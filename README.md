# Parallel-Computing-Cannon

Đồ án song song hóa bằng OpenMP gồm hai bài: tích vô hướng hai vector (Giang) và nhân ma trận, gồm bản tuần tự (Hoàng Anh) và bản song song chia dải hàng hoặc ô 2D (Minh). Mỗi bài có bản tuần tự, bản song song, thiết kế PCAM, bộ đo chính thức và bài đánh giá speedup, efficiency.

**Báo cáo tổng hợp:** [docs/report.md](docs/report.md), gồm đối chiếu từng yêu cầu của đề với tệp minh chứng.

## Kết quả và tài liệu

| Nội dung | Tệp |
| --- | --- |
| Báo cáo tổng hợp, môi trường đo, kết quả chính | [docs/report.md](docs/report.md) |
| Thiết kế PCAM cho cả hai bài | [docs/pcam.md](docs/pcam.md) |
| Quy ước đo, CSV, runner, thống kê, scaling | [docs/benchmark.md](docs/benchmark.md) |
| Khảo sát SIMD | [docs/simd.md](docs/simd.md) |
| Thuật toán Cannon và so sánh với cách chia ô 2D | [docs/cannon.md](docs/cannon.md) |
| Kết quả tích vô hướng | [results/dot/README.md](results/dot/README.md), đối chứng [results/dot_recheck/README.md](results/dot_recheck/README.md) |
| Kết quả nhân ma trận tuần tự | [results/matmul_seq/README.md](results/matmul_seq/README.md) |
| Kết quả nhân ma trận song song | [results/matmul_omp/README.md](results/matmul_omp/README.md) |
| Cách nhóm dùng AI và kiểm chứng | [AI_USAGE.md](AI_USAGE.md) |

## Cây thư mục và người phụ trách

```text
Parallel-Computing-Cannon/
├── CMakeLists.txt                Cả nhóm · build và đăng ký kiểm thử
├── README.md                     Cả nhóm · hướng dẫn build, test và tái lập
├── AI_USAGE.md                   Cả nhóm · ghi cách dùng và kiểm chứng AI
├── CONTRIBUTIONS.md              Cả nhóm · ghi phần việc, commit và PR
├── requirements.txt              Giang · thư viện Python cho vẽ biểu đồ
├── include/
│   ├── dot_product.hpp           Giang · khai báo hàm tích vô hướng
│   ├── bench_config.hpp          Giang · tham số và cột dữ liệu đo chung
│   ├── bench_time.hpp            Giang · đo init, compute, I/O và tổng
│   ├── input_generator.hpp       Giang · sinh vector và ma trận theo seed
│   ├── matmul.hpp                Hoàng Anh · giao diện ma trận tuần tự
│   ├── matmul_tile.hpp           Hoàng Anh · hàm tính tile dùng chung
│   ├── matmul_omp.hpp            Minh · khai báo hai hàm OpenMP
│   └── matmul_verify.hpp         Minh · kiểm chứng kết quả ma trận
├── src/
│   ├── dot_product.cpp           Giang · vector tuần tự và OpenMP
│   ├── matmul_seq.cpp            Hoàng Anh · i–j–k, i–k–j, chia block và SIMD
│   ├── matmul_omp.cpp            Minh · chia dải hàng và chia ô 2D
│   └── matmul_verify.cpp         Minh · kiểm tra toàn bộ, kiểm tra mẫu và Freivalds
├── apps/
│   ├── dot_bench.cpp             Giang · chương trình đo vector
│   └── matmul_bench.cpp          Hoàng Anh và Minh · chương trình đo ma trận
├── tests/
│   ├── test_dot_product.cpp      Giang · kiểm thử vector
│   ├── test_dot_bench_cli.py     Giang · kiểm thử CLI vector
│   ├── test_benchmark_tools.py   Giang · kiểm thử runner, thống kê, môi trường, ảnh
│   ├── matrix_cases.hpp          Hoàng Anh · ca tính tay cho cả hai bản ma trận
│   ├── test_matmul_seq.cpp       Hoàng Anh · kiểm thử tuần tự và tile biên
│   ├── test_openmp.cpp           Minh · kiểm tra số luồng OpenMP thực tế
│   ├── test_matmul_omp.cpp       Minh · kiểm thử hai cách phân hoạch
│   ├── test_matmul_verify.cpp    Minh · kiểm thử kiểm chứng ma trận
│   └── test_scaling.py           Minh · kiểm thử speedup, efficiency và ảnh
├── configs/
│   ├── dot.json                  Giang · bộ đo vector
│   ├── smoke.json                Giang · bộ đo nhỏ kiểm tra quy trình
│   ├── matmul_seq.json           Hoàng Anh · vòng lặp, block và SIMD
│   ├── matmul_seq_ijk_2048.json  Hoàng Anh · đo lại ijk ở n = 2048
│   ├── matmul_omp.json           Minh · bộ đo song song chính thức
│   └── matmul_omp_small.json     Minh · chạy thử tích hợp
├── scripts/
│   ├── run_benchmarks.py         Giang · chạy lặp và xuất dữ liệu từng lượt
│   ├── bench_common.py           Giang · cột CSV và hàm dùng chung
│   ├── environment_info.py       Giang · ghi thông tin máy và runtime
│   ├── summarize.py              Giang · tính median, min và max
│   ├── plot_timing.py            Giang · vẽ thời gian và ảnh tách thời gian
│   ├── run_matmul_benchmarks.py  Minh · runner riêng cho bộ ma trận song song
│   └── scaling.py                Minh · tính và vẽ speedup, efficiency
├── data/mau/README.md            Giang và Hoàng Anh · nơi đặt dữ liệu mẫu nhỏ
├── results/                      Cả nhóm · CSV, ảnh và đánh giá từ số đo thực tế
└── docs/
    ├── report.md                 Minh · báo cáo tổng hợp
    ├── pcam.md                   Cả nhóm · thiết kế PCAM
    ├── benchmark.md              Giang · quy ước đo dùng chung
    ├── simd.md                   Hoàng Anh · cách khảo sát SIMD
    └── cannon.md                 Minh · tìm hiểu thuật toán Cannon
```

## Quy trình làm việc trên Git

Cả nhóm làm trực tiếp trên `main`. Bấm Pull trước khi bắt đầu, commit sớm rồi Sync ngay; trước khi Sync, số commit đi lên phải bằng số commit vừa tạo. Mỗi máy đặt `git config pull.rebase true` để không sinh commit gộp. Không force push và không sửa commit đã push. Tên commit ngắn, không chứa mã việc. Mỗi việc có dùng AI thêm một mục vào cuối `AI_USAGE.md`.

## Build và kiểm thử toàn project

Cần compiler C++17 hỗ trợ OpenMP, CMake và Ninja trong PATH. Trên Windows, dùng
GCC/MinGW và Ninja để tránh lỗi MinGW Makefiles với đường dẫn có dấu.

```powershell
cmake -S . -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/release --parallel 4
ctest --test-dir build/release --output-on-failure
```

CMake tạo thư viện vector/ma trận tuần tự/song song và hai chương trình đo,
đăng ký kiểm thử vector, ma trận và số luồng OpenMP. Smoke test chạy CLI ma trận
chữ nhật với ijk/ikj, blocked SIMD off/on, rows/tiles và các chế độ kiểm chứng.
CTest hiện có 18 test; test CLI vector chạy khi CMake tìm thấy Python.

## Chạy lặp, tổng hợp và vẽ thời gian

Các bộ đo chính thức dùng runner `scripts/run_benchmarks.py`, rồi `summarize.py`,
`plot_timing.py` và `scaling.py`. CSV có cột build_id để phân biệt binary và cấu hình
build. Lệnh tái lập đúng từng bộ đo nằm ở mục "Tái lập" trong README của thư mục kết quả.

Cài thư viện vẽ biểu đồ bằng Python 3.9 trở lên:

```powershell
python -m pip install -r requirements.txt
python tests/test_benchmark_tools.py
```

Sau khi build CMake/Ninja, chạy vector (ba kích thước theo kế hoạch, 5 mẫu mỗi cấu hình):

```powershell
python scripts/run_benchmarks.py --config configs/dot.json --exe build/release/dot_bench.exe --output results/dot_new.csv --build-flags="CMake Release: -O3 -DNDEBUG -fopenmp"
python scripts/summarize.py results/dot_new.csv --output results/dot_new_summary.csv
python scripts/plot_timing.py results/dot_new_summary.csv --output results/dot_new_timing.png
```

Chạy ma trận nhỏ để kiểm tra quy trình, có mốc blocked mặc định cho scaling:

```powershell
python scripts/run_benchmarks.py --config configs/smoke.json --exe build/release/matmul_bench.exe --output results/matrix_new.csv --build-flags="CMake Release: -O3 -DNDEBUG; matmul_seq: -fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1; runtime: -fopenmp"
python scripts/summarize.py results/matrix_new.csv --output results/matrix_new_summary.csv
python scripts/plot_timing.py results/matrix_new_summary.csv --output results/matrix_new_timing.png
python scripts/scaling.py results/matrix_new.csv --output results/matrix_new_scaling.csv
```

Cờ build ở ví dụ dành cho GCC Release; phải sửa thành cờ thực tế nếu đổi compiler.
Đổi tên output khi chạy lại, công cụ không ghi đè số liệu. Thư mục
`results/verification/` có CSV và biểu đồ từ phép chạy kiểm chứng ngày 14/12/2026.

Với cấu hình ma trận tuần tự hiện có, chọn `--study loop_order`, `block_sweep`,
`simd_pair` hoặc `omp_baseline`. Xem trước cấu hình để tránh chạy bộ lớn ngoài ý muốn:

```powershell
python scripts/run_benchmarks.py --config configs/matmul_seq.json --study simd_pair --exe build/release/matmul_bench.exe --output results/simd.csv --build-flags="Cờ build thực tế" --dry-run
```

Bỏ `--dry-run` để đo. Ma trận song song dùng `configs/matmul_omp.json`, không cần
`--study`; runner tự thêm baseline blocked theo cấu hình. Chọn số thread theo máy.
Chi tiết quy ước, phạm vi đo và thống kê xem [tài liệu benchmark](docs/benchmark.md).

## Chạy thử tích hợp hai bản OpenMP

`configs/matmul_omp_small.json` chạy `rows`, `tiles` và mốc `blocked` trên ma trận nhỏ để kiểm tra trọn quy trình từ build, CTest, CSV gốc đến biểu đồ scaling. Lệnh, môi trường, kết quả và lưu ý khi đọc số liệu nằm trong [results/m09/README.md](results/m09/README.md).

Với MinGW-w64 g++ 12.1, đặt `libgomp-1.dll` của MSYS2 cạnh các tệp `.exe` trong thư mục build; runtime đi kèm compiler này làm ba test OpenMP dừng với mã `0xc0000374`.

## Đo vector gọi lặp trong cùng tiến trình

Giữ chế độ runner mặc định cho phép đo một lần. Để khảo sát ứng dụng đã khởi tạo
dữ liệu và gọi phép tính nhiều lần, dùng `--mode repeated` (hiện dành riêng vector):

```powershell
python scripts/run_benchmarks.py --config configs/dot.json --exe build/verification/dot_bench.exe --output results/repeated_new_raw.csv --mode repeated --build-flags="CMake Release: -O3 -DNDEBUG -fopenmp"
python scripts/summarize.py results/repeated_new_raw.csv --output results/repeated_new_summary.csv
python scripts/scaling.py results/repeated_new_raw.csv --output results/repeated_new_scaling.csv --plot-dir results
```

Ở chế độ này setup được ghi riêng, total_s là mỗi lần gọi sau khởi tạo/warmup.
Đọc docs/benchmark.md trước khi so với total_s của chế độ process.
Xem results/dot_recheck/README.md cho dữ liệu đo lại và đối chứng đồng bộ cũ/mới.
Kiểm tra CLI bổ sung chạy trong CTest với tên `dot_bench_cli` khi CMake tìm thấy Python. Chạy riêng bằng `python tests/test_dot_bench_cli.py build/verification/dot_bench.exe`, hoặc đặt biến môi trường `DOT_BENCH_EXE` trỏ tới `dot_bench.exe` rồi chạy `python -m pytest tests`. Không có đường dẫn này thì test được bỏ qua.
