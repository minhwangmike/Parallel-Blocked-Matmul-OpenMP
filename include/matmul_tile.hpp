#pragma once
#include <cstddef>

void matmul_tile_block(
    const double* A, const double* B, double* C,
    std::size_t tile_rows,
    std::size_t tile_inner,
    std::size_t tile_cols,
    std::size_t lda,
    std::size_t ldb,
    std::size_t ldc
);