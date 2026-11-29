#include <cstdio>
#include <cmath>
#include <vector>
#include "matmul.hpp"
#include "matrix_cases.hpp"

static const double EPS = 1e-9;

bool check(const double* C, const std::vector<double>& expected,
           std::size_t size, const char* test_name, const char* algo_name) {
    for (std::size_t idx = 0; idx < size; ++idx) {
        if (std::fabs(C[idx] - expected[idx]) > EPS) {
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
    auto cases = get_matmul_cases();
    int pass = 0, fail = 0;

    for (const auto& tc : cases) {
        std::size_t m = tc.m, k = tc.k, n = tc.n;
        std::vector<double> C(m * n);

        printf("[Test] %s (%zux%zu * %zux%zu)\n", tc.name.c_str(), m, k, k, n);

        C.assign(m * n, 0.0);
        matmul_ijk(tc.A.data(), tc.B.data(), C.data(), m, k, n);
        if (check(C.data(), tc.expected, m * n, tc.name.c_str(), "ijk")) ++pass; else ++fail;

        C.assign(m * n, 0.0);
        matmul_ikj(tc.A.data(), tc.B.data(), C.data(), m, k, n);
        if (check(C.data(), tc.expected, m * n, tc.name.c_str(), "ikj")) ++pass; else ++fail;

        C.assign(m * n, 0.0);
        matmul_tile(tc.A.data(), tc.B.data(), C.data(), m, k, n, 2);
        if (check(C.data(), tc.expected, m * n, tc.name.c_str(), "tile(2)")) ++pass; else ++fail;

        printf("\n");
    }

    printf("=== Ket qua: %d PASS, %d FAIL ===\n", pass, fail);
    return (fail == 0) ? 0 : 1;
}