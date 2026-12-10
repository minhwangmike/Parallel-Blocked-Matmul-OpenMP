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
            std::cout << "dot_bench --algorithm seq|omp --n N --seed S --threads P [--repeat R]\n";
            return 0;
        }
        parallel::BenchConfig config;
        std::uint64_t repeat = 1;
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
            else throw std::invalid_argument("Unknown option: " + key);
        }
        parallel::validate_config(config);
        if (repeat == 0) throw std::invalid_argument("Repeat ID must be positive");
        omp_set_dynamic(0);
        const parallel::Timer total_timer;
        const parallel::Timer init_timer;
        const auto a = parallel::generate_vector(config.n, config.seed);
        // Unsigned wrap at maximum seed is defined; this keeps two deterministic streams.
        const auto b = parallel::generate_vector(config.n, config.seed + std::uint64_t{1});
        const double init_s = init_timer.seconds();
        const parallel::Timer compute_timer;
        const auto result = config.algorithm == "seq"
            ? parallel::DotResult{parallel::dot_seq(a,b),1}
            : parallel::dot_omp(a,b,config.requested_threads);
        const double compute_s = compute_timer.seconds();
        const double total_s = total_timer.seconds();

        // Validation and CSV output are deliberately outside all measured scopes.
        long double reference = 0;
        for (std::size_t i=0; i<a.size(); ++i) reference += static_cast<long double>(a[i])*b[i];
        const long double error = std::abs(static_cast<long double>(result.value)-reference);
        const bool valid = std::isfinite(result.value) && error <= 1e-12L + 1e-9L*std::abs(reference);
        std::cout << parallel::csv_header << '\n' << std::setprecision(17)
            << "dot," << config.algorithm << ",0,0," << config.n << ',' << config.seed
            << ",0," << config.requested_threads << ',' << result.threads << ",default,"
            << repeat << ',' << init_s << ',' << compute_s << ",0," << total_s << ',' << error
            << ',' << (valid ? 1 : 0) << '\n';
        return valid ? 0 : 2;
    } catch (const std::exception& error) {
        std::cerr << "dot_bench: " << error.what() << '\n';
        return 1;
    }
}
