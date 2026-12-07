#pragma once
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <string>

namespace parallel {
// Shared configuration contract; CLI parsing/runner are implemented in later tasks.
struct BenchConfig {
    std::string problem = "dot"; // dot or matmul
    std::string algorithm = "seq"; // seq/omp or ijk/ikj/blocked/rows/tiles
    std::size_t n = 65536; // vector length; output columns for matmul
    std::size_t m = 0;     // unused for dot
    std::size_t k = 0;     // unused for dot
    std::uint64_t seed = 42;
    std::size_t block = 0; // zero means not applicable
    int requested_threads = 1;
    std::string simd = "default"; // off/on/default; compiler configuration is recorded separately
};

inline void validate_config(const BenchConfig& config) {
    if (config.requested_threads < 1) {
        throw std::invalid_argument("Thread count must be positive");
    }
    if (config.simd != "off" && config.simd != "on" && config.simd != "default") {
        throw std::invalid_argument("Unknown SIMD configuration");
    }
    if (config.problem == "dot") {
        if (config.algorithm != "seq" && config.algorithm != "omp") {
            throw std::invalid_argument("Unknown dot algorithm");
        }
        if (config.m != 0 || config.k != 0 || config.block != 0) {
            throw std::invalid_argument("Dot does not use m, k or block");
        }
    } else if (config.problem == "matmul") {
        if (config.algorithm != "ijk" && config.algorithm != "ikj" &&
            config.algorithm != "blocked" && config.algorithm != "rows" && config.algorithm != "tiles") {
            throw std::invalid_argument("Unknown matrix algorithm");
        }
        if ((config.algorithm == "blocked" || config.algorithm == "rows" || config.algorithm == "tiles") && config.block == 0) {
            throw std::invalid_argument("Blocked algorithms require a positive block size");
        }
    } else {
        throw std::invalid_argument("Unknown problem");
    }
    const bool is_parallel = config.algorithm == "omp" || config.algorithm == "rows" || config.algorithm == "tiles";
    if (!is_parallel && config.requested_threads != 1) {
        throw std::invalid_argument("Sequential algorithms require one thread");
    }
}

inline constexpr const char* csv_header =
    "problem,algorithm,m,k,n,seed,block,requested_threads,actual_threads,simd,repeat,init_s,compute_s,io_s,total_s,abs_error,valid";
}
