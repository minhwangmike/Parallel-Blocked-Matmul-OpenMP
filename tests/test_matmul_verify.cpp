#include "input_generator.hpp"
#include "matmul.hpp"
#include "matmul_omp.hpp"
#include "matmul_tile.hpp"
#include "matmul_verify.hpp"

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <limits>
#include <string>
#include <utility>
#include <vector>

namespace {

using parallel::VerifyMode;
using parallel::VerifyResult;

int passed = 0;
int failed = 0;

void expect(bool condition, const std::string& label) {
    if (condition) {
        ++passed;
    } else {
        ++failed;
        std::fprintf(stderr, "[FAIL] %s\n", label.c_str());
    }
}

struct Problem {
    std::size_t m;
    std::size_t k;
    std::size_t n;
    std::vector<double> A;
    std::vector<double> B;
    std::vector<double> C;
};

Problem make_problem(std::size_t m, std::size_t k, std::size_t n, std::uint64_t seed, bool signed_values) {
    Problem problem{m, k, n, parallel::generate_matrix(m, k, seed), parallel::generate_matrix(k, n, seed + 1),
                    std::vector<double>(m * n)};
    if (signed_values) {
        for (double& value : problem.A) value = 2.0 * value - 1.0;
        for (double& value : problem.B) value = 2.0 * value - 1.0;
    }
    matmul_ijk(problem.A.data(), problem.B.data(), problem.C.data(), m, k, n);
    return problem;
}

VerifyResult verify(const Problem& problem, const std::vector<double>& C, VerifyMode mode,
                    std::uint64_t stream = 1) {
    return parallel::verify_matmul(problem.A.data(), problem.B.data(), C.data(),
                                   problem.m, problem.k, problem.n, mode, 42, stream);
}

std::pair<double, bool> legacy_full_check(const Problem& problem, const std::vector<double>& C) {
    double max_error = 0;
    bool valid = true;
    for (std::size_t i = 0; i < problem.m; ++i) {
        for (std::size_t j = 0; j < problem.n; ++j) {
            long double expected = 0;
            for (std::size_t p = 0; p < problem.k; ++p) {
                expected += static_cast<long double>(problem.A[i * problem.k + p]) * problem.B[p * problem.n + j];
            }
            long double error = std::abs(C[i * problem.n + j] - expected);
            if (!std::isfinite(error)) error = std::numeric_limits<long double>::infinity();
            max_error = std::max(max_error, static_cast<double>(error));
            if (error > 1e-12L + 1e-9L * std::abs(expected)) valid = false;
        }
    }
    return {max_error, valid};
}

std::string shape(const Problem& problem) {
    return std::to_string(problem.m) + "x" + std::to_string(problem.k) + "x" + std::to_string(problem.n);
}

void test_full_matches_legacy() {
    const std::size_t shapes[][3] = {{1, 1, 1}, {1, 33, 17}, {31, 1, 29}, {5, 7, 9},
                                     {67, 45, 53}, {64, 64, 64}, {3, 200, 2}};
    for (const auto& dims : shapes) {
        for (const bool signed_values : {false, true}) {
            const Problem problem = make_problem(dims[0], dims[1], dims[2], 7, signed_values);
            std::vector<double> perturbed = problem.C;
            perturbed[perturbed.size() / 2] += 1e-3;
            const std::vector<double>* outputs[] = {&problem.C, &perturbed};
            for (const auto* C : outputs) {
                const VerifyResult result = verify(problem, *C, VerifyMode::full);
                const auto legacy = legacy_full_check(problem, *C);
                const std::string label = "full matches legacy " + shape(problem);
                expect(result.max_abs_error == legacy.first, label + " error");
                expect(result.valid == legacy.second, label + " valid");
                expect(result.rows_checked == problem.m, label + " rows");
            }
        }
    }
}

void test_correct_results_accepted() {
    const std::size_t shapes[][3] = {{257, 301, 263}, {6, 50000, 5}, {1, 4096, 1}};
    for (const auto& dims : shapes) {
        for (const bool signed_values : {false, true}) {
            const Problem problem = make_problem(dims[0], dims[1], dims[2], 11, signed_values);
            const std::size_t m = problem.m, k = problem.k, n = problem.n;
            const double* A = problem.A.data();
            const double* B = problem.B.data();
            std::vector<std::pair<std::string, std::function<void(double*)>>> algorithms = {
                {"ijk", [&](double* C) { matmul_ijk(A, B, C, m, k, n); }},
                {"ikj", [&](double* C) { matmul_ikj(A, B, C, m, k, n); }},
                {"blocked", [&](double* C) { matmul_tile(A, B, C, m, k, n, 48); }},
                {"blocked_nosimd", [&](double* C) { matmul_tile_nosimd(A, B, C, m, k, n, 64); }},
                {"rows", [&](double* C) { matmul_rows(A, B, C, m, k, n, 64, 4); }},
                {"tiles", [&](double* C) { matmul_tiles(A, B, C, m, k, n, 40, 4); }},
            };
            if (matmul_omp_simd_active()) {
                algorithms.emplace_back("blocked_simd", [&](double* C) { matmul_tile_simd(A, B, C, m, k, n, 64); });
            }
            for (const auto& [name, multiply] : algorithms) {
                std::vector<double> C(m * n, std::numeric_limits<double>::quiet_NaN());
                multiply(C.data());
                const std::string label = name + " " + shape(problem) + (signed_values ? " signed" : "");
                for (std::uint64_t stream = 1; stream <= 3; ++stream) {
                    expect(verify(problem, C, VerifyMode::sampled, stream).valid, label + " sampled");
                }
                if (m * k * n <= (1ULL << 24)) {
                    expect(verify(problem, C, VerifyMode::full).valid, label + " full");
                }
            }
        }
    }
}

void test_single_wrong_element_in_every_row() {
    for (const bool signed_values : {false, true}) {
        const Problem problem = make_problem(67, 45, 53, 3, signed_values);
        for (std::size_t i = 0; i < problem.m; ++i) {
            std::vector<double> C = problem.C;
            const std::size_t j = (i * 7) % problem.n;
            C[i * problem.n + j] += 1e-6 * (1.0 + std::abs(C[i * problem.n + j]));
            expect(!verify(problem, C, VerifyMode::sampled).valid,
                   "wrong C[" + std::to_string(i) + "," + std::to_string(j) + "] rejected");
        }
    }
}

void test_swapped_pair_in_every_row() {
    const Problem problem = make_problem(67, 45, 53, 19, false);
    for (std::size_t i = 0; i < problem.m; ++i) {
        std::vector<double> C = problem.C;
        const std::size_t a = (i * 5) % problem.n;
        const std::size_t b = (a + 1 + i % (problem.n - 1)) % problem.n;
        std::swap(C[i * problem.n + a], C[i * problem.n + b]);
        expect(!verify(problem, C, VerifyMode::sampled).valid,
               "swapped C[" + std::to_string(i) + "," + std::to_string(a) + "] and C[" +
                   std::to_string(i) + "," + std::to_string(b) + "] rejected");
    }
}

void test_corruptions_rejected() {
    const Problem problem = make_problem(129, 97, 113, 5, false);
    const std::size_t m = problem.m, n = problem.n;
    const double nan = std::numeric_limits<double>::quiet_NaN();
    const double inf = std::numeric_limits<double>::infinity();
    std::vector<std::pair<std::string, std::function<void(std::vector<double>&)>>> corruptions = {
        {"nan", [&](std::vector<double>& C) { C[(m / 2) * n + n / 3] = nan; }},
        {"plus infinity", [&](std::vector<double>& C) { C[(m / 3) * n + n / 2] = inf; }},
        {"minus infinity", [&](std::vector<double>& C) { C[(m / 4) * n + 1] = -inf; }},
        {"missing tile", [&](std::vector<double>& C) {
             for (std::size_t i = 48; i < 64; ++i)
                 for (std::size_t j = 32; j < 48; ++j) C[i * n + j] = 0.0;
         }},
        {"swapped rows", [&](std::vector<double>& C) {
             for (std::size_t j = 0; j < n; ++j) std::swap(C[40 * n + j], C[90 * n + j]);
         }},
        {"swapped columns", [&](std::vector<double>& C) {
             for (std::size_t i = 0; i < m; ++i) std::swap(C[i * n + 10], C[i * n + 70]);
         }},
        {"last element", [&](std::vector<double>& C) { C.back() *= 1.0 + 1e-6; }},
        {"stale buffer", [&](std::vector<double>& C) {
             for (std::size_t j = 0; j < n; ++j) C[77 * n + j] *= 2.0;
         }},
    };
    for (const auto& [name, corrupt] : corruptions) {
        std::vector<double> C = problem.C;
        corrupt(C);
        for (std::uint64_t stream = 1; stream <= 5; ++stream) {
            expect(!verify(problem, C, VerifyMode::sampled, stream).valid, name + " rejected by sampled");
        }
        expect(!verify(problem, C, VerifyMode::full).valid, name + " rejected by full");
    }
}

void test_sampled_rows() {
    for (const std::size_t m : {std::size_t{1}, std::size_t{2}, std::size_t{8}, std::size_t{9}, std::size_t{500}}) {
        const Problem problem = make_problem(m, 19, 23, 13, false);
        const VerifyResult sampled = verify(problem, problem.C, VerifyMode::sampled);
        const VerifyResult full = verify(problem, problem.C, VerifyMode::full);
        const std::size_t expected_rows = m < parallel::sampled_verify_rows ? m : parallel::sampled_verify_rows;
        const std::string label = "sampled rows m=" + std::to_string(m);
        expect(sampled.valid, label + " valid");
        expect(sampled.rows_checked == expected_rows, label + " count");
        expect(sampled.max_abs_error <= full.max_abs_error, label + " error bounded by full");
        if (m <= parallel::sampled_verify_rows) {
            expect(sampled.max_abs_error == full.max_abs_error, label + " covers all rows");
        }
        const VerifyResult again = verify(problem, problem.C, VerifyMode::sampled);
        expect(again.max_abs_error == sampled.max_abs_error && again.valid == sampled.valid &&
                   again.rows_checked == sampled.rows_checked,
               label + " deterministic");
    }
    const Problem problem = make_problem(300, 11, 13, 17, false);
    for (const std::size_t row : {std::size_t{0}, std::size_t{299}}) {
        std::vector<double> C = problem.C;
        C[row * problem.n + 5] = std::numeric_limits<double>::quiet_NaN();
        const VerifyResult result = verify(problem, C, VerifyMode::sampled);
        expect(!result.valid && std::isinf(result.max_abs_error),
               "boundary row " + std::to_string(row) + " always sampled");
    }
}

void test_mode_selection() {
    const std::size_t max = std::numeric_limits<std::size_t>::max();
    expect(parallel::select_verify_mode(64, 64, 64) == VerifyMode::full, "mode 64^3");
    expect(parallel::select_verify_mode(512, 512, 512) == VerifyMode::full, "mode at limit");
    expect(parallel::select_verify_mode(512, 512, 513) == VerifyMode::sampled, "mode above limit");
    expect(parallel::select_verify_mode(2048, 2048, 2048) == VerifyMode::sampled, "mode 2048^3");
    expect(parallel::select_verify_mode(max, max, 2) == VerifyMode::sampled, "mode no overflow");
    expect(parallel::select_verify_mode(0, max, max) == VerifyMode::full, "mode zero dimension");
}

void test_empty_dimensions() {
    const std::vector<double> empty;
    const std::vector<double> B(12, 1.0);
    for (const VerifyMode mode : {VerifyMode::full, VerifyMode::sampled}) {
        const VerifyResult no_rows = parallel::verify_matmul(empty.data(), B.data(), empty.data(), 0, 3, 4, mode, 1, 1);
        expect(no_rows.valid && no_rows.rows_checked == 0, "m=0");
        const VerifyResult no_cols = parallel::verify_matmul(B.data(), empty.data(), empty.data(), 4, 3, 0, mode, 1, 1);
        expect(no_cols.valid && no_cols.rows_checked == 0, "n=0");
        const std::vector<double> zeros(20, 0.0);
        const std::vector<double> ones(20, 1.0);
        const VerifyResult zero_k = parallel::verify_matmul(empty.data(), empty.data(), zeros.data(), 4, 0, 5, mode, 1, 1);
        expect(zero_k.valid && zero_k.max_abs_error == 0.0, "k=0 zero output accepted");
        const VerifyResult wrong_k = parallel::verify_matmul(empty.data(), empty.data(), ones.data(), 4, 0, 5, mode, 1, 1);
        expect(!wrong_k.valid, "k=0 nonzero output rejected");
    }
}

}

int main() {
    test_full_matches_legacy();
    test_correct_results_accepted();
    test_single_wrong_element_in_every_row();
    test_swapped_pair_in_every_row();
    test_corruptions_rejected();
    test_sampled_rows();
    test_mode_selection();
    test_empty_dimensions();
    if (failed != 0) {
        std::fprintf(stderr, "test_matmul_verify: %d failed, %d passed\n", failed, passed);
        return 1;
    }
    std::printf("test_matmul_verify: %d checks passed\n", passed);
    return 0;
}
