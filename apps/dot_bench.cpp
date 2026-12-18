#include "bench_config.hpp"
#include "bench_time.hpp"
#include "dot_product.hpp"
#include "input_generator.hpp"
#include <charconv>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <set>
#include <string_view>
#include <omp.h>

namespace {
std::uint64_t unsigned_number(std::string_view text) {
    std::uint64_t value = 0;
    const auto result = std::from_chars(text.data(),text.data()+text.size(),value);
    if (text.empty() || result.ec != std::errc{} || result.ptr != text.data()+text.size()) {
        throw std::invalid_argument("Expected unsigned integer");
    }
    return value;
}
}

int main(int argc, char** argv) {
    try {
        if (argc == 2 && std::string_view(argv[1]) == "--help") {
            std::cout << "dot_bench --algorithm seq|omp --n N --seed S --threads P [--repeat R]\n"
                         "          [--mode single|repeated --samples COUNT --warmups COUNT]\n";
            return 0;
        }
        parallel::BenchConfig config;
        std::uint64_t repeat = 1;
        std::uint64_t samples = 1, warmups = 0;
        std::string mode = "single";
        std::set<std::string> seen;
        for (int i=1; i<argc; i+=2) {
            const std::string key = argv[i];
            if (i+1 >= argc || !seen.insert(key).second) {
                throw std::invalid_argument("Missing value or duplicate option: " + key);
            }
            if (key == "--algorithm") config.algorithm = argv[i+1];
            else if (key == "--n") {
                const auto n = unsigned_number(argv[i+1]);
                if (n > std::vector<double>().max_size()) throw std::invalid_argument("Vector too large");
                config.n = static_cast<std::size_t>(n);
            } else if (key == "--seed") config.seed = unsigned_number(argv[i+1]);
            else if (key == "--threads") {
                const auto threads = unsigned_number(argv[i+1]);
                if (threads > static_cast<unsigned>(std::numeric_limits<int>::max())) {
                    throw std::invalid_argument("Thread count too large");
                }
                config.requested_threads = static_cast<int>(threads);
            } else if (key == "--repeat") repeat = unsigned_number(argv[i+1]);
            else if (key == "--mode") mode = argv[i+1];
            else if (key == "--samples") samples = unsigned_number(argv[i+1]);
            else if (key == "--warmups") warmups = unsigned_number(argv[i+1]);
            else throw std::invalid_argument("Unknown option: " + key);
        }
        parallel::validate_config(config);
        if (repeat == 0) throw std::invalid_argument("Repeat ID must be positive");
        if ((mode != "single" && mode != "repeated") || samples == 0 ||
            samples > 1000000 || warmups > 1000000 ||
            repeat > std::numeric_limits<std::uint64_t>::max() - (samples-1)) {
            throw std::invalid_argument("Invalid mode, samples, warmups or repeat range");
        }
        if (mode == "single" && (seen.count("--samples") || seen.count("--warmups"))) {
            throw std::invalid_argument("--samples and --warmups require --mode repeated");
        }
        omp_set_dynamic(0);
        const parallel::Timer total_timer;
        const parallel::Timer init_timer;
        const auto a = parallel::generate_vector(config.n, config.seed);

        const auto b = parallel::generate_vector(config.n, config.seed + std::uint64_t{1});
        const double init_s = init_timer.seconds();
        auto calculate = [&]() {
            return config.algorithm == "seq" ? parallel::DotResult{parallel::dot_seq(a,b),1}
                : parallel::dot_omp(a,b,config.requested_threads);
        };
        struct Sample { parallel::DotResult result; double compute_s; double total_s; };
        std::vector<Sample> measured;
        std::vector<double> warmup_values;
        measured.reserve(static_cast<std::size_t>(samples));
        warmup_values.reserve(static_cast<std::size_t>(warmups));
        for (std::uint64_t i=0; i<warmups; ++i) warmup_values.push_back(calculate().value);
        for (std::uint64_t i=0; i<samples; ++i) {
            const parallel::Timer invocation_timer;
            const parallel::Timer compute_timer;
            const auto result = calculate();
            const double compute_s = compute_timer.seconds();
            const double total_s = mode == "single" ? total_timer.seconds() : invocation_timer.seconds();
            measured.push_back({result, compute_s, total_s});
        }

        long double reference = 0;
        for (std::size_t i=0; i<a.size(); ++i) reference += static_cast<long double>(a[i])*b[i];
        auto correct = [&](double value) {
            return std::isfinite(value) && std::abs(static_cast<long double>(value)-reference)
                <= 1e-12L + 1e-9L*std::abs(reference);
        };
        for (double value : warmup_values) {
            if (!correct(value)) throw std::runtime_error("Warmup result validation failed");
        }
        std::cout << parallel::csv_header;
        if (mode == "repeated") std::cout << ",measurement_mode,setup_s";
        std::cout << '\n' << std::setprecision(17);
        bool all_valid = true;
        for (std::size_t i=0; i<measured.size(); ++i) {
            const auto& sample = measured[i];
            const auto& result = sample.result;
            const long double error = std::abs(static_cast<long double>(result.value)-reference);
            const bool valid = correct(result.value);
            all_valid = all_valid && valid;
            std::cout
            << "dot," << config.algorithm << ",0,0," << config.n << ',' << config.seed
            << ",0," << config.requested_threads << ',' << result.threads << ",default,"
            << (repeat+i) << ',' << (mode == "single" ? init_s : 0.0) << ',' << sample.compute_s
            << ",0," << sample.total_s << ',' << error << ',' << (valid ? 1 : 0);
            if (mode == "repeated") std::cout << ",repeated," << init_s;
            std::cout << '\n';
        }
        return all_valid ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << "dot_bench: " << error.what() << '\n';
        return 1;
    }
}
