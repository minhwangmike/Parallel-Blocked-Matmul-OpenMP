#include <cstdio>
#include <omp.h>

int main() {
    omp_set_dynamic(0);
    const int limit = omp_get_thread_limit();
    const int requests[] = {1, 2, 4};
    for (int requested : requests) {
        int actual = 0;
        #pragma omp parallel num_threads(requested)
        {
            #pragma omp master
            {
                actual = omp_get_num_threads();
            }
        }
        std::printf("requested=%d actual=%d limit=%d\n", requested, actual, limit);
        const bool limited = requested > limit;
        if (actual < 1 || actual > requested || (!limited && actual != requested)) {
            std::fprintf(stderr, "OpenMP team size check failed.\n");
            return 1;
        }
    }
    return 0;
}
