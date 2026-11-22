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

Phần Giang đã triển khai: tích vô hướng tuần tự/OpenMP, bộ sinh dữ liệu theo seed,
đo thời gian, test, runner CSV, tổng hợp thống kê và vẽ biểu đồ. Phần ma trận của
Hoàng Anh và Minh vẫn đang là tệp rỗng; chưa đăng ký target ma trận.

## Chạy phần Giang

Trong PowerShell tại thư mục chứa README này, với g++ có hỗ trợ OpenMP:

```powershell
./scripts/build_giang.ps1
./build/dot_bench.exe seq 1000000 1 42
./build/dot_bench.exe omp 1000000 4 42
```

Hoặc dùng CMake khi đã cài (cấu hình này chưa được chạy trên máy hiện tại):

```powershell
cmake -S . -B build-cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build-cmake --config Release
ctest --test-dir build-cmake -C Release --output-on-failure
```

Dùng Python 3.9 trở lên. Thay `python` bằng đường dẫn Python trên máy nếu cần:

```powershell
python -m pip install -r requirements.txt
python scripts/run_benchmarks.py --exe build/dot_bench.exe --output results/dot_raw.csv
python scripts/summarize.py results/dot_raw.csv --output results/dot_summary.csv
python scripts/plot_timing.py results/dot_summary.csv --output results/dot_timing.png
```

Chọn tên output mới khi chạy lại để giữ số liệu cũ. Đọc [quy ước benchmark](docs/benchmark.md)
trước khi thay đổi phạm vi đo. Bộ số liệu đã chạy thử nằm ở `results/giang_dot_*`.

Bản triển khai ban đầu được làm trong ZIP; các thay đổi nay được chuyển sang clone Git trên nhánh riêng. Khi review
thật, chuyển các tệp đã sửa vào clone và để từng thành viên commit phần mình đã
kiểm tra, không khai lịch sử phát triển chưa tồn tại.

