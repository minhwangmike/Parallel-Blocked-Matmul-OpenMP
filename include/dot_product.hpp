#pragma once
#include <vector>

namespace parallel {
struct DotResult {
    double value;
    int threads;
};

// Equal lengths required; empty vectors have dot product zero.
double dot_seq(const std::vector<double>& a, const std::vector<double>& b);
// Positive thread request required; threads reports the actual OpenMP team size.
DotResult dot_omp(const std::vector<double>& a, const std::vector<double>& b,
                  int requested_threads);
}
