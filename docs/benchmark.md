# G01 — Giao diện đo dùng chung (đề xuất bàn giao)

G01–G03 chỉ cung cấp hợp đồng đo, khung build và hai hàm tích vô hướng.
Chương trình đo, sinh dữ liệu, runner và thống kê thuộc G05–G09.
Hoàng Anh và Minh cần xác nhận hợp đồng trước khi nối chương trình ma trận.

## Tham số thống nhất

`BenchConfig` nằm trong include/bench_config.hpp, namespace parallel.
CLI dự kiến cho các chương trình đo:

```text
dot_bench --algorithm seq|omp --n N --seed S --threads P
matmul_bench --algorithm ijk|ikj|blocked|rows|tiles --m M --k K --n N --seed S --block B --threads P --simd default|off|on
```

Đây là giao diện cần triển khai ở G06/H08/M05, chưa phải lệnh CLI hiện có.
Ma trận A=M×K, B=K×N, C=M×N, double theo hàng. Mỗi phiên bản dùng cùng đầu vào.
Vector dùng n; m,k,block=0. Ma trận blocked/rows/tiles yêu cầu block>0.
ijk/ikj không dùng block, ghi block=0. Bản tuần tự dùng threads=1.
simd ghi cấu hình build/biến thể thực sự được dùng, không tự bật SIMD bằng nhãn.
Compiler, phiên bản, cờ tối ưu, CPU, RAM, OS ghi trong metadata của lượt thí nghiệm.

## CSV từng lượt

```text
problem,algorithm,m,k,n,seed,block,requested_threads,actual_threads,simd,repeat,init_s,compute_s,io_s,total_s,abs_error,valid
```

Mỗi lượt hợp lệ một dòng, repeat bắt đầu từ 1. Tất cả thời gian dùng giây,
đồng hồ steady_clock. init gồm cấp phát/sinh dữ liệu; compute gồm lời gọi thuật toán,
khởi tạo nhóm thread và reduction nếu có; io là đọc/ghi dữ liệu trong phạm vi đo,
bằng 0 khi chỉ sinh trong bộ nhớ. total từ trước init tới sau compute và I/O;
kiểm tra tham chiếu và in CSV nằm ngoài total. Ghi rõ nếu đổi phạm vi này.
valid=1 khi đạt ngưỡng sai số, 0 nếu không; abs_error là sai số tuyệt đối
(ma trận lấy lớn nhất trên các phần tử). Ghi actual_threads trong vùng OpenMP,
không suy ra từ số lõi hoặc requested_threads.

Warmup không tính vào dữ liệu thống kê. Tối thiểu 5 lượt hợp lệ mỗi cấu hình;
không gộp khác seed, kích thước, block, thuật toán, số thread, SIMD hoặc build flags.
Vector G08 dự kiến n=65536,1048576,16777216.

## G02/G03 — hợp đồng tích vô hướng

dot_seq(a,b) trả double. dot_omp(a,b,p) trả DotResult{value,threads}.
Khác độ dài hoặc p<1 báo invalid_argument. Vector rỗng trả 0.
OpenMP chia chỉ số schedule(static), đầu vào chỉ đọc, tổng dùng reduction.
Kết quả có thể khác bit vì thứ tự cộng. Với test dữ liệu thông thường, đối chiếu
abs(actual-reference) <= 1e-12 + 1e-9*abs(reference); dữ liệu triệt tiêu mạnh
cần đánh giá sai số riêng. Không dùng -ffast-math cho kiểm chứng này.

## Build khung G01

```powershell
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

Khung chỉ thêm target có mã thực hiện; test vector và benchmark vector vẫn
để đúng đầu việc G04/G06, test ma trận OpenMP chờ M04. G07 hoàn thiện tích hợp.
