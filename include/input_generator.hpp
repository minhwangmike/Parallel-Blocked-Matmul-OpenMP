#pragma once
#include <cstddef>
#include <cstdint>
#include <limits>
#include <random>
#include <stdexcept>
#include <vector>

namespace parallel {
// Explicit 53-bit mapping gives repeatable double values in [0, 1).
inline std::vector<double> generate_vector(std::size_t n, std::uint64_t seed) {
    std::mt19937_64 generator(seed);
    std::vector<double> values(n);
    for (double& value : values) {
        value = static_cast<double>(generator() >> 11) * 0x1.0p-53;
    }
    return values;
}

// Matrix storage is row-major, as in the group's matrix interface.
inline std::vector<double> generate_matrix(std::size_t rows, std::size_t cols,
                                            std::uint64_t seed) {
    if (cols != 0 && rows > std::numeric_limits<std::size_t>::max() / cols) {
        throw std::overflow_error("Matrix dimensions overflow");
    }
    return generate_vector(rows * cols, seed);
}
}
