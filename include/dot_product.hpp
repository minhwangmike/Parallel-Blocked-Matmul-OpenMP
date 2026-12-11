#pragma once
#include <vector>

namespace parallel {
struct DotResult {
    double value;
    int threads;
};

double dot_seq(const std::vector<double>& a, const std::vector<double>& b);

DotResult dot_omp(const std::vector<double>& a, const std::vector<double>& b,
                  int requested_threads);
}
