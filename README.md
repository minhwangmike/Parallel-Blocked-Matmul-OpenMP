# Song song hóa tích vô hướng và nhân ma trận bằng OpenMP

Đồ án môn Tính toán song song. Nhóm cài đặt hai bài toán, mỗi bài có bản tuần tự và
bản song song bằng OpenMP, thiết kế theo quy trình PCAM, đo thời gian theo từng phạm
vi (khởi tạo, tính toán, I/O) và phân tích speedup, efficiency trên số liệu đo thực tế.

| Bài toán | Bản tuần tự | Bản song song | Phụ trách |
| --- | --- | --- | --- |
| Tích vô hướng hai vector | Vòng lặp tuần tự | `omp for` lịch tĩnh với `reduction(+)` | Giang |
| Nhân ma trận | `ijk`, `ikj`, chia khối, SIMD | Chia dải hàng (`rows`) và chia ô 2D (`tiles`) | Hoàng Anh (tuần tự), Minh (song song) |

## Kết quả chính

| Phần | Máy đo | Kết quả |
| --- | --- | --- |
| Tích vô hướng | Intel Core i5-1235U | Gần như không tăng tốc: tốt nhất 1,11 lần ở `N = 2^24`. Nguyên nhân nhiều khả năng là băng thông bộ nhớ; ở `N` nhỏ, chi phí OpenMP lớn hơn phần tính nên bản song song chậm hơn. |
| Nhân ma trận tuần tự | Intel Core i9-13900H | Đổi `ijk` sang `ikj` nhanh hơn 23–29 lần ở `n = 2048`; chia khối `B = 64` nhanh hơn `ikj` 1,49 lần, tổng cộng khoảng 35 lần so với `ijk`. Bản chia khối bật SIMD nhanh hơn bản tắt SIMD 1,6–2,2 lần; mức 35 lần đã gồm phần vector hóa do compiler tự sinh. |
| Nhân ma trận song song | Intel Core i7-1260P | 16 luồng nhanh hơn 4,9–6,4 lần ở `n ≥ 1024`. `rows` và `tiles` gần ngang nhau ở phần lớn mức luồng; `tiles` nhanh hơn 6–17% ở 12 luồng (theo lượt nhanh nhất) và khi số dải hàng ít hơn số luồng. Lõi E chậm hơn lõi P khoảng 1,65 lần, kéo speedup xuống khi chia việc tĩnh. |

Phân tích đầy đủ, môi trường đo và đối chiếu từng yêu cầu của đề nằm trong
[báo cáo tổng hợp](docs/report.md).

## Tài liệu

| Nội dung | Tệp |
| --- | --- |
| Báo cáo tổng hợp, môi trường đo, kết quả, hạn chế | [docs/report.md](docs/report.md) |
| Thiết kế PCAM cho cả hai bài | [docs/pcam.md](docs/pcam.md) |
| Quy ước đo, định dạng CSV, thống kê, speedup | [docs/benchmark.md](docs/benchmark.md) |
| Khảo sát SIMD | [docs/simd.md](docs/simd.md) |
| Dữ liệu đầu vào và dữ liệu mẫu | [data/README.md](data/README.md) |
| Kết quả đo và đánh giá từng phần | [results/README.md](results/README.md) |
| Đóng góp của thành viên | [CONTRIBUTIONS.md](CONTRIBUTIONS.md) |
| Công khai việc sử dụng AI | [AI_USAGE.md](AI_USAGE.md) |

## Cấu trúc thư mục

```text
.
├── include/                 Khai báo thư viện
│   ├── dot_product.hpp          tích vô hướng tuần tự và OpenMP
│   ├── matmul.hpp               nhân ma trận tuần tự
│   ├── matmul_tile.hpp          hàm tính một ô kết quả, dùng chung cho mọi bản
│   ├── matmul_omp.hpp           nhân ma trận song song rows và tiles
│   ├── matmul_verify.hpp        kiểm chứng kết quả nhân ma trận
│   ├── input_generator.hpp      sinh vector và ma trận theo seed
│   ├── bench_config.hpp         tham số và cột dữ liệu đo chung
│   └── bench_time.hpp           đo thời gian khởi tạo, tính toán, I/O và tổng
├── src/                     Cài đặt tương ứng
├── apps/                    Chương trình đo, mỗi lần chạy in một dòng CSV
│   ├── dot_bench.cpp
│   └── matmul_bench.cpp
├── tests/                   Kiểm thử C++ (CTest) và Python
├── configs/                 Cấu hình bộ đo
│   ├── dot.json                 tích vô hướng
│   ├── matmul_seq.json          ma trận tuần tự: thứ tự vòng lặp, block, SIMD
│   ├── matmul_seq_ijk_2048.json đo lại ijk ở n = 2048
│   ├── matmul_omp.json          ma trận song song
│   └── smoke.json               bộ nhỏ kiểm tra quy trình
├── scripts/                 Công cụ thí nghiệm (Python)
│   ├── run_benchmarks.py        chạy lặp, trộn thứ tự, ghi CSV và thông tin môi trường
│   ├── summarize.py             median, min, max theo cấu hình
│   ├── plot_timing.py           ảnh thời gian và ảnh tách thời gian
│   ├── scaling.py               speedup, efficiency và ảnh
│   ├── environment_info.py      thông tin CPU, RAM, nguồn điện, OpenMP
│   └── bench_common.py          cột CSV và hàm dùng chung
├── data/                    Mô tả dữ liệu đầu vào (dữ liệu được sinh, không lưu tệp lớn)
├── results/                 Số liệu đo chính thức (CSV, JSON), ảnh và đánh giá
│   ├── dot/   dot_recheck/   matmul_seq/   matmul_omp/
├── docs/                    Báo cáo, PCAM, quy ước đo, SIMD
├── CMakeLists.txt
└── requirements.txt         Thư viện Python
```

## Yêu cầu hệ thống

- Compiler C++17 hỗ trợ OpenMP (đã dùng GCC 12.1, 15.2 và 16.2).
- CMake 3.16 trở lên và Ninja.
- Python 3.9 trở lên với matplotlib (`requirements.txt`) và pytest.

Trên Windows nên dùng MinGW-w64 với Ninja để tránh lỗi MinGW Makefiles với đường dẫn
có dấu. Riêng MinGW-w64 GCC 12.1: đặt `libgomp-1.dll` của MSYS2 (gói
`mingw-w64-x86_64-libgomp`, nhóm dùng bản 16.2.0-7) cạnh các tệp `.exe`
trong thư mục build, vì runtime đi kèm compiler này làm các test OpenMP dừng với mã
`0xc0000374`.

## Build và kiểm thử

```powershell
git clone https://github.com/minhwangmike/Parallel-Blocked-Matmul-OpenMP.git
cd Parallel-Blocked-Matmul-OpenMP
python -m pip install -r requirements.txt pytest
cmake -S . -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/release --parallel 4
ctest --test-dir build/release --output-on-failure
python -m pytest tests
```

CTest có 18 test: kiểm thử thư viện vector và ma trận, số luồng OpenMP thực tế,
kiểm chứng kết quả, và chạy thử hai chương trình đo với mọi thuật toán. Test CLI
vector `dot_bench_cli` được đăng ký khi CMake tìm thấy Python. Khi chạy `pytest`
trực tiếp, đặt biến môi trường `DOT_BENCH_EXE` trỏ tới `dot_bench.exe` để chạy luôn
test này; nếu không, test được bỏ qua.

## Tái lập thí nghiệm

Quy trình chung cho mọi bộ đo:

1. `run_benchmarks.py` chạy mỗi cấu hình 5 lần sau một lượt warmup, trộn thứ tự các
   lượt, ghi CSV từng lượt và tệp `*.environment.json` (CPU, RAM, số lõi, hệ điều
   hành, compiler, cờ build, phiên bản OpenMP, chế độ nguồn).
2. `summarize.py` tính median, min và max theo cấu hình.
3. `plot_timing.py` vẽ thời gian; `--mode stacked` tách khởi tạo, tính toán và I/O.
4. `scaling.py` tính speedup và efficiency rồi vẽ ảnh.

Ví dụ với bộ đo tích vô hướng:

```powershell
python scripts/run_benchmarks.py --config configs/dot.json --exe build/release/dot_bench.exe --output results/dot_new_raw.csv --build-flags="CMake Release: -O3 -DNDEBUG -fopenmp"
python scripts/summarize.py results/dot_new_raw.csv --output results/dot_new_summary.csv
python scripts/plot_timing.py results/dot_new_summary.csv --output results/dot_new_timing.png
python scripts/scaling.py results/dot_new_raw.csv --output results/dot_new_scaling.csv --plot-dir results
```

Ma trận tuần tự chọn từng study bằng `--study loop_order`, `block_sweep`, `simd_pair`
hoặc `omp_baseline`. Thêm `--dry-run` để xem trước danh sách lượt đo:

```powershell
python scripts/run_benchmarks.py --config configs/matmul_seq.json --study simd_pair --exe build/release/matmul_bench.exe --output results/simd_new_raw.csv --build-flags="<cờ build thực tế>" --dry-run
```

Ma trận song song dùng `configs/matmul_omp.json`; runner tự thêm mốc `blocked`
1 luồng để tính speedup. Để kiểm tra nhanh toàn bộ quy trình, dùng `configs/smoke.json`
(chạy trong vài giây).

Lệnh tái lập đúng từng bộ số liệu chính thức, kể cả cờ build, nằm ở mục "Tái lập"
trong README của thư mục kết quả tương ứng. Các công cụ không ghi đè tệp có sẵn:
đặt tên output mới khi chạy lại. Chi tiết về phạm vi đo, chế độ gọi lặp
`--mode repeated` và cách chọn mốc so sánh xem [docs/benchmark.md](docs/benchmark.md).

## Thư viện ngoài và giấy phép

Dự án không chép mã nguồn của bên thứ ba. Các thành phần bên ngoài chỉ được dùng
qua compiler hoặc trình quản lý gói:

| Thành phần | Dùng cho | Giấy phép |
| --- | --- | --- |
| OpenMP runtime `libgomp` (GCC) | Chạy song song | GPLv3 kèm GCC Runtime Library Exception |
| Thư viện chuẩn C++ (`<random>`, `<chrono>`, ...) | Sinh dữ liệu, đo thời gian | GPLv3 kèm GCC Runtime Library Exception |
| matplotlib | Vẽ biểu đồ | Matplotlib License (dựa trên PSF, kiểu BSD) |
| pytest | Chạy kiểm thử Python | MIT |
| CMake, Ninja | Build | BSD-3-Clause; Apache 2.0 |

Các thuật toán và phương pháp lấy từ tài liệu học thuật, do nhóm tự cài đặt hoặc
trình bày lại:

- PCAM: I. Foster, *Designing and Building Parallel Programs*, Addison-Wesley, 1995.
- Kiểm chứng ngẫu nhiên trong `src/matmul_verify.cpp`: R. Freivalds, "Probabilistic
  Machines Can Use Less Running Time", *IFIP Congress*, 1977.
- Đặc tả OpenMP: OpenMP Architecture Review Board, *OpenMP Application Programming
  Interface*, phiên bản 4.5 (2015) trở lên.

## Nhóm và quy trình làm việc

| Thành viên | Phụ trách |
| --- | --- |
| Nguyễn Đạt Minh | Nhân ma trận song song OpenMP, công cụ speedup, báo cáo tổng hợp |
| Trần Đoàn Hoàng Anh | Nhân ma trận tuần tự, SIMD |
| Lê Hương Giang | Tích vô hướng, hạ tầng đo, build CMake |

Chi tiết đóng góp và commit của từng người: [CONTRIBUTIONS.md](CONTRIBUTIONS.md). Slide và
báo cáo cuối kỳ được soạn bằng LaTeX, lưu ngoài kho này.

Cả nhóm làm trực tiếp trên `main` với `git config pull.rebase true` để lịch sử không
có commit gộp thừa. Pull trước khi bắt đầu, commit sớm rồi đồng bộ ngay; không force
push và không sửa commit đã push. Mỗi việc có dùng AI được ghi thêm vào
[AI_USAGE.md](AI_USAGE.md).
