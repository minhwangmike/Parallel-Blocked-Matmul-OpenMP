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
| `matmul_omp_stacked_128.png` … `matmul_omp_stacked_2048.png` | Median init_s, compute_s, io_s xếp chồng và median total_s, mỗi kích thước một ảnh (M14) |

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

## Đánh giá kết quả (M14)

Mọi số liệu dưới đây lấy từ `matmul_omp_summary.csv` (median, min, max theo cấu hình)
và `matmul_omp_scaling.csv` (speedup, efficiency theo median); mục 5 dùng thêm từng
mẫu trong `matmul_omp_raw.csv` và phép ghim lõi ở mục M13 (không lưu thành CSV). Các số "theo min" được
tính từ cột `compute_s_min` của summary: thời gian nhỏ nhất của mốc chia cho thời gian
nhỏ nhất của phương án, cùng kích thước và block. Môi trường đo ở mục "Môi trường".

### 1. Thời gian tính: median và khoảng min–max

Đơn vị ms, cột `compute_s` của `matmul_omp_summary.csv`, dạng `median [min–max]`.
Mỗi cột rows hoặc tiles được so với mốc blocked cùng block ở dòng đầu.

n = 2048:

| Luồng | rows B=32 | rows B=64 | tiles B=32 | tiles B=64 |
| --- | ---: | ---: | ---: | ---: |
| Mốc blocked, 1 luồng | 2565 [2463–3186] | 2190 [2094–3102] | 2565 [2463–3186] | 2190 [2094–3102] |
| 1 | 2572 [2542–4011] | 2206 [2084–2651] | 2533 [2460–2584] | 2920 [2318–3141] |
| 2 | 1981 [1430–2102] | 1261 [1210–1687] | 1507 [1419–2113] | 1357 [1230–1653] |
| 4 | 1002 [846–1473] | 945 [800–1146] | 948 [825–1297] | 809 [776–1030] |
| 8 | 681 [640–808] | 625 [544–654] | 679 [637–835] | 626 [522–666] |
| 12 | 588 [523–693] | 474 [457–550] | 536 [495–578] | 441 [421–471] |
| 16 | 480 [452–566] | 423 [396–507] | 502 [462–568] | 448 [392–479] |

n = 1024:

| Luồng | rows B=32 | rows B=64 | tiles B=32 | tiles B=64 |
| --- | ---: | ---: | ---: | ---: |
| Mốc blocked, 1 luồng | 297,2 [275,4–414,7] | 300,5 [262,0–431,4] | 297,2 [275,4–414,7] | 300,5 [262,0–431,4] |
| 1 | 428,8 [282,3–484,9] | 259,4 [254,7–409,2] | 299,6 [275,0–314,1] | 279,5 [262,8–497,1] |
| 2 | 147,2 [143,2–286,2] | 219,3 [145,9–222,4] | 165,5 [151,2–223,0] | 157,9 [152,3–205,0] |
| 4 | 104,0 [93,6–148,6] | 92,4 [86,8–139,5] | 110,0 [86,7–172,0] | 94,5 [87,7–99,8] |
| 8 | 77,4 [67,8–90,9] | 70,4 [61,0–74,2] | 82,1 [70,9–88,8] | 76,2 [66,5–87,0] |
| 12 | 63,5 [60,4–87,9] | 69,1 [59,7–74,2] | 62,4 [54,0–74,6] | 55,4 [51,1–58,5] |
| 16 | 58,2 [52,0–75,4] | 47,0 [45,3–47,2] | 55,6 [50,7–58,3] | 51,5 [45,0–62,9] |

n = 512:

| Luồng | rows B=32 | rows B=64 | tiles B=32 | tiles B=64 |
| --- | ---: | ---: | ---: | ---: |
| Mốc blocked, 1 luồng | 53,5 [34,1–58,6] | 28,7 [27,7–30,1] | 53,5 [34,1–58,6] | 28,7 [27,7–30,1] |
| 1 | 36,0 [32,3–56,6] | 30,3 [28,9–43,1] | 33,4 [32,9–37,2] | 31,2 [29,8–50,4] |
| 4 | 9,9 [8,9–11,1] | 11,5 [7,8–14,2] | 12,8 [8,2–20,5] | 9,7 [8,2–19,9] |
| 16 | 6,3 [5,8–8,1] | 9,1 [6,3–11,7] | 6,8 [6,0–8,0] | 6,0 [5,5–7,9] |

n = 128:

| Luồng | rows B=32 | rows B=64 | tiles B=32 | tiles B=64 |
| --- | ---: | ---: | ---: | ---: |
| Mốc blocked, 1 luồng | 0,42 [0,40–0,54] | 0,42 [0,38–0,90] | 0,42 [0,40–0,54] | 0,42 [0,38–0,90] |
| 1 | 0,43 [0,39–0,49] | 0,49 [0,45–0,64] | 0,45 [0,42–1,19] | 0,45 [0,42–0,49] |
| 4 | 0,40 [0,37–0,61] | 0,64 [0,45–0,81] | 0,58 [0,36–0,75] | 0,45 [0,37–0,92] |
| 16 | 1,02 [0,83–1,38] | 1,18 [0,82–1,97] | 0,97 [0,65–1,50] | 1,15 [1,03–1,36] |

- Ở 1024 và 2048, thời gian giảm đều theo số luồng: từ khoảng 2,2–2,9 s xuống
  0,42–0,50 s ở 2048, và từ khoảng 0,26–0,43 s xuống 47–58 ms ở 1024 (16 luồng).
- Khoảng min–max rộng nhất ở 1 và 2 luồng (ví dụ rows B=32, 2048, 1 luồng:
  2542–4011 ms), là lúc hệ điều hành có thể xếp tiến trình lên lõi P hoặc lõi E
  (mục 5). Ở 1024 và 2048, từ 8 luồng trở lên max/min không quá 1,46 lần
  (16/24 cấu hình dưới 1,3 lần).
- Ở 128, thời gian tính dưới 1,2 ms; 16 luồng chậm hơn 1 luồng ở cả bốn cột.

### 2. Tách thời gian khởi tạo, tính toán và I/O

Ảnh cột chồng vẽ bằng `plot_timing.py --mode stacked`, mỗi kích thước một ảnh:
[128](matmul_omp_stacked_128.png), [512](matmul_omp_stacked_512.png),
[1024](matmul_omp_stacked_1024.png), [2048](matmul_omp_stacked_2048.png).

![Tách thời gian ở n = 2048](matmul_omp_stacked_2048.png)

- `init_s` là thời gian sinh A, B và cấp phát C, chạy tuần tự nên gần như không đổi
  theo số luồng: median 0,28–0,38 ms (128), 3,8–4,7 ms (512), 16–22 ms (1024),
  66–87 ms (2048).
- `io_s` bằng 0 ở mọi mẫu: `matmul_bench` ghi CSV sau khi bấm giờ xong, nên phần
  đo không có I/O.
- Phần khởi tạo chiếm tỉ lệ lớn dần khi tăng luồng, vì chỉ phần tính được chia:

  | n | init / total, mốc blocked 1 luồng | init / total, rows và tiles 16 luồng |
  | --- | --- | --- |
  | 128 | 41,2–41,3% | 19,8–27,7% |
  | 512 | 7,5–12,5% | 31,5–40,1% |
  | 1024 | 5,4% | 23,1–26,4% |
  | 2048 | 2,5–3,0% | 12,1–13,8% |

- Tổng ba median thành phần lệch median `total_s` tối đa 6,0% (128), 7,1% (512),
  6,7% (1024), 2,5% (2048), do median không cộng được và `total_s` có thêm chi phí
  bấm giờ. Công cụ in cảnh báo này khi vẽ; ảnh vẫn đúng cho mục đích so tỉ lệ.

### 3. Định luật Amdahl

- **Theo tổng thời gian:** phần tuần tự là `init_s`. Nếu phần tính tăng tốc vô hạn,
  speedup tổng tối đa bằng total / init của mốc: khoảng 2,4 lần ở 128, 18,5–18,6 lần ở
  1024 và 34–40 lần ở 2048. Dùng speedup đo được của phần tính S, công thức
  total / (init + compute / S) dự đoán đúng speedup tổng đo được trong
  `matmul_omp_scaling.csv`: ở 16 luồng, sai lệch không quá 0,3 cho mọi cấu hình
  (ví dụ rows B=64, 2048: dự đoán 4,61, đo 4,60; tiles B=64, 1024: dự đoán 4,64,
  đo 4,35). Vậy phần khởi tạo giải thích gần như toàn bộ khoảng cách giữa `speedup_compute`
  và `speedup_total`.
- **Theo thời gian tính:** vùng song song không có đoạn mã tuần tự (mỗi tile của C do
  một luồng tính trọn, không có khóa hay critical). Dù vậy, chỉ số Karp–Flatt
  e = (1/S − 1/p) / (1 − 1/p), tính với speedup theo min so với chính phương án ở
  1 luồng, cho e khoảng 0,09–0,18 ở 4–16 luồng (0,11–0,14 ở 16 luồng) cho 1024 và
  2048. e gần như không tăng theo p, nên phần mất mát hành xử như một "phần tuần tự"
  cố định khoảng 13%, giới hạn speedup tính quanh 1/e ≈ 7–9 lần. Phần này đến từ
  phần cứng (mục 5), không từ mã.

### 4. Block 32 và 64

Tỉ số `compute_s` của B=32 chia B=64, cùng phương án và số luồng (lớn hơn 1 là
B=64 nhanh hơn), theo min:

| n | blocked 1 luồng | rows, 1–16 luồng | tiles, 1–16 luồng |
| --- | --- | --- | --- |
| 2048 | 1,18 | 1,06–1,22 | 1,06–1,22 |
| 1024 | 1,05 | 0,98–1,15 | 0,99–1,13 |
| 512 | 1,23 | 0,93–1,14 | 0,98–1,14 |
| 128 | 1,06 | 0,83–1,06 | 0,63–1,01 |

- Ở 2048, B=64 nhanh hơn 6–22% ở mọi số luồng; ở 1024, B=64 bằng hoặc nhanh hơn
  tới 15%. Ba ô A, B, C cỡ 64×64 số double chiếm khoảng 96 KiB, so với 24 KiB của
  B=32: ít vòng lặp khối hơn mà vẫn đủ nhỏ để nằm trong bộ nhớ đệm cấp 2
  của mỗi lõi. Kết luận này khớp với
  khảo sát block của phần tuần tự (block 64 tốt nhất, xem
  [results/matmul_seq/README.md](../matmul_seq/README.md) mục 4.2), dù hai phần đo
  trên hai máy khác nhau.
- Ở 512, B=64 chỉ có 8 dải hàng nên rows 16 luồng chậm hơn B=32 (0,93 theo min,
  0,70 theo median); tiles với 64 ô không bị ảnh hưởng. Khi n nhỏ, block lớn làm
  thiếu việc cho các luồng (mục "So sánh rows và tiles").
- Ở 128, tỉ số dao động 0,63–1,06 theo nhiễu đo, không kết luận được.

### 5. Ảnh hưởng của lõi P/E và siêu phân luồng

i7-1260P có 4 lõi P (mỗi lõi 2 luồng phần cứng) và 8 lõi E (1 luồng mỗi lõi). Phép
ghim lõi ở mục M13, phần Kiểm tra, cho thấy một luồng trên lõi E chậm hơn trên lõi P khoảng 1,65
lần. Mã dùng `schedule(static)`: mỗi luồng nhận phần việc bằng nhau, nên vùng song
song kết thúc khi luồng chậm nhất xong.

- **2 luồng:** mẫu chia hai cụm, khớp gần với hai cách xếp lõi. Đơn vị ms, cột
  `compute_s` của `matmul_omp_raw.csv`, n = 2048; "2 lõi P" = min 1 luồng / 2,
  "P + E" = min 1 luồng × 1,65 / 2:

  | Cấu hình | Min 1 luồng | 5 mẫu 2 luồng | 2 lõi P | P + E |
  | --- | --- | --- | --- | --- |
  | rows B=32 | 2542 | 1430, 1922, 1981, 1995, 2102 | 1271 | 2097 |
  | rows B=64 | 2084 | 1210, 1235, 1261, 1467, 1687 | 1042 | 1719 |
  | tiles B=32 | 2460 | 1419, 1440, 1507, 1934, 2113 | 1230 | 2030 |
  | tiles B=64 | 2318 | 1230, 1319, 1357, 1649, 1653 | 1159 | 1912 |

  Cụm chậm nằm gần mức P + E: luồng trên lõi E làm cả hai luồng phải chờ. Đây là lý
  do median 2 luồng có lúc chỉ đạt 1,3 lần (rows B=32).
- **12 và 16 luồng:** máy chỉ có 8 luồng phần cứng trên lõi P, nên từ 12 luồng chắc
  chắn có luồng chạy trên lõi E. Nếu mỗi luồng chạy với tốc độ lõi E, speedup tối đa
  so với 1 lõi P là p / 1,65: 7,3 ở 12 luồng và 9,7 ở 16 luồng. Đo được theo min (so
  với mốc blocked, 1024 và 2048): 4,4–5,1 ở 12 luồng và 5,3–5,8 ở 16 luồng.
- **Năng lực phần cứng:** quy đổi ra lõi P, máy có khoảng 4 + 8 / 1,65 ≈ 8,8 lõi P.
  Speedup 16 luồng đạt khoảng 60–66% mức này. Efficiency theo số luồng
  (0,31–0,40 ở 16 luồng, `matmul_omp_scaling.csv`) trông thấp chủ yếu vì 16 luồng
  logic không tương đương 16 lõi P.
- **Siêu phân luồng (12 → 16 luồng):** 4 luồng thêm chạy chung lõi P với luồng sẵn
  có. Speedup theo min tăng 7–32% (7/8 cấu hình không quá 16%), thấp hơn mức 33%
  nếu 4 luồng thêm chạy với tốc độ đầy đủ. Hai luồng chung một lõi chia nhau đơn vị
  tính và bộ nhớ đệm, nên mỗi luồng chậm hơn.
- **Phần chênh còn lại** (5,3–5,8 so với mức 9,7) chưa được đo trực tiếp. Giả thuyết
  phù hợp: xung nhịp giảm khi mọi lõi cùng chạy dưới giới hạn công suất của chip
  laptop, và các luồng dùng chung bộ nhớ đệm cấp 3 và băng thông bộ nhớ. Bộ đo không
  ghi xung nhịp nên không tách được hai yếu tố này.

### 6. Kết luận

1. Với n ≥ 1024, cả rows và tiles đều tăng tốc rõ: khoảng 4,9–6,4 lần ở 16 luồng
   theo median (5,3–5,8 theo min), so với mốc blocked 1 luồng.
2. rows và tiles nhanh như nhau ở 1024 và 2048; tiles chỉ có lợi khi số dải hàng ít
   hơn số luồng (512, B=64). Nên chọn tiles khi n nhỏ so với block × số luồng.
3. B=64 tốt hơn hoặc bằng B=32 ở 1024 và 2048; ở n nhỏ, block lớn làm thiếu việc.
4. Speedup bị giới hạn chủ yếu bởi phần cứng lai P/E kết hợp `schedule(static)`, siêu
   phân luồng chỉ thêm 7–16% ở phần lớn cấu hình, và phần khởi tạo tuần tự (12,1–13,8%
   tổng thời gian ở 2048 khi chạy 16 luồng).
5. Với n = 128, song song không có lợi: từ 8 luồng trở lên chậm hơn bản tuần tự.

### 7. Giới hạn của phép đo

- Hệ điều hành tự xếp luồng lên lõi P hoặc E; bộ đo không ghi vị trí luồng, nên phân
  tích ở mục 5 dựa trên mô hình tốc độ lõi và cụm thời gian, không phải quan sát trực
  tiếp. Số đo 512 nhạy với cách xếp lõi (speedup 16 luồng của rows 8,48 ở B=32 nhưng
  3,18 ở B=64); kết luận chính dựa vào 1024 và 2048.
- Tỉ số tốc độ lõi E / lõi P 1,65 đo ở n = 1024, B = 64; dùng cho n = 2048 là ước lượng.
- Chưa thử `schedule(dynamic)` hay ghim luồng (`OMP_PLACES`, `OMP_PROC_BIND`); đây là
  hướng tiếp theo để giảm ảnh hưởng của lõi E.
- Biểu đồ thời gian `matmul_omp_compute.png`, `matmul_omp_total.png` dùng trục tuyến
  tính nên cấu hình 128 và 512 gần như sát 0; dùng bảng ở mục 1 cho các kích thước này.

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
foreach ($n in 128, 512, 1024, 2048) {
    Import-Csv results/matmul_omp/matmul_omp_new_summary.csv | Where-Object m -eq "$n" | Export-Csv "$env:TEMP/matmul_omp_summary_$n.csv" -NoTypeInformation -Encoding utf8
    python scripts/plot_timing.py "$env:TEMP/matmul_omp_summary_$n.csv" --mode stacked --output "results/matmul_omp/matmul_omp_new_stacked_$n.png"
}
```

Toàn bộ bộ đo mất khoảng 5 phút. Trước khi chạy: cắm sạc, chọn Best performance,
đóng ứng dụng nặng và không dùng máy trong lúc đo. Công cụ không ghi đè output cũ.
