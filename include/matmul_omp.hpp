#pragma once
#include <cstddef>

int matmul_rows(const double* A, const double* B, double* C,
                std::size_t m, std::size_t k, std::size_t n,
                std::size_t tile_size, int requested_threads);

int matmul_tiles(const double* A, const double* B, double* C,
                 std::size_t m, std::size_t k, std::size_t n,
                 std::size_t tile_size, int requested_threads);
