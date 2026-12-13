#pragma once
#include <cstddef>
#include <string>
#include <vector>

struct MatmulCase {
    std::string name;
    std::size_t m, k, n;
    std::vector<double> A;
    std::vector<double> B;
    std::vector<double> expected;
};

inline std::vector<MatmulCase> get_matmul_cases() {
    return {
        {
            "2x2 co ban",
            2, 2, 2,
            {1.0, 2.0, 3.0, 4.0},
            {5.0, 6.0, 7.0, 8.0},
            {19.0, 22.0, 43.0, 50.0}
        },
        {
            "1x1 bien nho",
            1, 1, 1,
            {3.0},
            {4.0},
            {12.0}
        },
        {
            "2x3 nhan 3x2",
            2, 3, 2,
            {1.0, 2.0, 3.0, 4.0, 5.0, 6.0},
            {7.0, 8.0, 9.0, 10.0, 11.0, 12.0},
            {58.0, 64.0, 139.0, 154.0}
        },
        {
            "nhan voi ma tran don vi",
            2, 2, 2,
            {3.0, 5.0, 7.0, 2.0},
            {1.0, 0.0, 0.0, 1.0},
            {3.0, 5.0, 7.0, 2.0}
        },
        {
            "co phan tu zero",
            2, 2, 2,
            {0.0, 0.0, 0.0, 0.0},
            {5.0, 6.0, 7.0, 8.0},
            {0.0, 0.0, 0.0, 0.0}
        },
        {
            "3x2 nhan 2x4 so am",
            3, 2, 4,
            {1.5, -2.0, 0.0, 3.5, -1.0, 0.5},
            {2.0, -1.0, 0.5, 4.0, -3.0, 2.0, 1.0, -0.5},
            {9.0, -5.5, -1.25, 7.0, -10.5, 7.0, 3.5, -1.75, -3.5, 2.0, 0.0, -4.25}
        }
    };
}
