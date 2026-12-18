# Bộ đo và đánh giá nhân ma trận tuần tự (`loop_order`, `block_sweep`, `simd_pair`)

Chạy ngày 17/12/2026 trên một máy, một binary Release duy nhất build từ `main` tại commit `40fce8c` bằng `scripts/run_benchmarks.py`. Không sửa tay file CSV và không trộn số liệu với máy của thành viên khác.

## Dữ liệu bàn giao

| Study / Nhóm | Tệp | Nội dung |
| --- | --- | --- |
| `loop_order` | [`loop_order_raw.csv`](loop_order_raw.csv), [`loop_order_raw.environment.json`](loop_order_raw.environment.json) | 45 mẫu đo (9 cấu hình: `ijk`, `ikj`, `blocked` block 64 × `n=256, 1024, 2048`), không gồm warmup |
| `loop_order` | [`loop_order_summary.csv`](loop_order_summary.csv), [`loop_order_compute.png`](loop_order_compute.png), [`loop_order_total.png`](loop_order_total.png), [`loop_order_stacked.png`](loop_order_stacked.png) | Median, min–max cho `init_s`, `compute_s`, `io_s`, `total_s`, ảnh thời gian và ảnh tách thời gian |
| `block_sweep` | [`block_sweep_raw.csv`](block_sweep_raw.csv), [`block_sweep_raw.environment.json`](block_sweep_raw.environment.json) | 60 mẫu đo (12 cấu hình: `blocked`, block `16, 32, 64, 128` × `n=256, 1024, 2048`), không gồm warmup |
| `block_sweep` | [`block_sweep_summary.csv`](block_sweep_summary.csv), [`block_sweep_compute.png`](block_sweep_compute.png), [`block_sweep_total.png`](block_sweep_total.png), [`block_sweep_stacked.png`](block_sweep_stacked.png) | Median, min–max, ảnh thời gian và ảnh tách thời gian |
| `simd_pair` | [`simd_pair_raw.csv`](simd_pair_raw.csv), [`simd_pair_raw.environment.json`](simd_pair_raw.environment.json) | 30 mẫu đo (6 cấu hình: `blocked` block 64, `simd=off|on` × `n=256, 1024, 2048`), không gồm warmup |
| `simd_pair` | [`simd_pair_summary.csv`](simd_pair_summary.csv), [`simd_pair_compute.png`](simd_pair_compute.png), [`simd_pair_total.png`](simd_pair_total.png), [`simd_pair_stacked.png`](simd_pair_stacked.png) | Median, min–max, ảnh thời gian và ảnh tách thời gian |
| `ijk_2048` (đo lại riêng) | [`ijk_2048_raw.csv`](ijk_2048_raw.csv), [`ijk_2048_raw.environment.json`](ijk_2048_raw.environment.json) | 5 mẫu đo riêng cho `ijk` ở `n = 2048` (1 warmup + 5 lượt, giữ nguyên `loop_order_raw.csv`) |
| `ijk_2048` (đo lại riêng) | [`ijk_2048_summary.csv`](ijk_2048_summary.csv), [`ijk_2048_compute.png`](ijk_2048_compute.png), [`ijk_2048_total.png`](ijk_2048_total.png) | Median, min–max và ảnh thời gian của lần đo riêng `ijk n = 2048` |
| Speedup (`loop_order`) | [`loop_order_speedup.csv`](loop_order_speedup.csv), [`loop_order_speedup_matmul_speedup_by_size.png`](loop_order_speedup_matmul_speedup_by_size.png) | 6 dòng speedup `ikj` và `blocked` (block 64) so với mốc `ijk` theo kích thước |
| Speedup (`block_sweep`) | [`block_speedup.csv`](block_speedup.csv), [`block_speedup_matmul_speedup_by_block.png`](block_speedup_matmul_speedup_by_block.png) | 12 dòng speedup `blocked` (block `16, 32, 64, 128`, nguồn `block_sweep_raw.csv`) so với mốc `ijk` theo block |
| Speedup (`simd_pair`) | [`simd_speedup.csv`](simd_speedup.csv), [`simd_speedup_matmul_speedup_by_size.png`](simd_speedup_matmul_speedup_by_size.png) | 3 dòng speedup `simd=on` so với mốc `simd=off` (`blocked` block 64) theo kích thước |
| Speedup (`n=2048` đo lại) | [`loop_order_2048_rerun_speedup.csv`](loop_order_2048_rerun_speedup.csv), [`loop_order_2048_rerun_speedup_matmul_speedup_by_size.png`](loop_order_2048_rerun_speedup_matmul_speedup_by_size.png) | 2 dòng đối chiếu `ikj` và `blocked` (block 64) ở `n = 2048` với mốc đo lại `ijk_2048_raw.csv` |

Tất cả các lần đo dùng chung một `build_id` (`697a210f7d3902b1`), `seed = 42`, `threads = 1`, `1` lượt warmup và `5` lượt đo (`repeat = 1..5`) mỗi cấu hình. Ba study chính gồm `135` mẫu đo hợp lệ (bỏ `27` warmup), cộng thêm `5` mẫu đo lại riêng `ijk n = 2048` (bỏ `1` warmup) — tổng `140` mẫu. Mỗi lượt là một tiến trình riêng và thứ tự mẫu trong từng study được trộn theo `seed`.

## Môi trường đo

Nguồn metadata tự động: [`loop_order_raw.environment.json`](loop_order_raw.environment.json), [`block_sweep_raw.environment.json`](block_sweep_raw.environment.json), [`simd_pair_raw.environment.json`](simd_pair_raw.environment.json), [`ijk_2048_raw.environment.json`](ijk_2048_raw.environment.json).

- **CPU:** 13th Gen Intel Core i9-13900H, 14 lõi vật lý (6 lõi P `EfficiencyClass=1`, 8 lõi E `EfficiencyClass=0`), 20 luồng logic.
- **Phân cấp bộ nhớ đệm** *(truy vấn trực tiếp qua Windows API `GetLogicalProcessorInformationEx(RelationCache)`, kích thước cache line `64 B`)*:
  - **L1 Data:** `48 KiB` / lõi P (12-way), `32 KiB` / lõi E (8-way).
  - **L1 Instruction:** `32 KiB` / lõi P (8-way), `64 KiB` / lõi E (8-way).
  - **L2 Unified:** `1280 KiB` (`1,25 MiB`) / lõi P (10-way), `2048 KiB` (`2 MiB`) / cụm 4 lõi E (16-way).
  - **L3 Unified:** `24 576 KiB` (`24 MiB`, 12-way, chia sẻ toàn CPU).
- **RAM khả dụng cho OS:** `16 821 317 632` byte (~15,67 GiB).
- **Hệ điều hành & nguồn:** Windows 11 `10.0.26200-SP0`; cắm sạc, `battery_saver = false`, Power mode **Best Performance** (`effective_mode_guid = ded574b5-45a0-4f42-8737-46345c09c238`), pin trước bốn lượt chạy lần lượt 51%, 52%, 54%, 95%. Không ghim lõi ở các bộ đo chính thức.
- **Trình biên dịch & build:** WinLibs MinGW-w64 GCC `16.2.0` (x86_64-ucrt-posix-seh r3), CMake `4.4.4`, Ninja `1.13.2`, cấu hình Release:
  `CMake Release (WinLibs MinGW-w64 GCC 16.2.0): -O3 -DNDEBUG -std=c++17; matmul_omp, matmul_bench: -fopenmp; matmul_seq: -fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1`
- **OpenMP & binary:** `_OPENMP = 202111` (từ probe `environment_info.py`); `binary_sha256 = 1ad074964b1367fb77ecb32802212c5f86230fb9cdf075c8875426c23e465001`; `libgomp-1.dll` SHA256 `6dc1afd45171e340acdf66dc677b228d3138e8d5b28c46ab29c35503f151ddcb`. Không dùng `-ffast-math` và không thêm `-march=native` / `-mavx2`.

## Kiểm tra dữ liệu

- **Đầy đủ & hợp lệ:** `140/140` dòng (`135` mẫu 3 study + `5` mẫu `ijk_2048`) có `valid = 1`, `actual_threads = 1`, `requested_threads = 1`; mỗi cấu hình đúng 5 lượt `repeat = 1..5`; cả bốn file `.environment.json` đều `status = complete` và cùng `build_id = 697a210f7d3902b1`.
- **Đối chiếu tổng hợp:** tính lại độc lập `median`, `min`, `max` cho cả 4 cột `init_s`, `compute_s`, `io_s`, `total_s` từ CSV gốc khớp toàn bộ với 4 file `*_summary.csv` (sai lệch `<= 1e-15`).
- **Sai số số thực:** `abs_error` lớn nhất trên toàn bộ 140 mẫu là `2,88186141617075e-12` (tại `n = 2048`). Với `n = 256` kiểm chứng toàn bộ (`full`), với `n >= 1024` kiểm chứng 8 hàng + Freivalds (`sampled`) nằm ngoài `total_s`.
- **Thời gian chạy thực tế:** `simd_pair` `42,8 s`, `block_sweep` `75,2 s`, `loop_order` `531,0 s` (tổng 3 study `649,1 s`); lần đo lại riêng `ijk_2048` `652,2 s`.

---

## Đánh giá kết quả ma trận tuần tự

### 1. Bảng số liệu median và khoảng `min–max`

Đơn vị trong ba bảng dưới là **ms** (đổi từ giây trong file `*_summary.csv` bằng cách nhân 1000), định dạng `median [min; max]`. Cột `io_s` bằng `0` (`median = min = max = 0`) ở mọi cấu hình vì dữ liệu sinh trực tiếp trong RAM và xuất CSV nằm ngoài phạm vi đo `total_s`. Hiệu năng hiệu dụng ước tính theo `2 * n^3 / median(compute_s)` (chỉ là tỉ số tính từ thời gian đo, không phải counter phần cứng). Mọi dòng đều truy ngược về CSV gốc bằng `(algorithm, m=k=n, seed=42, block, simd, actual_threads=1, build_id=697a210f7d3902b1)`.

#### Bảng A — So sánh thứ tự vòng lặp (`loop_order_summary.csv` và `ijk_2048_summary.csv`)

Nguồn: [`loop_order_summary.csv`](loop_order_summary.csv) (truy về [`loop_order_raw.csv`](loop_order_raw.csv)) và hàng cuối từ [`ijk_2048_summary.csv`](ijk_2048_summary.csv) (truy về [`ijk_2048_raw.csv`](ijk_2048_raw.csv)).

| `n` | Phương án | Block | Init: median [min; max] (ms) | Compute: median [min; max] (ms) | Total: median [min; max] (ms) | `init/total` | GFLOP/s hiệu dụng |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 256 | `ijk` | 0 | 0,534 [0,502; 0,660] | 9,482 [8,787; 10,367] | 9,992 [9,306; 11,027] | 5,34% | 3,54 |
| 256 | `ikj` | 0 | 0,611 [0,491; 0,646] | 3,797 [2,913; 3,895] | 4,429 [3,404; 4,542] | 13,80% | 8,84 |
| 256 | `blocked` | 64 | 0,587 [0,532; 0,633] | 3,389 [3,134; 3,679] | 3,977 [3,683; 4,312] | 14,76% | 9,90 |
| 1024 | `ijk` | 0 | 8,866 [8,438; 8,941] | 2877,527 [2754,464; 2890,859] | 2886,394 [2763,377; 2899,631] | 0,31% | 0,75 |
| 1024 | `ikj` | 0 | 9,690 [8,546; 9,929] | 315,654 [294,508; 330,579] | 325,583 [304,436; 340,269] | 2,98% | 6,80 |
| 1024 | `blocked` | 64 | 9,164 [8,479; 9,513] | 305,364 [282,923; 314,018] | 314,529 [291,402; 323,531] | 2,91% | 7,03 |
| 2048 | `ijk` (`loop_order`) | 0 | 45,862 [40,905; 48,306] | 86981,838 [36043,970; 101410,869] | 87022,743 [36090,130; 101452,677] | 0,05% | 0,20 |
| 2048 | `ikj` | 0 | 41,420 [39,785; 45,447] | 3731,312 [3574,446; 4150,695] | 3776,760 [3615,360; 4190,480] | 1,10% | 4,60 |
| 2048 | `blocked` | 64 | 46,678 [42,283; 48,223] | 2504,537 [2386,388; 2755,227] | 2548,290 [2433,067; 2803,450] | 1,83% | 6,86 |
| 2048 | `ijk` (`ijk_2048` đo lại) | 0 | 40,222 [37,923; 45,207] | 107549,630 [104489,783; 109825,334] | 107593,774 [104527,707; 109864,925] | 0,04% | 0,16 |

#### Bảng B — Khảo sát kích thước block (`block_sweep_summary.csv`)

Nguồn: [`block_sweep_summary.csv`](block_sweep_summary.csv) (truy về [`block_sweep_raw.csv`](block_sweep_raw.csv); `algorithm = blocked`, `simd = default`). Khi so sánh các block `16, 32, 64, 128` với nhau, chỉ dùng số liệu trong bảng này để tránh sai lệch nhiệt/lập lịch giữa hai phiên chạy.

| `n` | Block | Init: median [min; max] (ms) | Compute: median [min; max] (ms) | Total: median [min; max] (ms) | `init/total` | So với `B=64` | GFLOP/s hiệu dụng |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 256 | 16 | 0,519 [0,448; 0,711] | 5,787 [3,111; 10,403] | 6,311 [3,822; 10,852] | 8,22% | +97,7% | 5,80 |
| 256 | 32 | 0,499 [0,476; 0,541] | 3,442 [2,939; 3,795] | 3,983 [3,438; 4,312] | 12,53% | +17,6% | 9,75 |
| 256 | **64** | 0,498 [0,449; 0,533] | **2,927** [2,603; 3,926] | **3,427** [3,101; 4,383] | 14,52% | **0,0%** | **11,46** |
| 256 | 128 | 0,535 [0,506; 0,553] | 3,449 [3,066; 9,213] | 3,985 [3,601; 9,735] | 13,43% | +17,8% | 9,73 |
| 1024 | 16 | 9,931 [7,980; 12,149] | 315,013 [306,409; 324,263] | 323,167 [317,260; 336,412] | 3,07% | +31,7% | 6,82 |
| 1024 | 32 | 8,643 [7,499; 8,896] | 262,756 [252,141; 269,760] | 270,922 [260,918; 278,403] | 3,19% | +9,8% | 8,17 |
| 1024 | **64** | 8,624 [7,681; 9,203] | **239,229** [234,662; 257,944] | **248,077** [243,286; 266,247] | 3,48% | **0,0%** | **8,98** |
| 1024 | 128 | 7,654 [7,420; 10,250] | 246,944 [239,530; 262,215] | 254,555 [247,787; 269,870] | 3,01% | +3,2% | 8,70 |
| 2048 | 16 | 34,994 [34,396; 38,428] | 2962,198 [2919,647; 3010,511] | 3000,626 [2954,346; 3045,506] | 1,17% | +45,1% | 5,80 |
| 2048 | 32 | 36,378 [34,322; 38,363] | 2337,161 [2287,999; 2388,097] | 2375,524 [2322,321; 2425,584] | 1,53% | +14,5% | 7,35 |
| 2048 | **64** | 35,059 [33,795; 36,876] | **2040,930** [2007,549; 2076,815] | **2075,012** [2041,345; 2113,691] | 1,69% | **0,0%** | **8,42** |
| 2048 | 128 | 36,524 [34,390; 38,482] | 2442,586 [2398,737; 2528,098] | 2479,262 [2435,262; 2562,643] | 1,47% | +19,7% | 7,03 |

#### Bảng C — Khảo sát cặp SIMD (`simd_pair_summary.csv`)

Nguồn: [`simd_pair_summary.csv`](simd_pair_summary.csv) (truy về [`simd_pair_raw.csv`](simd_pair_raw.csv); `algorithm = blocked`, `block = 64`).

| `n` | SIMD | Init: median [min; max] (ms) | Compute: median [min; max] (ms) | Total: median [min; max] (ms) | `init/total` | GFLOP/s hiệu dụng |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 256 | `off` | 0,457 [0,452; 0,473] | 6,698 [5,176; 7,013] | 7,151 [5,649; 7,476] | 6,39% | 5,01 |
| 256 | `on` | 0,510 [0,477; 0,572] | 3,096 [2,926; 3,313] | 3,642 [3,436; 3,801] | 13,99% | 10,84 |
| 1024 | `off` | 8,370 [7,744; 8,563] | 403,693 [384,462; 412,204] | 412,063 [392,207; 420,695] | 2,03% | 5,32 |
| 1024 | `on` | 8,312 [7,892; 22,269] | 251,189 [235,096; 258,767] | 259,870 [242,988; 267,079] | 3,20% | 8,55 |
| 2048 | `off` | 36,630 [32,843; 43,244] | 3434,313 [3302,156; 3455,042] | 3470,943 [3337,073; 3487,886] | 1,06% | 5,00 |
| 2048 | `on` | 36,734 [34,137; 41,686] | 1993,586 [1941,080; 2062,605] | 2030,320 [1982,766; 2098,490] | 1,81% | 8,62 |

---

### 2. Ảnh tách thời gian khởi tạo, tính toán và I/O

Sinh bằng `scripts/plot_timing.py --mode stacked` từ ba file `*_summary.csv`. Dấu gạch đen `|` chỉ `median(total_s)` độc lập; chênh lệch tương đối lớn nhất giữa tổng ba median thành phần (`init_s + compute_s + io_s`) và `median(total_s)` là **`0,47%`** (`loop_order`), **`1,05%`** (`block_sweep`) và **`0,99%`** (`simd_pair`) — đều rất nhỏ và không xuất hiện cảnh báo `> 5%`.

![Tách thời gian loop_order](loop_order_stacked.png)

![Tách thời gian block_sweep](block_sweep_stacked.png)

![Tách thời gian simd_pair](simd_pair_stacked.png)

- **Tỷ trọng `compute_s` áp đảo khi tăng `n`:** khởi tạo ma trận (`generate_matrix` cho `A`, `B` và cấp phát `C`) có độ phức tạp $O(n^2)$, tăng xấp xỉ `16×` từ `n = 256` (`~0,5–0,6 ms`) lên `n = 1024` (`~7,7–9,9 ms`) và `~4×` lên `n = 2048` (`~35–47 ms`). Ngược lại, tính toán có độ phức tạp $O(n^3)$, tăng `64×` từ `256` lên `1024` và `8×` từ `1024` lên `2048`.
- Do đó, tỷ lệ `median(init_s) / median(total_s)` của phương án nhanh (`blocked B=64`) giảm mạnh từ `14,5–14,8%` ở `n = 256` xuống `2,9–3,5%` ở `n = 1024` và chỉ còn **`1,7–1,8%`** ở `n = 2048` (riêng `ijk` ở `n = 2048` chỉ `0,04–0,05%`). Đây là lý do trong các bảng speedup bên dưới, `speedup_total` chỉ thấp hơn `speedup_compute` rõ rệt ở `n = 256` (ví dụ `simd=on`: `1,96×` so với `2,16×`), còn từ `n = 1024` trở lên hai giá trị gần như trùng nhau (`1,71×` so với `1,72×` ở `n = 2048`). Trái ngược hoàn toàn với bài tích vô hướng (khởi tạo $O(n)$ chiếm tới ~84% tổng thời gian), tối ưu nhân ma trận tuần tự mang lại lợi ích trực tiếp gần như trọn vẹn cho `total_s`.
- `io_s = 0` ở mọi cấu hình nên phần cột I/O có độ rộng bằng 0 và chỉ hiện trong chú giải.

---

### 3. Speedup các bước tối ưu tuần tự

Tính bằng `scripts/scaling.py` từ CSV gốc (mọi cấu hình đều chạy `1` luồng nên không có cột `efficiency`). Tỉ số `speedup = median(mốc) / median(phương án)`, cùng `seed = 42` và `build_id = 697a210f7d3902b1`.

#### 3.1. Thứ tự vòng lặp ([`loop_order_speedup.csv`](loop_order_speedup.csv) và [`loop_order_2048_rerun_speedup.csv`](loop_order_2048_rerun_speedup.csv))

| `n` | Mốc `ijk` | `ikj` (`compute_s` / `total_s`) | `blocked` B=64 (`compute_s` / `total_s`) |
| ---: | --- | ---: | ---: |
| 256 | [`loop_order_raw.csv`](loop_order_raw.csv) | `2,50×` / `2,26×` | `2,80×` / `2,51×` |
| 1024 | [`loop_order_raw.csv`](loop_order_raw.csv) | `9,12×` / `8,87×` | `9,42×` / `9,18×` |
| 2048 | [`loop_order_raw.csv`](loop_order_raw.csv) (median `86,98 s`) | `23,31×` / `23,04×` | `34,73×` / `34,15×` |
| 2048 | [`ijk_2048_raw.csv`](ijk_2048_raw.csv) (median `107,55 s`) | `28,82×` / `28,49×` | `42,94×` / `42,22×` |

![Speedup thứ tự vòng lặp theo kích thước](loop_order_speedup_matmul_speedup_by_size.png)

![Đối chiếu speedup n=2048 với lần đo lại ijk](loop_order_2048_rerun_speedup_matmul_speedup_by_size.png)

#### 3.2. Chia block so với `ijk` ([`block_speedup.csv`](block_speedup.csv), dùng `source=block_sweep_raw.csv`)

| `n` | `B=16` (`compute` / `total`) | `B=32` (`compute` / `total`) | `B=64` (`compute` / `total`) | `B=128` (`compute` / `total`) |
| ---: | ---: | ---: | ---: | ---: |
| 256 | `1,64×` / `1,58×` | `2,75×` / `2,51×` | **`3,24×` / `2,92×`** | `2,75×` / `2,51×` |
| 1024 | `9,13×` / `8,93×` | `10,95×` / `10,65×` | **`12,03×` / `11,64×`** | `11,65×` / `11,34×` |
| 2048 | `29,36×` / `29,00×` | `37,22×` / `36,63×` | **`42,62×` / `41,94×`** | `35,61×` / `35,10×` |

![Speedup chia block so với ijk theo kích thước block](block_speedup_matmul_speedup_by_block.png)

Ở `n = 2048`, `B = 64` đạt `42,62×` trong bảng này nhưng `34,73×` ở mục 3.1. Hai bảng dùng chung mốc `ijk` của `loop_order_raw.csv` (median `86,98 s`), còn `blocked` lấy từ hai lần chạy khác nhau, lệch khoảng 23% (mục 6.2). Vì vậy so sánh các block với nhau trong bảng này là tin được, nhưng giá trị tuyệt đối ở `n = 2048` phụ thuộc mốc `ijk` dao động (mục 6.1). Nếu dùng mốc đo lại `107,55 s` thì `B = 64` đạt khoảng `52,7×`.

#### 3.3. SIMD `on` so với `off` ([`simd_speedup.csv`](simd_speedup.csv), `blocked` B=64)

| `n` | Median `off` (`compute_s`) | Median `on` (`compute_s`) | Speedup (`compute_s` / `total_s`) |
| ---: | ---: | ---: | ---: |
| 256 | `6,698 ms` | `3,096 ms` | `2,16×` / `1,96×` |
| 1024 | `403,693 ms` | `251,189 ms` | `1,61×` / `1,59×` |
| 2048 | `3434,313 ms` | `1993,586 ms` | `1,72×` / `1,71×` |

![Speedup SIMD on so với off theo kích thước](simd_speedup_matmul_speedup_by_size.png)

*Kiểm tra số liệu speedup:* tổng `23` dòng so sánh (`6 + 12 + 3 + 2`), mọi dòng đều `runs = 5`, `baseline_runs = 5`, `actual_threads = 1`, cùng `build_id = 697a210f7d3902b1`, không có cột `efficiency_*`. Tính lại độc lập `138` giá trị số từ CSV gốc cho sai lệch tương đối tối đa `4,11e-9` (do làm tròn 9 chữ số của CSV); các median khớp `*_summary.csv` (`<= 1e-15`).

---

### 4. Phân tích theo bộ nhớ đệm (thứ tự vòng lặp và kích thước block)

#### 4.1. Thứ tự vòng lặp (`ijk` → `ikj` → `blocked`) và quy mô ma trận so với L1/L2/L3

Với ma trận vuông `n × n` kiểu `double` (8 byte/phần tử), dung lượng dữ liệu so với phân cấp cache của i9-13900H (`L1D 48 KiB / 32 KiB`, `L2 1,25 MiB / 2 MiB`, `L3 24 MiB`):

| `n` | Dung lượng 1 ma trận | Tổng 3 ma trận (`A, B, C`) | Vị trí so với cache | `ijk` (GFLOP/s) | `ikj` (GFLOP/s) | `blocked B=64` (GFLOP/s, `loop_order`) |
| ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 256 | `512 KiB` | `1,5 MiB` | Gọn trong L3 (`24 MiB`), tiệm cận L2 (`1,25–2 MiB`) | 3,54 | 8,84 | 9,90 |
| 1024 | `8 MiB` | `24 MiB` | Đúng biên L3 (`24 MiB`), vượt xa L2 | 0,75 | 6,80 | 7,03 |
| 2048 | `32 MiB` | `96 MiB` | Vượt **4×** dung lượng L3 (`24 MiB`) | 0,20 (`0,16` đo lại) | 4,60 | 6,86 (`8,42` trong `block_sweep`) |

- **Vì sao `ijk` suy giảm thảm hại theo `n`:** ở vòng trong cùng `p`, `ijk` truy cập `B[p * n + j]` theo **cột** với bước nhảy `8n` byte (mỗi cache line `64 B` mang 8 phần tử `double` nhưng chỉ dùng đúng 1 phần tử rồi bị đẩy ra).
  - Tại `n = 256` (bước nhảy `2 KiB`), toàn bộ dữ liệu `1,5 MiB` vẫn nằm trong L3 nên `ijk` còn đạt `3,54 GFLOP/s`.
  - Tại `n = 1024` (bước nhảy `8 KiB`) và đặc biệt `n = 2048` (bước nhảy `16 KiB`), bước nhảy là **bội lũy thừa 2 của kích thước 1 way L1D** (`48 KiB / 12 = 4 KiB` trên lõi P; `32 KiB / 8 = 4 KiB` trên lõi E) và mỗi bước `16 KiB` nhảy qua 4 trang bộ nhớ `4 KiB`, gây **cache set-conflict miss liên tục ở L1/L2 và TLB thrashing**. Hiệu năng `ijk` sụp từ `3,54` xuống `0,75` (`n=1024`) rồi còn `0,16–0,20 GFLOP/s` (`n=2048`).
- **Vì sao `ikj` tăng tốc đột biến so với `ijk`, nhưng vẫn hụt hơi ở `n = 2048`:** đưa `j` vào vòng trong cùng giúp đọc `B[p * n + j]` và cập nhật `C[i * n + j]` **liên tục theo hàng** (tận dụng đủ 8 phần tử trên mỗi cache line `64 B`, phần cứng prefetch tuyến tính hiệu quả và trình biên dịch dễ vector hóa). Nhờ đó `ikj` vượt `ijk` từ `2,50×` (`n=256`), `9,12×` (`n=1024`) lên `23,31×` (`loop_order`) / `28,82×` (`ijk_2048`) ở `n = 2048`. Tuy nhiên ở `n = 2048`, toàn bộ ma trận `B` nặng `32 MiB > L3 (24 MiB)`: với mỗi hàng `i` của `A`, `ikj` phải quét lại toàn bộ `32 MiB` của `B` nên dữ liệu `B` không thể tái sử dụng giữa các hàng `i` kế tiếp, làm hiệu năng `ikj` tụt từ `8,84` (`256`) → `6,80` (`1024`) → `4,60 GFLOP/s` (`2048`).
- **Lợi thế cục bộ thời gian của `blocked` khi vượt biên L3:** chia ma trận thành các tile `B × B` (`B = 64`) giữ tập làm việc chỉ ở mức `96 KiB` bất kể `n` lớn tới đâu. Trong cùng `loop_order_summary.csv`, `blocked(64)` chỉ hơn `ikj` nhẹ ở `n = 256` (`1,12×`) và `n = 1024` (`1,03×`, khi `B` `8 MiB` vẫn vừa L3), nhưng khi lên `n = 2048` (vượt L3), khoảng cách nới rộng rõ rệt: `blocked(64)` nhanh hơn `ikj` **`1,49×`** trong cùng `loop_order` (`2,505 s` so với `3,731 s`) và giữ hiệu năng ổn định `6,86–8,42 GFLOP/s` thay vì tụt xuống `4,60 GFLOP/s`.

#### 4.2. Vì sao `block = 64` tối ưu nhất trong `block_sweep_summary.csv`

Xét 3 khối con `A_tile`, `B_tile`, `C_tile` (mỗi khối `B × B × 8` byte) và số lần gọi `matmul_tile_block` (`noinline`) bằng `(n / B)^3` ở `n = 2048`:

| Block `B` | 1 khối `B×B` | 3 khối (`A,B,C`) | Chiều dài 1 hàng tile | Số lần gọi `matmul_tile_block` (`n=2048`) | Median `compute_s` (`n=2048`, `block_sweep`) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 16 | `2 KiB` | `6 KiB` | `128 B` (2 cache line) | `2 097 152` | `2962,2 ms` (+45,1%) |
| 32 | `8 KiB` | `24 KiB` | `256 B` (4 cache line) | `262 144` | `2337,2 ms` (+14,5%) |
| **64** | **`32 KiB`** | **`96 KiB`** | **`512 B` (8 cache line)** | **`32 768`** | **`2040,9 ms` (tốt nhất)** |
| 128 | `128 KiB` | `384 KiB` | `1024 B` (16 cache line) | `4 096` | `2442,6 ms` (+19,7%) |

- **`B = 16` quá nhỏ:** tuy `3` khối (`6 KiB`) lọt hoàn toàn trong L1D, nhưng hàng chỉ dài `128 B` (ngắn cho vector hóa + unroll), tỷ lệ tái sử dụng dữ liệu trên mỗi lần nạp thấp (chỉ `16` lần tích lũy mỗi phần tử) và phải thực hiện tới `2,1 triệu` lần gọi hàm `noinline` cùng overhead vòng điều phối khối, khiến thời gian chậm hơn `B = 64` tới `+45,1%` ở `n = 2048` (và `+97,7%` ở `n = 256`).
- **`B = 32` cải thiện mạnh nhưng chưa đạt đỉnh:** `3` khối (`24 KiB`) vừa khít L1D cả lõi P lẫn lõi E, số lần gọi hàm giảm 8× so với `B = 16`, nhưng số lần gọi vẫn gấp 8× `B = 64` và mức tái sử dụng dữ liệu mỗi tile chỉ bằng một nửa `B = 64`, nên vẫn chậm hơn `B = 64` khoảng `+9,8%` (`n=1024`) đến `+14,5%` (`n=2048`).
- **`B = 64` cân bằng tốt nhất với L1D/L2 của i9-13900H:** một khối `C_tile` (`32 KiB`) cộng các dòng `B_tile` đang đọc vừa gọn trong L1D `48 KiB` của lõi P, đồng thời toàn bộ tập làm việc `96 KiB` nằm rất thoải mái trong L2 (`1,25 MiB` lõi P / `2 MiB` cụm lõi E), mỗi hàng `512 B` (8 cache line, 32 phần tử vector 16-byte) tối ưu cho đường ống vector hóa, và số lần gọi `noinline` chỉ còn `32 768`. Nhờ vậy `B = 64` đạt tốc độ nhanh nhất ở **cả ba kích thước** (`256`, `1024`, `2048`) với độ ổn định cao (`max/min = 1,03` ở `n = 2048`).
- **`B = 128` bắt đầu tràn L1D:** dù `384 KiB` vẫn vừa L2 (`1,25 MiB`), chỉ riêng một khối `128 KiB` đã vượt gấp `2,67×` L1D lõi P (`48 KiB`) và `4×` L1D lõi E (`32 KiB`). Trong suốt vòng lặp `p = 0..127`, toàn bộ `C_tile` bị đẩy khỏi L1D rồi phải nạp lại từ L2 ở lượt tiếp theo, làm hiệu năng giảm xuống `7,03 GFLOP/s` (chậm hơn `B = 64` `+19,7%` ở `n = 2048`).

---

### 5. Hiệu quả SIMD (đối chiếu [`docs/simd.md`](../../docs/simd.md))

- **Đối chiếu kiểm chứng trình biên dịch:** trong [`docs/simd.md`](../../docs/simd.md) và biên dịch thực tế `src/matmul_seq.cpp` bằng đúng GCC `16.2.0` (`-O3 -DNDEBUG -fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1 -fopt-info-vec-optimized -fopt-info-vec-missed`), báo cáo compiler xác nhận:
  - `matmul_tile_block_simd` (`--simd on`, có `#pragma omp simd` + con trỏ `restrict` cục bộ): vòng `j` được vector hóa bằng **vector 16 byte (SSE2, 2 `double`/thanh ghi) với unroll factor 2**, **không cần** nhánh kiểm tra aliasing lúc chạy.
  - `matmul_tile_block_nosimd` (`--simd off`, gắn `__attribute__((noinline, optimize("no-tree-vectorize")))`): vòng `j` giữ nguyên vô hướng (scalar), không vector hóa.
  - `matmul_tile_block` (`--simd default`): GCC `-O3` tự động vector hóa cùng độ rộng **16 byte + unroll factor 2**, kèm nhánh kiểm tra aliasing lúc chạy (`loop versioned for vectorization because of possible aliasing`).
- **Giải thích con số speedup `1,61× – 2,16×` trong [`simd_speedup.csv`](simd_speedup.csv):**
  - Do build CMake Release chuẩn chỉ truyền `-O3 -DNDEBUG` (không truyền `-mavx2` hay `-march=native`), GCC sinh mã x86-64 mặc định dùng **SSE2 128-bit (2 `double`/lệnh)** chứ chưa dùng AVX2 256-bit (4 `double`/lệnh). Vì vậy mức tăng tốc lý thuyết của vector hóa trên binary này quanh mốc **`~2×`**.
  - Tại `n = 256` (dữ liệu nằm gọn trong cache, bị giới hạn bởi năng lực tính toán và vòng lặp), `simd=on` đạt **`2,16×`** (`3,096 ms` so với `6,698 ms`) — khớp sát mức `2×` của SSE2 cộng lợi ích giảm lệnh điều khiển vòng lặp nhờ unroll.
  - Tại `n = 1024` (`1,61×`) và `n = 2048` (`1,72×`: `1993,6 ms` so với `3434,3 ms`), tỷ lệ truy cập L2/L3/DRAM và chi phí nạp ghi tăng lên so với `n = 256`, nên lợi ích thực tế thấp hơn trần `2×` một chút nhưng vẫn rất rõ ràng và ổn định (`max/min = 1,05–1,06`).
- **So sánh `simd=on` với `simd=default` (cùng `B = 64`):** tại `n = 2048`, `simd=on` (`1993,6 ms`, [`simd_pair_summary.csv`](simd_pair_summary.csv)) gần tương đương `block_sweep` `simd=default` (`2040,9 ms`, [`block_sweep_summary.csv`](block_sweep_summary.csv), chênh chỉ `2,4%`). Điều này hoàn toàn phù hợp với báo cáo compiler: ở `-O3`, GCC đã tự vector hóa bản `default` cùng độ rộng 16 byte; `#pragma omp simd` + `restrict` giúp bảo đảm vector hóa chắc chắn và bỏ bước kiểm tra aliasing, trong khi `simd=off` cô lập đúng hiệu ứng thực của SIMD. Nếu muốn khai thác thanh ghi 256-bit AVX2 (4 `double`/lệnh) trên i9-13900H, cần biên dịch thêm `-march=native` hoặc `-mavx2` như hướng dẫn trong [`docs/simd.md`](../../docs/simd.md) (nằm ngoài cờ CMake Release chung của bộ đo này).

---

### 6. Ghi chú quan trọng về độ phân tán, giới hạn đo và đối chiếu giữa các phần

#### 6.1. Độ phân tán của `ijk` ở `n = 2048` (báo cả speedup theo median và theo min)

| Lần đo (`ijk`, `n = 2048`) | 5 mẫu `compute_s` (sắp tăng, s) | Median (s) | Min–Max (s) | `max / min` |
| --- | --- | ---: | --- | ---: |
| Trong [`loop_order_raw.csv`](loop_order_raw.csv) | `36,044`, `45,798`, `86,982`, `95,297`, `101,411` | `86,982` | `36,044–101,411` | `2,814` |
| Đo riêng [`ijk_2048_raw.csv`](ijk_2048_raw.csv) | `104,490`, `105,846`, `107,550`, `109,810`, `109,825` | `107,550` | `104,490–109,825` | `1,051` |

So sánh độ nhạy của speedup ở `n = 2048` theo **median** và theo **min** (`compute_s`, phương án từ `loop_order_summary.csv`):

| Phương án (`n = 2048`) | So với `loop_order` `ijk` (median) | So với `loop_order` `ijk` (min) | So với `ijk_2048` đo lại (median) | So với `ijk_2048` đo lại (min) |
| --- | ---: | ---: | ---: | ---: |
| `ikj` | `23,31×` | `10,08×` | `28,82×` | `29,23×` |
| `blocked` (`B = 64`) | `34,73×` | `15,10×` | `42,94×` | `43,79×` |

- **Kiểm tra chẩn đoán ghim lõi** *(1 lượt/ô, chỉ để xác minh nguyên nhân, không thay thế CSV chính thức)*:

  | Loại lõi | `blocked (B=64, n=2048)` | `ijk (n=1024)` | `ijk (n=2048)` |
  | --- | ---: | ---: | ---: |
  | Lõi P (`CPU 0`, `EfficiencyClass=1`) | `2,086 s` | `3,510 s` | `91,421 s` |
  | Lõi E (`CPU 12`, `EfficiencyClass=0`) | `3,076 s` | `3,049 s` | `97,002 s` |

  Ở `n = 2048`, `ijk` chạy chậm gần như nhau trên cả lõi P (`91,4 s`) và lõi E (`97,0 s`, chênh ~6%), xác nhận nguyên nhân chủ yếu là **cache set-conflict miss / TLB** ở bước nhảy cột `16 KiB` chứ không thuần túy do lõi E. Trong lần đo riêng `ijk_2048_raw.csv`, 5 mẫu gom rất chặt (`max/min = 1,051`). Dù lấy mốc bảo thủ nhất là lượt nhanh nhất của `loop_order` (`36,04 s`), `ikj` vẫn nhanh hơn `10,08×` và `blocked(64)` vẫn nhanh hơn `15,10×`; còn theo lần đo lại ổn định `ijk_2048_raw.csv`, kết quả theo median và min gần trùng nhau (`28,8–29,2×` cho `ikj` và `42,9–43,8×` cho `blocked`).

#### 6.2. Chênh lệch giữa hai lần đo `blocked (B = 64)` trong `loop_order` và `block_sweep`

Cùng cấu hình `blocked (B = 64, simd = default)` nhưng `loop_order_summary.csv` chậm hơn `block_sweep_summary.csv` ở cả 3 kích thước: `+15,8%` ở `n = 256` (`3,389 ms` vs `2,927 ms`), `+27,6%` ở `n = 1024` (`305,36 ms` vs `239,23 ms`) và **`+22,7%`** (~23%) ở `n = 2048` (`2504,54 ms` vs `2040,93 ms`). Nguyên nhân phù hợp với dữ liệu là `loop_order` chạy sau cùng và kéo dài liên tục `531 s` (làm máy ấm lên, giảm xung boost) kết hợp lập lịch không ghim lõi trên CPU lai P/E (qua phép ghim lõi trên, `blocked 2048` trên lõi E chậm hơn lõi P `1,47×`: `3,076 s` so với `2,086 s`). Vì vậy:
- Khi so sánh trực tiếp các block `16, 32, 64, 128`, **chỉ sử dụng bảng B (`block_sweep_summary.csv`)**.
- Khi tính `block_speedup.csv` bằng `scaling.py`, đã truyền `source=block_sweep_raw.csv` để không trộn mẫu với `loop_order_raw.csv`.

#### 6.3. Khác biệt máy đo và trình biên dịch giữa các phần trong đồ án

- Bộ đo ma trận tuần tự này chạy trên **Intel Core i9-13900H** với **GCC 16.2.0**, **khác máy và khác trình biên dịch** với phần ma trận song song ([`results/matmul_omp/README.md`](../matmul_omp/README.md): Intel Core i7-1260P, GCC `12.1.0`) và phần tích vô hướng ([`results/dot/README.md`](../dot/README.md): Intel Core i5-1235U, GCC `15.2.0`).
- **Không so sánh trực tiếp thời gian chạy tuyệt đối (giây/ms) giữa các phần**; mọi so sánh speedup đều phải nằm trong cùng một máy và cùng `build_id`.
- Không tự đóng toàn bộ tiến trình nền của người dùng (RAM trống trước khi chạy khoảng `6,2 GiB`, không chạy tác vụ build/test song song); ở kích thước nhỏ `n = 256` (thời gian tính vài mili giây), một vài cấu hình như `B = 16` (`max/min = 3,34`) và `B = 128` (`3,01`) có độ phân tán lớn, nên các kết luận chính dựa trên `n = 1024` và `n = 2048` nơi độ phân tán chỉ `1,03–1,16` (trừ `ijk 2048` đã phân tích riêng).

### 7. Kết luận ngắn cho bước thiết kế tiếp theo

Trong phạm vi bộ đo trên i9-13900H (GCC 16.2.0 Release):
1. Đổi thứ tự vòng lặp `i-j-k` → `i-k-j` là bước cải thiện cục bộ không gian quan trọng nhất (`9,1×` ở `1024`, `23,3–28,8×` ở `2048`), sau đó chia khối `blocked` duy trì cục bộ thời gian khi vượt L3 (`1,49×` nhanh hơn `ikj` ở `n = 2048` trong cùng `loop_order`).
2. **`block = 64`** là kích thước tile tốt nhất ở cả ba kích thước ma trận (`256, 1024, 2048`), cân bằng tốt giữa dung lượng L1D (`48 KiB` / `32 KiB`), L2 (`1,25 MiB` / `2 MiB`) và chi phí gọi kernel `noinline`.
3. Vector hóa vòng `j` (`simd=on`) mang lại thêm `1,61× – 2,16×` (với độ rộng SSE2 16 byte mặc định của `-O3`) mà không làm thay đổi tính đúng (`max abs_error = 2,88e-12`).

---

## Tái lập

Chạy trong PowerShell tại thư mục gốc repo (thêm `mingw64\bin` vào `PATH` nếu chưa có). Đổi tên tệp output vì các công cụ không ghi đè số đo cũ.

```powershell
cmake -S . -B build/h11-release -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build/h11-release --parallel 6
ctest --test-dir build/h11-release --output-on-failure

$flags = "CMake Release (WinLibs MinGW-w64 GCC 16.2.0): -O3 -DNDEBUG -std=c++17; matmul_omp, matmul_bench: -fopenmp; matmul_seq: -fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1"
foreach ($study in @("simd_pair", "block_sweep", "loop_order")) {
    python scripts/run_benchmarks.py --config configs/matmul_seq.json --study $study --exe build/h11-release/matmul_bench.exe --output "results/matmul_seq/${study}_new_raw.csv" --compiler g++ --build-flags $flags
    python scripts/summarize.py "results/matmul_seq/${study}_new_raw.csv" --output "results/matmul_seq/${study}_new_summary.csv"
    python scripts/plot_timing.py "results/matmul_seq/${study}_new_summary.csv" --output "results/matmul_seq/${study}_new_compute.png" --metric compute_s
    python scripts/plot_timing.py "results/matmul_seq/${study}_new_summary.csv" --output "results/matmul_seq/${study}_new_total.png" --metric total_s
    python scripts/plot_timing.py "results/matmul_seq/${study}_new_summary.csv" --output "results/matmul_seq/${study}_new_stacked.png" --mode stacked
}

python scripts/run_benchmarks.py --config configs/matmul_seq_ijk_2048.json --exe build/h11-release/matmul_bench.exe --output results/matmul_seq/ijk_2048_new_raw.csv --compiler g++ --build-flags $flags
python scripts/summarize.py results/matmul_seq/ijk_2048_new_raw.csv --output results/matmul_seq/ijk_2048_new_summary.csv

python scripts/scaling.py results/matmul_seq/loop_order_raw.csv --baseline algorithm=ijk --compare algorithm=ikj --compare algorithm=blocked --output results/matmul_seq/loop_order_speedup_new.csv --plot-dir results/matmul_seq
python scripts/scaling.py results/matmul_seq/simd_pair_raw.csv --baseline algorithm=blocked,simd=off --compare simd=on --output results/matmul_seq/simd_speedup_new.csv --plot-dir results/matmul_seq
python scripts/scaling.py results/matmul_seq/loop_order_raw.csv results/matmul_seq/block_sweep_raw.csv --baseline algorithm=ijk --compare algorithm=blocked,source=block_sweep_raw.csv --x-axis block --output results/matmul_seq/block_speedup_new.csv --plot-dir results/matmul_seq
python scripts/scaling.py results/matmul_seq/loop_order_raw.csv results/matmul_seq/ijk_2048_raw.csv --baseline algorithm=ijk,n=2048,source=ijk_2048_raw.csv --compare algorithm=ikj,n=2048 --compare algorithm=blocked,n=2048,source=loop_order_raw.csv --output results/matmul_seq/loop_order_2048_rerun_speedup_new.csv --plot-dir results/matmul_seq
```
