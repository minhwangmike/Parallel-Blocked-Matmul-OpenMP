#include <cstdio>    // printf — in ra màn hình
#include <cmath>     // std::fabs — giá trị tuyệt đối
#include <vector>    // std::vector
#include "matmul.hpp"           // Các hàm cần test
#include "matrix_cases.hpp"     // Các bộ dữ liệu test (H02)

// Giá trị sai số cho phép khi so sánh số thực
// (do máy tính tính số thực có thể sai một chút ở chữ số cuối)
static const double EPS = 1e-9;

// Hàm kiểm tra kết quả: so sánh C tính được với expected
// Trả về true nếu tất cả phần tử sai số < EPS
bool check(const double* C, const std::vector<double>& expected,
           std::size_t size, const char* test_name, const char* algo_name) {
    for (std::size_t idx = 0; idx < size; ++idx) {
        if (std::fabs(C[idx] - expected[idx]) > EPS) {
            // In thông báo lỗi chi tiết
            printf("  [FAIL] %s / %s: vi tri %zu got=%.6f expected=%.6f\n",
                   test_name, algo_name, idx, C[idx], expected[idx]);
            return false;
        }
    }
    printf("  [PASS] %s / %s\n", test_name, algo_name);
    return true;
}

int main() {
    printf("=== Kiem thu nhan ma tran tuan tu ===\n\n");

    // Lấy tất cả test case từ H02
    auto cases = get_matmul_cases();

    int pass = 0, fail = 0;

    // Duyệt qua từng test case
    for (const auto& tc : cases) {
        std::size_t m = tc.m, k = tc.k, n = tc.n;

        // Cấp phát mảng kết quả C (m*n phần tử)
        std::vector<double> C(m * n);

        printf("[Test] %s (%zux%zu * %zux%zu)\n", tc.name.c_str(), m, k, k, n);

        // ── Kiểm tra thuật toán ijk ──
        C.assign(m * n, 0.0);  // Reset C về 0
        matmul_ijk(tc.A.data(), tc.B.data(), C.data(), m, k, n);
        if (check(C.data(), tc.expected, m * n, tc.name.c_str(), "ijk")) ++pass;
        else ++fail;

        // ── Kiểm tra thuật toán ikj ──
        C.assign(m * n, 0.0);
        matmul_ikj(tc.A.data(), tc.B.data(), C.data(), m, k, n);
        if (check(C.data(), tc.expected, m * n, tc.name.c_str(), "ikj")) ++pass;
        else ++fail;

        // ── Kiểm tra thuật toán tile (tile_size = 2) ──
        C.assign(m * n, 0.0);
        matmul_tile(tc.A.data(), tc.B.data(), C.data(), m, k, n, 2);
        if (check(C.data(), tc.expected, m * n, tc.name.c_str(), "tile(2)")) ++pass;
        else ++fail;

        printf("\n");
    }

    printf("=== Ket qua: %d PASS, %d FAIL ===\n", pass, fail);

    // Trả về 0 nếu tất cả pass, 1 nếu có lỗi (CMake/CTest đọc giá trị này)
    return (fail == 0) ? 0 : 1;
}