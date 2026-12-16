#include "matmul.hpp"
#include "matmul_tile.hpp"
#include <algorithm>
#include <stdexcept>

#if defined(_MSC_VER)
#define MATMUL_RESTRICT __restrict
#elif defined(__GNUC__) || defined(__clang__)
#define MATMUL_RESTRICT __restrict__
#else
#define MATMUL_RESTRICT
#endif

#if (defined(_MSC_VER) && defined(_OPENMP) && _OPENMP != 200203) || \
    (!defined(_MSC_VER) && (defined(_OPENMP) || defined(MATMUL_ENABLE_OMP_SIMD)))
#define MATMUL_HAS_OMP_SIMD 1
#else
#define MATMUL_HAS_OMP_SIMD 0
#endif

#if defined(_MSC_VER)
#define MATMUL_NOINLINE __declspec(noinline)
#elif defined(__GNUC__) && !defined(__clang__)
#define MATMUL_NOINLINE __attribute__((noinline, noclone))
#elif defined(__clang__)
#define MATMUL_NOINLINE __attribute__((noinline))
#else
#define MATMUL_NOINLINE
#endif

#if defined(__GNUC__) && !defined(__clang__)
#define MATMUL_NO_VECTORIZE __attribute__((noinline, optimize("no-tree-vectorize")))
#else
#define MATMUL_NO_VECTORIZE
#endif

namespace {

void check_tile_size(std::size_t tile_size) {
    if (tile_size == 0) {
        throw std::invalid_argument("tile_size must be positive");
    }
}

using TileKernel = void (*)(const double*, const double*, double*,
                            std::size_t, std::size_t, std::size_t,
                            std::size_t, std::size_t, std::size_t);

void compute_tile_with_kernel(const double* A, const double* B, double* C,
                              std::size_t m, std::size_t k, std::size_t n,
                              std::size_t row, std::size_t col,
                              std::size_t tile_size, TileKernel kernel) {
    const std::size_t rows = std::min(tile_size, m - row);
    const std::size_t cols = std::min(tile_size, n - col);
    double* output = C + row * n + col;
    for (std::size_t i = 0; i < rows; ++i) {
        std::fill_n(output + i * n, cols, 0.0);
    }

    for (std::size_t p = 0; p < k;) {
        const std::size_t inner = std::min(tile_size, k - p);
        kernel(A + row * k + p, B + p * n + col, output,
               rows, inner, cols, k, n, n);
        p += inner;
    }
}

void run_blocked(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size, TileKernel kernel) {
    check_tile_size(tile_size);
    if (m == 0 || n == 0) {
        return;
    }
    for (std::size_t i0 = 0; i0 < m;) {
        const std::size_t rows = std::min(tile_size, m - i0);
        for (std::size_t j0 = 0; j0 < n;) {
            const std::size_t cols = std::min(tile_size, n - j0);
            compute_tile_with_kernel(A, B, C, m, k, n, i0, j0, tile_size, kernel);
            j0 += cols;
        }
        i0 += rows;
    }
}

} // namespace

bool matmul_omp_simd_active() {
    return MATMUL_HAS_OMP_SIMD != 0;
}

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
    if (m == 0 || n == 0) {
        return;
    }
    std::fill_n(C, m * n, 0.0);
    for (std::size_t i = 0; i < m; ++i) {
        for (std::size_t p = 0; p < k; ++p) {
            const double a_ip = A[i * k + p];
            for (std::size_t j = 0; j < n; ++j) {
                C[i * n + j] += a_ip * B[p * n + j];
            }
        }
    }
}

MATMUL_NOINLINE
void matmul_tile_block(
    const double* A, const double* B, double* C,
    std::size_t tile_rows, std::size_t tile_inner, std::size_t tile_cols,
    std::size_t lda, std::size_t ldb, std::size_t ldc) {
    for (std::size_t i = 0; i < tile_rows; ++i) {
        for (std::size_t p = 0; p < tile_inner; ++p) {
            const double a_ip = A[i * lda + p];
            const double* b_row = B + p * ldb;
            double* c_row = C + i * ldc;
            for (std::size_t j = 0; j < tile_cols; ++j) {
                c_row[j] += a_ip * b_row[j];
            }
        }
    }
}

MATMUL_NO_VECTORIZE
void matmul_tile_block_nosimd(
    const double* A, const double* B, double* C,
    std::size_t tile_rows, std::size_t tile_inner, std::size_t tile_cols,
    std::size_t lda, std::size_t ldb, std::size_t ldc) {
    for (std::size_t i = 0; i < tile_rows; ++i) {
        for (std::size_t p = 0; p < tile_inner; ++p) {
            const double a_ip = A[i * lda + p];
            const double* b_row = B + p * ldb;
            double* c_row = C + i * ldc;
#if defined(_MSC_VER)
#pragma loop(no_vector)
#elif defined(__clang__)
#pragma clang loop vectorize(disable)
#endif
            for (std::size_t j = 0; j < tile_cols; ++j) {
                c_row[j] += a_ip * b_row[j];
            }
        }
    }
}

void matmul_tile_block_simd(
    const double* A, const double* B, double* C,
    std::size_t tile_rows, std::size_t tile_inner, std::size_t tile_cols,
    std::size_t lda, std::size_t ldb, std::size_t ldc) {
    for (std::size_t i = 0; i < tile_rows; ++i) {
        for (std::size_t p = 0; p < tile_inner; ++p) {
            const double a_ip = A[i * lda + p];
            const double* MATMUL_RESTRICT b_row = B + p * ldb;
            double* MATMUL_RESTRICT c_row = C + i * ldc;
#if MATMUL_HAS_OMP_SIMD
#pragma omp simd
#endif
            for (std::size_t j = 0; j < tile_cols; ++j) {
                c_row[j] += a_ip * b_row[j];
            }
        }
    }
}

void matmul_tile_update(
    const double* A, const double* B, double* C,
    std::size_t m, std::size_t k, std::size_t n,
    std::size_t row, std::size_t col,
    std::size_t tile_size,
    bool use_simd) {
    check_tile_size(tile_size);
    if (row >= m || col >= n) {
        return;
    }
    TileKernel kernel = use_simd ? matmul_tile_block_simd : matmul_tile_block_nosimd;
    compute_tile_with_kernel(A, B, C, m, k, n, row, col, tile_size, kernel);
}

void matmul_tile(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size) {
    run_blocked(A, B, C, m, k, n, tile_size, matmul_tile_block);
}

void matmul_tile_nosimd(const double* A, const double* B, double* C,
                        std::size_t m, std::size_t k, std::size_t n,
                        std::size_t tile_size) {
    run_blocked(A, B, C, m, k, n, tile_size, matmul_tile_block_nosimd);
}

void matmul_tile_simd(const double* A, const double* B, double* C,
                      std::size_t m, std::size_t k, std::size_t n,
                      std::size_t tile_size) {
    run_blocked(A, B, C, m, k, n, tile_size, matmul_tile_block_simd);
}
