# Kết quả chạy kiểm chứng

- dot_raw.csv: 60 mẫu, ba độ dài 65536/1048576/16777216, seq và omp 1/2/4 thread.
- dot_summary.csv và dot_timing.png: 12 cấu hình với median và min–max.
- matrix_smoke_raw.csv: 120 mẫu, 24 cấu hình cho 17/33/65, block 8; ijk/ikj,
  blocked off/on và rows/tiles 1/2 thread.
- matrix_smoke_summary.csv và matrix_smoke_timing.png: thống kê và hình từ số đo thật.
- Các file .environment.json ghi compiler, build flags, SHA256 binary và môi trường.

Mỗi cấu hình có 5 mẫu đo; warmup không xuất vào CSV. Đây là số liệu chạy kiểm chứng,
đặc biệt ma trận nhỏ chỉ để kiểm tra quy trình. Cần bổ sung RAM/lõi vật lý trong
metadata trước khi sử dụng cho báo cáo chính thức. Không ghi đè các file này;
chọn output mới khi đo lại. Build/CTest và lệnh chạy xem README.md ở gốc.
