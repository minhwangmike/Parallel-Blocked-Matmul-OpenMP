# Parallel-Computing-Cannon

Đồ án gồm hai bài. Giang phụ trách tích vô hướng hai vector. Hoàng Anh phụ trách nhân ma trận tuần tự. Minh phụ trách nhân ma trận song song bằng OpenMP. Các tệp mã nguồn trong bộ khung có ghi người phụ trách, mã việc trong Excel và phần cần cài đặt.

## Cây thư mục và người phụ trách

```text
nhan-ma-tran-theo-khoi/
├── CMakeLists.txt                Cả nhóm · build và đăng ký kiểm thử
├── .gitignore                    Cả nhóm · quy tắc bỏ qua tệp sinh tự động
├── README.md                     Cả nhóm · hướng dẫn build, test và tái lập
├── AI_USAGE.md                   Cả nhóm · ghi cách dùng và kiểm chứng AI
├── CONTRIBUTIONS.md              Cả nhóm · ghi phần việc, commit và PR
├── include/
│   ├── dot_product.hpp           Giang · khai báo hàm tích vô hướng
│   ├── bench_config.hpp          Giang · tham số và cột dữ liệu đo chung
│   ├── bench_time.hpp            Giang · đo init, compute, I/O và tổng
│   ├── input_generator.hpp       Giang · sinh vector và ma trận theo seed
│   ├── matmul.hpp                Hoàng Anh · giao diện ma trận tuần tự
│   ├── matmul_tile.hpp           Hoàng Anh · hàm tính tile, Minh dùng lại
│   └── matmul_omp.hpp            Minh · khai báo hai hàm OpenMP
├── src/
│   ├── dot_product.cpp           Giang · vector tuần tự và OpenMP
│   ├── matmul_seq.cpp            Hoàng Anh · i–j–k, i–k–j và chia block
│   └── matmul_omp.cpp            Minh · chia dải hàng và chia ô 2D
├── apps/
│   ├── dot_bench.cpp             Giang · chương trình đo vector
│   └── matmul_bench.cpp          Hoàng Anh tạo phần tuần tự, Minh nối OpenMP
├── tests/
│   ├── test_dot_product.cpp      Giang · kiểm thử vector
│   ├── matrix_cases.hpp          Hoàng Anh · ca tính tay cho cả hai bản ma trận
│   ├── test_matmul_seq.cpp       Hoàng Anh · kiểm thử tuần tự và tile biên
│   ├── test_openmp.cpp           Minh · kiểm tra số luồng OpenMP thực tế
│   └── test_matmul_omp.cpp       Minh · kiểm thử hai cách phân hoạch
├── configs/
│   ├── dot.json                  Giang · cấu hình đo vector
│   ├── matmul_seq.json           Hoàng Anh · cấu hình vòng lặp, block và SIMD
│   └── matmul_omp.json           Minh · cấu hình số luồng và phân hoạch
├── scripts/
│   ├── run_benchmarks.py         Giang · chạy lặp và xuất dữ liệu từng lượt
│   ├── summarize.py              Giang · tính median, min và max
│   ├── plot_timing.py            Giang · vẽ biểu đồ thời gian
│   └── scaling.py                Minh · tính và vẽ speedup, efficiency
├── data/
│   └── mau/README.md             Giang và Hoàng Anh · nơi đặt dữ liệu mẫu nhỏ
├── results/README.md             Cả nhóm · nơi lưu CSV và hình từ số đo thực tế
└── docs/
    ├── benchmark.md              Giang · quy ước đo dùng chung
    ├── simd.md                   Hoàng Anh · cách khảo sát SIMD
    └── cannon.md                 Minh · tìm hiểu và minh họa Cannon
```

## Bắt đầu từ đâu

| Người | Mở các tệp này trước | Bàn giao đầu tiên |
| --- | --- | --- |
| **Giang** | `CMakeLists.txt`, `include/bench_config.hpp`, `include/dot_product.hpp`, `src/dot_product.cpp` | G01 thống nhất cách chạy và định dạng CSV. G02 viết `dot_seq` và thử ca `[1, 2, 3] · [4, 5, 6] = 32`. |
| **Hoàng Anh** | `include/matmul.hpp`, `tests/matrix_cases.hpp` | H01 chốt đầu vào, đầu ra và quy ước lưu ma trận theo hàng. H02 chuẩn bị các ca tính tay để Minh dùng chung. |
| **Minh** | `include/matmul_omp.hpp`, `tests/test_openmp.cpp` | M01 chuẩn bị giao diện hai bản song song sau G01 và H01. Kiểm tra cách đọc số luồng thực tế trong vùng OpenMP. |

Hoàng Anh bàn giao `include/matmul_tile.hpp` sau H05 để Minh dùng cùng phép tính bên trong cho dải hàng và ô 2D. Trong `apps/matmul_bench.cpp`, Hoàng Anh hoàn tất H08 trước, sau đó Minh thêm hai tùy chọn OpenMP ở M05. Giang nối các chương trình và kiểm thử vào CMake khi các phần đã sẵn sàng.

Minh thực hiện M09 sau khi các phần đã ghép. Chạy thử từ build và kiểm thử đến CSV, biểu đồ trên dữ liệu nhỏ, rồi ghi lệnh và liên kết kết quả trong PR.

## Đưa bộ khung vào repo GitHub chung

1. Một người giải nén gói và chép nội dung bộ khung vào thư mục repo đã clone, sao cho `CMakeLists.txt` nằm cùng cấp với thư mục `.git` của repo. Nếu repo đã có `README.md` hoặc `.gitignore`, mở hai bản và gộp nội dung cần dùng.
2. Đưa bộ khung lên bằng một PR, chẳng hạn `G01 - Thêm bộ khung dự án`. Sau khi gộp PR, cả nhóm cập nhật `main`.
3. Mỗi người tạo nhánh cho đầu việc của mình và dùng mã việc Excel trong tiêu đề PR. Ví dụ `G02 - Viết tích vô hướng tuần tự`, `H01 - Thêm giao diện ma trận` hoặc `M01 - Kiểm tra OpenMP`.

## Tình trạng bộ khung

Các tệp C++, Python và JSON hiện là chỗ bắt đầu cho từng đầu việc. Sau khi Giang thêm target và các bạn triển khai mã, cập nhật README này với lệnh build, chạy kiểm thử, sinh dữ liệu, chạy thí nghiệm và vẽ biểu đồ đã được nhóm chạy thử.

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
chữ nhật với ijk/ikj, blocked SIMD off/on và rows/tiles.
Không bao gồm công cụ chạy lặp, tổng hợp CSV hoặc vẽ biểu đồ trong lần bàn giao này.

## Chạy lặp, tổng hợp và vẽ thời gian

Giang bàn giao công cụ chung bên dưới. `scripts/run_matmul_benchmarks.py` và
`scripts/scaling.py` của Minh được giữ nguyên; công cụ mới không thay đổi định dạng
CSV cơ sở, chỉ bổ sung cột build_id để phân biệt binary/cấu hình build.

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
