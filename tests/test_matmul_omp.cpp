#include "input_generator.hpp"
#include "matmul.hpp"
#include "matmul_omp.hpp"
#include "matrix_cases.hpp"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <limits>
#include <omp.h>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {

using Multiply = int (*)(const double*, const double*, double*,
                         std::size_t, std::size_t, std::size_t, std::size_t, int);

struct Algorithm {
    const char* name;
    Multiply run;
};

const Algorithm algorithms[] = {{"rows", matmul_rows}, {"tiles", matmul_tiles}};
const double nan_value = std::numeric_limits<double>::quiet_NaN();
int checks = 0;

bool fail(const std::string& message) {
    std::fprintf(stderr, "%s\n", message.c_str());
    return false;
}

std::string describe(const std::string& name, const Algorithm& algorithm, std::size_t block, int threads) {
    return name + " " + algorithm.name + " block=" + std::to_string(block) +
           " threads=" + std::to_string(threads);
}

std::string element(std::size_t index, std::size_t n, double actual, double expected) {
    char text[160];
    std::snprintf(text, sizeof text, " C[%zu,%zu]: %.17g expected %.17g",
                  index / n, index % n, actual, expected);
    return text;
}

bool check_threads(int actual, int requested, const std::string& where) {
    const bool limited = requested > omp_get_thread_limit();
    if (actual < 1 || actual > requested || (!limited && actual != requested)) {
        return fail(where + ": requested " + std::to_string(requested) +
                    " threads, got " + std::to_string(actual));
    }
    return true;
}

bool check_close(const std::vector<double>& actual, const std::vector<double>& expected,
                 std::size_t n, const std::string& where) {
    for (std::size_t i = 0; i < expected.size(); ++i) {
        const double error = std::abs(actual[i] - expected[i]);
        if (!(error <= 1e-12 + 1e-9 * std::abs(expected[i]))) {
            return fail(where + element(i, n, actual[i], expected[i]));
        }
    }
    return true;
}

bool check_identical(const std::vector<double>& actual, const std::vector<double>& expected,
                     std::size_t n, const std::string& where) {
    for (std::size_t i = 0; i < expected.size(); ++i) {
        if (std::memcmp(&actual[i], &expected[i], sizeof(double)) != 0) {
            return fail(where + " differs from sequential blocked result" +
                        element(i, n, actual[i], expected[i]));
        }
    }
    return true;
}

MatmulCase generated(const char* name, std::size_t m, std::size_t k, std::size_t n, std::uint64_t seed) {
    MatmulCase tc{name, m, k, n, parallel::generate_matrix(m, k, seed),
                  parallel::generate_matrix(k, n, seed + 1), std::vector<double>(m * n)};
    for (double& value : tc.A) {
        value = 2.0 * value - 1.0;
    }
    for (double& value : tc.B) {
        value = 2.0 * value - 1.0;
    }
    matmul_ijk(tc.A.data(), tc.B.data(), tc.expected.data(), m, k, n);
    return tc;
}

std::vector<MatmulCase> all_cases() {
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
    cases.push_back(generated("67x45 times 45x53", 67, 45, 53, 7));
    cases.push_back(generated("1x33 times 33x17", 1, 33, 17, 11));
    cases.push_back(generated("31x1 times 1x29", 31, 1, 29, 13));
    cases.push_back(generated("17x9 times 9x3", 17, 9, 3, 17));
    cases.push_back(generated("3x4 times 4x5", 3, 4, 5, 19));
    return cases;
}

bool check_results() {
    for (const auto& tc : all_cases()) {
        for (std::size_t block : {1, 2, 3, 4, 8, 16, 64}) {
            std::vector<double> blocked(tc.m * tc.n);
            matmul_tile(tc.A.data(), tc.B.data(), blocked.data(), tc.m, tc.k, tc.n, block);
            for (const auto& algorithm : algorithms) {
                for (int threads : {1, 2, 3, 4, 8}) {
                    const auto where = describe(tc.name, algorithm, block, threads);
                    std::vector<double> output(tc.m * tc.n, nan_value);
                    const int actual = algorithm.run(tc.A.data(), tc.B.data(), output.data(),
                                                     tc.m, tc.k, tc.n, block, threads);
                    if (!check_threads(actual, threads, where) ||
                        !check_close(output, tc.expected, tc.n, where) ||
                        !check_identical(output, blocked, tc.n, where)) {
                        return false;
                    }
                    ++checks;
                }
            }
        }
    }
    return true;
}

bool check_repeated_runs() {
    const auto tc = generated("repeat 67x45 times 45x53", 67, 45, 53, 23);
    const std::size_t block = 8;
    std::vector<double> blocked(tc.m * tc.n);
    matmul_tile(tc.A.data(), tc.B.data(), blocked.data(), tc.m, tc.k, tc.n, block);
    for (const auto& algorithm : algorithms) {
        for (int threads : {4, 8}) {
            const auto where = describe(tc.name, algorithm, block, threads);
            std::vector<double> output(tc.m * tc.n);
            for (int run = 1; run <= 50; ++run) {
                std::fill(output.begin(), output.end(), run % 2 ? nan_value : 12345.6789);
                const int actual = algorithm.run(tc.A.data(), tc.B.data(), output.data(),
                                                 tc.m, tc.k, tc.n, block, threads);
                const auto attempt = where + " run=" + std::to_string(run);
                if (!check_threads(actual, threads, attempt) ||
                    !check_identical(output, blocked, tc.n, attempt)) {
                    return false;
                }
                ++checks;
            }
        }
    }
    return true;
}

bool check_empty_dimensions() {
    const std::vector<double> zeros(3 * 4, 0.0);
    for (const auto& algorithm : algorithms) {
        for (int threads : {1, 4}) {
            const auto where = describe("empty dimension", algorithm, 2, threads);
            std::vector<double> b(3 * 4, 1.0);
            if (!check_threads(algorithm.run(nullptr, b.data(), nullptr, 0, 3, 4, 2, threads), threads, where + " m=0") ||
                !check_threads(algorithm.run(b.data(), nullptr, nullptr, 4, 3, 0, 2, threads), threads, where + " n=0")) {
                return false;
            }
            std::vector<double> output(3 * 4, nan_value);
            const int actual = algorithm.run(nullptr, nullptr, output.data(), 3, 0, 4, 2, threads);
            if (!check_threads(actual, threads, where + " k=0") ||
                !check_identical(output, zeros, 4, where + " k=0")) {
                return false;
            }
            checks += 3;
        }
    }
    return true;
}

bool check_invalid_arguments() {
    const auto tc = get_matmul_cases().front();
    const std::pair<std::size_t, int> invalid[] = {{0, 2}, {4, 0}, {4, -1}, {0, 0}};
    for (const auto& algorithm : algorithms) {
        for (const auto& [block, threads] : invalid) {
            const auto where = describe("invalid", algorithm, block, threads);
            std::vector<double> output(tc.m * tc.n, 7.5);
            bool rejected = false;
            try {
                algorithm.run(tc.A.data(), tc.B.data(), output.data(), tc.m, tc.k, tc.n, block, threads);
            } catch (const std::invalid_argument&) {
                rejected = true;
            }
            if (!rejected) {
                return fail(where + ": expected std::invalid_argument");
            }
            for (double value : output) {
                if (value != 7.5) {
                    return fail(where + ": C was modified before rejecting arguments");
                }
            }
            ++checks;
        }
    }
    return true;
}

}

int main() {
    omp_set_dynamic(0);
    try {
        if (!check_results() || !check_repeated_runs() ||
            !check_empty_dimensions() || !check_invalid_arguments()) {
            return 1;
        }
    } catch (const std::exception& error) {
        std::fprintf(stderr, "Unexpected exception: %s\n", error.what());
        return 1;
    }
    std::printf("%d OpenMP matrix checks passed (thread limit %d)\n", checks, omp_get_thread_limit());
    return 0;
}
