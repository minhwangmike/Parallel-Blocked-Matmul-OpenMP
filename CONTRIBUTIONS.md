# Đóng góp và trạng thái bàn giao

Theo README, Giang chịu trách nhiệm bài tích vô hướng và hạ tầng benchmark.
Phiên làm việc 22/11/2026: Codex hỗ trợ triển khai phần được phân công cho Giang:

- include/dot_product.hpp, src/dot_product.cpp: tuần tự và OpenMP reduction.
- include/bench_config.hpp, bench_time.hpp, input_generator.hpp: hợp đồng CSV,
  timer, bộ sinh vector và ma trận theo seed.
- apps/dot_bench.cpp, tests/test_dot_product.cpp, configs/dot.json.
- CMakeLists.txt, scripts/build_giang.ps1: build và test phần vector.
- scripts/run_benchmarks.py, summarize.py, plot_timing.py: số đo thật và biểu đồ.
- docs/benchmark.md, dữ liệu mẫu, README, AI_USAGE và số liệu results/giang_dot_*.

Chưa tạo commit/PR vì thư mục là bản ZIP, không có .git. Giang cần đọc, kiểm chứng
và giải thích được mã trước khi nhận bàn giao và nộp bài. Hoàng Anh/Minh chưa
được ghi nhận là đã hoàn thành phần ma trận trong bản này. CMake tích hợp ma trận
và scaling.py chờ phần triển khai của hai bạn.
