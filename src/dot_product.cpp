#include "dot_product.hpp"
#include <omp.h>
#include <stdexcept>
namespace parallel {
double dot_seq(const std::vector<double>& a, const std::vector<double>& b) {
    if (a.size() != b.size()) throw std::invalid_argument("Vector sizes differ");
    double sum = 0;
    for (std::size_t i = 0; i < a.size(); ++i) sum += a[i] * b[i];
    return sum;
}
DotResult dot_omp(const std::vector<double>& a, const std::vector<double>& b, int threads) {
    if (a.size() != b.size() || threads < 1) throw std::invalid_argument("Invalid vectors or threads");
    double sum = 0;
    int actual = 1;
    #pragma omp parallel num_threads(threads) reduction(+:sum) shared(actual, a, b)
    {
        #pragma omp single
        actual = omp_get_num_threads();
        #pragma omp for schedule(static)
        for (std::size_t i = 0; i < a.size(); ++i) sum += a[i] * b[i];
    }
    return {sum, actual};
}
}
