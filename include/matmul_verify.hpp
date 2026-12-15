#pragma once
#include <cstddef>
#include <cstdint>

namespace parallel {

enum class VerifyMode { full, sampled };

struct VerifyResult {
    double max_abs_error = 0.0;
    bool valid = true;
    std::size_t rows_checked = 0;
};

inline constexpr unsigned long long full_verify_work_limit = 1ULL << 27;
inline constexpr std::size_t sampled_verify_rows = 8;
inline constexpr int sampled_verify_probes = 2;

VerifyMode select_verify_mode(std::size_t m, std::size_t k, std::size_t n);

VerifyResult verify_matmul(const double* A, const double* B, const double* C,
                           std::size_t m, std::size_t k, std::size_t n,
                           VerifyMode mode, std::uint64_t seed, std::uint64_t stream);

}
