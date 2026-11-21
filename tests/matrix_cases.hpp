#pragma once
#include <vector>    // std::vector — mảng động, tự quản lý bộ nhớ
#include <string>    // std::string — chuỗi ký tự

// Cấu trúc lưu một bộ test case
struct MatmulCase {
    std::string name;              // Tên test case (để dễ đọc khi báo lỗi)
    std::size_t m, k, n;          // Kích thước: A(m×k), B(k×n), C(m×n)
    std::vector<double> A;        // Ma trận A, lưu theo hàng (row-major)
    std::vector<double> B;        // Ma trận B, lưu theo hàng
    std::vector<double> expected; // Kết quả đúng C = A*B, tính tay trước
};

// Hàm trả về danh sách tất cả các test case
// Từ khóa inline: hàm được nhúng trực tiếp vào nơi gọi, tránh lỗi "định nghĩa nhiều lần"
inline std::vector<MatmulCase> get_matmul_cases() {
    return {
        // ── Test 1: Ma trận 2×2 ──────────────────────────────────
        // A = | 1 2 |    B = | 5 6 |
        //     | 3 4 |        | 7 8 |
        //
        // C[0][0] = 1*5 + 2*7 = 19    C[0][1] = 1*6 + 2*8 = 22
        // C[1][0] = 3*5 + 4*7 = 43    C[1][1] = 3*6 + 4*8 = 50
        {
            "2x2 co ban",
            2, 2, 2,
            {1.0, 2.0,
             3.0, 4.0},         // A (đọc theo hàng: hàng 0 rồi hàng 1)
            {5.0, 6.0,
             7.0, 8.0},         // B
            {19.0, 22.0,
             43.0, 50.0}        // Kết quả mong đợi C
        },

        // ── Test 2: Ma trận 1×1 (trường hợp biên nhỏ nhất) ──────
        // A = | 3 |   B = | 4 |   C = | 12 |
        {
            "1x1 bien nho",
            1, 1, 1,
            {3.0},
            {4.0},
            {12.0}
        },

        // ── Test 3: Ma trận chữ nhật 2×3 nhân 3×2 ───────────────
        // A(2×3) * B(3×2) → C(2×2)
        // A = | 1 2 3 |    B = | 7  8  |
        //     | 4 5 6 |        | 9  10 |
        //                      | 11 12 |
        //
        // C[0][0] = 1*7 + 2*9 + 3*11 = 7+18+33 = 58
        // C[0][1] = 1*8 + 2*10+ 3*12 = 8+20+36 = 64
        // C[1][0] = 4*7 + 5*9 + 6*11 = 28+45+66 = 139
        // C[1][1] = 4*8 + 5*10+ 6*12 = 32+50+72 = 154
        {
            "2x3 nhan 3x2",
            2, 3, 2,
            {1.0, 2.0, 3.0,
             4.0, 5.0, 6.0},
            {7.0,  8.0,
             9.0,  10.0,
             11.0, 12.0},
            {58.0, 64.0,
             139.0, 154.0}
        },

        // ── Test 4: Ma trận đơn vị (Identity matrix) ─────────────
        // A*I = A, nhân với ma trận đơn vị cho ra chính nó
        // I = | 1 0 |
        //     | 0 1 |
        {
            "nhan voi ma tran don vi",
            2, 2, 2,
            {3.0, 5.0,
             7.0, 2.0},
            {1.0, 0.0,   // Ma trận đơn vị I
             0.0, 1.0},
            {3.0, 5.0,   // Kết quả = chính A
             7.0, 2.0}
        },

        // ── Test 5: Có phần tử 0 ─────────────────────────────────
        {
            "co phan tu zero",
            2, 2, 2,
            {0.0, 0.0,
             0.0, 0.0},  // Ma trận toàn 0
            {5.0, 6.0,
             7.0, 8.0},
            {0.0, 0.0,   // 0 * bất cứ gì = 0
             0.0, 0.0}
        },
    };
}