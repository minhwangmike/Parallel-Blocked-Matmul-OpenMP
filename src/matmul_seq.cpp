#include "matmul.hpp"      // Khai báo các hàm (H01)
#include "matmul_tile.hpp" // Khai báo hàm tile (H03-H05)
#include <cstring>         // memset — khởi tạo vùng nhớ về 0

// ============================================================
// Thuật toán 1: i-j-k (tự nhiên nhất, ít tối ưu cache nhất)
//
// Cách hiểu: với mỗi ô C[i][j], ta tính tổng A[i][0]*B[0][j] + A[i][1]*B[1][j] + ...
// Vấn đề: vòng lặp trong cùng (k) truy cập B theo cột → không liên tục trong RAM
// ============================================================
void matmul_ijk(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n) {
    // Duyệt qua từng hàng i của C (và A)
    for (std::size_t i = 0; i < m; ++i) {
        // Duyệt qua từng cột j của C (và B)
        for (std::size_t j = 0; j < n; ++j) {
            double sum = 0.0;
            // Tính tổng tích: C[i][j] = Σ A[i][p] * B[p][j]
            for (std::size_t p = 0; p < k; ++p) {
                // A[i][p] = A[i*k + p] (hàng i, cột p)
                // B[p][j] = B[p*n + j] (hàng p, cột j)
                sum += A[i * k + p] * B[p * n + j];
            }
            C[i * n + j] = sum;  // Gán kết quả vào C[i][j]
        }
    }
}

// ============================================================
// Thuật toán 2: i-k-j (cache-friendly hơn — khuyên dùng)
//
// Thủ thuật: đổi thứ tự vòng j và k.
// Khi k cố định, vòng j duyệt B[k][0..n-1] và C[i][0..n-1] liên tục → cache tốt!
// ============================================================
void matmul_ikj(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n) {
    // Bước 1: Khởi tạo C = 0 (vì ta sẽ cộng dần vào C)
    // memset đặt toàn bộ vùng nhớ của C về 0 — nhanh hơn vòng lặp
    std::memset(C, 0, m * n * sizeof(double));

    for (std::size_t i = 0; i < m; ++i) {
        for (std::size_t p = 0; p < k; ++p) {
            // Lấy A[i][p] ra biến tạm — tránh đọc lại từ RAM nhiều lần
            double a_ip = A[i * k + p];

            // Vòng j: cập nhật cả hàng i của C cùng lúc
            // B[p][j] và C[i][j] đều truy cập liên tục trong RAM → rất nhanh!
            for (std::size_t j = 0; j < n; ++j) {
                C[i * n + j] += a_ip * B[p * n + j];
            }
        }
    }
}

// ============================================================
// Thuật toán 3: Chia block (Tiled Matrix Multiplication)
//
// Ý tưởng: thay vì duyệt toàn bộ ma trận, chia thành các ô nhỏ (tile)
// vừa đủ để fit vào cache L1/L2. Tính từng cặp tile_A × tile_B → tile_C.
// ============================================================
void matmul_tile(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size) {
    // Khởi tạo C = 0
    std::memset(C, 0, m * n * sizeof(double));

    // Duyệt qua các tile theo hàng (bước nhảy = tile_size)
    for (std::size_t i0 = 0; i0 < m; i0 += tile_size) {
        for (std::size_t j0 = 0; j0 < n; j0 += tile_size) {
            for (std::size_t p0 = 0; p0 < k; p0 += tile_size) {

                // Tính ranh giới thực của tile (đề phòng tile cuối bị thừa)
                std::size_t i_end = std::min(i0 + tile_size, m);
                std::size_t j_end = std::min(j0 + tile_size, n);
                std::size_t p_end = std::min(p0 + tile_size, k);

                // Tính phần đóng góp của tile này vào C
                matmul_tile_block(
                    A + i0 * k + p0,  // Góc trên-trái của tile_A
                    B + p0 * n + j0,  // Góc trên-trái của tile_B
                    C + i0 * n + j0,  // Góc trên-trái của tile_C
                    i_end - i0,       // Số hàng thực của tile
                    p_end - p0,       // Chiều k thực của tile
                    j_end - j0,       // Số cột thực của tile
                    k,                // lda = số cột của A đầy đủ
                    n,                // ldb = số cột của B đầy đủ
                    n                 // ldc = số cột của C đầy đủ
                );
            }
        }
    }
}

// ============================================================
// Cài đặt hàm tile_block (khai báo trong matmul_tile.hpp)
// Tính đóng góp của một cặp tile vào tile kết quả
// ============================================================
void matmul_tile_block(
    const double* A, const double* B, double* C,
    std::size_t tile_rows, std::size_t tile_inner, std::size_t tile_cols,
    std::size_t lda, std::size_t ldb, std::size_t ldc) {

    for (std::size_t i = 0; i < tile_rows; ++i) {
        for (std::size_t p = 0; p < tile_inner; ++p) {
            double a_ip = A[i * lda + p];  // Lấy phần tử A tương ứng
            for (std::size_t j = 0; j < tile_cols; ++j) {
                // Cộng dồn vào C (không reset vì nhiều tile đóng góp vào cùng 1 ô C)
                C[i * ldc + j] += a_ip * B[p * ldb + j];
            }
        }
    }
}