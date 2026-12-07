#pragma once
#include <cstddef>

// A[m x k], B[k x n], C[m x n] are stored in row-major order.
// Both functions overwrite C and return the actual OpenMP team size.
// tile_size and requested_threads must be positive.
int matmul_rows(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n,
                std::size_t tile_size, int requested_threads);

int matmul_tiles(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size, int requested_threads);
