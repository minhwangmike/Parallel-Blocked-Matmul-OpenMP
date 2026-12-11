#pragma once
#include <cstddef>

// Accumulates a single tile product C_tile += A_tile * B_tile with strides lda, ldb, ldc.
void matmul_tile_block(
    const double* A, const double* B, double* C,
    std::size_t tile_rows,
    std::size_t tile_inner,
    std::size_t tile_cols,
    std::size_t lda,
    std::size_t ldb,
    std::size_t ldc
);

void matmul_tile_block_nosimd(
    const double* A, const double* B, double* C,
    std::size_t tile_rows,
    std::size_t tile_inner,
    std::size_t tile_cols,
    std::size_t lda,
    std::size_t ldb,
    std::size_t ldc
);

void matmul_tile_block_simd(
    const double* A, const double* B, double* C,
    std::size_t tile_rows,
    std::size_t tile_inner,
    std::size_t tile_cols,
    std::size_t lda,
    std::size_t ldb,
    std::size_t ldc
);

// Zeroes and computes output tile at (row, col) across the full K dimension, clipping boundaries.
void matmul_tile_update(
    const double* A, const double* B, double* C,
    std::size_t m, std::size_t k, std::size_t n,
    std::size_t row, std::size_t col,
    std::size_t tile_size,
    bool use_simd = false
);

// Reports whether this build enabled the OpenMP simd directive in matmul_tile_block_simd.
bool matmul_omp_simd_active();
