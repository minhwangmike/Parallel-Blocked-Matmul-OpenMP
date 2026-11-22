#include "dot_product.hpp"
#include "input_generator.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>
#include <stdexcept>
void check(bool ok) { if (!ok) throw std::runtime_error("Test failed"); }
int main() {
    try {
        check(parallel::dot_seq({1,2,3},{4,5,6}) == 32);
        for (int t : {1,2,4}) {
            check(parallel::dot_omp({1,2,3},{4,5,6},t).value == 32);
            check(parallel::dot_omp({}, {},t).value == 0);
            check(parallel::dot_omp({-1,2,-3},{4,-5,6},t).value == -32);
            check(parallel::dot_omp({0},{8},t).value == 0);
            const auto a = parallel::generate_vector(100003,42);
            const auto b = parallel::generate_vector(100003,43);
            long double expected = 0;
            for (std::size_t i=0;i<a.size();++i) expected += static_cast<long double>(a[i])*b[i];
            check(std::abs(parallel::dot_omp(a,b,t).value-expected) < 1e-9L*expected);
            check(std::abs(parallel::dot_seq(a,b)-expected) < 1e-9L*expected);
        }
        check(parallel::generate_vector(10,5) == parallel::generate_vector(10,5));
        check(parallel::generate_matrix(2,5,5) == parallel::generate_vector(10,5));
        bool threw=false;
        try { parallel::dot_seq({1},{}); } catch (const std::invalid_argument&) { threw=true; }
        check(threw); threw=false;
        try { parallel::dot_omp({1},{1},0); } catch (const std::invalid_argument&) { threw=true; }
        check(threw); threw=false;
        try { parallel::dot_omp({1},{},2); } catch (const std::invalid_argument&) { threw=true; }
        check(threw);
        std::cout << "All dot-product tests passed\n";
    } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
