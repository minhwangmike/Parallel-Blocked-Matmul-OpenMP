#include <cstdio>
#include <cstdlib>
#include <vector>
#include <chrono>
#include "matmul.hpp"

double measure_ms(
    void (*func)(const double*, const double*, double*, std::size_t, std::size_t, std::size_t),
    const double* A, const double* B, double* C,
    std::size_t m, std::size_t k, std::size_t n,
    int repeats)
{
    func(A, B, C, m, k, n);
    auto t0 = std::chrono::high_resolution_clock::now();
    for (int r = 0; r < repeats; ++r) {
        func(A, B, C, m, k, n);
    }
    auto t1 = std::chrono::high_resolution_clock::now();
    return std::chrono::duration<double, std::milli>(t1 - t0).count() / repeats;
}

int main(int argc, char* argv[]) {
    std::size_t N       = (argc > 1) ? (std::size_t)std::atoi(argv[1]) : 256;
    std::size_t TILE    = (argc > 2) ? (std::size_t)std::atoi(argv[2]) : 64;
    int         REPEATS = (argc > 3) ? std::atoi(argv[3])              : 5;

    printf("=== Benchmark Nhan Ma Tran Tuan Tu ===\n");
    printf("Kich thuoc: %zu x %zu | Tile: %zu | Lap: %d\n\n", N, N, TILE, REPEATS);

    std::vector<double> A(N * N), B(N * N), C(N * N);
    for (std::size_t i = 0; i < N * N; ++i) {
        A[i] = (double)(i % 10 + 1);
        B[i] = (double)((i * 3 + 1) % 7);
    }

    double t_ijk = measure_ms(matmul_ijk, A.data(), B.data(), C.data(), N, N, N, REPEATS);
    printf("ijk:      %8.3f ms\n", t_ijk);

    double t_ikj = measure_ms(matmul_ikj, A.data(), B.data(), C.data(), N, N, N, REPEATS);
    printf("ikj:      %8.3f ms\n", t_ikj);

    {
        matmul_tile(A.data(), B.data(), C.data(), N, N, N, TILE);
        auto t0 = std::chrono::high_resolution_clock::now();
        for (int r = 0; r < REPEATS; ++r)
            matmul_tile(A.data(), B.data(), C.data(), N, N, N, TILE);
        auto t1 = std::chrono::high_resolution_clock::now();
        double t_tile = std::chrono::duration<double, std::milli>(t1 - t0).count() / REPEATS;
        printf("tile(%zu): %8.3f ms\n", TILE, t_tile);
    }

    printf("\n=== Hoan tat ===\n");
    return 0;
}