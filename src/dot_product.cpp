#include "dot_product.hpp"
#include <omp.h>
#include <stdexcept>

namespace parallel {
double dot_seq(const std::vector<double>& a, const std::vector<double>& b) {
    if (a.size() != b.size()) {
        throw std::invalid_argument("dot_seq: vector lengths must match");
    }
    double sum = 0.0;
    for (std::size_t i = 0; i < a.size(); ++i) {
        sum += a[i] * b[i];
    }
    return sum;
}

DotResult dot_omp(const std::vector<double>& a, const std::vector<double>& b,
                  int requested_threads) {
    if (a.size() != b.size()) {
        throw std::invalid_argument("dot_omp: vector lengths must match");
    }
    if (requested_threads < 1) {
        throw std::invalid_argument("dot_omp: thread count must be positive");
    }
    double sum = 0.0;
    int actual_threads = 1;
    #pragma omp parallel num_threads(requested_threads) default(none) shared(a, b, actual_threads) reduction(+:sum)
    {
        // Only the caller reads actual_threads, after the parallel region joins.
        #pragma omp master
        actual_threads = omp_get_num_threads();

        // The parallel-region barrier still completes the reduction before return.
        #pragma omp for schedule(static) nowait
        for (std::size_t i = 0; i < a.size(); ++i) {
            sum += a[i] * b[i];
        }
    }
    return {sum, actual_threads};
}
}
