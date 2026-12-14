#include "bench_config.hpp"
#include "bench_time.hpp"
#include "input_generator.hpp"
#include "matmul_omp.hpp"
#include <algorithm>
#include <charconv>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <omp.h>
#include <set>
#include <string_view>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <chrono>
#include "matmul.hpp"
#include "matmul_tile.hpp"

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

template<class T>
T parse_number(std::string_view text) {
    T value{};
    auto result = std::from_chars(text.data(), text.data() + text.size(), value);
    if (result.ec != std::errc{} || result.ptr != text.data() + text.size() || value < 0) {
        throw std::invalid_argument("Invalid number: " + std::string(text));
    }
    return value;
}

template<class T>
T parse_positive(std::string_view text, const char* name) {
    const T value = parse_number<T>(text);
    if (value == 0) {
        throw std::invalid_argument(std::string(name) + " must be positive");
    }
    return value;
}

int legacy_benchmark(int argc, char* argv[]) {
    if (argc > 4) {
        throw std::invalid_argument("Positional mode accepts at most N TILE REPEATS");
    }
    const std::size_t N    = argc > 1 ? parse_positive<std::size_t>(argv[1], "N") : 256;
    const std::size_t TILE = argc > 2 ? parse_positive<std::size_t>(argv[2], "TILE") : 64;
    const int REPEATS      = argc > 3 ? parse_positive<int>(argv[3], "REPEATS") : 5;
    if (N > std::vector<double>().max_size() / N) {
        throw std::length_error("Matrix too large");
    }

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

int main(int argc, char** argv) {
    if (argc == 1 || (argc == 2 && std::string_view(argv[1]) == "--help")) {
        std::cout << "matmul_bench --algorithm ijk|ikj|blocked|rows|tiles --m M --k K --n N "
                     "[--block B] [--threads P] [--seed S] [--repeat ID] [--simd default|off|on]\n"
                     "matmul_bench N [TILE [REPEATS]]\n";
        return 0;
    }
    if (argv[1][0] != '-') {
        try {
            return legacy_benchmark(argc, argv);
        } catch (const std::exception& error) {
            std::cerr << "matmul_bench: " << error.what() << '\n';
            return 1;
        }
    }
    try {
        parallel::BenchConfig cfg;
        cfg.problem = "matmul";
        cfg.algorithm = "ijk";
        cfg.m = cfg.k = cfg.n = 256;
        std::uint64_t repeat = 1;
        std::set<std::string_view> seen;
        for (int i = 1; i < argc; i += 2) {
            std::string_view key = argv[i];
            if (i + 1 >= argc || !seen.insert(key).second) {
                throw std::invalid_argument("Missing value or duplicate option: " + std::string(key));
            }
            std::string_view value = argv[i + 1];
            if (key == "--algorithm") cfg.algorithm = value;
            else if (key == "--m") cfg.m = parse_number<std::size_t>(value);
            else if (key == "--k") cfg.k = parse_number<std::size_t>(value);
            else if (key == "--n") cfg.n = parse_number<std::size_t>(value);
            else if (key == "--block") cfg.block = parse_number<std::size_t>(value);
            else if (key == "--threads") cfg.requested_threads = parse_number<int>(value);
            else if (key == "--repeat") repeat = parse_number<std::uint64_t>(value);
            else if (key == "--seed") cfg.seed = parse_number<std::uint64_t>(value);
            else if (key == "--simd") cfg.simd = value;
            else throw std::invalid_argument("Unknown option: " + std::string(key));
        }
        parallel::validate_config(cfg);
        if (cfg.simd != "default" && cfg.algorithm != "blocked") {
            throw std::invalid_argument("Only blocked supports --simd off|on in this build");
        }
        if (cfg.simd == "on" && !matmul_omp_simd_active()) {
            throw std::invalid_argument("This binary was built without OpenMP SIMD support");
        }
        if ((cfg.algorithm == "ijk" || cfg.algorithm == "ikj") && cfg.block != 0) {
            throw std::invalid_argument("ijk and ikj require block=0");
        }
        if (!repeat || !cfg.m || !cfg.k || !cfg.n) {
            throw std::invalid_argument("Matrix dimensions and repeat ID must be positive");
        }
        if (cfg.m > std::vector<double>().max_size() / cfg.n) {
            throw std::length_error("Output matrix too large");
        }
        omp_set_dynamic(0);
        const parallel::Timer total_timer;
        const parallel::Timer init_timer;
        auto A = parallel::generate_matrix(cfg.m, cfg.k, cfg.seed);
        auto B = parallel::generate_matrix(cfg.k, cfg.n, cfg.seed + 1);
        std::vector<double> C(cfg.m * cfg.n);
        const double init_s = init_timer.seconds();
        int actual = 1;
        const parallel::Timer compute_timer;
        if (cfg.algorithm == "rows" || cfg.algorithm == "tiles") {
            auto multiply = cfg.algorithm == "rows" ? matmul_rows : matmul_tiles;
            actual = multiply(A.data(), B.data(), C.data(), cfg.m, cfg.k, cfg.n, cfg.block, cfg.requested_threads);
        } else if (cfg.algorithm == "blocked") {
            if (cfg.simd == "off") {
                matmul_tile_nosimd(A.data(), B.data(), C.data(), cfg.m, cfg.k, cfg.n, cfg.block);
            } else if (cfg.simd == "on") {
                matmul_tile_simd(A.data(), B.data(), C.data(), cfg.m, cfg.k, cfg.n, cfg.block);
            } else {
                matmul_tile(A.data(), B.data(), C.data(), cfg.m, cfg.k, cfg.n, cfg.block);
            }
        } else {
            auto multiply = cfg.algorithm == "ijk" ? matmul_ijk : matmul_ikj;
            multiply(A.data(), B.data(), C.data(), cfg.m, cfg.k, cfg.n);
        }
        const double compute_s = compute_timer.seconds();
        const double total_s = total_timer.seconds();

        double max_error = 0;
        bool valid = true;
        for (std::size_t i = 0; i < cfg.m; ++i) {
            for (std::size_t j = 0; j < cfg.n; ++j) {
                long double expected = 0;
                for (std::size_t p = 0; p < cfg.k; ++p) {
                    expected += static_cast<long double>(A[i * cfg.k + p]) * B[p * cfg.n + j];
                }
                long double error = std::abs(C[i * cfg.n + j] - expected);
                if (!std::isfinite(error)) error = std::numeric_limits<long double>::infinity();
                max_error = std::max(max_error, static_cast<double>(error));
                if (error > 1e-12L + 1e-9L * std::abs(expected)) valid = false;
            }
        }
        std::cout << parallel::csv_header << '\n' << std::setprecision(17)
                  << "matmul," << cfg.algorithm << ',' << cfg.m << ',' << cfg.k << ',' << cfg.n << ','
                  << cfg.seed << ',' << cfg.block << ',' << cfg.requested_threads << ',' << actual << ','
                  << cfg.simd << ',' << repeat << ',' << init_s << ',' << compute_s << ",0," << total_s
                  << ',' << max_error << ',' << valid << '\n';
        return valid ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << "matmul_bench: " << error.what() << '\n';
        return 1;
    }
}
