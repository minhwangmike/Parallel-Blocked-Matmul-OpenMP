#pragma once          // Đảm bảo file này chỉ được đọc 1 lần khi biên dịch
#include <cstddef>    // Cung cấp kiểu std::size_t (số nguyên không âm, dùng cho kích thước)

// ============================================================
// Nhân ma trận tuần tự (Sequential Matrix Multiplication)
// Ma trận lưu theo hàng (row-major): phần tử [i][j] = data[i*cols + j]
// A có kích thước m×k, B có kích thước k×n, kết quả C có kích thước m×n
// ============================================================

// Thuật toán i-j-k: vòng lặp ngoài theo hàng i, giữa theo cột j, trong theo k
// Đây là cách viết tự nhiên nhất nhưng không tối ưu cache
void matmul_ijk(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n);

// Thuật toán i-k-j: đổi thứ tự vòng lặp j và k
// Tối ưu hơn vì truy cập B theo hàng (cache-friendly)
void matmul_ikj(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n);

// Thuật toán chia block (tiled/blocked): chia ma trận thành các ô nhỏ (tile)
// Giúp tận dụng cache L1/L2 tốt hơn khi ma trận lớn
// tile_size: kích thước mỗi ô (thường là 32, 64 hoặc 128)
void matmul_tile(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size);