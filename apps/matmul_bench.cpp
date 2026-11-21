#include <cstdio>    // printf
#include <cstdlib>   // atoi, atof
#include <vector>    // std::vector
#include <chrono>    // Đo thời gian chính xác
#include "matmul.hpp"           // Các hàm nhân ma trận (H01)

// Hàm đo thời gian chạy của một hàm nhân ma trận
// Trả về thời gian tính bằng giây (seconds)
double measure_ms(
    void (*func)(const double*, const double*, double*, std::size_t, std::size_t, std::size_t),
    const double* A, const double* B, double* C,
    std::size_t m, std::size_t k, std::size_t n,
    int repeats)
{
    // Chạy thử 1 lần để "làm nóng" cache (warm-up)
    func(A, B, C, m, k, n);

    // Đo thời gian thực sự
    auto t0 = std::chrono::high_resolution_clock::now();
    for (int r = 0; r < repeats; ++r) {
        func(A, B, C, m, k, n);
    }
    auto t1 = std::chrono::high_resolution_clock::now();

    // Tính thời gian trung bình (đơn vị: giây)
    double elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    return elapsed_ms / repeats;
}

int main(int argc, char* argv[]) {
    // Đọc tham số từ dòng lệnh, hoặc dùng giá trị mặc định
    std::size_t N       = (argc > 1) ? (std::size_t)std::atoi(argv[1]) : 256;
    std::size_t TILE    = (argc > 2) ? (std::size_t)std::atoi(argv[2]) : 64;
    int         REPEATS = (argc > 3) ? std::atoi(argv[3])              : 5;

    printf("=== Benchmark Nhan Ma Tran Tuan Tu ===\n");
    printf("Kich thuoc ma tran: %zu x %zu\n", N, N);
    printf("Tile size: %zu\n", TILE);
    printf("So lan lap: %d\n\n", REPEATS);

    // Cấp phát và khởi tạo ma trận A, B, C
    std::vector<double> A(N * N), B(N * N), C(N * N);

    // Điền A và B bằng giá trị đơn giản để kiểm tra
    for (std::size_t i = 0; i < N * N; ++i) {
        A[i] = (double)(i % 10 + 1);       // Giá trị 1..10 lặp lại
        B[i] = (double)((i * 3 + 1) % 7);  // Giá trị 1..6 lặp lại
    }

    // ── Đo thuật toán ijk ──────────────────────────────────
    double t_ijk = measure_ms(matmul_ijk, A.data(), B.data(), C.data(), N, N, N, REPEATS);
    printf("ijk:      %8.3f ms\n", t_ijk);

    // ── Đo thuật toán ikj ──────────────────────────────────
    double t_ikj = measure_ms(matmul_ikj, A.data(), B.data(), C.data(), N, N, N, REPEATS);
    printf("ikj:      %8.3f ms\n", t_ikj);

    // ── Đo thuật toán tile ─────────────────────────────────
    // tile dùng chữ ký khác (có thêm tile_size) nên dùng lambda
    {
        auto t0 = std::chrono::high_resolution_clock::now();
        matmul_tile(A.data(), B.data(), C.data(), N, N, N, TILE); // warm-up
        for (int r = 0; r < REPEATS; ++r)
            matmul_tile(A.data(), B.data(), C.data(), N, N, N, TILE);
        auto t1 = std::chrono::high_resolution_clock::now();
        double t_tile = std::chrono::duration<double, std::milli>(t1 - t0).count() / REPEATS;
        printf("tile(%zu): %8.3f ms\n", TILE, t_tile);
    }

    printf("\n=== Hoan tat ===\n");
    // TODO (Minh): them phan OpenMP vao day sau H08
    return 0;
}