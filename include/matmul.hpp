#pragma once
#include <cstddef>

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
