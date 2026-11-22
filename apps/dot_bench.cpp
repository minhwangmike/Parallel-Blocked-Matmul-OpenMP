#include "bench_config.hpp"
#include "bench_time.hpp"
#include "dot_product.hpp"
#include "input_generator.hpp"
#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <omp.h>
int main(int argc, char** argv) {
    try {
        if (argc != 5) throw std::invalid_argument("Usage: dot_bench seq|omp N threads seed");
        const std::string algorithm = argv[1];
        const auto n = parallel::parse_unsigned(argv[2]);
        const auto requested = parallel::parse_unsigned(argv[3]);
        const auto seed = parallel::parse_unsigned(argv[4]);
        if ((algorithm != "seq" && algorithm != "omp") || requested < 1 ||
            requested > static_cast<unsigned>(std::numeric_limits<int>::max()) ||
            (algorithm == "seq" && requested != 1) || n > std::vector<double>().max_size())
            throw std::invalid_argument("Invalid algorithm, size or thread count");
        omp_set_dynamic(0);
        const parallel::Timer total;
        const parallel::Timer init;
        const auto a = parallel::generate_vector(static_cast<std::size_t>(n), seed);
        const auto b = parallel::generate_vector(static_cast<std::size_t>(n), seed + 1);
        const double init_s = init.seconds();
        const parallel::Timer compute;
        const auto result = algorithm == "seq" ? parallel::DotResult{parallel::dot_seq(a,b),1}
            : parallel::dot_omp(a,b,static_cast<int>(requested));
        const double compute_s = compute.seconds();
        const double total_s = total.seconds();
        // Independent long-double reference, outside the measured region.
        long double reference = 0;
        for (std::size_t i = 0; i < a.size(); ++i) reference += static_cast<long double>(a[i]) * b[i];
        const double ref = static_cast<double>(reference);
        const double error = std::abs(result.value - ref);
        const bool valid = std::isfinite(result.value) && error <= 1e-9 * std::max(1.0, std::abs(ref));
        std::cout << parallel::csv_header << '\n' << std::setprecision(17)
            << algorithm << ',' << n << ',' << seed << ',' << requested << ',' << result.threads << ','
            << init_s << ',' << compute_s << ",0," << total_s << ',' << result.value << ','
            << ref << ',' << error << ',' << valid << '\n';
        return valid ? 0 : 2;
    } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
