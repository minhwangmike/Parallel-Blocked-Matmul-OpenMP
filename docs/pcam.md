# Thiết kế PCAM

## Tích vô hướng

Đầu vào là hai vector double cùng độ dài N; kết quả là
`s = Σ a[i] × b[i]`. Thiết kế dưới đây mô tả đúng triển khai
[`dot_omp`](../src/dot_product.cpp), không giả định GPU hoặc bộ nhớ phân tán.
Hai vector khác độ dài hoặc số luồng không dương bị từ chối trước vùng song song.
N=0 có kết quả 0.

### Partitioning — phân chia

Chia miền chỉ số [0,N) thành các phần độc lập. Tác vụ nguyên thủy tại i đọc
a[i],b[i], tính tích và cộng vào tổng của luồng sở hữu i. Mỗi chỉ số được xử lý
một lần. Có N phép nhân và xấp xỉ N phép cộng; dữ liệu đầu vào được lưu liên tiếp.
Không chia thành N tác vụ OpenMP riêng vì mỗi tích quá nhỏ để bù chi phí quản lý.

### Communication — trao đổi và đồng bộ

A và B là dữ liệu chung chỉ đọc. `reduction(+:sum)` tạo tổng riêng cho các luồng
rồi gộp thành kết quả; không có cập nhật tổng chung chưa được bảo vệ trong vòng lặp.
Luồng master lấy `omp_get_num_threads()` trong vùng parallel bằng `master`, không
cần barrier ngay sau đó vì luồng khác không đọc biến này trong vùng. Vòng for dùng
`nowait` để bỏ barrier lặp dư; barrier cuối vùng parallel vẫn bảo đảm reduction
hoàn tất. Kết quả và số luồng chỉ được dùng sau khi vùng song song kết thúc.

Không có truyền thông MPI, lock tự quản lý hay yêu cầu thứ tự cập nhật giữa các i.
Thứ tự reduction không nhất thiết giống tuần tự nên tổng double có thể khác bit.
Test dùng sai số tuyệt đối + tương đối, không yêu cầu bằng bit. Không khẳng định
runtime gộp theo cây hay có chi phí O(log p), vì cách gộp do triển khai OpenMP quyết định.

### Agglomeration — gom việc

Gom nhiều chỉ số liên tiếp cho mỗi luồng bằng `omp for schedule(static)` không
chỉ định chunk size. Chi phí mỗi chỉ số gần như đồng đều, nên lịch tĩnh có chi
phí điều phối thấp và giữ truy cập liên tiếp. Cách chia ranh giới cụ thể do
runtime quyết định; không mặc định i/p hoặc một công thức ranh giới riêng.
Mỗi luồng nhận cỡ N/p phần tử, có thể rỗng khi N<p. Bộ nhớ chính là 2N double,
tức 16N byte; reduction cần cỡ p tổng riêng, không tạo bản sao vector cho từng luồng.

### Mapping — ánh xạ

`num_threads(requested_threads)` đề nghị số luồng; nhóm luồng thực tế được ghi
trong `DotResult.threads` và CSV. `dot_bench` tắt dynamic bằng omp_set_dynamic(0),
nhưng giới hạn môi trường vẫn có thể làm số luồng thực tế nhỏ hơn yêu cầu.
Các mức đo 1,2,4,8,10 lấy từ máy i5-1235U có 10 lõi vật lý và 12 luồng logic.
Thread OpenMP không tương đương một lõi vật lý cố định; việc ánh xạ lên lõi P/E,
di chuyển thread và xung nhịp do runtime/hệ điều hành quản lý. Chưa đặt affinity,
OMP_PLACES hoặc OMP_PROC_BIND; vì vậy không suy ra 2 thread chắc chắn chạy trên 2 lõi P.

Chọn số luồng từ dữ liệu đo, không mặc định nhiều nhất là tốt nhất. Bộ hiện tại
cho thấy N nhỏ có thể dùng seq; với N lớn, omp 4 có median compute tốt nhất trong
các mức đã thử nhưng khoảng thời gian chồng lấn, còn total tốt nhất ở omp 8.
Đây là nhận xét của một máy/bộ đo, chưa đủ để đặt ngưỡng tự động cho mọi máy.

## Ma trận

Đầu vào là hai ma trận `double` lưu theo hàng (**row-major**) `A` kích thước `m × k` và `B` kích thước `k × n`; đầu ra là ma trận `C` kích thước `m × n` với `C[i, j] = Σ_{p=0}^{k-1} A[i, p] × B[p, j]` theo giao diện [`include/matmul.hpp`](../include/matmul.hpp). Hai bản song song OpenMP (`matmul_rows`, `matmul_tiles` trong [`src/matmul_omp.cpp`](../src/matmul_omp.cpp)) dùng chung hạt nhân tính khối [`matmul_tile_block`](../src/matmul_seq.cpp) khai báo tại [`include/matmul_tile.hpp`](../include/matmul_tile.hpp).

Thiết kế mô tả đúng hai hàm song song hiện có; không giả định GPU hay bộ nhớ phân tán. `tile_size = 0` hoặc số luồng không dương bị từ chối trước vùng song song; `m = 0` hoặc `n = 0` không có tác vụ nào, `k = 0` cho `C` toàn 0. Bước Agglomeration gồm cơ sở thiết kế tuần tự (mục 1–4: thứ tự vòng lặp `i–k–j`, kích thước tile `B = 64`, kernel SIMD/noinline) và phần gom việc cho hai phương án song song (mục 5).

### Partitioning — phân chia

- **Phân rã theo dữ liệu đầu ra.** Tác vụ nguyên thủy là tính một phần tử `C[i, j]`: đọc hàng `i` của `A` và cột `j` của `B`, thực hiện `k` phép nhân–cộng. Có `m · n` tác vụ độc lập, mỗi tác vụ ghi đúng một phần tử và không đọc kết quả của tác vụ khác.
- **Không chia theo chiều `k`.** Chia tổng `Σ_p` cho nhiều luồng sẽ tạo nhiều tổng riêng cho cùng một `C[i, j]` và cần thêm bước gộp (reduction) hoặc ghi chung có khóa. Giữ trọn chiều `k` trong một tác vụ thì không có ghi trùng.
- **Hai cách chia thô được cài đặt**, đều dựa trên lưới tile `B × B` của `C` (`⌈m/B⌉` hàng tile, `⌈n/B⌉` cột tile; tile biên cắt bằng `std::min`):
  - `matmul_rows`: đơn vị là một **dải hàng** gồm mọi tile của một hàng tile, có `⌈m/B⌉` đơn vị.
  - `matmul_tiles`: đơn vị là một **ô 2D**, có `⌈m/B⌉ · ⌈n/B⌉` đơn vị.

  Số đơn vị ở các kích thước đã đo (ma trận vuông):

  | n | rows, B=32 / B=64 | tiles, B=32 / B=64 |
  | ---: | ---: | ---: |
  | 128 | 4 / 2 | 16 / 4 |
  | 512 | 16 / 8 | 256 / 64 |
  | 1024 | 32 / 16 | 1024 / 256 |
  | 2048 | 64 / 32 | 4096 / 1024 |

### Communication — trao đổi và đồng bộ

- **Không có trao đổi dữ liệu giữa các tác vụ.** `A` và `B` là dữ liệu chung chỉ đọc. `C` là dữ liệu chung nhưng mỗi tile do đúng một luồng ghi: [`compute_output_tile`](../src/matmul_omp.cpp) đặt tile về 0 rồi cộng dồn qua toàn bộ chiều `k` trong cùng luồng. Khác với tích vô hướng, không cần `reduction`.
- **Đồng bộ:** chỉ có barrier ngầm cuối `omp for` và cuối vùng `parallel`. Luồng master ghi `omp_get_num_threads()` vào `actual_threads`; biến này chỉ được đọc sau khi vùng song song kết thúc. Không có lock, `critical` hay `atomic`, nên không thể xảy ra deadlock.
- **Kết quả tất định:** thứ tự cộng của mỗi phần tử chỉ phụ thuộc `B`, không phụ thuộc luồng nào tính. [`tests/test_matmul_omp.cpp`](../tests/test_matmul_omp.cpp) kiểm tra kết quả trùng từng bit với `matmul_tile` ở 1, 2, 3, 4 và 8 luồng, kể cả 50 lượt chạy lặp trên cùng bộ đệm `C`.
- **Trao đổi ngầm qua bộ nhớ chung:** các luồng cùng đọc `A`, `B` qua bộ nhớ đệm cấp 3 và RAM dùng chung; đây là chi phí trao đổi duy nhất của mô hình bộ nhớ chung. Với `tiles`, hai tile cạnh nhau trên cùng hàng của `C` có thể thuộc hai luồng; nếu `C` không căn theo 64 byte, hai luồng ghi chung một cache line ở ranh giới (false sharing). Mỗi hàng của tile có tối đa một line như vậy ở mỗi ranh giới; ảnh hưởng này chưa được đo riêng.

### Agglomeration — gom việc

Mục 1–4 là cơ sở thiết kế tuần tự; mục 5 là gom việc cho hai phương án song song.

Ở mức phân rã mịn nhất, mỗi phần tử `C[i, j]` cần `k` phép nhân–cộng (tổng `m · k · n` phép FMA, xấp xỉ `2 · m · k · n` phép toán dấu phẩy động). Nếu thực hiện trực tiếp theo từng phần tử hoặc theo thứ tự `i–j–k` chuẩn, dữ liệu `B` bị truy cập rời rạc theo cột và không tái sử dụng được trong bộ nhớ đệm. Thiết kế gom công việc theo từng **tile khối con `B × B`** (phần biên không chia hết được cắt bằng `std::min(tile_size, m - row)`, tương tự theo `k` và `n`) và tính từng tile bằng thứ tự vòng lặp `i–k–j`.

#### 1. Lý do chọn thứ tự vòng lặp `i–k–j` bên trong tile

- **Loại bỏ truy cập theo cột của `i–j–k`:** trong [`matmul_ijk`](../src/matmul_seq.cpp), vòng trong cùng theo `p` đọc `B[p * n + j]` với bước nhảy `8n` byte, chỉ dùng 1 trong 8 phần tử `double` của mỗi cache line `64 B`. Tại `n = 1024` (bước nhảy `8 KiB`) và `n = 2048` (bước nhảy `16 KiB`), bước nhảy là bội lũy thừa 2 của kích thước 1 way L1D (`4 KiB` trên cả lõi P `48 KiB / 12-way` và lõi E `32 KiB / 8-way` của máy đo i9-13900H) và nhảy qua 4 trang `4 KiB` mỗi bước, gây xung đột tập cache (set-conflict miss) và TLB thrashing. Hiệu năng hiệu dụng (`2 · n^3 / median(compute_s)`) sụp từ `3,54 GFLOP/s` (`n = 256`) xuống `0,75 GFLOP/s` (`n = 1024`) và còn `0,20 GFLOP/s` (`loop_order`, median `86,982 s`) hoặc `0,16 GFLOP/s` (`ijk_2048` đo lại, median `107,550 s`) tại `n = 2048` ([`loop_order_summary.csv`](../results/matmul_seq/loop_order_summary.csv), [`ijk_2048_summary.csv`](../results/matmul_seq/ijk_2048_summary.csv)).
- **Tận dụng cục bộ không gian bằng `i–k–j`:** trong [`matmul_ikj`](../src/matmul_seq.cpp) và [`matmul_tile_block`](../src/matmul_seq.cpp), vòng trong cùng chạy theo `j` với `a_ip = A[i * lda + p]` giữ trong thanh ghi; cả `b_row[j]` và `c_row[j]` đều đọc/ghi liên tiếp bước nhảy 1 (`stride-1`), dùng hết 8 phần tử trên mỗi cache line `64 B`, thuận lợi cho hardware prefetcher tuyến tính và vector hóa SIMD. Riêng bước đổi sang `ikj` tăng tốc `compute_s` đạt **`2,50×`** (`n = 256`), **`9,12×`** (`n = 1024`) và **`23,31×`** (`loop_order`) / **`28,82×`** (`ijk_2048` đo lại) ở `n = 2048` ([`loop_order_speedup.csv`](../results/matmul_seq/loop_order_speedup.csv), [`loop_order_2048_rerun_speedup.csv`](../results/matmul_seq/loop_order_2048_rerun_speedup.csv); ngay cả với mốc bảo thủ `min(ijk) = 36,044 s` trong `loop_order`, `ikj` vẫn nhanh hơn `10,08×`).
- **Duy trì cục bộ thời gian bằng chia khối (`blocked`) khi vượt dung lượng L3:** ở `n = 256` (3 ma trận `1,5 MiB`) và `n = 1024` (`B` nặng `8 MiB`, 3 ma trận `24 MiB` đúng biên L3 `24 MiB` của i9-13900H), `blocked (B = 64)` chỉ nhỉnh hơn `ikj` nhẹ trong cùng `loop_order` (`1,12×` ở `256` và `1,03×` ở `1024`). Nhưng khi lên `n = 2048`, riêng `B` nặng **`32 MiB > L3 (24 MiB)`** (3 ma trận `96 MiB`): mỗi hàng `i` của `ikj` phải quét lại toàn bộ `B`, làm hiệu năng tụt xuống `4,60 GFLOP/s`. Chia khối `B = 64` thu gọn tập làm việc còn `96 KiB` bất kể `n`, tái sử dụng mỗi phần tử `A_tile`, `B_tile` tới `64` lần; nhờ đó trong cùng `loop_order`, `blocked (B = 64)` nhanh hơn `ikj` **`1,49×`** tại `n = 2048` (`2504,5 ms` so với `3731,3 ms`, đạt `34,73×` so với `loop_order` `ijk` và `42,94×` so với `ijk_2048` đo lại, hoặc `15,10×` theo mốc bảo thủ `min(ijk)`).
- **Gom trọn vòng tích lũy `p` cho từng ô `C_tile`:** trong `compute_tile_with_kernel` ([`src/matmul_seq.cpp`](../src/matmul_seq.cpp), tương ứng `compute_output_tile` của [`src/matmul_omp.cpp`](../src/matmul_omp.cpp)), một ô `C_tile` được đặt về `0` một lần rồi cộng dồn qua toàn bộ chiều `k` theo từng bước `B`. Cách gom này vừa giữ `C_tile` trong cache suốt quá trình tích lũy, vừa biến mỗi ô `C_tile` thành đơn vị ghi độc lập để các luồng song song không phải đồng bộ hay ghi trùng vùng nhớ.

#### 2. Lý do chọn kích thước tile `B = 64`

Với khối vuông `B × B` kiểu `double`, dung lượng một khối là `8 · B^2` byte, tập làm việc 3 khối (`A_tile`, `B_tile`, `C_tile`) là `24 · B^2` byte, chiều dài một hàng tile là `8B` byte (`B / 8` cache line `64 B`), và tổng số lần gọi kernel `noinline` cho ma trận vuông `n × n` là `⌈n / B⌉^3`. Đối chiếu số đo trong cùng phiên [`block_sweep_summary.csv`](../results/matmul_seq/block_sweep_summary.csv) và [`block_speedup.csv`](../results/matmul_seq/block_speedup.csv) (i9-13900H: L1D `48 KiB`/lõi P, `32 KiB`/lõi E; L2 `1,25 MiB`/lõi P, `2 MiB`/cụm 4 lõi E; L3 `24 MiB`):

| Block `B` | 1 khối / 3 khối | Hàng tile | Số lần gọi (`n=2048`) | Median `compute_s`: `256 / 1024 / 2048` (ms) | Chênh so với `B=64` (`n=2048`) | Speedup vs `ijk` (`n=2048`)* |
| ---: | --- | --- | ---: | --- | ---: | ---: |
| 16 | `2 KiB` / `6 KiB` | `128 B` (2 line) | `2 097 152` | `5,787` / `315,013` / `2962,198` | `+45,1%` | `29,36×` |
| 32 | `8 KiB` / `24 KiB` | `256 B` (4 line) | `262 144` | `3,442` / `262,756` / `2337,161` | `+14,5%` | `37,22×` |
| **64** | **`32 KiB` / `96 KiB`** | **`512 B` (8 line)** | **`32 768`** | **`2,927` / `239,229` / `2040,930`** | **`0,0%` (tốt nhất)** | **`42,62×`** |
| 128 | `128 KiB` / `384 KiB` | `1024 B` (16 line) | `4 096` | `3,449` / `246,944` / `2442,586` | `+19,7%` | `35,61×` |

*\*Cột Speedup lấy từ [`block_speedup.csv`](../results/matmul_seq/block_speedup.csv) (dùng `source=block_sweep_raw.csv` so với mốc `ijk` trong `loop_order_raw.csv`, median `86,982 s`); vì `blocked (B = 64)` trong `loop_order` chậm hơn `block_sweep` `22,7%` do chạy sau cùng kéo dài `531 s`, khi so sánh giữa các block với nhau chỉ dùng cùng một phiên `block_sweep`.*

- **`B = 16` quá mịn:** 3 khối (`6 KiB`) lọt gọn L1D nhưng mỗi phần tử chỉ tái sử dụng 16 lần, hàng ngắn `128 B` bất lợi cho vector hóa + unroll và phải chịu tới `2 097 152` lần gọi hàm `noinline` ở `n = 2048`, chậm hơn `B = 64` từ `+31,7%` (`1024`) đến `+45,1%` (`2048`) và `+97,7%` (`256`).
- **`B = 32` giảm mạnh chi phí gọi nhưng chưa tối ưu:** 3 khối (`24 KiB`) vừa L1D cả lõi P lẫn lõi E, nhưng số lần gọi kernel vẫn gấp `8×` và mức tái sử dụng dữ liệu mỗi tile chỉ bằng một nửa `B = 64`, nên chậm hơn `B = 64` khoảng `+9,8%` (`1024`) đến `+14,5%` (`2048`).
- **`B = 64` đạt điểm cân bằng tốt nhất ở cả ba kích thước:** một khối `C_tile` (`32 KiB`) cùng các hàng `B_tile` đang đọc vừa L1D `48 KiB` của lõi P, toàn bộ tập làm việc `96 KiB` nằm thoải mái trong L2 (`1,25 MiB` lõi P / `2 MiB` cụm lõi E), chiều dài hàng `512 B` (8 cache line) khai thác tốt đường ống vector hóa và số lần gọi kernel chỉ còn `32 768`. Tại `n = 2048`, `B = 64` đạt tốc độ nhanh nhất (`2040,9 ms`, `8,42 GFLOP/s`) với độ phân tán thấp (`max/min = 1,03`).
- **`B = 128` tràn L1D:** dù 3 khối (`384 KiB`) vẫn vừa L2, chỉ riêng một khối `128 KiB` đã vượt `2,67×` L1D lõi P (`48 KiB`) và `4×` L1D lõi E (`32 KiB`). Trong vòng lặp `p`, `C_tile` bị đẩy khỏi L1D rồi nạp lại từ L2, làm thời gian tăng `+19,7%` so với `B = 64` ở `n = 2048` (`7,03 GFLOP/s`).
- **Tác động tới độ mịn song song:** chọn `B = 64` tối ưu hiệu năng từng luồng nhưng giảm số đơn vị công việc khi `n` nhỏ hoặc vừa (ví dụ tại `n = 512`, `B = 64` chỉ có `8` dải hàng và `64` ô 2D, còn `B = 32` có `16` dải hàng và `256` ô 2D). Do đó [`configs/matmul_omp.json`](../configs/matmul_omp.json) giữ cặp `blocks = [32, 64]` để đánh giá sự đánh đổi giữa hiệu năng mỗi tile và độ mịn cân bằng tải khi nhiều luồng chạy đồng thời.

#### 3. Vector hóa SIMD, đóng gói kernel dùng chung và tỷ trọng thời gian tính

- **Hiệu quả SIMD ở vòng `j`:** nhờ truy cập `stride-1` trên `b_row` và `c_row`, vòng `j` trong `matmul_tile_block_simd` (`#pragma omp simd` + con trỏ `restrict`) nhanh hơn bản tắt vector hóa `matmul_tile_block_nosimd` đạt **`2,16×`** (`n = 256`), **`1,61×`** (`n = 1024`) và **`1,72×`** (`n = 2048`, `1993,6 ms` so với `3434,3 ms`, nguồn [`simd_speedup.csv`](../results/matmul_seq/simd_speedup.csv)). Báo cáo `-fopt-info-vec-optimized` của GCC `16.2.0` (đối chiếu [`docs/simd.md`](simd.md)) xác nhận với cờ Release mặc định (`-O3`, không thêm `-mavx2`/`-march=native`), cả `matmul_tile_block_simd` lẫn kernel dùng chung `matmul_tile_block` đều được vector hóa bằng vector **16 byte (SSE2, 2 `double`/lệnh) kèm unroll factor 2**; chênh lệch giữa `simd=on` (`1993,6 ms`) và `block_sweep` `simd=default` (`2040,9 ms`) ở `n = 2048` chỉ `2,4%`.
- **Thống nhất mã máy bằng `MATMUL_NOINLINE`:** định nghĩa [`matmul_tile_block`](../src/matmul_seq.cpp) gắn `__attribute__((noinline, noclone))` trên GCC (và `__declspec(noinline)` trên MSVC) để `matmul_tile`, `matmul_rows` và `matmul_tiles` gọi cùng một bản mã máy thay vì bị trình biên dịch inline khác nhau giữa bản tuần tự và OpenMP. Ràng buộc này giữ phép so sánh speedup công bằng, đồng thời là một phần lý do khiến `B = 16` chịu overhead gọi hàm lớn và củng cố việc chọn `B = 64`.
- **Tỷ trọng `compute_s` áp đảo ở kích thước lớn:** biểu đồ tách thời gian trong [`results/matmul_seq/README.md`](../results/matmul_seq/README.md) cho thấy khởi tạo `O(n^2)` giảm từ `14,5–14,8%` tổng thời gian (`n = 256`) xuống còn **`1,7–1,8%`** tại `n = 2048` (`io_s = 0`). Vì tính toán `O(n^3)` chiếm gần như toàn bộ `total_s`, tối ưu gom việc theo tile mang lại lợi ích trực tiếp cho toàn chương trình (khác với bài tích vô hướng có khởi tạo `O(n)` chiếm tỷ trọng lớn).

#### 4. Giới hạn và phạm vi áp dụng

- Lựa chọn `B = 64` và các tỉ số tăng tốc trên được rút ra từ **một máy đo (Intel Core i9-13900H, GCC 16.2.0 Release, vector 16-byte SSE2, không ghim lõi)**. Trên máy có cấu trúc cache L1/L2 khác, bật tập lệnh AVX2/AVX-512 (`-mavx2` / `-march=native`), hoặc khi nhiều luồng chia sẻ cùng L2/L3 (như cụm lõi E dùng chung L2 và toàn CPU dùng chung L3), kích thước tile tối ưu cần kiểm chứng trực tiếp trên máy chạy song song và không so thời gian tuyệt đối giữa các máy khác nhau.
- Thiết kế hiện dùng một cấp chia khối đơn giản, **không** cấp phát bộ đệm phụ để đóng gói lại (packing) `A_tile`/`B_tile` nhằm giữ mã gọn, không phát sinh chi phí bộ nhớ phụ trong kernel và dễ kiểm chứng tính đúng (`max abs_error = 2,88e-12` trên toàn bộ 140 mẫu tuần tự).

#### 5. Gom việc cho hai phương án song song

- **Độ lớn mỗi đơn vị:** một tile cần `B² · k` phép nhân–cộng. Ở `n = 2048`, một luồng tính một tile mất khoảng 2,2 ms với `B = 64` và 0,6 ms với `B = 32` (median `compute_s` 1 luồng chia số tile, [`results/matmul_omp/matmul_omp_summary.csv`](../results/matmul_omp/matmul_omp_summary.csv)), lớn hơn nhiều chi phí chia việc của OpenMP. Không cần chia nhỏ hơn tile.
- **Cân bằng tải với `schedule(static)`:** `U` đơn vị chia cho `p` luồng, luồng nhiều việc nhất nhận `⌈U/p⌉` đơn vị. Nếu mọi đơn vị tốn như nhau và mọi lõi nhanh như nhau, efficiency tối đa là `U / (p · ⌈U/p⌉)`:

  | n, B | rows, 12 / 16 luồng | tiles, 12 / 16 luồng |
  | --- | --- | --- |
  | 512, B=64 | 0,67 / 0,50 | 0,89 / 1,00 |
  | 1024, B=64 | 0,67 / 1,00 | 0,97 / 1,00 |
  | 2048, B=64 | 0,89 / 1,00 | 0,99 / 1,00 |
  | 2048, B=32 | 0,89 / 1,00 | 1,00 / 1,00 |

  Giới hạn này khớp với số đo: rows `B = 64` ở `n = 1024` gần như không nhanh hơn khi tăng từ 8 lên 12 luồng (70,4 → 69,1 ms) trong khi tiles giảm 76,2 → 55,4 ms; rows `B = 64` ở `n = 512` dừng ở khoảng 3,2–4,0 lần từ 8 luồng ([`results/matmul_omp/README.md`](../results/matmul_omp/README.md), mục M17 và M14).
- **Chọn cách gom:** `tiles` có nhiều đơn vị hơn `rows` khoảng `⌈n/B⌉` lần nên cân bằng tải tốt hơn khi `⌈m/B⌉` nhỏ so với số luồng; khi số dải đủ lớn, hai cách nhanh như nhau vì cùng kernel và cùng cách đọc dữ liệu. `B = 64` cho hiệu năng mỗi tile tốt hơn (mục 2) nhưng giảm số đơn vị 4 lần so với `B = 32`; bộ đo giữ cả hai block để thấy đánh đổi này.
- **Bộ nhớ:** không có bản sao dữ liệu cho từng luồng; tổng bộ nhớ là ba ma trận `8(mk + kn + mn)` byte, như bản tuần tự.

### Mapping — ánh xạ

- **Số luồng:** `num_threads(requested_threads)` đề nghị số luồng; [`matmul_bench`](../apps/matmul_bench.cpp) tắt dynamic bằng `omp_set_dynamic(0)` và ghi số luồng thực tế vào CSV. Giới hạn môi trường như `OMP_THREAD_LIMIT` vẫn có thể làm số luồng thực tế nhỏ hơn.
- **Gán đơn vị cho luồng:** `rows` dùng `omp for schedule(static)` trên chỉ số dải `r`, mỗi luồng nhận một đoạn dải liền nhau. `tiles` dùng `collapse(2)`, gộp `(r, c)` thành một chỉ số `r · ⌈n/B⌉ + c` rồi chia tĩnh, nên mỗi luồng nhận một đoạn ô liền nhau theo thứ tự hàng. Lịch tĩnh có chi phí điều phối thấp và mỗi lần chạy giao cùng một tập ô cho cùng một luồng.
- **Lên lõi vật lý:** máy đo i7-1260P có 4 lõi P (8 luồng phần cứng) và 8 lõi E, tổng 16 luồng logic; các mức đo là 1, 2, 4, 8, 12, 16 luồng. Chưa đặt `OMP_PLACES` hoặc `OMP_PROC_BIND`, nên hệ điều hành tự xếp luồng. Vì lịch tĩnh giao phần việc bằng nhau, luồng trên lõi E (chậm hơn lõi P khoảng 1,65 lần) quyết định thời gian kết thúc; ở 16 luồng speedup đạt khoảng 60–66% năng lực quy đổi của máy ([`results/matmul_omp/README.md`](../results/matmul_omp/README.md), mục M14, phần 5).
- **Phương án chưa thử:** `schedule(dynamic)` hoặc `guided` có thể cân bằng tải giữa lõi P và E vì luồng nhanh nhận thêm ô, đổi lại chi phí điều phối cao hơn; kết quả vẫn trùng bit vì mỗi tile được tính độc lập. Ghim luồng bằng `OMP_PLACES=cores` cũng là hướng thử tiếp theo.
- **Chọn cấu hình từ số đo của máy này:** với `n ≥ 1024`, 16 luồng cho thời gian nhỏ nhất (speedup theo median 4,9–6,4 lần), `B = 64` bằng hoặc tốt hơn `B = 32`; với `n = 512`, nên dùng `tiles` hoặc `B = 32` khi chạy từ 8 luồng; với `n = 128`, bản tuần tự nhanh hơn từ 8 luồng trở lên. Đây là kết luận cho một máy, chưa đủ để đặt ngưỡng tự động.

## Kiểm chứng và liên kết

### Tích vô hướng

- [Test vector và generator](../tests/test_dot_product.cpp): ca tính tay, âm,
  zero, lẻ, rỗng, sai độ dài, nhiều mức thread và tham chiếu long double.
- [Chương trình đo](../apps/dot_bench.cpp): init/compute/total tách biệt;
  kiểm tra tham chiếu và xuất CSV ngoài vùng đo.
- [Kết quả và đánh giá](../results/dot/README.md): bảng median/min–max,
  speedup/efficiency và giới hạn phép đo. Bộ này đo với mã đồng bộ cũ
  (`single` và barrier cuối `for`).
- [Đối chứng sau tối ưu đồng bộ](../results/dot_recheck/README.md): số đo với
  mã `master` + `nowait` mô tả ở trên.

### Ma trận (cơ sở tuần tự)

- [Giao diện tuần tự](../include/matmul.hpp), [giao diện tile dùng chung](../include/matmul_tile.hpp)
  và [cài đặt nhân ma trận tuần tự](../src/matmul_seq.cpp): `matmul_ijk`, `matmul_ikj`,
  `matmul_tile_block` (`noinline`) và cặp biến thể SIMD.
- [Kiểm thử ma trận tuần tự và tile biên](../tests/test_matmul_seq.cpp): ca tính tay,
  ma trận chữ nhật/lẻ, block lớn hơn kích thước ma trận và tái sử dụng bộ đệm `C`.
- [Khảo sát SIMD và báo cáo compiler](simd.md): cấu hình cờ báo cáo vector hóa và kết quả kiểm chứng.
- [Kết quả và đánh giá ma trận tuần tự](../results/matmul_seq/README.md): bảng median/min–max,
  ảnh tách thời gian, speedup `loop_order`/`block_sweep`/`simd_pair`, phân tích cache L1/L2/L3 và giới hạn phép đo.

### Ma trận (song song)

- [Cài đặt `matmul_rows`, `matmul_tiles`](../src/matmul_omp.cpp) và [giao diện](../include/matmul_omp.hpp).
- [Kiểm thử song song](../tests/test_matmul_omp.cpp): đối chiếu với bản tuần tự, trùng bit với `matmul_tile`,
  chạy lặp, chiều bằng 0, ít đơn vị hơn số luồng và tham số sai.
- [Chương trình đo](../apps/matmul_bench.cpp): tách init/compute/total, kiểm chứng kết quả ngoài vùng đo.
- [Kết quả và đánh giá ma trận song song](../results/matmul_omp/README.md): bảng median/min–max, ảnh tách
  thời gian, speedup/efficiency, so sánh rows và tiles, block 32 và 64, lõi P/E và Amdahl.

Tài liệu này gồm thiết kế PCAM hoàn chỉnh cho tích vô hướng và nhân ma trận (hai phương án `rows`, `tiles`).
