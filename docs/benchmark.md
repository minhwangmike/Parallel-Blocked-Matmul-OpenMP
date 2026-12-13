# G01 — Giao diện đo dùng chung (đề xuất bàn giao)

G01–G03 cung cấp hợp đồng đo, khung build và hai hàm tích vô hướng.
G04–G06 bổ sung test vector, sinh dữ liệu và chương trình đo vector.
Runner và thống kê tiếp tục ở G08–G09.
Hoàng Anh và Minh cần xác nhận hợp đồng trước khi nối chương trình ma trận.

## Tham số thống nhất

`BenchConfig` nằm trong include/bench_config.hpp, namespace parallel.
CLI dự kiến cho các chương trình đo:

```text
dot_bench --algorithm seq|omp --n N --seed S --threads P
matmul_bench --algorithm ijk|ikj|blocked|rows|tiles --m M --k K --n N --seed S --block B --threads P --simd default|off|on
```

CLI vector đã triển khai ở G06; CLI ma trận là hợp đồng chờ H08/M05 tích hợp.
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

Khung đã có target dot_bench, test_dot_product và hai smoke test CLI vector.
Test ma trận OpenMP chờ M04; G07 hoàn thiện tích hợp toàn nhóm.

## G04–G06: chạy và kiểm tra

```powershell
./build/dot_bench.exe --algorithm seq --n 65536 --seed 42 --threads 1
./build/dot_bench.exe --algorithm omp --n 65536 --seed 42 --threads 4 --repeat 1
```

Với generator nhiều cấu hình của CMake, binary có thể nằm trong build/Release.
CLI --help hiển thị các tham số. Mặc định seq, n=65536, seed=42, threads=1,
repeat=1. --repeat là số thứ tự lượt đo, không phải yêu cầu chạy lặp; G08 phụ trách
chạy nhiều lần. Mỗi tiến trình in một header và một dòng CSV, theo G01.
Chỉ nhận các tùy chọn liệt kê; số âm, số vượt kiểu, tùy chọn lặp/không biết,
thiếu giá trị và threads=0 gây exit code 1, lỗi ra stderr, không in CSV.
Kết quả không đạt sai số gây exit code 2; đạt trả 0.

Sinh a với seed S, b với seed S+1 (quay vòng uint64 nếu S là giá trị lớn nhất).
Mỗi mẫu phân bố [0,1), dùng mt19937_64 và lấy 53 bit cao, nhân 2^-53.
Ví dụ generate_vector(3,42):

```text
0.75515553295453897
0.63903139385469743
0.7521452007480266
```

generate_matrix(1,3,42) có cùng ba giá trị theo hàng. Các kích thước gây tràn
phép nhân rows*cols bị từ chối. Đây là dữ liệu sinh để đo, không phải dữ liệu CSV tải vào.

Timer dùng steady_clock. init_s gồm cấp phát và sinh a,b; compute_s gồm một lần
gọi dot_seq/dot_omp; total_s đo liên tục từ trước init đến sau compute, có overhead
đồng hồ nhỏ. io_s=0 vì không đọc file trong phép đo. Kiểm chứng long double
(nâng kiểu trước khi nhân) và in CSV nằm ngoài total_s. total_s không phải thời
gian sống toàn bộ tiến trình. Không có warmup trong G06; runner G08 sẽ quản lý.
abs_error <= 1e-12 + 1e-9*abs(reference) là tiêu chí valid cho dữ liệu [0,1).

G04 kiểm thử tính tay=32, số âm, toàn 0, độ dài lẻ, rỗng, một phần tử,
kết quả triệt tiêu bằng 0, sai độ dài và thread không hợp lệ. Mỗi ca hợp lệ chạy
seq và omp 1/2/4 thread. Dữ liệu sinh 100003 phần tử đối chiếu long double;
kiểm tra lặp seed, khoảng giá trị, bố trí ma trận và overflow.

Nếu chưa có CMake, kiểm tra bằng GCC trong PowerShell:

```powershell
New-Item -ItemType Directory -Force build | Out-Null
g++ -std=c++17 -O3 -Wall -Wextra -Wpedantic -Werror -fopenmp -I include src/dot_product.cpp tests/test_dot_product.cpp -o build/test_dot_product.exe
g++ -std=c++17 -O3 -Wall -Wextra -Wpedantic -Werror -fopenmp -I include src/dot_product.cpp apps/dot_bench.cpp -o build/dot_bench.exe
./build/test_dot_product.exe
```

Ngày 10/12/2026: hai binary trên đã build và chạy bằng GCC 15.2.0. Test cũng
đạt khi OMP_THREAD_LIMIT=2; yêu cầu 4 luồng được ghi nhận thực tế 2.
CMake chưa được chạy trên máy này vì chưa có cmake trong PATH.

## Công cụ chạy lặp, tổng hợp và vẽ biểu đồ

Runner nhận `--config`, `--exe`, `--output`, `--build-flags` và tùy chọn `--study`.
Nó hỗ trợ cả vector và ma trận theo giao diện CSV chung, kể cả ma trận chữ nhật
bằng sizes chứa các bộ [M,K,N]. Cấu hình vector chính dùng 65536,1048576,16777216
phần tử; seq một thread và omp ở các mức thread cấu hình. Tối thiểu 5 lượt hợp lệ.

Các study trong cấu hình ma trận tuần tự được chọn tường minh để không vô tình
trộn thí nghiệm vòng lặp, block, SIMD và mốc song song. Dry-run liệt kê toàn bộ
cấu hình, số warmup và số mẫu sẽ đo mà chưa chạy binary.

Warmup chạy bằng tiến trình riêng và không ghi vào CSV. Mỗi mẫu đo cũng là tiến
trình mới; chi phí tạo nhóm OpenMP vẫn nằm trong compute_s. Warmup không làm nóng
thread pool của mẫu tiếp theo. Thứ tự mẫu được trộn bằng seed cố định.
Runner kiểm tra header, valid, số thread và tham số trả về; ghi từng mẫu ngay
khi xong. Khi lỗi/timeout/thiếu mẫu, dừng và đánh dấu metadata incomplete.

CSV gốc giữ mọi cột của chương trình đo và thêm build_id. ID dựa trên SHA256 của
binary, phiên bản compiler, cờ build do người chạy khai báo và biến môi trường OMP.
Metadata cùng tên đuôi .environment.json lưu thông tin này, cấu hình, thời gian UTC,
OS, CPU, số CPU logic, số mẫu dự kiến/thực tế và trạng thái. Phải bổ sung RAM và
số lõi vật lý, xác nhận cờ build trước khi nộp. Đổi binary hoặc cờ sẽ tạo ID khác;
không dùng ID này làm khóa ghép vector với binary ma trận khi tính scaling.

Summarize nhóm theo build_id, bài toán, thuật toán, M,K,N,seed,block, thread yêu
cầu/thực tế và SIMD. Mỗi nhóm phải có ít nhất 5 repeat duy nhất. Từ chối số đo
không hữu hạn, âm, invalid hoặc metadata chưa hoàn tất; đối chiếu số dòng với
metadata nếu có. Không cộng các lần chạy độc lập có repeat trùng: tổng hợp riêng
hoặc thiết kế ID lượt đo toàn cục trước khi ghép. CSV thủ công thiếu metadata
vẫn kiểm tra được từng nhóm, nhưng không thể xác nhận cấu hình bị mất hoàn toàn.

CSV tổng hợp chứa số mẫu, median,min,max cho init,compute,I/O,total. Plot tạo
biểu đồ điểm ngang theo từng cấu hình, thanh sai số min–max, không nội suy/trộn
ma trận khác hình dạng hoặc build khác nhau. `--metric total_s` đổi phạm vi vẽ.
Không dùng biểu đồ thời gian này làm biểu đồ speedup/efficiency; phần scaling
vẫn theo phân công của Minh.

Đã kiểm chứng với CMake/Ninja/GCC trên Windows. Các phép chạy trong results/
là số đo thật; bộ matrix_smoke chỉ kiểm tra quy trình ở kích thước nhỏ, không
thay thế khảo sát hiệu năng lớn. Cấu hình 2048 có tham chiếu O(N^3) ngoài vùng đo
nên thời gian toàn tiến trình có thể dài đáng kể. Không chạy cùng tác vụ nặng khác.
