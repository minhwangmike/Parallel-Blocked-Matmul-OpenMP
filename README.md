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

Các thuật toán vector, ma trận tuần tự/song song, chương trình đo và công cụ chạy
thí nghiệm đã được tích hợp. Hướng dẫn dưới đây dùng đúng tên tệp hiện có.

## Build và kiểm thử

Cần GCC có OpenMP và Python 3.9 trở lên. Cài công cụ Python vào môi trường riêng:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cmake -S . -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/release --parallel 4
ctest --test-dir build/release --output-on-failure
```

Đảm bảo thư mục bin của GCC nằm trong PATH. Dùng Ninja trên Windows để tránh lỗi
đường dẫn tiếng Việt của MinGW Makefiles. CMake đăng ký test C++, smoke test cho
các thuật toán ma trận/SIMD và test công cụ Python nếu tìm được interpreter.
Có thể truyền `-DPython3_EXECUTABLE=...` để chọn Python chạy kiểm thử.

## Chạy thí nghiệm

```powershell
python scripts/run_benchmarks.py --config configs/dot.json --exe build/release/dot_bench.exe --output results/dot_new.csv --build-flags="CMake Release: -O3 -DNDEBUG -fopenmp"
python scripts/summarize.py results/dot_new.csv --output results/dot_new_summary.csv
python scripts/plot_timing.py results/dot_new_summary.csv --output results/dot_new_timing.png
```

Thử quy trình ma trận nhỏ trước khi chạy cấu hình lớn:

```powershell
python scripts/run_benchmarks.py --config configs/smoke.json --exe build/release/matmul_bench.exe --output results/matrix_new.csv --build-flags="CMake Release: -O3 -DNDEBUG; matmul_seq: -fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1; runtime: -fopenmp"
python scripts/summarize.py results/matrix_new.csv --output results/matrix_new_summary.csv
python scripts/plot_timing.py results/matrix_new_summary.csv --output results/matrix_new_timing.png
```

Với cấu hình tuần tự, chọn một nghiên cứu: `--study loop_order`, `block_sweep`,
`simd_pair` hoặc `omp_baseline`. Ví dụ kiểm tra số cấu hình trước khi chạy:

```powershell
python scripts/run_benchmarks.py --config configs/matmul_seq.json --study simd_pair --exe build/release/matmul_bench.exe --output results/simd.csv --build-flags="Ghi dung co build cua binary" --dry-run
```

Bỏ `--dry-run` để đo thật; sửa `--build-flags` thành cờ thực tế. Cấu hình song song
dùng `configs/matmul_omp.json`, không cần `--study`. Điều chỉnh thread theo CPU.
Mỗi file output phải có tên mới; công cụ không ghi đè số liệu. Đọc
[hướng dẫn đo](docs/benchmark.md) để hiểu warmup, metadata và giới hạn số đo.
