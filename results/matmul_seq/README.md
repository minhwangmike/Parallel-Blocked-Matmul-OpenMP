# Bộ đo nhân ma trận tuần tự (`loop_order`, `block_sweep`, `simd_pair`)

Chạy ngày 17/12/2026 trên một máy, một binary Release duy nhất build từ `main` tại commit `40fce8c` bằng `scripts/run_benchmarks.py`. Không sửa tay file CSV.

## Dữ liệu bàn giao

| Study | Tệp | Nội dung |
| --- | --- | --- |
| `loop_order` | `loop_order_raw.csv`, `loop_order_raw.environment.json` | 45 mẫu đo (9 cấu hình: `ijk`, `ikj`, `blocked` block 64 × `n=256, 1024, 2048`), không gồm warmup |
| `loop_order` | `loop_order_summary.csv`, `loop_order_compute.png`, `loop_order_total.png` | Median, min–max cho `init_s`, `compute_s`, `io_s`, `total_s` và ảnh thời gian |
| `block_sweep` | `block_sweep_raw.csv`, `block_sweep_raw.environment.json` | 60 mẫu đo (12 cấu hình: `blocked`, block `16, 32, 64, 128` × `n=256, 1024, 2048`), không gồm warmup |
| `block_sweep` | `block_sweep_summary.csv`, `block_sweep_compute.png`, `block_sweep_total.png` | Median, min–max và ảnh thời gian `compute_s`, `total_s` |
| `simd_pair` | `simd_pair_raw.csv`, `simd_pair_raw.environment.json` | 30 mẫu đo (6 cấu hình: `blocked` block 64, `simd=off|on` × `n=256, 1024, 2048`), không gồm warmup |
| `simd_pair` | `simd_pair_summary.csv`, `simd_pair_compute.png`, `simd_pair_total.png` | Median, min–max và ảnh thời gian `compute_s`, `total_s` |
| `ijk_2048` (đo lại riêng) | `ijk_2048_raw.csv`, `ijk_2048_raw.environment.json` | 5 mẫu đo riêng cho `ijk` ở `n = 2048` (1 warmup + 5 lượt, giữ nguyên `loop_order_raw.csv`) |
| `ijk_2048` (đo lại riêng) | `ijk_2048_summary.csv`, `ijk_2048_compute.png`, `ijk_2048_total.png` | Median, min–max và ảnh thời gian của lần đo riêng `ijk n = 2048` |
| Speedup (`loop_order`) | `loop_order_speedup.csv`, `loop_order_speedup_matmul_speedup_by_size.png` | 6 dòng speedup `ikj` và `blocked` (block 64) so với mốc `ijk` theo kích thước |
| Speedup (`block_sweep`) | `block_speedup.csv`, `block_speedup_matmul_speedup_by_block.png` | 12 dòng speedup `blocked` (block `16, 32, 64, 128`, nguồn `block_sweep_raw.csv`) so với mốc `ijk` theo block |
| Speedup (`simd_pair`) | `simd_speedup.csv`, `simd_speedup_matmul_speedup_by_size.png` | 3 dòng speedup `simd=on` so với mốc `simd=off` (`blocked` block 64) theo kích thước |
| Speedup (`n=2048` đo lại) | `loop_order_2048_rerun_speedup.csv`, `loop_order_2048_rerun_speedup_matmul_speedup_by_size.png` | 2 dòng đối chiếu `ikj` và `blocked` (block 64) ở `n = 2048` với mốc đo lại `ijk_2048_raw.csv` |

Tất cả các lần đo dùng chung một `build_id` (`697a210f7d3902b1`), `seed = 42`, `threads = 1`, `1` lượt warmup và `5` lượt đo (`repeat = 1..5`) mỗi cấu hình. Ba study chính gồm `135` mẫu đo hợp lệ (bỏ `27` warmup), cộng thêm `5` mẫu đo lại riêng `ijk n = 2048` (bỏ `1` warmup) — tổng `140` mẫu. Mỗi lượt là một tiến trình riêng và thứ tự mẫu trong từng study được trộn theo `seed`.

## Môi trường

- **CPU:** 13th Gen Intel Core i9-13900H, 14 lõi vật lý (6 lõi P `EfficiencyClass=1`, 8 lõi E `EfficiencyClass=0`), 20 luồng logic.
- **RAM khả dụng cho OS:** `16 821 317 632` byte (~15,67 GiB).
- **Hệ điều hành & nguồn:** Windows 11 `10.0.26200-SP0`; cắm sạc, `battery_saver = false`, Power mode **Best Performance** (`effective_mode_guid = ded574b5-45a0-4f42-8737-46345c09c238`), pin trước ba study lần lượt 51%, 52%, 54%. Không ghim lõi.
- **Trình biên dịch & build:** WinLibs MinGW-w64 GCC `16.2.0` (x86_64-ucrt-posix-seh r3), CMake `4.4.4`, Ninja `1.13.2`, cấu hình Release:
  `CMake Release (WinLibs MinGW-w64 GCC 16.2.0): -O3 -DNDEBUG -std=c++17; matmul_omp, matmul_bench: -fopenmp; matmul_seq: -fopenmp-simd -DMATMUL_ENABLE_OMP_SIMD=1`
- **OpenMP & binary:** `_OPENMP = 202111` (từ probe `environment_info.py`); `binary_sha256 = 1ad074964b1367fb77ecb32802212c5f86230fb9cdf075c8875426c23e465001`; `libgomp-1.dll` SHA256 `6dc1afd45171e340acdf66dc677b228d3138e8d5b28c46ab29c35503f151ddcb` (chi tiết đầy đủ trong từng file `*.environment.json`).

## Kiểm tra dữ liệu

- **Đầy đủ & hợp lệ:** `135/135` dòng `valid = 1`, `actual_threads = 1`, `requested_threads = 1`; đủ `27` cấu hình, mỗi cấu hình đúng 5 lượt `repeat` `1..5`; cả ba file `.environment.json` đều `status = complete` và cùng `build_id = 697a210f7d3902b1`.
- **Đối chiếu tổng hợp:** tính lại độc lập `median`, `min`, `max` cho cả 4 cột `init_s`, `compute_s`, `io_s`, `total_s` từ CSV gốc khớp toàn bộ với 3 file `*_summary.csv` (sai lệch `<= 1e-15`).
- **Sai số số thực:** `abs_error` lớn nhất trên toàn bộ 135 mẫu là `2,88186141617075e-12` (tại `loop_order`, `blocked`, `n=2048`, `B=64`, `repeat=5`). Với `n = 256` kiểm chứng toàn bộ (`full`), với `n >= 1024` kiểm chứng 8 hàng + Freivalds (`sampled`) nằm ngoài `total_s`.
- **Thời gian chạy thực tế:** `simd_pair` `42,8 s`, `block_sweep` `75,2 s`, `loop_order` `531,0 s` (tổng 3 study `649,1 s`); lần đo lại riêng `ijk_2048` `652,2 s` (`5/5` dòng `valid = 1`, `actual_threads = 1`, `repeat = 1..5`, cùng `build_id = 697a210f7d3902b1`, pin 95%, Best Performance, `status = complete`, summary khớp CSV gốc `<= 1e-15`).

## Ghi chú quan trọng về độ phân tán và đối chiếu

### 1. Độ phân tán của `ijk` ở `n = 2048` và lần đo lại riêng

| Lần đo (`ijk`, `n = 2048`) | 5 mẫu `compute_s` (sắp tăng, s) | Median (s) | Min–Max (s) | `max / min` |
| --- | --- | ---: | --- | ---: |
| Trong `loop_order_raw.csv` | `36,044`, `45,798`, `86,982`, `95,297`, `101,411` | `86,982` | `36,044–101,411` | `2,814` |
| Đo riêng `ijk_2048_raw.csv` | `104,490`, `105,846`, `107,550`, `109,810`, `109,825` | `107,550` | `104,490–109,825` | `1,051` |

- Khi chạy lại riêng `ijk` ở `n = 2048` trong điều kiện cắm sạc, Best Performance và không dùng máy, 5 mẫu gom rất chặt quanh `104,5–109,8 s` (`max/min = 1,051`), khớp với cụm 3 lượt cao trong `loop_order_raw.csv`.
- **Kiểm tra chẩn đoán ghim lõi** *(1 lượt/ô, chỉ để xác minh nguyên nhân, không thay thế CSV chính thức)*:

  | Loại lõi | `blocked (B=64, n=2048)` | `ijk (n=1024)` | `ijk (n=2048)` |
  | --- | ---: | ---: | ---: |
  | Lõi P (`CPU 0`, `EfficiencyClass=1`) | `2,086 s` | `3,510 s` | `91,421 s` |
  | Lõi E (`CPU 12`, `EfficiencyClass=0`) | `3,076 s` | `3,049 s` | `97,002 s` |

  Ở `n = 2048`, `ijk` chạy chậm tương đương nhau trên cả lõi P (`91,4 s`) và lõi E (`97,0 s`, chỉ chênh ~6%), cho thấy nút cổ chai chính là **cache set-conflict miss / TLB** khi duyệt cột ma trận `B` với bước nhảy `2048 × 8 = 16 KiB` chứ không thuần túy do lõi E. Hai mẫu thấp (`36,0 s`, `45,8 s`) trong `loop_order_raw.csv` có thể do trạng thái bộ nhớ đệm / ánh xạ trang vật lý (page coloring) hoặc prefetcher thuận lợi hơn ở hai tiến trình đó.
- **Hướng xử lý khi tính speedup và đánh giá:**
  - `ijk_2048_raw.csv` chỉ chứa `n = 2048`, nên khi chạy `scaling.py` cho cả 3 kích thước (`256, 1024, 2048`) sẽ lấy mốc từ `loop_order_raw.csv` và giữ `ijk_2048_raw.csv` làm mốc đối chiếu riêng cho `n = 2048`.
  - Khi đánh giá ở `n = 2048`, cần báo **cả speedup theo median lẫn theo min** của `loop_order_raw.csv` (ví dụ `blocked(64)` so với `ijk`: `34,73×` theo median, `15,10×` theo min) **kèm đối chiếu với `ijk_2048_raw.csv`** (`42,94×` theo median, `43,79×` theo min), giải thích rõ lõi P/E và xung đột cache bước `16 KiB`.

### 2. Chênh lệch ~23% giữa hai lần đo `blocked (B = 64, n = 2048)`

- Trong `loop_order_raw.csv`, `blocked (B = 64, n = 2048)` có median `2,505 s` (`2,386–2,755 s`); trong `block_sweep_raw.csv`, cùng cấu hình có median `2,041 s` (`2,008–2,077 s`) — chênh **`+22,7%`** (~23%).
- Nguyên nhân khả dĩ: `loop_order` chạy liên tục `531 s` làm máy ấm lên (giảm xung boost) kết hợp với việc hệ điều hành lập lịch tiến trình 1 luồng không ghim lõi trên CPU lai P/E (qua phép ghim lõi trên, `blocked 2048` chạy trên lõi E chậm hơn lõi P `1,47×`: `3,076 s` so với `2,086 s`).
- **Quy tắc dùng số liệu:**
  - Khi tính speedup theo block bằng `scripts/scaling.py`, bắt buộc truyền `source=block_sweep_raw.csv` (để tránh báo lỗi trùng mẫu với `loop_order_raw.csv`).
  - Khi so sánh trực tiếp các kích thước block (`16, 32, 64, 128`) với nhau, **chỉ sử dụng số liệu trong `block_sweep_raw.csv` / `block_sweep_summary.csv`**.

### 3. Lưu ý khác máy và khác trình biên dịch

- Bộ đo ma trận tuần tự này chạy trên **Intel Core i9-13900H** với **GCC 16.2.0**, **khác máy và khác trình biên dịch** với phần ma trận song song (`results/matmul_omp/`: Intel Core i7-1260P, GCC `12.1.0`) và phần tích vô hướng (`results/dot/`: Intel Core i5-1235U, GCC `15.2.0`).
- **Không so sánh trực tiếp thời gian chạy tuyệt đối (giây) giữa các phần**; mọi so sánh speedup phải nằm trong cùng một máy và cùng `build_id`.

## Speedup các bước tối ưu tuần tự

Tính bằng `scripts/scaling.py` từ CSV gốc (mọi cấu hình đều chạy `1` luồng nên không có cột `efficiency`). Tỉ số `speedup = median(mốc) / median(phương án)`, cùng `seed = 42` và `build_id = 697a210f7d3902b1`.

### 1. Thứ tự vòng lặp (`loop_order_speedup.csv` và `loop_order_2048_rerun_speedup.csv`)

| `n` | Mốc `ijk` | `ikj` (`compute_s` / `total_s`) | `blocked` B=64 (`compute_s` / `total_s`) |
| ---: | --- | ---: | ---: |
| 256 | `loop_order_raw.csv` | `2,50×` / `2,26×` | `2,80×` / `2,51×` |
| 1024 | `loop_order_raw.csv` | `9,12×` / `8,87×` | `9,42×` / `9,18×` |
| 2048 | `loop_order_raw.csv` (median `86,98 s`) | `23,31×` / `23,04×` | `34,73×` / `34,15×` |
| 2048 | `ijk_2048_raw.csv` (median `107,55 s`) | `28,82×` / `28,49×` | `42,94×` / `42,22×` |

### 2. Chia block so với `ijk` (`block_speedup.csv`, dùng `source=block_sweep_raw.csv`)

| `n` | `B=16` (`compute` / `total`) | `B=32` (`compute` / `total`) | `B=64` (`compute` / `total`) | `B=128` (`compute` / `total`) |
| ---: | ---: | ---: | ---: | ---: |
| 256 | `1,64×` / `1,58×` | `2,75×` / `2,51×` | **`3,24×` / `2,92×`** | `2,75×` / `2,51×` |
| 1024 | `9,13×` / `8,93×` | `10,95×` / `10,65×` | **`12,03×` / `11,64×`** | `11,65×` / `11,34×` |
| 2048 | `29,36×` / `29,00×` | `37,22×` / `36,63×` | **`42,62×` / `41,94×`** | `35,61×` / `35,10×` |

### 3. SIMD `on` so với `off` (`simd_speedup.csv`, `blocked` B=64)

| `n` | Median `off` (`compute_s`) | Median `on` (`compute_s`) | Speedup (`compute_s` / `total_s`) |
| ---: | ---: | ---: | ---: |
| 256 | `0,0067 s` | `0,0031 s` | `2,16×` / `1,96×` |
| 1024 | `0,4037 s` | `0,2512 s` | `1,61×` / `1,59×` |
| 2048 | `3,4343 s` | `1,9936 s` | `1,72×` / `1,71×` |

### Kiểm tra số liệu speedup

- Tổng `23` dòng so sánh (`6 + 12 + 3 + 2`), mọi dòng đều `runs = 5`, `baseline_runs = 5`, `actual_threads = 1`, cùng `build_id = 697a210f7d3902b1`, không có cột `efficiency_*`.
- Tính lại độc lập `138` giá trị số (`baseline`, `median`, `speedup` cho cả `compute_s` và `total_s`) từ CSV gốc khớp toàn bộ với 4 file speedup (sai lệch tương đối tối đa `4,11e-9` do làm tròn 9 chữ số của CSV); các median khớp `*_summary.csv` (`<= 1e-15`).
- Đã kiểm tra trực tiếp 4 biểu đồ PNG; bài đánh giá chi tiết theo bộ nhớ đệm và ảnh tách thời gian `init_s`/`compute_s`/`io_s` sẽ được bổ sung ở bước tiếp theo.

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
}

python scripts/scaling.py results/matmul_seq/loop_order_raw.csv --baseline algorithm=ijk --compare algorithm=ikj --compare algorithm=blocked --output results/matmul_seq/loop_order_speedup_new.csv --plot-dir results/matmul_seq
python scripts/scaling.py results/matmul_seq/simd_pair_raw.csv --baseline algorithm=blocked,simd=off --compare simd=on --output results/matmul_seq/simd_speedup_new.csv --plot-dir results/matmul_seq
python scripts/scaling.py results/matmul_seq/loop_order_raw.csv results/matmul_seq/block_sweep_raw.csv --baseline algorithm=ijk --compare algorithm=blocked,source=block_sweep_raw.csv --x-axis block --output results/matmul_seq/block_speedup_new.csv --plot-dir results/matmul_seq
python scripts/scaling.py results/matmul_seq/loop_order_raw.csv results/matmul_seq/ijk_2048_raw.csv --baseline algorithm=ijk,n=2048,source=ijk_2048_raw.csv --compare algorithm=ikj,n=2048 --compare algorithm=blocked,n=2048,source=loop_order_raw.csv --output results/matmul_seq/loop_order_2048_rerun_speedup_new.csv --plot-dir results/matmul_seq
```
