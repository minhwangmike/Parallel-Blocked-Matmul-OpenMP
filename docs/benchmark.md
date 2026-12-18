# Giao diện đo dùng chung

Tài liệu ghi quy ước đo của cả nhóm: tham số, cột CSV, phạm vi thời gian, runner,
thống kê, kiểm chứng kết quả và scaling. Các chương trình và công cụ dưới đây đã
được dùng cho bộ đo chính thức trong results/ (tổng hợp ở docs/report.md).

## Tham số thống nhất

`BenchConfig` nằm trong include/bench_config.hpp, namespace parallel.
CLI của hai chương trình đo:

```text
dot_bench --algorithm seq|omp --n N --seed S --threads P
matmul_bench --algorithm ijk|ikj|blocked|rows|tiles --m M --k K --n N --seed S --block B --threads P --simd default|off|on --verify auto|full|sampled
```

Cả hai CLI đã triển khai và có smoke test trong CTest.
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
Bộ đo vector dùng n=65536,1048576,16777216 (configs/dot.json).

## Hợp đồng tích vô hướng

dot_seq(a,b) trả double. dot_omp(a,b,p) trả DotResult{value,threads}.
Khác độ dài hoặc p<1 báo invalid_argument. Vector rỗng trả 0.
OpenMP chia chỉ số schedule(static), đầu vào chỉ đọc, tổng dùng reduction.
Kết quả có thể khác bit vì thứ tự cộng. Với test dữ liệu thông thường, đối chiếu
abs(actual-reference) <= 1e-12 + 1e-9*abs(reference); dữ liệu triệt tiêu mạnh
cần đánh giá sai số riêng. Không dùng -ffast-math cho kiểm chứng này.

## Build

```powershell
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

CMake tạo thư viện vector, ma trận tuần tự, ma trận OpenMP, kiểm chứng ma trận, hai
chương trình đo và 18 test CTest (vector, ma trận tuần tự và OpenMP, kiểm chứng ma trận,
số luồng OpenMP, smoke test CLI, test CLI vector bằng Python). Trên Windows nên dùng
`-G Ninja` như README.md.

## Chạy và kiểm tra chương trình đo vector

```powershell
./build/dot_bench.exe --algorithm seq --n 65536 --seed 42 --threads 1
./build/dot_bench.exe --algorithm omp --n 65536 --seed 42 --threads 4 --repeat 1
```

Với generator nhiều cấu hình của CMake, binary có thể nằm trong build/Release.
CLI --help hiển thị các tham số. Mặc định seq, n=65536, seed=42, threads=1,
repeat=1. --repeat là số thứ tự lượt đo, không phải yêu cầu chạy lặp; runner
run_benchmarks.py chạy nhiều lần. Mỗi tiến trình in một header và một dòng CSV theo định dạng ở trên.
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
gian sống toàn bộ tiến trình. Warmup do runner quản lý.
abs_error <= 1e-12 + 1e-9*abs(reference) là tiêu chí valid cho dữ liệu [0,1).

Test vector kiểm tra tính tay=32, số âm, toàn 0, độ dài lẻ, rỗng, một phần tử,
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
Từ 14/12/2026 nhóm build và kiểm thử bằng CMake/Ninja; lệnh build tay ở trên chỉ
dùng khi máy chưa có CMake.

## Quy trình chạy lặp và thống kê

`scripts/run_benchmarks.py` nhận --config, --exe, --output, --build-flags;
--compiler chỉ compiler đã dùng (mặc định g++), --timeout giới hạn giây mỗi tiến
trình, --dry-run liệt kê cấu hình. Cấu hình có studies phải chọn --study để
không trộn khảo sát vòng lặp, block và SIMD. Kích thước ma trận có thể là N hoặc
[M,K,N]. File cấu hình vector dùng n=65536,1048576,16777216.

Mỗi cấu hình chạy warmups lần trước khi lấy mẫu, warmup không ghi CSV và không
tham gia thống kê. Mỗi lượt là tiến trình riêng; warmup chỉ làm nóng môi trường
chung, không giữ thread pool giữa các lượt. Compute vẫn bao gồm tạo nhóm OpenMP.
Thứ tự mẫu đo trộn bằng seed cố định. Runner yêu cầu ít nhất 5 mẫu mỗi cấu hình,
đối chiếu tham số CSV với lệnh gọi, valid và số thread thực tế; dừng khi lỗi.
Các mẫu đã hoàn tất được ghi ngay, metadata đánh dấu incomplete nếu lỗi/timeout.

CSV giữ các cột chung, bổ sung build_id. File .environment.json đi kèm lưu
SHA256 binary, phiên bản compiler, flags do người chạy khai báo, biến OMP, cấu
hình, thời gian UTC, hệ điều hành, CPU logic và số mẫu thực tế/dự kiến. Người
chạy cần bổ sung RAM, số lõi vật lý và xác nhận build flags đúng với binary.
Output đã tồn tại bị từ chối để bảo toàn số đo.

`summarize.py` nhận một hoặc nhiều CSV gốc. Khóa nhóm gồm build_id, bài toán,
thuật toán, M,K,N,seed,block,thread yêu cầu/thực tế và SIMD. Mỗi nhóm ít nhất 5
repeat duy nhất; thiếu mẫu, repeat trùng, valid=0, số âm/NaN/Inf hoặc metadata
incomplete đều bị từ chối. Khi có metadata, kiểm tra cả build_id và tổng số dòng.
Nếu nhóm thread thực tế thay đổi dẫn tới thiếu 5 mẫu ở từng nhóm, cần đo lại.

CSV chuẩn từ runner khác của nhóm vẫn được nhận; nếu thiếu build_id thì ghi
unrecorded và cảnh báo. Chỉ ghép những CSV này nếu xác nhận cùng môi trường và
cờ build. Khi không có metadata, công cụ không thể phát hiện cấu hình mất toàn bộ.
Không ghép hai lần đo độc lập có cùng repeat; tổng hợp riêng để tránh trùng mẫu.

Thống kê xuất samples, median,min,max cho init_s,compute_s,io_s,total_s.
`plot_timing.py summary.csv --output figure.png` vẽ điểm median và thanh min–max
riêng cho từng cấu hình; --metric total_s (hoặc init_s/io_s) chọn phạm vi khác.
Nhãn giữ kích thước đầy đủ, block, SIMD, thread, seed và build để không trộn
ma trận chữ nhật hoặc build khác nhau. Đây là biểu đồ thời gian, scaling dùng
script của Minh từ CSV gốc, không phải CSV tổng hợp.

Kiểm chứng ngày 14/12/2026: test công cụ kiểm tra thống kê biết trước, cấu hình
studies, baseline ma trận, dữ liệu chữ nhật, repeat trùng, thiếu mẫu, build/SIMD
khác nhau và CSV chuẩn không có metadata. Build/CTest toàn nhóm vẫn chạy được.
Bộ ma trận nhỏ trong results/verification chỉ kiểm tra quy trình, không thay
thế thí nghiệm lớn.

## Speedup và efficiency bằng scaling.py

Mặc định `scripts/scaling.py raw.csv --output scaling.csv [--plot-dir DIR]` ghép
mỗi bản song song (omp; rows, tiles) với mốc tuần tự (seq; blocked) cùng cấu hình,
tính speedup = median mốc / median song song và efficiency = speedup / số luồng
thực tế, theo compute_s và total_s; biểu đồ có trục ngang là số luồng.
Khi một bài toán có từ hai cách phân hoạch trở lên (rows và tiles), công cụ vẽ thêm
`<output>_<problem>_partitions.png`: mỗi kích thước một cột, hàng trên speedup,
hàng dưới efficiency theo median compute_s, các cách phân hoạch và block chung một
trục. Trục speedup riêng từng kích thước; trục efficiency chung cho cả hàng.

Để so các phương án tuần tự với nhau, chọn mốc và phương án bằng `khóa=giá trị`
(khóa: problem, algorithm, m, k, n, block, simd, requested_threads, actual_threads,
source; source là tên file CSV đầu vào; m, k, n chọn kích thước, ví dụ khi một file
đo lại chỉ có một kích thước). Mốc và phương án được ghép theo bài toán, M, K, N,
seed và build; mỗi cấu hình phải có đúng một mốc chạy 1 luồng. Cột efficiency chỉ
có khi phương án nào đó chạy nhiều luồng. `--x-axis size|block` chọn trục ngang.

```powershell
python scripts/scaling.py loop_order_raw.csv --baseline algorithm=ijk --compare algorithm=ikj --compare algorithm=blocked --output loop_order_speedup.csv --plot-dir results/matmul_seq
python scripts/scaling.py simd_pair_raw.csv --baseline algorithm=blocked,simd=off --compare simd=on --output simd_speedup.csv --plot-dir results/matmul_seq
python scripts/scaling.py loop_order_raw.csv block_sweep_raw.csv --baseline algorithm=ijk --compare algorithm=blocked,source=block_sweep_raw.csv --x-axis block --output block_speedup.csv --plot-dir results/matmul_seq
python scripts/scaling.py loop_order_raw.csv ijk_2048_raw.csv --baseline algorithm=ijk,n=2048,source=ijk_2048_raw.csv --compare algorithm=ikj,n=2048 --compare algorithm=blocked,n=2048,source=loop_order_raw.csv --output loop_order_2048_rerun_speedup.csv --plot-dir results/matmul_seq
```

Hai CSV cùng đo một cấu hình (như blocked block=64 ở loop_order và block_sweep) bị
từ chối vì trùng mẫu; thêm source= để chọn một lần đo. Công cụ không ghi đè CSV
hay hình đã có.

## Kiểm chứng kết quả nhân ma trận

`matmul_bench --verify auto|full|sampled` chọn cách kiểm chứng C sau khi đo;
mặc định auto. Phần kiểm chứng nằm ngoài total_s. Mã ở src/matmul_verify.cpp.

- full: đối chiếu mọi phần tử với tham chiếu long double, cùng tiêu chí
  abs_error <= 1e-12 + 1e-9*abs(reference). Kết quả trùng từng bit với cách kiểm
  tra cũ nhưng duyệt B theo hàng nên nhanh hơn khoảng 3 lần.
- sampled: đối chiếu đầy đủ 8 hàng (luôn có hàng đầu và hàng cuối, các hàng còn
  lại chọn ngẫu nhiên theo seed và repeat) với cùng tiêu chí, rồi kiểm tra
  Freivalds 2 lần trên toàn bộ C: so C·r với A·(B·r) cho vector trọng số ngẫu
  nhiên r có |r_j| thuộc [1,2). Ngưỡng mỗi hàng là 8(K+N)u·(|A|·|B|·1)_i với u là
  đơn vị làm tròn của double, chặn trên sai số làm tròn của mọi thứ tự cộng (kể cả
  FMA), nên kết quả đúng không bị báo sai. Một phần tử sai ở bất kỳ hàng nào luôn
  bị phát hiện; hoán đổi, mất tile, NaN/Inf cũng bị bắt. Chi phí O(MK + KN + MN).
- auto: full khi M·K·N <= 2^27 (đến 512^3), sampled khi lớn hơn.

Ở chế độ sampled, abs_error là sai số lớn nhất trên các hàng đã đối chiếu đầy đủ.
Đo trên i7-1260P với tiles, 8 luồng: n=1024 giảm từ 7,2 s xuống 0,3 s mỗi tiến
trình; n=2048 khoảng 1,3 s, trong đó tính toán khoảng 1,0 s.

## Tự thu thập thông tin môi trường

Runner bổ sung `environment.hardware`, `environment.power`, `environment.openmp`
trong .environment.json trước warmup, không đưa việc truy vấn vào thời gian đo.
Trên Windows, hardware ghi tên CPU từ registry, RAM khả dụng cho hệ điều hành
(ram_bytes, không phải tổng dung lượng thanh RAM vật lý), số lõi vật lý và bảng
EfficiencyClass từ GetLogicalProcessorInformationEx. Nếu có đúng hai lớp, lớp
cao được báo performance_cores và lớp thấp efficiency_cores; không tự suy đoán
P/E khi hệ điều hành không cung cấp phân loại rõ ràng.

Power ghi AC/battery saver, phần trăm pin, active_scheme từ powercfg và GUID chế
độ nguồn hiệu lực. Đây là ảnh chụp trạng thái trước phép đo, không bảo đảm nguồn
không đổi giữa lượt chạy. Công cụ chỉ đọc, không tự đổi chế độ nguồn hay cắm sạc.

OpenMP được kiểm tra bằng chương trình probe nhỏ, build bằng --compiler và
-fopenmp, đặt cạnh binary đo để tìm DLL theo cùng thư mục ứng dụng. Ghi giá trị
compiler_openmp_macro (_OPENMP), đường dẫn DLL libgomp đang được probe nạp,
FileVersion/ProductVersion nếu có và SHA256. Đây là thông tin từ probe compiler
được khai báo, không trích macro compile-time hay danh sách module từ binary
benchmark; phải dùng compiler thực sự build benchmark và cùng môi trường PATH.
Các thiết lập tìm DLL tùy biến trong ứng dụng có thể làm runtime khác probe.
Probe được dọn sau khi thu thông tin. DLL không có version resource được ghi
version null kèm lý do, không lấy số phiên bản GCC để gán giả cho libgomp.

Nếu nền tảng/API/permission không hỗ trợ, từng phần có `unavailable` hoặc
`mode_error` giải thích; runner vẫn đo được nhưng cần bổ sung thông tin thiếu
trước khi chạy bộ chính thức. Hiện thu thập chi tiết tự động hỗ trợ Windows;
trên nền tảng khác ghi rõ chưa hỗ trợ.

## Biểu đồ tách thời gian

```powershell
python scripts/plot_timing.py results/dot/dot_summary.csv --output results/dot/dot_stacked_new.png --mode stacked
```

Chế độ mặc định `--mode timing` giữ nguyên biểu đồ median và min–max của
`--metric`. Chế độ `--mode stacked` dùng median init_s, compute_s, io_s làm
ba phần của mỗi cột ngang; dấu đen là median total_s tính độc lập. Mọi cấu hình
được giữ riêng theo nhãn kích thước, block, SIMD, thread, seed và build.
Trong chế độ stacked, --metric không chọn thành phần: cả ba luôn được vẽ.

Công cụ in chênh lệch tương đối lớn nhất giữa tổng các median thành phần và
median tổng, cảnh báo nếu vượt 5%. Đây là ngưỡng cảnh báo trực quan, không phải
tiêu chí sai kết quả tính toán. Median không có tính cộng; hơn nữa total_s gồm
overhead điều phối/đọc đồng hồ, vì vậy không ép rescale cột để khớp total_s.
Khi io_s=0, chú giải I/O vẫn có nhưng phần cột không có độ rộng.

Kiểm chứng: ảnh trong results/verification từ dữ liệu cũ chỉ kiểm tra công cụ;
ảnh results/dot/dot_stacked.png dùng đúng bộ số liệu vector hiện tại. Chênh lệch
lớn nhất lần lượt 5.24% (vector verification), 6.27% (ma trận verification),
5.78% (vector hiện tại). Cần đọc cả dấu total và CSV trước khi đánh giá.

## Hai chế độ đo tích vô hướng

Mặc định giữ `dot_bench` một lần gọi (`--mode single`) và runner `--mode process`:
mỗi mẫu là tiến trình riêng, init_s tính cấp phát/sinh dữ liệu, total_s bao gồm
init và compute. Warmup runner ở tiến trình khác không giữ thread pool cho mẫu đo.

Thêm chế độ vector gọi lặp trong cùng tiến trình:

```powershell
./build/verification/dot_bench.exe --algorithm omp --n 16777216 --threads 4 --seed 42 --mode repeated --warmups 1 --samples 5
python scripts/run_benchmarks.py --config configs/dot.json --exe build/verification/dot_bench.exe --output results/repeated_new.csv --mode repeated --build-flags="CMake Release: -O3 -DNDEBUG -fopenmp"
```

Repeated sinh a,b một lần, thực hiện warmup cùng thuật toán/thread trong cùng
tiến trình, rồi đo từng lần gọi riêng. Mỗi lần gọi vẫn vào/ra một vùng parallel;
không giữ một vùng parallel xuyên tất cả mẫu. Runtime/cache có thể được tái sử dụng.
Tham chiếu long double, kiểm tra warmup/mẫu và in CSV diễn ra sau tất cả mẫu để
không chen vào giữa vòng đo; các giá trị kết quả được giữ lại để tránh bỏ phép tính.

Raw repeated thêm measurement_mode=repeated và setup_s. `setup_s` là chi phí
sinh đầu vào một lần được lặp lại như nhãn, **không phải** chi phí cấp phát mỗi
mẫu và không được cộng nhiều lần. init_s=0, io_s=0, compute_s là một lần tính,
total_s là thời gian một lần gọi sau setup/warmup, không gồm khởi động chương
trình, setup hay warmup. Không so trực tiếp total_s repeated với total_s process
để tuyên bố tăng tốc toàn chương trình. Chi phí chạy trọn phiên cũng gồm setup,
warmup, kiểm chứng và I/O nên không thể đọc từ một total_s repeated.

Runner repeated chỉ hỗ trợ vector; một tiến trình/cấu hình trả đúng repeats mẫu
và repeat liên tục; cấu hình được xáo trộn nhưng không thể xáo trộn mẫu giữa các
cấu hình như process. Metadata luôn ghi measurement_mode. build_id chỉ thêm
measurement_mode khi chạy repeated, nên thống kê và scaling không gộp hai protocol,
còn build_id của process giữ công thức cũ và ghép được với dữ liệu đo trước đó. Mỗi bộ phải có mốc seq cùng chế độ và cùng build.
Giữ riêng CSV cho hai chế độ. Các mẫu lặp liên tiếp cùng tiến trình có tương quan,
5 mẫu không phải 5 lần khởi động độc lập; không diễn giải như khoảng tin cậy.

`dot_omp` bỏ barrier ở single và cuối for bằng master + nowait; vẫn giữ reduction
và barrier cuối parallel. Mã tuần tự và phép toán đầu vào không đổi. Bộ đối chứng
và giới hạn đánh giá ở results/dot_recheck/README.md; số liệu results/dot giữ nguyên.
