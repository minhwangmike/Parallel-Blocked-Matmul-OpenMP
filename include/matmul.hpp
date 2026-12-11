#pragma once
#include <cstddef>

// Matrix multiplication C = A * B in row-major layout (double):
//   A has shape m x k (element A[i, p] = A[i * k + p])
//   B has shape k x n (element B[p, j] = B[p * n + j])
//   C has shape m x n (element C[i, j] = C[i * n + j])
// Every function overwrites/zeroes C internally; callers do not need to pre-zero C.
// Blocked variants require tile_size > 0 and throw std::invalid_argument otherwise.
//
// Example:
//   std::vector<double> A(m * k), B(k * n), C(m * n);
//   matmul_ijk(A.data(), B.data(), C.data(), m, k, n);
//   matmul_tile(A.data(), B.data(), C.data(), m, k, n, 64);

void matmul_ijk(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n);

void matmul_ikj(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n);

void matmul_tile(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size);

void matmul_tile_nosimd(const double* A, const double* B, double* C,
                        std::size_t m, std::size_t k, std::size_t n,
                        std::size_t tile_size);

void matmul_tile_simd(const double* A, const double* B, double* C,
                      std::size_t m, std::size_t k, std::size_t n,
                      std::size_t tile_size);
