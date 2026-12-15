#include "matmul_verify.hpp"

#include <algorithm>
#include <cmath>
#include <limits>
#include <random>
#include <vector>

namespace parallel {
namespace {

constexpr long double abs_tolerance = 1e-12L;
constexpr long double rel_tolerance = 1e-9L;

void check_row(const double* A, const double* B, const double* C,
               std::size_t k, std::size_t n, std::size_t row,
               std::vector<long double>& expected, VerifyResult& result) {
    std::fill(expected.begin(), expected.end(), 0.0L);
    const double* a = A + row * k;
    for (std::size_t p = 0; p < k; ++p) {
        const long double factor = a[p];
        const double* b = B + p * n;
        for (std::size_t j = 0; j < n; ++j) {
            expected[j] += factor * b[j];
        }
    }
    const double* c = C + row * n;
    for (std::size_t j = 0; j < n; ++j) {
        long double error = std::abs(c[j] - expected[j]);
        if (!std::isfinite(error)) {
            error = std::numeric_limits<long double>::infinity();
        }
        result.max_abs_error = std::max(result.max_abs_error, static_cast<double>(error));
        if (error > abs_tolerance + rel_tolerance * std::abs(expected[j])) {
            result.valid = false;
        }
    }
    ++result.rows_checked;
}

std::vector<std::size_t> pick_rows(std::size_t m, std::mt19937_64& engine) {
    std::vector<std::size_t> rows;
    if (m <= sampled_verify_rows) {
        rows.resize(m);
        for (std::size_t i = 0; i < m; ++i) {
            rows[i] = i;
        }
        return rows;
    }
    rows = {0, m - 1};
    std::uniform_int_distribution<std::size_t> pick(1, m - 2);
    while (rows.size() < sampled_verify_rows) {
        const std::size_t row = pick(engine);
        if (std::find(rows.begin(), rows.end(), row) == rows.end()) {
            rows.push_back(row);
        }
    }
    std::sort(rows.begin(), rows.end());
    return rows;
}

std::vector<long double> random_weights(std::size_t n, std::mt19937_64& engine) {
    std::vector<long double> weights(n);
    for (long double& weight : weights) {
        const std::uint64_t bits = engine();
        const long double magnitude = 1.0L + static_cast<long double>(bits & ((1ULL << 53) - 1)) * 0x1.0p-53L;
        weight = (bits >> 63) ? -magnitude : magnitude;
    }
    return weights;
}

bool passes_probes(const double* A, const double* B, const double* C,
                   std::size_t m, std::size_t k, std::size_t n, std::mt19937_64& engine) {
    std::vector<long double> b_row_abs(k, 0.0L);
    for (std::size_t p = 0; p < k; ++p) {
        const double* b = B + p * n;
        for (std::size_t j = 0; j < n; ++j) {
            b_row_abs[p] += std::abs(static_cast<long double>(b[j]));
        }
    }
    const long double length = static_cast<long double>(k) + static_cast<long double>(n);
    const long double relative = 8.0L * length * (std::numeric_limits<double>::epsilon() / 2);
    const long double absolute = 8.0L * length * std::numeric_limits<double>::denorm_min();
    std::vector<long double> tolerance(m);
    for (std::size_t i = 0; i < m; ++i) {
        const double* a = A + i * k;
        long double bound = 0.0L;
        for (std::size_t p = 0; p < k; ++p) {
            bound += std::abs(static_cast<long double>(a[p])) * b_row_abs[p];
        }
        tolerance[i] = relative * bound + absolute;
    }
    std::vector<long double> projected(k);
    for (int probe = 0; probe < sampled_verify_probes; ++probe) {
        const std::vector<long double> weights = random_weights(n, engine);
        for (std::size_t p = 0; p < k; ++p) {
            const double* b = B + p * n;
            long double sum = 0.0L;
            for (std::size_t j = 0; j < n; ++j) {
                sum += b[j] * weights[j];
            }
            projected[p] = sum;
        }
        for (std::size_t i = 0; i < m; ++i) {
            const double* a = A + i * k;
            long double expected = 0.0L;
            for (std::size_t p = 0; p < k; ++p) {
                expected += a[p] * projected[p];
            }
            const double* c = C + i * n;
            long double actual = 0.0L;
            for (std::size_t j = 0; j < n; ++j) {
                actual += c[j] * weights[j];
            }
            if (!(std::abs(actual - expected) <= tolerance[i])) {
                return false;
            }
        }
    }
    return true;
}

}

VerifyMode select_verify_mode(std::size_t m, std::size_t k, std::size_t n) {
    unsigned long long work = 1;
    for (const std::size_t dimension : {m, k, n}) {
        if (dimension == 0) {
            return VerifyMode::full;
        }
        if (work > full_verify_work_limit / dimension) {
            return VerifyMode::sampled;
        }
        work *= dimension;
    }
    return work <= full_verify_work_limit ? VerifyMode::full : VerifyMode::sampled;
}

VerifyResult verify_matmul(const double* A, const double* B, const double* C,
                           std::size_t m, std::size_t k, std::size_t n,
                           VerifyMode mode, std::uint64_t seed, std::uint64_t stream) {
    VerifyResult result;
    if (m == 0 || n == 0) {
        return result;
    }
    std::vector<long double> expected(n);
    if (mode == VerifyMode::full) {
        for (std::size_t i = 0; i < m; ++i) {
            check_row(A, B, C, k, n, i, expected, result);
        }
        return result;
    }
    std::seed_seq sequence{static_cast<std::uint32_t>(seed), static_cast<std::uint32_t>(seed >> 32),
                           static_cast<std::uint32_t>(stream), static_cast<std::uint32_t>(stream >> 32)};
    std::mt19937_64 engine(sequence);
    for (const std::size_t row : pick_rows(m, engine)) {
        check_row(A, B, C, k, n, row, expected, result);
    }
    if (!passes_probes(A, B, C, m, k, n, engine)) {
        result.valid = false;
    }
    return result;
}

}
