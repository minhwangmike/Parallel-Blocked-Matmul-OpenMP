#include "dot_product.hpp"
#include "input_generator.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>

namespace {
void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}
// Absolute + relative tolerance, including zero-valued reference results.
bool close(double actual, long double expected) {
    return std::isfinite(actual) &&
        std::abs(static_cast<long double>(actual) - expected) <= 1e-12L + 1e-9L * std::abs(expected);
}
void check_case(const std::vector<double>& a, const std::vector<double>& b,
                long double expected) {
    require(close(parallel::dot_seq(a,b), expected), "Sequential result mismatch");
    for (int threads : {1,2,4}) {
        const auto result = parallel::dot_omp(a,b,threads);
        require(close(result.value, expected), "OpenMP result mismatch");
        require(result.threads >= 1 && result.threads <= threads, "Invalid actual team size");
    }
}
template<class F> void expect_invalid(F operation) {
    bool caught = false;
    try { operation(); } catch (const std::invalid_argument&) { caught = true; }
    require(caught, "Expected invalid_argument");
}
}

int main() {
    try {
        check_case({1,2,3},{4,5,6},32);
        check_case({-1,2,-3},{4,-5,6},-32);
        check_case(std::vector<double>(17,0),std::vector<double>(17,0),0);
        check_case({1,2,3,4,5},{5,4,3,2,1},35);
        check_case({}, {}, 0);
        check_case({2},{3},6);
        check_case({1,-1},{1,1},0);
        expect_invalid([] { parallel::dot_seq({1},{}); });
        expect_invalid([] { parallel::dot_seq({}, {1}); });
        for (int threads : {1,2,4}) {
            expect_invalid([threads] { parallel::dot_omp({1},{},threads); });
        }
        expect_invalid([] { parallel::dot_omp({1},{1},0); });
        expect_invalid([] { parallel::dot_omp({1},{1},-1); });
        const auto a = parallel::generate_vector(100003,42);
        const auto b = parallel::generate_vector(100003,43);
        require(a == parallel::generate_vector(a.size(),42), "Seed not repeatable");
        require(a != b, "Different seeds should produce different sample data");
        require(std::all_of(a.begin(),a.end(),[](double x){return x>=0 && x<1;}), "Invalid data range");
        long double expected = 0;
        for (std::size_t i=0; i<a.size(); ++i) expected += static_cast<long double>(a[i])*b[i];
        check_case(a,b,expected);
        require(parallel::generate_matrix(2,3,42) == parallel::generate_vector(6,42), "Matrix layout mismatch");
        require(parallel::generate_matrix(0,3,42).empty(), "Empty matrix mismatch");
        bool overflow = false;
        try { parallel::generate_matrix(std::numeric_limits<std::size_t>::max(),2,42); }
        catch (const std::overflow_error&) { overflow = true; }
        require(overflow, "Matrix overflow not rejected");
        std::cout << "G04/G05: all vector and generator checks passed\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
