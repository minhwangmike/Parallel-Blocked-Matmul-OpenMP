# Bộ đo tích vô hướng

Chạy ngày 16/12/2026 trên một máy, binary Release từ main hiện tại.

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
băng thông/Amdahl sẽ thực hiện ở bước phân tích tiếp theo.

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

Ảnh cung cấp cơ sở cho phần đánh giá thời gian, chưa thay thế nhận xét băng thông,
Amdahl hoặc phân tích ảnh hưởng lõi P/E.
