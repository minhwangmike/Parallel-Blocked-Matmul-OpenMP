#include "matmul_omp.hpp"
#include "matmul_tile.hpp"

#include <algorithm>
#include <omp.h>
#include <stdexcept>

namespace {

void check_config(std::size_t tile_size, int requested_threads) {
    if (tile_size == 0 || requested_threads <= 0) {
        throw std::invalid_argument("tile_size and requested_threads must be positive");
    }
}

std::size_t tile_count(std::size_t length, std::size_t tile_size) {
    return length / tile_size + (length % tile_size != 0);
}

// One worker initializes its output tile and computes its entire inner product.
void compute_output_tile(const double* A, const double* B, double* C,
                         std::size_t m, std::size_t k, std::size_t n,
                         std::size_t row, std::size_t col, std::size_t tile_size) {
    const std::size_t rows = std::min(tile_size, m - row);
    const std::size_t cols = std::min(tile_size, n - col);
    double* output = C + row * n + col;
    for (std::size_t i = 0; i < rows; ++i) {
        std::fill_n(output + i * n, cols, 0.0);
    }

    for (std::size_t p = 0; p < k; ) {
        const std::size_t inner = std::min(tile_size, k - p);
        matmul_tile_block(A + row * k + p, B + p * n + col, output,
                          rows, inner, cols, k, n, n);
        p += inner;
    }
}

} // namespace

int matmul_rows(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n,
                std::size_t tile_size, int requested_threads) {
    check_config(tile_size, requested_threads);
    const std::size_t row_tiles = tile_count(m, tile_size);
    const std::size_t col_tiles = tile_count(n, tile_size);
    int actual_threads = 0;
    #pragma omp parallel num_threads(requested_threads)
    {
        #pragma omp master
        {
            actual_threads = omp_get_num_threads();
        }

        // M02: a worker owns all column tiles of its assigned row strip.
        #pragma omp for schedule(static)
        for (std::size_t r = 0; r < row_tiles; ++r) {
            for (std::size_t c = 0; c < col_tiles; ++c) {
                compute_output_tile(A, B, C, m, k, n, r * tile_size, c * tile_size, tile_size);
            }
        }
    }
    return actual_threads;
}

int matmul_tiles(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size, int requested_threads) {
    check_config(tile_size, requested_threads);
    const std::size_t row_tiles = tile_count(m, tile_size);
    const std::size_t col_tiles = tile_count(n, tile_size);
    int actual_threads = 0;
    #pragma omp parallel num_threads(requested_threads)
    {
        #pragma omp master
        {
            actual_threads = omp_get_num_threads();
        }

        // M03: each (row tile, column tile) pair can go to a different worker.
        #pragma omp for collapse(2) schedule(static)
        for (std::size_t r = 0; r < row_tiles; ++r) {
            for (std::size_t c = 0; c < col_tiles; ++c) {
                compute_output_tile(A, B, C, m, k, n, r * tile_size, c * tile_size, tile_size);
            }
        }
    }
    return actual_threads;
}
