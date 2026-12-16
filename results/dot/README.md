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
ở file .environment.json. Bộ này chưa tính speedup/efficiency hay đánh giá
băng thông/Amdahl; đó là bước phân tích tiếp theo.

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
