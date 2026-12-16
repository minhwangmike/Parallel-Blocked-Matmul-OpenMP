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
| `matmul_omp_scaling.csv` | 96 dòng speedup/efficiency theo compute_s và total_s, so với blocked 1 luồng và với chính phương án ở 1 luồng (M13) |
| `matmul_omp_scaling_matmul_rows.png`, `matmul_omp_scaling_matmul_tiles.png` | Speedup và efficiency của rows, tiles theo số luồng, mỗi kích thước và block một đường (M13) |
| `matmul_omp_scaling_matmul_partitions.png` | So sánh rows và tiles trên cùng trục, mỗi kích thước một cột, speedup và efficiency theo compute_s (M17) |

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

## Speedup và efficiency (M13)

Speedup = median thời gian blocked 1 luồng / median thời gian phương án; efficiency =
speedup / actual_threads. `speedup_vs_1thread_*` so với chính rows hoặc tiles ở 1 luồng.
Mọi phép so sánh cùng kích thước và block.

Speedup theo compute_s ở 16 luồng:

| n | block | rows | tiles | efficiency (rows / tiles) |
| --- | --- | --- | --- | --- |
| 128 | 32 / 64 | 0,42 / 0,35 | 0,44 / 0,36 | ≤ 0,03 |
| 512 | 32 / 64 | 8,48 / 3,18 | 7,85 / 4,81 | 0,53 / 0,49 (block 32) |
| 1024 | 32 / 64 | 5,11 / 6,39 | 5,34 / 5,84 | 0,32–0,40 |
| 2048 | 32 / 64 | 5,35 / 5,18 | 5,11 / 4,89 | 0,31–0,33 |

- Từ 1024 trở lên, rows và tiles tăng đều theo số luồng và đạt khoảng 5–6,4 lần ở
  16 luồng; hai cách phân hoạch chênh nhau trong phạm vi nhiễu đo.
- Kích thước 128 không có lợi từ song song: tốt nhất chỉ 1,08 lần (2–4 luồng) và từ
  8 luồng trở lên chậm hơn bản tuần tự, vì phần tính chỉ khoảng 0,4 ms, cùng cỡ chi
  phí tạo và đồng bộ nhóm luồng.
- Theo total_s, speedup thấp hơn (2048, 16 luồng: 4,4–4,8) vì sinh ma trận đầu vào
  chạy tuần tự và không đổi theo số luồng.

### Kiểm tra

- 96 dòng = 2 phương án × 4 kích thước × 2 block × 6 mức luồng, mốc đủ 5 mẫu.
- 960 giá trị (speedup, efficiency, median, mốc, so với 1 luồng; cả compute_s và
  total_s) khớp tính lại độc lập từ CSV gốc, sai lệch tương đối tối đa 4,3e-9 do CSV
  làm tròn 9 chữ số; median trong scaling khớp summary.
- Speedup ở 1 luồng so với blocked lệch khỏi 1 ở vài cấu hình (0,69–1,61). Ghim tiến
  trình 1 luồng vào từng loại lõi (n=1024, block 64, 3 lượt mỗi ô):

  | Lõi | blocked | rows | tiles |
  | --- | --- | --- | --- |
  | P (CPU 0, 6) | 213–226 ms | 219–239 ms | 217–241 ms |
  | E (CPU 8, 15) | 362–368 ms | 362–376 ms | 363–394 ms |

  Cùng loại lõi thì ba bản chênh nhau ≤ 5% (xác nhận noinline của H10); lõi E chậm
  hơn lõi P khoảng 1,65 lần. Trong bộ đo, hệ điều hành tự xếp tiến trình 1 luồng nên
  mẫu chia hai cụm và median rơi vào cụm nào tùy lần chạy.
- So theo lượt nhanh nhất (min thay median), speedup ở 1 luồng về 0,90–1,06 (trừ 128,
  block 64: 0,86), và speedup 16 luồng ở 1024, 2048 lệch so với median không quá 10%.
  Kết luận ở kích thước lớn vì vậy không phụ thuộc cách chọn thống kê.
- Efficiency theo compute_s vượt 1 ở 10 dòng: 1, 2, 4 luồng của rows và tiles ở 512
  block 32; 1 luồng ở 1024 block 64 (rows, tiles) và tiles 2048 block 32; rows 1024
  block 32 ở 2 luồng (1,009). Mốc blocked của các cấu hình này có median rơi vào cụm
  lõi E (ví dụ blocked 512, block 32: 34,1/38,7/53,5/54,7/58,6 ms) trong khi phương án
  rơi vào cụm lõi P. Các giá trị này không phải siêu tuyến tính thật.

## So sánh rows và tiles (M17)

`matmul_omp_scaling_matmul_partitions.png` đặt hai cách phân hoạch cạnh nhau: màu
theo phương án (rows xanh, tiles cam), nét theo block (liền 32, đứt 64). Trục
speedup riêng từng kích thước để thấy chênh lệch trong cùng kích thước; trục
efficiency chung cả hàng nên hiện cả các điểm trên 1 đã giải thích ở M13.

Để so trực tiếp hai cách mà không phụ thuộc mốc blocked, lấy tỉ số thời gian
compute_s của tiles / rows ở cùng kích thước, block và số luồng (lớn hơn 1 là rows
nhanh hơn), ở 2–16 luồng:

| n | Theo median | Theo min |
| --- | --- | --- |
| 1024 | 0,72–1,12 | 0,86–1,09, trung vị 1,00 |
| 2048 | 0,76–1,08 | 0,92–1,02, trung vị 0,98 |

- Từ 1024 trở lên, rows và tiles nhanh như nhau trong phạm vi nhiễu đo: theo lượt
  nhanh nhất chênh nhau phần lớn dưới 10%, và không cách nào nhanh hơn ổn định.
  Theo median chênh tới khoảng 30% nhưng đổi chiều giữa các mức luồng, do mẫu bị
  chia cụm lõi P/E.
- Hai cách có chi phí tính như nhau: cùng hàm `compute_output_tile` và kernel
  `matmul_tile_block`, mỗi tile của C do một luồng tính trọn qua mọi khối k, không có
  đồng bộ trong vòng lặp. Khác biệt chỉ ở đơn vị chia việc: rows chia ⌈n/block⌉ dải
  hàng (16–64 dải ở 1024, 2048), tiles dùng `collapse(2)` chia ⌈n/block⌉² ô (256–4096
  ô). Với `schedule(static)`, tiles giao cho mỗi luồng một đoạn ô liền nhau theo thứ
  tự hàng, nên cách đọc A, B gần giống rows; điểm lợi của tiles chỉ là cân bằng tải
  mịn hơn khi số dải không chia hết cho số luồng. Ở 1024 và 2048, số dải đã đủ lớn so
  với 16 luồng nên lợi thế này không thể hiện rõ.
- Ở 512, block 64 chỉ có 8 dải: từ 8 luồng trở lên rows dùng tối đa 8 luồng, các
  luồng còn lại không có việc, nên speedup dừng ở 3,5/4,0/3,2 (8/12/16 luồng); tiles
  có 64 ô nên vẫn tăng tới 4,08/4,24/4,81. Hai bản cùng cấu hình dùng chung một mốc
  nên chênh lệch này không do nhiễu của mốc. Ngoài kích thước 128, đây là trường hợp
  duy nhất trong bộ đo mà cách chia tiles có lợi rõ.
- Ở 128, cả hai đều chậm hơn bản tuần tự từ 8 luồng; chênh lệch giữa hai cách
  không có ý nghĩa vì thời gian tính dưới 1 ms.

## Lưu ý khi phân tích (M14)

- Số đo 512 nhạy với cách xếp lõi: speedup 16 luồng của rows là 8,48 ở block 32 nhưng
  3,18 ở block 64, chủ yếu do mốc. Nên dùng 1024 và 2048 cho kết luận chính và nêu
  khoảng min–max hoặc cả speedup theo min.
- Máy có 4 lõi P (8 luồng) và 8 lõi E; từ 8 luồng trở lên công việc chia đều cho lõi
  E chậm hơn, nên efficiency giảm nhanh sau 4–8 luồng.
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
python scripts/scaling.py results/matmul_omp/matmul_omp_new_raw.csv --output results/matmul_omp/matmul_omp_new_scaling.csv --plot-dir results/matmul_omp
```

Toàn bộ bộ đo mất khoảng 5 phút. Trước khi chạy: cắm sạc, chọn Best performance,
đóng ứng dụng nặng và không dùng máy trong lúc đo. Công cụ không ghi đè output cũ.
