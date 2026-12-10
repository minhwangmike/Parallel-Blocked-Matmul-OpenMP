#include "matmul.hpp"
#include "matmul_omp.hpp"
#include "matrix_cases.hpp"

#include <cmath>
#include <cstdio>
#include <limits>
#include <omp.h>
#include <vector>

int main() {
    omp_set_dynamic(0);
    auto cases = get_matmul_cases();
    MatmulCase odd{"5x7 times 7x9", 5, 7, 9, {}, {}, {}};
    for (std::size_t i = 0; i < odd.m * odd.k; ++i) {
        odd.A.push_back((static_cast<int>(i % 11) - 5) / 8.0);
    }
    for (std::size_t j = 0; j < odd.k * odd.n; ++j) {
        odd.B.push_back((static_cast<int>(j % 13) - 6) / 4.0);
    }
    odd.expected.resize(odd.m * odd.n);
    matmul_ijk(odd.A.data(), odd.B.data(), odd.expected.data(), odd.m, odd.k, odd.n);
    cases.push_back(odd);

    int passed = 0;
    for (const auto& tc : cases) {
        for (auto multiply : {matmul_rows, matmul_tiles}) {
            for (std::size_t block : {1, 2, 4, 16}) {
                for (int threads : {1, 2, 4}) {
                    std::vector<double> output(tc.m * tc.n, std::numeric_limits<double>::quiet_NaN());
                    int actual = multiply(tc.A.data(), tc.B.data(), output.data(),
                                          tc.m, tc.k, tc.n, block, threads);
                    const char* algorithm = multiply == matmul_rows ? "rows" : "tiles";
                    if (actual != threads) {
                        std::fprintf(stderr, "%s %s: requested %d threads, got %d\n",
                                     tc.name.c_str(), algorithm, threads, actual);
                        return 1;
                    }
                    for (std::size_t i = 0; i < output.size(); ++i) {
                        double error = std::abs(output[i] - tc.expected[i]);
                        if (!(error <= 1e-12 + 1e-9 * std::abs(tc.expected[i]))) {
                            std::fprintf(stderr, "%s %s block=%zu threads=%d C[%zu,%zu]: %.17g expected %.17g\n",
                                         tc.name.c_str(), algorithm, block, threads,
                                         i / tc.n, i % tc.n, output[i], tc.expected[i]);
                            return 1;
                        }
                    }
                    ++passed;
                }
            }
        }
    }
    std::printf("%d matrix checks passed\n", passed);
    return 0;
}
