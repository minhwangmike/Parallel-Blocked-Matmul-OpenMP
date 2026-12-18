# Báo cáo tổng hợp: tích vô hướng và nhân ma trận song song bằng OpenMP

Báo cáo ghép ba phần đánh giá và thiết kế PCAM của nhóm, đối chiếu với từng yêu cầu của đề và chỉ tới tệp minh chứng trong repo. Số liệu chi tiết, ảnh và lệnh tái lập nằm trong README của từng thư mục kết quả.

## 1. Bài toán và phân công

| Phần | Người phụ trách | Mã nguồn | Kết quả và đánh giá |
| --- | --- | --- | --- |
| Tích vô hướng hai vector, tuần tự và OpenMP | Giang | [`src/dot_product.cpp`](../src/dot_product.cpp) | [`results/dot`](../results/dot/README.md), đối chứng [`results/dot_recheck`](../results/dot_recheck/README.md) |
| Nhân ma trận tuần tự: `ijk`, `ikj`, chia khối, SIMD | Hoàng Anh | [`src/matmul_seq.cpp`](../src/matmul_seq.cpp) | [`results/matmul_seq`](../results/matmul_seq/README.md) |
| Nhân ma trận song song: chia dải hàng (`rows`) và ô 2D (`tiles`) | Minh | [`src/matmul_omp.cpp`](../src/matmul_omp.cpp) | [`results/matmul_omp`](../results/matmul_omp/README.md) |

Công cụ dùng chung: chương trình đo [`apps/dot_bench.cpp`](../apps/dot_bench.cpp), [`apps/matmul_bench.cpp`](../apps/matmul_bench.cpp); runner, thống kê và vẽ thời gian trong [`scripts/`](../scripts) (Giang); tính và vẽ speedup, efficiency bằng [`scripts/scaling.py`](../scripts/scaling.py) (Minh). Quy ước đo ghi trong [`docs/benchmark.md`](benchmark.md).

## 2. Đối chiếu yêu cầu của đề

| Yêu cầu | Cách đáp ứng | Minh chứng |
| --- | --- | --- |
| Thiết kế theo PCAM | 4 bước Partitioning, Communication, Agglomeration, Mapping cho tích vô hướng và cho nhân ma trận (`rows`, `tiles`), kèm số liệu đo đối chiếu | [`docs/pcam.md`](pcam.md); tham khảo thêm [`docs/cannon.md`](cannon.md) |
| Cài đặt bản tuần tự và bản song song | Vector: `dot_seq`, `dot_omp`. Ma trận: `matmul_ijk`, `matmul_ikj`, `matmul_tile` (chia khối, có biến thể SIMD) và `matmul_rows`, `matmul_tiles` | Mã nguồn ở mục 1; kiểm thử trong [`tests/`](../tests) (mục 6) |
| Đo tổng thời gian và theo phạm vi | Mỗi lượt ghi `init_s` (cấp phát, sinh dữ liệu), `compute_s` (gọi thuật toán, gồm tạo nhóm luồng), `io_s`, `total_s`; kiểm chứng kết quả và ghi CSV nằm ngoài vùng đo | [`include/bench_time.hpp`](../include/bench_time.hpp), [`docs/benchmark.md`](benchmark.md); ảnh tách thời gian: [`dot_stacked.png`](../results/dot/dot_stacked.png), [`loop_order_stacked.png`](../results/matmul_seq/loop_order_stacked.png), [`matmul_omp_stacked_2048.png`](../results/matmul_omp/matmul_omp_stacked_2048.png) |
| Phân tích speedup và efficiency theo phương án cài đặt | seq/omp; `ijk`/`ikj`/chia khối; SIMD bật/tắt; block 16–128; `rows`/`tiles`; đo một lần mỗi tiến trình hoặc gọi lặp trong một tiến trình | `*_scaling.csv`, `*_speedup.csv` và mục đánh giá trong từng README kết quả |
| … theo quy mô dữ liệu | Vector 3 kích thước; ma trận tuần tự 3 kích thước; ma trận song song 4 kích thước | Như trên |
| … theo số thread, core | Vector 1, 2, 4, 8, 10 luồng; ma trận song song 1, 2, 4, 8, 12, 16 luồng; phân tích lõi P/E và siêu phân luồng | [`results/dot/README.md`](../results/dot/README.md) mục "Lõi P/E và số luồng"; [`results/matmul_omp/README.md`](../results/matmul_omp/README.md) mục M14 phần 5 |
| Tối thiểu 3 kích thước, có một kích thước đủ lớn | Vector `N = 2^16, 2^20, 2^24` (hai vector `2^24` chiếm 256 MiB); ma trận tuần tự `n = 256, 1024, 2048`; ma trận song song `n = 128, 512, 1024, 2048` (ba ma trận `2048` chiếm 96 MiB, vượt bộ nhớ đệm cấp 3 của cả hai máy đo ma trận) | [`configs/dot.json`](../configs/dot.json), [`configs/matmul_seq.json`](../configs/matmul_seq.json), [`configs/matmul_omp.json`](../configs/matmul_omp.json) |
| Mỗi cấu hình chạy ít nhất 5 lần | Runner từ chối cấu hình dưới 5 mẫu, chạy warmup không ghi CSV, trộn thứ tự mẫu; mọi bộ chính thức có đúng 5 mẫu mỗi cấu hình, mọi dòng `valid=1` | [`scripts/run_benchmarks.py`](../scripts/run_benchmarks.py); mục "Kiểm tra dữ liệu" trong từng README kết quả |
| Median và độ phân tán | `summarize.py` tính median, min, max cho từng phạm vi thời gian; các bảng báo `median [min–max]`; nơi mẫu dao động mạnh, báo thêm speedup theo min | `*_summary.csv`; [`scripts/summarize.py`](../scripts/summarize.py) |
| Ghi rõ môi trường | Runner tự ghi CPU, số lõi P/E, RAM, hệ điều hành, compiler, cờ build, macro `_OPENMP`, đường dẫn và SHA256 của libgomp, nguồn điện, SHA256 binary | `*.environment.json` cạnh mỗi CSV; tóm tắt ở mục 3 |

## 3. Môi trường đo

Mỗi phần được đo trên máy của người phụ trách, toàn bộ một phần trên cùng một máy và một bản build. **Không so thời gian tuyệt đối giữa các phần.**

| | Tích vô hướng | Ma trận tuần tự | Ma trận song song |
| --- | --- | --- | --- |
| CPU | Intel Core i5-1235U | Intel Core i9-13900H | Intel Core i7-1260P |
| Lõi vật lý / luồng logic | 10 (2 P, 8 E) / 12 | 14 (6 P, 8 E) / 20 | 12 (4 P, 8 E) / 16 |
| RAM | 15,7 GiB | 15,7 GiB | 15,7 GiB |
| Hệ điều hành | Windows 11, build 22631 | Windows 11, build 26300 | Windows 11 Home, build 26300 |
| Compiler | GCC 15.2.0 (MinGW-Builds) | GCC 16.2.0 (WinLibs) | GCC 12.1.0 (MinGW-w64) |
| `_OPENMP` | 201511 (OpenMP 4.5) | 202111 (OpenMP 5.2) | 201511 (OpenMP 4.5) |
| Cờ build | CMake Release `-O3 -DNDEBUG -fopenmp` | CMake Release `-O3 -DNDEBUG -std=c++17`, `-fopenmp`, `matmul_seq`: `-fopenmp-simd` | Như ma trận tuần tự |
| libgomp | Đi kèm compiler | Đi kèm compiler | Bản MSYS2 đặt cạnh binary (bản đi kèm GCC 12.1 lỗi trong vùng song song) |
| Nguồn điện | Cắm sạc, High performance | Cắm sạc, Best performance | Cắm sạc, Best performance |
| Ngày đo | 16/12/2026 | 17/12/2026 | 17/12/2026 |
| Tệp môi trường | [`dot_raw.environment.json`](../results/dot/dot_raw.environment.json) | [`loop_order_raw.environment.json`](../results/matmul_seq/loop_order_raw.environment.json) | [`matmul_omp_raw.environment.json`](../results/matmul_omp/matmul_omp_raw.environment.json) |

Cả ba CPU đều lai lõi P/E; hệ điều hành tự xếp luồng, nhóm không ghim luồng (`OMP_PLACES`, `OMP_PROC_BIND`). Đây là nguồn dao động chính ở số luồng thấp.

## 4. Thiết kế PCAM (tóm tắt)

Chi tiết và lập luận: [`docs/pcam.md`](pcam.md).

| Bước | Tích vô hướng | Nhân ma trận |
| --- | --- | --- |
| Partitioning | Chia miền chỉ số `[0, N)`; mỗi chỉ số một tích | Chia theo phần tử của `C`, không chia chiều `k`; gom thành dải hàng (`rows`) hoặc ô 2D (`tiles`) |
| Communication | `A`, `B` chỉ đọc; gộp tổng bằng `reduction(+:sum)` | Không trao đổi giữa tác vụ: mỗi tile của `C` do một luồng ghi; chỉ có barrier ngầm; kết quả trùng bit ở mọi số luồng |
| Agglomeration | Đoạn chỉ số liên tiếp cho mỗi luồng, `schedule(static)` | Tile `B × B`, thứ tự `i–k–j`, `B = 64` tốt nhất ở bản tuần tự; giới hạn cân bằng tải `U / (p · ⌈U/p⌉)` giải thích vì sao `tiles` tốt hơn khi ít dải hàng |
| Mapping | `num_threads`, chọn số luồng theo số đo | `schedule(static)`, `collapse(2)` cho `tiles`; lịch tĩnh trên CPU lai P/E khiến luồng ở lõi E quyết định thời gian |

## 5. Kết quả chính

### 5.1. Tích vô hướng (i5-1235U)

Nguồn: [`results/dot/README.md`](../results/dot/README.md), [`dot_scaling.csv`](../results/dot/dot_scaling.csv).

- **Gần như không tăng tốc.** Ở `N = 2^24`, tốt nhất là 4 luồng: speedup theo `compute_s` 1,11 lần, efficiency 0,28; 10 luồng đạt 1,09 lần. Khoảng min–max của seq và omp chồng lấn.
- **N nhỏ thì OpenMP chậm hơn.** Ở `N = 2^16`, seq tính trong 0,036 ms, còn omp 2 luồng mất 1,17 ms: chi phí vào vùng song song, đồng bộ và reduction lớn hơn phần tính.
- **Giới hạn băng thông bộ nhớ.** Mỗi phần tử đọc 16 byte cho 2 phép toán (0,125 FLOP/byte). Tốc độ đọc hiệu dụng khoảng 12,6 GB/s (seq) và 14,0 GB/s (omp 4 luồng), nên thêm luồng không làm RAM nhanh hơn.
- **Amdahl theo tổng thời gian.** Sinh dữ liệu tuần tự chiếm 84% tổng thời gian của seq ở `N = 2^24`, nên dù phần tính nhanh vô hạn, tổng chỉ nhanh hơn tối đa khoảng 1,18 lần; speedup tổng đo được quanh 1.
- **Đối chứng sau tối ưu đồng bộ** ([`results/dot_recheck`](../results/dot_recheck/README.md)): khi gọi lặp trong một tiến trình, bỏ barrier dư (`master` + `nowait`) giảm thời gian omp 4 luồng ở `N = 2^16` từ 0,14 ms xuống 0,055 ms, nhưng vẫn chậm hơn seq (0,033 ms). Bộ số liệu chính ở `results/dot` được đo với mã đồng bộ cũ; README ghi rõ nguồn gốc.

![Speedup và efficiency tích vô hướng](../results/dot/dot_scaling_dot_omp.png)

### 5.2. Nhân ma trận tuần tự (i9-13900H)

Nguồn: [`results/matmul_seq/README.md`](../results/matmul_seq/README.md).

- **Thứ tự vòng lặp quan trọng nhất.** Đổi `ijk` sang `ikj` nhanh hơn 9,1 lần ở `n = 1024` và 23,3–28,8 lần ở `n = 2048` (tùy mốc `ijk`, vì `ijk` ở 2048 dao động mạnh), nhờ đọc `B` và ghi `C` liên tiếp.
- **Chia khối giữ dữ liệu trong bộ nhớ đệm khi ma trận vượt cấp 3.** Ở `n = 2048`, chia khối `B = 64` nhanh hơn `ikj` 1,49 lần.
- **`B = 64` tốt nhất** ở cả ba kích thước; ở `n = 2048`, `B = 16` chậm hơn 45% và `B = 128` chậm hơn 20%.
- **SIMD** ở vòng trong cùng nhanh thêm 1,61–2,16 lần, với vector 16 byte mặc định của `-O3`.

![Speedup chia khối theo kích thước block](../results/matmul_seq/block_speedup_matmul_speedup_by_block.png)

### 5.3. Nhân ma trận song song (i7-1260P)

Nguồn: [`results/matmul_omp/README.md`](../results/matmul_omp/README.md), [`matmul_omp_scaling.csv`](../results/matmul_omp/matmul_omp_scaling.csv). Mốc so sánh là bản chia khối tuần tự cùng block, 1 luồng.

- **Tăng tốc rõ khi `n ≥ 1024`.** Ở 16 luồng: 4,9–6,4 lần theo median, 5,3–5,8 lần theo min; efficiency 0,31–0,40.
- **`rows` và `tiles` nhanh như nhau ở 1024 và 2048.** `tiles` chỉ tốt hơn khi số dải hàng ít hơn số luồng (`n = 512`, `B = 64`: 8 dải, `rows` dừng ở khoảng 3,2–4,0 lần, `tiles` đạt 4,81 lần).
- **`B = 64` nhanh hơn `B = 32`** 6–22% ở `n = 2048` ở mọi số luồng.
- **Amdahl.** Sinh ma trận chiếm 3% tổng thời gian khi chạy 1 luồng nhưng 12–14% khi chạy 16 luồng ở `n = 2048`; công thức `total / (init + compute / S)` dự đoán speedup tổng sai lệch không quá 0,3.
- **Lõi P/E và siêu phân luồng.** Lõi E chậm hơn lõi P khoảng 1,65 lần; với lịch tĩnh, luồng trên lõi E quyết định thời gian kết thúc. Quy đổi, máy có khoảng 8,8 "lõi P", và 16 luồng đạt 60–66% mức đó; tăng từ 12 lên 16 luồng chỉ nhanh thêm 7–16% ở phần lớn cấu hình.
- **`n = 128` không có lợi:** từ 8 luồng trở lên chậm hơn bản tuần tự.

![So sánh rows và tiles](../results/matmul_omp/matmul_omp_scaling_matmul_partitions.png)

### 5.4. Nhận xét chung

1. Bài có cường độ tính toán thấp (tích vô hướng, `O(N)` phép toán trên `O(N)` dữ liệu) bị giới hạn bởi băng thông bộ nhớ và chi phí OpenMP; song song hầu như không có lợi trên máy đo. Bài có cường độ cao (nhân ma trận, `O(n³)` trên `O(n²)`) tăng tốc rõ khi dữ liệu đủ lớn.
2. Tối ưu tuần tự (thứ tự vòng lặp, chia khối, SIMD) cho mức tăng lớn hơn nhiều so với thêm luồng: `ijk` sang chia khối nhanh hơn hàng chục lần, còn 16 luồng thêm khoảng 5–6 lần. Nên tối ưu bản tuần tự trước, rồi mới song song.
3. Trên CPU lai P/E, efficiency tính theo số luồng logic đánh giá thấp hiệu quả thực; cần nêu năng lực quy đổi của máy và độ phân tán khi kết luận.

## 6. Kiểm thử và tính đúng

- **CTest: 18 test**, gồm kiểm thử vector, ma trận tuần tự (ca tính tay, ma trận chữ nhật, tile biên), ma trận OpenMP, module kiểm chứng ma trận, số luồng OpenMP thực tế, smoke test các CLI và test CLI vector bằng Python. Lệnh chạy ở [`README.md`](../README.md).
- **Test Python:** 35 test cho runner, thống kê, môi trường, vẽ ảnh tách thời gian và `scaling.py` (`python -m pytest tests`; 2 test CLI tự bỏ qua khi không truyền đường dẫn chương trình, và chạy trong CTest).
- **Không có tranh chấp ghi:** [`tests/test_matmul_omp.cpp`](../tests/test_matmul_omp.cpp) yêu cầu `rows` và `tiles` trùng từng bit với `matmul_tile` ở 1, 2, 3, 4 và 8 luồng, kể cả 50 lượt chạy lặp trên cùng bộ đệm; đạt cả khi giới hạn `OMP_THREAD_LIMIT=2`.
- **Kiểm chứng mỗi lượt đo:** vector đối chiếu tham chiếu `long double`; ma trận kiểm tra toàn bộ với `n ≤ 512`, kiểm tra 8 hàng và phép thử Freivalds với `n` lớn hơn. Sai số tuyệt đối lớn nhất trong các bộ ma trận chính thức khoảng `2,9e-12`.

## 7. Hạn chế và hướng tiếp theo

- Ba phần đo trên ba máy và ba phiên bản GCC khác nhau; chỉ so sánh trong cùng một phần.
- Chưa ghim luồng và chưa ghi vị trí luồng, xung nhịp hay bộ đếm phần cứng; các giải thích về lõi P/E, băng thông và giới hạn công suất dựa trên mô hình và cụm thời gian, có ghi rõ trong từng README.
- Bộ số liệu chính của tích vô hướng đo trước khi tối ưu đồng bộ; bộ đối chứng sau tối ưu nằm ở `results/dot_recheck`. Phần tích vô hướng chưa xác nhận đã đóng hết ứng dụng nền khi đo.
- Hướng thử tiếp: `schedule(dynamic)` hoặc ghim luồng để giảm ảnh hưởng lõi E; bật AVX2 (`-march=native`) cho kernel ma trận; đo song song trên cùng máy với bản tuần tự.

## 8. Tái lập và sử dụng AI

- Build, chạy kiểm thử, chạy bộ đo, tổng hợp và vẽ: [`README.md`](../README.md) và mục "Tái lập" trong từng README kết quả. Các công cụ không ghi đè số liệu cũ.
- Cách nhóm dùng AI và kiểm chứng: [`AI_USAGE.md`](../AI_USAGE.md).
