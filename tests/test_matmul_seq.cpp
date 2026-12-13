#include "input_generator.hpp"
#include "matmul.hpp"
#include "matmul_tile.hpp"
#include "matrix_cases.hpp"

#include <cmath>
#include <cstdio>
#include <limits>
#include <stdexcept>
#include <vector>

namespace {

constexpr double ABS_TOL = 1e-12;
constexpr double REL_TOL = 1e-9;

bool within_tolerance(double actual, double expected) {
    if (!std::isfinite(actual)) {
        return false;
    }
    return std::abs(actual - expected) <= ABS_TOL + REL_TOL * std::abs(expected);
}

bool check_matrix(const std::vector<double>& actual,
                  const std::vector<double>& expected,
                  std::size_t n,
                  const char* case_name,
                  const char* label) {
    if (actual.size() != expected.size()) {
        std::fprintf(stderr, "[FAIL] %s / %s: size mismatch\n", case_name, label);
        return false;
    }
    for (std::size_t idx = 0; idx < expected.size(); ++idx) {
        if (!within_tolerance(actual[idx], expected[idx])) {
            const std::size_t r = (n == 0) ? 0 : idx / n;
            const std::size_t c = (n == 0) ? 0 : idx % n;
            std::fprintf(stderr,
                         "[FAIL] %s / %s at C[%zu,%zu]: got=%.17g expected=%.17g\n",
                         case_name, label, r, c, actual[idx], expected[idx]);
            return false;
        }
    }
    return true;
}

template <class Fn>
bool run_and_verify_reuse(Fn&& fn,
                          const std::vector<double>& expected,
                          std::size_t n,
                          const char* case_name,
                          const char* label) {
    std::vector<double> C(expected.size(), std::numeric_limits<double>::quiet_NaN());
    fn(C.data());
    if (!check_matrix(C, expected, n, case_name, label)) {
        return false;
    }
    fn(C.data());
    if (!check_matrix(C, expected, n, case_name, label)) {
        std::fprintf(stderr, "[FAIL] %s / %s failed on repeated call reusing buffer C\n",
                     case_name, label);
        return false;
    }
    std::fill(C.begin(), C.end(), 12345.6789);
    fn(C.data());
    return check_matrix(C, expected, n, case_name, label);
}

MatmulCase make_reference_case(const char* name, std::size_t m, std::size_t k, std::size_t n,
                               std::uint64_t seed) {
    MatmulCase tc{name, m, k, n, {}, {}, {}};
    tc.A = parallel::generate_matrix(m, k, seed);
    tc.B = parallel::generate_matrix(k, n, seed + 1);
    for (double& v : tc.A) {
        v = v * 2.0 - 1.0;
    }
    for (double& v : tc.B) {
        v = v * 2.0 - 1.0;
    }
    tc.expected.assign(m * n, 0.0);
    matmul_ijk(tc.A.data(), tc.B.data(), tc.expected.data(), m, k, n);
    return tc;
}

template <class Fn>
bool expect_invalid_argument(Fn&& fn, const char* label) {
    try {
        fn();
    } catch (const std::invalid_argument&) {
        return true;
    }
    std::fprintf(stderr, "[FAIL] %s: expected std::invalid_argument\n", label);
    return false;
}

} // namespace

int main() {
    auto cases = get_matmul_cases();
    cases.push_back(make_reference_case("1x5 nhan 5x1", 1, 5, 1, 101));
    cases.push_back(make_reference_case("5x1 nhan 1x7", 5, 1, 7, 202));
    cases.push_back(make_reference_case("5x7 nhan 7x9", 5, 7, 9, 303));
    cases.push_back(make_reference_case("13x17 nhan 17x11", 13, 17, 11, 404));
    cases.push_back(make_reference_case("33x29 nhan 29x37", 33, 29, 37, 505));

    const std::size_t block_sizes[] = {1, 2, 3, 4, 7, 16, 32, 64};
    int checks = 0;

    for (const auto& tc : cases) {
        if (!run_and_verify_reuse(
                [&](double* C) { matmul_ijk(tc.A.data(), tc.B.data(), C, tc.m, tc.k, tc.n); },
                tc.expected, tc.n, tc.name.c_str(), "ijk")) {
            return 1;
        }
        ++checks;

        if (!run_and_verify_reuse(
                [&](double* C) { matmul_ikj(tc.A.data(), tc.B.data(), C, tc.m, tc.k, tc.n); },
                tc.expected, tc.n, tc.name.c_str(), "ikj")) {
            return 1;
        }
        ++checks;

        for (std::size_t block : block_sizes) {
            if (!run_and_verify_reuse(
                    [&](double* C) { matmul_tile(tc.A.data(), tc.B.data(), C, tc.m, tc.k, tc.n, block); },
                    tc.expected, tc.n, tc.name.c_str(), "blocked(default)")) {
                return 1;
            }
            ++checks;

            if (!run_and_verify_reuse(
                    [&](double* C) { matmul_tile_nosimd(tc.A.data(), tc.B.data(), C, tc.m, tc.k, tc.n, block); },
                    tc.expected, tc.n, tc.name.c_str(), "blocked(simd=off)")) {
                return 1;
            }
            ++checks;

            if (!run_and_verify_reuse(
                    [&](double* C) { matmul_tile_simd(tc.A.data(), tc.B.data(), C, tc.m, tc.k, tc.n, block); },
                    tc.expected, tc.n, tc.name.c_str(), "blocked(simd=on)")) {
                return 1;
            }
            ++checks;
        }
    }

    // Verify matmul_tile_update directly on a rectangular odd-sized matrix.
    {
        const auto& tc = cases.back();
        for (bool use_simd : {false, true}) {
            std::vector<double> C(tc.m * tc.n, std::numeric_limits<double>::quiet_NaN());
            const std::size_t tile = 8;
            for (std::size_t r = 0; r < tc.m; r += tile) {
                for (std::size_t c = 0; c < tc.n; c += tile) {
                    matmul_tile_update(tc.A.data(), tc.B.data(), C.data(),
                                       tc.m, tc.k, tc.n, r, c, tile, use_simd);
                }
            }
            if (!check_matrix(C, tc.expected, tc.n, tc.name.c_str(),
                              use_simd ? "tile_update(simd=on)" : "tile_update(simd=off)")) {
                return 1;
            }
            ++checks;
        }
    }

    // Verify k = 0 zeroes output C and m = 0 / n = 0 return safely.
    {
        std::vector<double> zeros(3 * 4, 0.0);
        if (!run_and_verify_reuse([](double* C) { matmul_ijk(nullptr, nullptr, C, 3, 0, 4); },
                                  zeros, 4, "3x0 nhan 0x4", "ijk") ||
            !run_and_verify_reuse([](double* C) { matmul_ikj(nullptr, nullptr, C, 3, 0, 4); },
                                  zeros, 4, "3x0 nhan 0x4", "ikj") ||
            !run_and_verify_reuse([](double* C) { matmul_tile(nullptr, nullptr, C, 3, 0, 4, 2); },
                                  zeros, 4, "3x0 nhan 0x4", "blocked(default)") ||
            !run_and_verify_reuse([](double* C) { matmul_tile_nosimd(nullptr, nullptr, C, 3, 0, 4, 2); },
                                  zeros, 4, "3x0 nhan 0x4", "blocked(simd=off)") ||
            !run_and_verify_reuse([](double* C) { matmul_tile_simd(nullptr, nullptr, C, 3, 0, 4, 2); },
                                  zeros, 4, "3x0 nhan 0x4", "blocked(simd=on)")) {
            return 1;
        }
        matmul_ijk(nullptr, nullptr, nullptr, 0, 3, 4);
        matmul_ikj(nullptr, nullptr, nullptr, 3, 4, 0);
        matmul_tile(nullptr, nullptr, nullptr, 0, 3, 4, 4);
        matmul_tile_nosimd(nullptr, nullptr, nullptr, 3, 4, 0, 4);
        matmul_tile_simd(nullptr, nullptr, nullptr, 0, 0, 0, 4);
        checks += 5;
    }

    // Verify invalid tile_size = 0 throws std::invalid_argument.
    {
        double a = 1.0, b = 2.0, c = 0.0;
        if (!expect_invalid_argument([&] { matmul_tile(&a, &b, &c, 1, 1, 1, 0); }, "matmul_tile(0)") ||
            !expect_invalid_argument([&] { matmul_tile_nosimd(&a, &b, &c, 1, 1, 1, 0); }, "matmul_tile_nosimd(0)") ||
            !expect_invalid_argument([&] { matmul_tile_simd(&a, &b, &c, 1, 1, 1, 0); }, "matmul_tile_simd(0)") ||
            !expect_invalid_argument([&] { matmul_tile_update(&a, &b, &c, 1, 1, 1, 0, 0, 0, false); }, "matmul_tile_update(0)")) {
            return 1;
        }
        checks += 4;
    }

    std::printf("%d sequential matrix checks passed (omp_simd_active=%d)\n",
                checks, matmul_omp_simd_active() ? 1 : 0);
    return 0;
}
