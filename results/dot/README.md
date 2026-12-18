# Bộ đo tích vô hướng

Chạy ngày 16/12/2026 trên một máy, binary Release build từ main lúc đó (trước commit
7844084). `dot_omp` khi đo còn dùng `single` và barrier ngầm cuối `for`; mã này được lưu
tại [results/dot_recheck/control_dot_product.cpp](../dot_recheck/control_dot_product.cpp).
Main hiện dùng `master` + `nowait`; số đo đối chứng với mã mới nằm ở
[results/dot_recheck/README.md](../dot_recheck/README.md). Các tệp trong thư mục này giữ nguyên.

## Dữ liệu bàn giao

- dot_raw.csv: 90 mẫu đo thật, không gồm warmup.
- dot_raw.environment.json: cấu hình, compiler, flags, SHA256 binary, CPU/RAM/lõi và nguồn.
- dot_summary.csv: 18 cấu hình, mỗi cấu hình 5 mẫu; median/min/max cho mọi phạm vi.
- dot_compute.png: median compute_s và khoảng min–max.
- dot_total.png: median total_s và khoảng min–max.

N = 65536,1048576,16777216. Mỗi N có seq 1 luồng và omp 1/2/4/8/10 luồng.
Máy Intel Core i5-1235U, 10 lõi vật lý (2 hiệu năng, 8 tiết kiệm), 12 luồng logic.
Mức 10 trong configs/dot.json là số lõi vật lý của chính máy này; khi đổi máy
cần cập nhật cấu hình và đo lại toàn bộ, không trộn số liệu máy khác.

Mỗi cấu hình có 1 warmup ở tiến trình riêng và 5 mẫu đo; tất cả 90 dòng valid=1,
repeat đúng 1..5 và actual_threads bằng requested_threads. Đã kiểm tra độc lập
số mẫu, median,min,max từ CSV gốc. Tham chiếu và xuất CSV nằm ngoài total_s theo
quy ước đo. Không dùng dữ liệu cũ trong results/verification cho bộ này.

Trước phép đo: cắm sạc, pin 93%, battery saver tắt; chọn High performance và
khôi phục Balanced khi hoàn tất. Không chủ động chạy build/test song song với
runner. Không tự đóng ứng dụng của người dùng; chưa xác nhận mọi ứng dụng nền
nặng đã được đóng. Cần người đo xác nhận điều kiện này trước khi dùng bộ số liệu
làm kết quả chính thức; nếu máy đang có tác vụ nặng, đo lại với output mới.

GCC 15.2.0, CMake Release -O3 -DNDEBUG -fopenmp; chi tiết môi trường và runtime
ở file .environment.json. Speedup/efficiency được bổ sung bên dưới; đánh giá
băng thông/Amdahl được trình bày trong phần đánh giá bên dưới.

## Tái lập trên máy này

```powershell
python scripts/run_benchmarks.py --config configs/dot.json --exe build/verification/dot_bench.exe --output results/dot/dot_new_raw.csv --build-flags="CMake Release: -O3 -DNDEBUG -fopenmp"
python scripts/summarize.py results/dot/dot_new_raw.csv --output results/dot/dot_new_summary.csv
python scripts/plot_timing.py results/dot/dot_new_summary.csv --output results/dot/dot_new_compute.png --metric compute_s
python scripts/plot_timing.py results/dot/dot_new_summary.csv --output results/dot/dot_new_total.png --metric total_s
```

Đảm bảo cắm sạc, chọn chế độ hiệu năng cao, đóng ứng dụng nặng trước khi chạy.
Các lệnh runner không tự đổi nguồn. Có thể thay đường dẫn binary bằng build Release
của bạn; xác nhận lại compiler và flags. Output cũ không bị ghi đè.

## Speedup và efficiency

- dot_scaling.csv: 15 cấu hình omp (3 kích thước × 5 mức thread), ghép mốc seq
  cùng kích thước, seed, block, SIMD và build_id. Mỗi phương án và mốc có 5 mẫu.
- dot_scaling_dot_omp.png: 4 ô speedup/efficiency theo compute_s và total_s;
  trục ngang là số luồng thực tế, có đường lý tưởng và nguồn dot_raw.csv.
- Công thức: speedup = median(seq)/median(omp); efficiency = speedup/actual_threads.
  Các cột speedup_vs_1thread_* là so với chính omp 1 luồng, không thay thế mốc seq.

Kiểm tra mốc 1 luồng, lấy trực tiếp từ dot_scaling.csv:

| N | Speedup compute | Speedup total |
| --- | ---: | ---: |
| 65536 | 0.628920 | 0.932738 |
| 1048576 | 1.206304 | 1.013463 |
| 16777216 | 0.980623 | 0.978752 |

Không thể kết luận speedup 1 luồng đều xấp xỉ 1: ở compute_s, hai kích thước nhỏ
lệch rõ. Với một luồng, efficiency bằng speedup, nên giá trị 1.206304 cũng
không có nghĩa hiệu suất phần cứng vượt 100%; đó là tỷ số thời gian giữa hai
triển khai và có thể chịu tác động của tối ưu mã, chi phí OpenMP và dao động máy.
Chưa thí nghiệm cô lập nguyên nhân; không sửa số đo để ép về 1. Cần xem độ phân
tán trong dot_summary.csv và điều kiện ứng dụng nền nêu ở trên trước khi kết luận.

Ngày 17/12/2026: đã tính lại độc lập median từ toàn bộ 90 mẫu, kiểm tra mọi
speedup/efficiency compute/total trong 15 dòng với sai số làm tròn CSV; tất cả khớp.
20 bài kiểm thử hiện có của scripts/scaling.py đạt. Không sửa raw CSV, summary
hoặc script scaling của thành viên khác.

Lệnh tái lập (chọn tên output mới vì script không ghi đè file):

```powershell
python scripts/scaling.py results/dot/dot_raw.csv --output results/dot/dot_scaling_new.csv --plot-dir results/dot
```

Ảnh sinh ra có tên dot_scaling_new_dot_omp.png. Dữ liệu đầu vào là CSV gốc,
không phải dot_summary.csv. Tính scaling kế thừa giới hạn chất lượng dữ liệu đo,
không thay thế việc xác nhận điều kiện chạy chính thức.

## Ảnh tách thời gian

`dot_stacked.png` lấy trực tiếp median init_s, compute_s, io_s trong
dot_summary.csv, có dấu đen chỉ median total_s. Chênh lệch tương đối lớn nhất
giữa tổng ba median và median total_s là khoảng 5.78%. Không ép các thành phần
khớp tổng vì median không có tính cộng và phạm vi tổng có overhead đồng hồ.
I/O bằng 0 theo thiết kế bài đo; thành phần này vẫn xuất hiện trong chú giải.

```powershell
python scripts/plot_timing.py results/dot/dot_summary.csv --output results/dot/dot_stacked_new.png --mode stacked
```

Ảnh được dùng cùng bảng số liệu trong phần đánh giá bên dưới.


## Đánh giá kết quả tích vô hướng

### Nguồn và cách đọc

Bảng dưới lấy trực tiếp [dot_summary.csv](dot_summary.csv), đơn vị **ms**,
đổi từ giây bằng nhân 1000, định dạng `median [min; max]`. Mỗi hàng có 5 mẫu,
được truy về [dot_raw.csv](dot_raw.csv) bằng algorithm,N,seed=42,block=0,
requested_threads=actual_threads,simd=default và build_id=5ff89f2247bc5327.
Không gộp dữ liệu verification hoặc dữ liệu máy của thành viên khác.

| N | Phiên bản | Luồng thực tế | Init: median [min; max] (ms) | Compute: median [min; max] (ms) | Total: median [min; max] (ms) |
| ---: | --- | ---: | ---: | ---: | ---: |
| 65536 | seq | 1 | 0.5586 [0.5494; 0.6631] | 0.0361 [0.0350; 0.0518] | 0.5949 [0.5849; 0.7151] |
| 65536 | omp | 1 | 0.5802 [0.5520; 0.8351] | 0.0574 [0.0523; 0.4527] | 0.6378 [0.6047; 1.2880] |
| 65536 | omp | 2 | 0.6503 [0.5506; 0.8250] | 1.1702 [0.8458; 1.3395] | 1.7211 [1.4011; 2.0931] |
| 65536 | omp | 4 | 0.5647 [0.5538; 0.6474] | 0.8093 [0.7098; 0.8981] | 1.3741 [1.3040; 1.4805] |
| 65536 | omp | 8 | 0.5717 [0.5555; 0.9685] | 0.9697 [0.8932; 1.3241] | 1.5662 [1.4559; 2.2926] |
| 65536 | omp | 10 | 0.5597 [0.5518; 0.7530] | 1.4552 [1.0832; 1.6144] | 2.0149 [1.6396; 2.3677] |
| 1048576 | seq | 1 | 7.6427 [7.1160; 8.4011] | 1.3700 [0.9484; 1.9827] | 9.3421 [8.3559; 9.9877] |
| 1048576 | omp | 1 | 7.9247 [7.4176; 9.5242] | 1.1357 [0.9658; 4.2106] | 9.2180 [8.3902; 12.1355] |
| 1048576 | omp | 2 | 8.5870 [7.1597; 9.8588] | 2.3768 [1.8436; 3.4427] | 10.4307 [9.5367; 12.5084] |
| 1048576 | omp | 4 | 8.1416 [7.3360; 9.2248] | 2.4196 [1.9823; 2.8631] | 10.1276 [9.7324; 12.0679] |
| 1048576 | omp | 8 | 8.0519 [7.1032; 8.0926] | 2.4955 [2.0421; 3.2120] | 10.1659 [9.5989; 11.2642] |
| 1048576 | omp | 10 | 7.9588 [7.1641; 8.6958] | 2.9599 [2.5271; 3.8037] | 11.1554 [10.1242; 12.0579] |
| 16777216 | seq | 1 | 124.0821 [121.9222; 131.0272] | 21.2902 [18.0921; 22.8611] | 146.9433 [141.9257; 150.5500] |
| 16777216 | omp | 1 | 127.7909 [124.4080; 138.7105] | 21.7109 [18.5774; 25.8141] | 150.1334 [144.5194; 160.4217] |
| 16777216 | omp | 2 | 128.9544 [124.1727; 131.3913] | 20.5162 [16.4343; 23.2108] | 149.2774 [141.3567; 154.6022] |
| 16777216 | omp | 4 | 130.7116 [126.2182; 137.4103] | 19.1649 [17.7393; 22.9745] | 149.8767 [143.9576; 160.3850] |
| 16777216 | omp | 8 | 124.9821 [124.6748; 128.1138] | 20.2579 [18.9240; 20.7502] | 145.7325 [144.3876; 147.5739] |
| 16777216 | omp | 10 | 137.0997 [124.4022; 247.7538] | 19.5026 [18.2465; 34.0377] | 159.0842 [142.6488; 281.7917] |

I/O median=min=max=0 cho mọi hàng trong dot_summary.csv: bài đo sinh dữ liệu
trong RAM và không tính việc in CSV là I/O trong vùng đo. min–max thể hiện độ
phân tán quan sát được của 5 lần chạy, không phải khoảng tin cậy thống kê.

### Biểu đồ và môi trường

![Thời gian tính toán](dot_compute.png)

![Tổng thời gian](dot_total.png)

![Tách thời gian khởi tạo, tính toán và I/O](dot_stacked.png)

![Speedup và efficiency theo compute và total](dot_scaling_dot_omp.png)

Nguồn môi trường duy nhất: [dot_raw.environment.json](dot_raw.environment.json),
phép đo ngày 16/12/2026. CPU 12th Gen Intel Core i5-1235U, 10 lõi vật lý (2P/8E),
12 luồng logic; RAM hệ điều hành sử dụng được 16.849.256.448 byte (khoảng 15,69 GiB).
Windows 11 build 22631, GCC 15.2.0, Release -O3 -DNDEBUG -fopenmp. Probe compiler
báo _OPENMP=201511; libgomp không có version resource, SHA256 và đường dẫn nằm
trong metadata. Probe không trích macro compile-time từ binary benchmark.
Lúc bắt đầu đo máy cắm sạc, pin 93%, battery saver tắt, power scheme High performance.
Biến OMP trong metadata rỗng; chưa cố định affinity. Các giới hạn ứng dụng nền
đã nêu đầu tài liệu vẫn áp dụng cho toàn bộ nhận xét dưới đây.

### Kích thước nhỏ và chi phí OpenMP

N=65536: seq compute median 0,0361 ms, omp 1 là 0,0574 ms và omp 2 là
1,1702 ms (bảng trên). Các cấu hình nhiều luồng đều chậm hơn seq trong bộ đo.
Mỗi mẫu tạo tiến trình riêng và compute gồm lần vào parallel, đồng bộ và reduction;
khối lượng phép nhân/cộng nhỏ khiến các chi phí này có thể chiếm tỷ trọng lớn.
Đây là cách giải thích phù hợp với cấu trúc mã, chưa phải phép đo riêng chi phí
khởi tạo thread. Không kết luận mọi OpenMP đều chậm ở kích thước nhỏ trên mọi máy.

N=1048576: omp 1 có speedup compute 1,2063 nhưng từ 2 luồng trở lên đều dưới 1;
ở một luồng đây chỉ là tỷ số thời gian hai triển khai, không phải bằng chứng
siêu tuyến tính do thêm lõi. Omp 1 compute dao động 0,9658–4,2106 ms, nên không
quy toàn bộ khác biệt cho một tối ưu hoặc một cơ chế phần cứng duy nhất.

### Kích thước lớn và băng thông bộ nhớ

N=16777216: hai vector double chứa tổng 268.435.456 byte (256 MiB).
Mỗi phần tử cần đọc 16 byte và thực hiện khoảng 2 phép toán dấu phẩy động,
cho cường độ số học lý tưởng khoảng 0,125 FLOP/byte theo dữ liệu đầu vào.
Truy cập liên tiếp có lợi cho cache/prefetch nhưng việc tăng luồng phải chia sẻ
đường truyền dữ liệu của hệ thống; đây là lý do cần xem giới hạn băng thông.

Từ bảng thời gian và công thức 16N/median(compute_s), tốc độ đọc **hiệu dụng**
là khoảng 12,61 GB/s cho seq và 14,01 GB/s cho omp 4. Đây không phải băng thông
DRAM đo bằng bộ đếm phần cứng: cache, reduction và overhead đều ảnh hưởng tỷ số.
Bộ đo chưa có counter hoặc benchmark băng thông độc lập, nên chưa chứng minh
băng thông DRAM đã bão hòa.

Omp 4 có compute median 19,1649 ms so với seq 21,2902 ms, speedup 1,1109 và
efficiency 0,2777; omp 10 có speedup 1,0917 và efficiency 0,1092
([dot_scaling.csv](dot_scaling.csv), N=16777216). Khoảng compute của seq
18,0921–22,8611 ms và omp 4 17,7393–22,9745 ms chồng lấn rõ; chênh lệch median
chưa đủ để tuyên bố hơn hẳn về mặt thống kê. Không thấy tăng tốc gần tuyến tính.

### Tổng thời gian và định luật Amdahl

Khởi tạo vector hiện chạy tuần tự. Với seq ở N lớn nhất, tỷ số
median(init_s)/median(total_s)=0,1240821/0,1469433≈84,44%.
Nếu minh họa Amdahl bằng cách giữ nguyên init và giả sử compute có thể tiến về 0,
giới hạn tăng tốc toàn chương trình theo các median này chỉ khoảng
0,1469433/0,1240821≈1,1842. Đây là ước lượng minh họa, không phải fitted serial
fraction hoặc giới hạn phần cứng được đo: median không có tính cộng và init
thực tế cũng dao động giữa các cấu hình.

Thực nghiệm phản ánh khác biệt compute/total: omp 4 speedup compute 1,1109
nhưng total 0,9804; omp 8 có total median tốt nhất 145,7325 ms, speedup total
1,0083 so với seq 146,9433 ms. Lợi ích tổng thể trong bộ số liệu này rất nhỏ.
Cột chồng cho thấy khởi tạo chiếm phần lớn thời gian ở N lớn; I/O=0. Tổng median
thành phần lệch median total tối đa khoảng 5,78%, đã giữ nguyên và đánh dấu
median tổng trên hình, không sửa cột để ép cộng khớp.

### Lõi P/E và số luồng

10 lõi vật lý có năng lực không đồng nhất. schedule(static) chia công việc gần
đều theo số phần tử, trong khi lõi P/E có thể xử lý với tốc độ khác nhau; luồng
nhanh có thể chờ luồng chậm ở barrier/reduction. Đây là giả thuyết cơ chế có thể
ảnh hưởng kết quả, chưa được cô lập bằng affinity hoặc trace vị trí thread.
Không suy ra 1/2 thread chỉ dùng lõi P, hoặc 8/10 thread chỉ khác nhau vì lõi E.

Ở N lớn nhất, tăng 8 lên 10 thread làm total median từ 145,7325 lên 159,0842 ms;
10 thread có total max 281,7917 ms. Quan sát này cho thấy số luồng lớn nhất
không bảo đảm tổng thời gian tốt nhất, nhưng không xác định riêng tác động P/E,
siêu phân luồng, xung nhịp hay ứng dụng nền. Chưa đo mức 12 luồng logic trong bộ này.

### Kết luận trong phạm vi bộ đo

Với N nhỏ, seq phù hợp hơn các cấu hình nhiều luồng đã thử. Với N lớn, omp 4
có median compute tốt nhất trong các mức đo, còn omp 8 có median total tốt nhất;
hiệu quả tổng thể thấp và khoảng min–max cho thấy dao động cần được tính đến.
Giữ nguyên số liệu chậm hơn hoặc speedup 1 luồng lệch 1. Để kết luận chắc hơn,
cần xác nhận đóng ứng dụng nặng, đo lại độc lập và khảo sát affinity/counter
bộ nhớ; không ghép các lần chạy khác môi trường vào một bảng hiện tại.

Thiết kế và lý do chia việc được mô tả trong [PCAM tích vô hướng](../../docs/pcam.md).
