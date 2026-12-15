# Chạy thử tích hợp từ build đến biểu đồ scaling

Lần chạy ngày 16/12/2026 kiểm tra toàn bộ quy trình trên ma trận nhỏ. Số liệu chỉ dùng
để xác nhận công cụ hoạt động đúng, không dùng cho kết luận hiệu năng trong báo cáo.

## Tệp và cách truy ngược

| Tệp | Sinh bởi | Đầu vào |
| --- | --- | --- |
| `matmul_omp_small_raw.csv` | `scripts/run_benchmarks.py` | `configs/matmul_omp_small.json`, `matmul_bench.exe` |
| `matmul_omp_small_raw.environment.json` | `scripts/run_benchmarks.py` | cờ build, hash binary, compiler, cấu hình |
| `matmul_omp_small_summary.csv` | `scripts/summarize.py` | `matmul_omp_small_raw.csv` |
| `matmul_omp_small_timing.png` | `scripts/plot_timing.py` | `matmul_omp_small_summary.csv` |
| `matmul_omp_small_scaling.csv` | `scripts/scaling.py` | `matmul_omp_small_raw.csv` |
| `matmul_omp_small_scaling_matmul_rows.png`, `..._tiles.png` | `scripts/scaling.py` | `matmul_omp_small_raw.csv` |

Mỗi biểu đồ scaling ghi tên CSV gốc và `build_id` ở góc trên bên phải. `build_id`
`8716c0e46d9b368f` có trong cột cuối của CSV gốc và trong tệp `.environment.json`.

## Môi trường

- CPU Intel Core i7-1260P: 12 lõi vật lý (4 lõi P, 8 lõi E), 16 luồng logic; RAM 15,7 GB.
- Windows 11 Home 10.0.26300, chạy trên laptop, không ghim lõi.
- MinGW-w64 g++ 12.1.0, CMake 4.5.1, Ninja, Release (`-O3 -DNDEBUG`).
- Runtime OpenMP: `libgomp-1.dll` của MSYS2 16.2.0-7 đặt cạnh tệp `.exe`. Với libgomp đi
  kèm MinGW g++ 12.1, ba test OpenMP dừng với mã `0xc0000374` (lỗi heap của runtime).
- Cấu hình: kích thước 128, 256, 512; block 32, 64; 1, 2, 4, 8, 12 luồng; seed 42;
  1 lượt làm nóng và 5 lượt đo mỗi cấu hình; mốc tuần tự `blocked` cho mỗi kích thước và block.

## Lệnh chạy lại

Chạy trong PowerShell tại thư mục gốc repo. Đổi tên tệp output, các công cụ không ghi đè số đo.

```powershell
$env:Path = "D:\mingw64\bin;$env:Path"
cmake -S . -B build/release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/release --parallel 4
Copy-Item <đường dẫn libgomp-1.dll của MSYS2> build/release/
ctest --test-dir build/release --output-on-failure
python tests/test_benchmark_tools.py

python scripts/run_benchmarks.py --config configs/matmul_omp_small.json --exe build/release/matmul_bench.exe --output results/m09/run2_raw.csv --compiler D:/mingw64/bin/g++.exe --build-flags="<cờ build thực tế>"
python scripts/summarize.py results/m09/run2_raw.csv --output results/m09/run2_summary.csv
python scripts/plot_timing.py results/m09/run2_summary.csv --output results/m09/run2_timing.png
python scripts/scaling.py results/m09/run2_raw.csv --output results/m09/run2_scaling.csv --plot-dir results/m09
```

Kết quả lần này: CTest 12/12, test công cụ Python 6/6, 330/330 lượt đo hợp lệ,
66 cấu hình tổng hợp, 60 dòng scaling, 3 biểu đồ. Cả quy trình đo mất khoảng 70 giây.

## Lưu ý khi đọc số liệu

- Ở 1 luồng, `rows` và `tiles` nhanh hơn mốc `blocked` khoảng 1,3 đến 1,7 lần, nên
  efficiency có chỗ vượt 1. Kết quả tính vẫn đúng. Nguyên nhân là GCC nhúng (inline)
  vòng lặp tile vào `matmul_tile`, nên mốc tuần tự chạy một bản mã máy khác với
  `matmul_tile_block` mà hai bản OpenMP gọi. Khi ghim một lõi P, n = 1024, mỗi tiến trình
  một lượt: `blocked` khoảng 400 ms, `rows`/`tiles` 1 luồng khoảng 300 ms. Trong cùng một
  tiến trình, ba cách chênh nhau không quá 10%. Speedup theo mốc `blocked` vì vậy lệch một
  hệ số gần như cố định.
- `scaling.py` ghi thêm `speedup_vs_1thread_*`: so mỗi mức luồng với chính thuật toán đó
  ở 1 luồng thực tế, không phụ thuộc mốc tuần tự.
- Với ma trận nhỏ, mỗi lượt tính chỉ vài mili-giây và đo một lần mỗi tiến trình, nên kết quả
  phụ thuộc lõi P/E, xung nhịp và bộ nhớ đệm. Cùng cấu hình `rows` 256, 1 luồng dao động từ
  4,6 đến 14,9 ms. Bộ đo chính thức nên dùng kích thước từ 1024, cắm sạc, chế độ nguồn
  hiệu năng cao, và ghi chú rằng 8 và 12 luồng có dùng lõi E.
