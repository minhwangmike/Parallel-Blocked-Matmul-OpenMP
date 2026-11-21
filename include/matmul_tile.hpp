#pragma once
#include <cstddef>

// ============================================================
// Hàm tính một tile (ô nhỏ) trong thuật toán nhân ma trận chia block
//
// Mục đích: tính phần đóng góp của ô tile_A (trong A) và ô tile_B (trong B)
// vào ô kết quả tile_C (trong C). Minh sẽ dùng lại hàm này trong OpenMP.
//
// Tham số:
//   A, B, C    : con trỏ tới đầu (góc trên-trái) của ô tile tương ứng
//   tile_rows  : số hàng của tile C (và tile A)
//   tile_inner : chiều "trong" (cột của A = hàng của B)
//   tile_cols  : số cột của tile C (và tile B)
//   lda        : số cột của ma trận A đầy đủ (leading dimension của A)
//   ldb        : số cột của ma trận B đầy đủ (leading dimension của B)
//   ldc        : số cột của ma trận C đầy đủ (leading dimension của C)
// ============================================================
void matmul_tile_block(
    const double* A, const double* B, double* C,
    std::size_t tile_rows,
    std::size_t tile_inner,
    std::size_t tile_cols,
    std::size_t lda,
    std::size_t ldb,
    std::size_t ldc
);