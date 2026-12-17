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

Cả ba study dùng chung một `build_id` (`697a210f7d3902b1`), `seed = 42`, `threads = 1`, `1` lượt warmup và `5` lượt đo (`repeat = 1..5`) mỗi cấu hình. Tổng cộng `135` mẫu đo hợp lệ (bỏ `27` lượt warmup). Mỗi lượt là một tiến trình riêng và thứ tự mẫu được trộn theo `seed`.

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
- **Thời gian chạy thực tế:** `simd_pair` `42,8 s`, `block_sweep` `75,2 s`, `loop_order` `531,0 s` (tổng `649,1 s`).

## Ghi chú ban đầu (phân tích chi tiết ở bước tính speedup và đánh giá)

- Không tự đóng toàn bộ tiến trình nền của người dùng; RAM trống trước khi bắt đầu vào khoảng 6,2 GiB và máy không chạy tác vụ build/test song song trong lúc đo.
- Ở `loop_order`, `ijk` tại `n = 2048` có độ phân tán rộng giữa 5 lượt (`36,044 s`, `45,798 s`, `86,982 s`, `95,297 s`, `101,411 s`; median `86,982 s`), khả năng cao do lập lịch tiến trình 1 luồng không ghim lõi trên CPU lai P/E kết hợp cache conflict miss mạnh khi bước nhảy cột bằng `2048 * 8 = 16 KiB`. Phần `blocked` và `simd_pair` ở `n = 1024, 2048` ổn định hơn nhiều (ví dụ `block_sweep` `B = 64`, `n = 2048`: `2,008–2,077 s`).
- Ở `block_sweep` và `loop_order`, cấu hình trùng `blocked` (`B = 64`, `simd = default`) có median chênh nhẹ giữa hai lượt chạy (`2,041 s` so với `2,505 s` ở `n = 2048`); khi tính speedup theo block bằng `scaling.py`, cần truyền `source=block_sweep_raw.csv` theo hướng dẫn trong `docs/benchmark.md` để không trộn mẫu.
- Các file speedup và bài đánh giá chi tiết (kèm biểu đồ tách thời gian `init_s`/`compute_s`/`io_s`) sẽ được bổ sung ở hai bước kế tiếp.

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
```
