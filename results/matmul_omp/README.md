# Bộ đo nhân ma trận song song (rows, tiles)

Chạy ngày 17/12/2026 trên một máy, một binary Release build từ `main` tại commit
`e4de2f3`, gồm noinline cho `matmul_tile_block` và bước kiểm chứng mẫu của
`matmul_bench`. Bộ này thay thế số liệu chạy thử trong `results/m09`.

## Dữ liệu bàn giao

| Tệp | Nội dung |
| --- | --- |
| `matmul_omp_raw.csv` | 520 mẫu đo (không gồm warmup), build_id `71d0b6750728c425` |
| `matmul_omp_raw.environment.json` | Cấu hình, compiler, flags, SHA256 binary, CPU/RAM/lõi, nguồn, OpenMP/libgomp |
| `matmul_omp_summary.csv` | 104 cấu hình, median/min/max cho init_s, compute_s, io_s, total_s |
| `matmul_omp_compute.png`, `matmul_omp_total.png` | Median và khoảng min–max của compute_s và total_s |

Cấu hình `configs/matmul_omp.json`: rows và tiles, M=K=N 128, 512, 1024, 2048
(2048 là kích thước lớn), block 32 và 64, 1/2/4/8/12/16 luồng, seed 42, 1 warmup
và 5 mẫu mỗi cấu hình. Mốc tuần tự blocked 1 luồng chạy cùng lượt cho từng kích
thước và block. Mỗi lượt là một tiến trình riêng; thứ tự mẫu được trộn.

## Môi trường

- CPU 12th Gen Intel Core i7-1260P: 12 lõi vật lý (4 lõi P, 8 lõi E), 16 luồng logic; RAM 15,7 GB.
- Windows 11 Home 10.0.26300; cắm sạc, pin 100%, Power mode Best performance
  (overlay `ded574b5-…`), battery saver tắt.
- MinGW-w64 GCC 12.1.0, CMake Release: `-O3 -DNDEBUG -std=c++17`; `matmul_omp`,
  `matmul_bench`: `-fopenmp`; `matmul_seq`: `-fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1`.
- OpenMP `_OPENMP=201511`; `libgomp-1.dll` của MSYS2 đặt cạnh binary (SHA256 trong file môi trường).

## Kiểm tra dữ liệu

- 520/520 dòng `valid=1`, một build_id; 104 cấu hình, mỗi cấu hình đúng repeat 1..5.
- actual_threads bằng requested_threads ở mọi dòng; mốc blocked luôn 1 luồng.
- Median/min/max trong summary khớp tính lại độc lập từ CSV gốc (0 sai lệch).
- Kiểm chứng kết quả: n ≤ 512 đối chiếu toàn bộ, n ≥ 1024 kiểm tra 8 hàng và Freivalds
  (xem `docs/benchmark.md`); abs_error lớn nhất là 2,9e-12 (n=2048).

## Lưu ý khi phân tích (M13, M14)

- Mẫu 1 luồng ở kích thước lớn chia hai cụm, ví dụ tiles 2048, block 64:
  2318/2443/2920/3099/3141 ms; rows 2048, block 32: 2542/2553/2572/3588/4011 ms.
  Nhiều khả năng do hệ điều hành xếp tiến trình 1 luồng lúc lên lõi P, lúc lên lõi E.
  Median của mốc và của 1 luồng vì vậy dao động; cần nêu khi giải thích speedup.
- Kích thước 128 có max/min tới 2,8 lần vì thời gian tính chỉ vài mili giây,
  cùng cỡ chi phí tạo nhóm luồng OpenMP trong compute_s.
- Biểu đồ thời gian dùng trục tuyến tính nên cấu hình 128 và 512 gần như sát 0.

## Tái lập

```powershell
cmake -S . -B build-m12 -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_COMPILER=D:/mingw64/bin/g++.exe
cmake --build build-m12
Copy-Item build-m04-m05/libgomp-1.dll build-m12/
python scripts/run_benchmarks.py --config configs/matmul_omp.json --exe build-m12/matmul_bench.exe --output results/matmul_omp/matmul_omp_new_raw.csv --compiler D:/mingw64/bin/g++.exe --build-flags "CMake Release (MinGW-w64 GCC 12.1): -O3 -DNDEBUG -std=c++17; matmul_omp, matmul_bench: -fopenmp; matmul_seq: -fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1"
python scripts/summarize.py results/matmul_omp/matmul_omp_new_raw.csv --output results/matmul_omp/matmul_omp_new_summary.csv
python scripts/plot_timing.py results/matmul_omp/matmul_omp_new_summary.csv --output results/matmul_omp/matmul_omp_new_compute.png --metric compute_s
python scripts/plot_timing.py results/matmul_omp/matmul_omp_new_summary.csv --output results/matmul_omp/matmul_omp_new_total.png --metric total_s
```

Toàn bộ bộ đo mất khoảng 5 phút. Trước khi chạy: cắm sạc, chọn Best performance,
đóng ứng dụng nặng và không dùng máy trong lúc đo. Công cụ không ghi đè output cũ.
