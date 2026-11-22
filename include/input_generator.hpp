#pragma once
#include <cstdint>
#include <limits>
#include <random>
#include <stdexcept>
#include <vector>
namespace parallel {
// Fixed mapping from mt19937_64 bits to [0,1), independent of standard distributions.
inline std::vector<double> generate_vector(std::size_t n, std::uint64_t seed) {
    std::mt19937_64 rng(seed);
    std::vector<double> values(n);
    for (auto& x : values) x = static_cast<double>(rng() >> 11) * 0x1.0p-53;
    return values;
}
inline std::vector<double> generate_matrix(std::size_t rows, std::size_t cols, std::uint64_t seed) {
    if (cols && rows > std::numeric_limits<std::size_t>::max() / cols)
        throw std::overflow_error("Matrix dimensions overflow");
    return generate_vector(rows * cols, seed); // Row-major storage.
}
}
