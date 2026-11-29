#include "matmul.hpp"
#include "matmul_tile.hpp"
#include <cstring>
#include <algorithm>

void matmul_ijk(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n) {
    for (std::size_t i = 0; i < m; ++i) {
        for (std::size_t j = 0; j < n; ++j) {
            double sum = 0.0;
            for (std::size_t p = 0; p < k; ++p) {
                sum += A[i * k + p] * B[p * n + j];
            }
            C[i * n + j] = sum;
        }
    }
}

void matmul_ikj(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n) {
    std::memset(C, 0, m * n * sizeof(double));
    for (std::size_t i = 0; i < m; ++i) {
        for (std::size_t p = 0; p < k; ++p) {
            double a_ip = A[i * k + p];
            for (std::size_t j = 0; j < n; ++j) {
                C[i * n + j] += a_ip * B[p * n + j];
            }
        }
    }
}

void matmul_tile_block(
    const double* A, const double* B, double* C,
    std::size_t tile_rows, std::size_t tile_inner, std::size_t tile_cols,
    std::size_t lda, std::size_t ldb, std::size_t ldc) {

    for (std::size_t i = 0; i < tile_rows; ++i) {
        for (std::size_t p = 0; p < tile_inner; ++p) {
            double a_ip = A[i * lda + p];
            for (std::size_t j = 0; j < tile_cols; ++j) {
                C[i * ldc + j] += a_ip * B[p * ldb + j];
            }
        }
    }
}

void matmul_tile(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size) {
    std::memset(C, 0, m * n * sizeof(double));
    for (std::size_t i0 = 0; i0 < m; i0 += tile_size) {
        for (std::size_t j0 = 0; j0 < n; j0 += tile_size) {
            for (std::size_t p0 = 0; p0 < k; p0 += tile_size) {
                std::size_t i_end = std::min(i0 + tile_size, m);
                std::size_t j_end = std::min(j0 + tile_size, n);
                std::size_t p_end = std::min(p0 + tile_size, k);

                matmul_tile_block(
                    A + i0 * k + p0,
                    B + p0 * n + j0,
                    C + i0 * n + j0,
                    i_end - i0,
                    p_end - p0,
                    j_end - j0,
                    k, n, n
                );
            }
        }
    }
}