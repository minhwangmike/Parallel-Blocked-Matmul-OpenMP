# Kết quả kiểm chứng công cụ

Thư mục verification chứa số liệu chạy thực tế ngày 14/12/2026:

- dot_raw.csv: 60 mẫu, 12 cấu hình với n=65536/1048576/16777216; seq và omp 1/2/4 thread.
- matrix_raw.csv: 135 mẫu, 27 cấu hình, n=17/33/65, block=8; ijk,ikj,blocked default/off/on,rows,tiles.
- Các file *_summary.csv: số mẫu, median,min,max theo từng cấu hình.
- Các file *_timing.png: điểm median và khoảng min–max từ CSV tổng hợp.
- Các file .environment.json: cấu hình, build flags, hash binary, compiler và môi trường.

Mỗi cấu hình có 5 mẫu; warmup không ghi vào CSV. Ma trận nhỏ chỉ dùng kiểm chứng
quy trình. Cần ghi thêm RAM và số lõi vật lý trước khi dùng cho báo cáo chính thức.
Không ghi đè số đo; chọn output mới khi chạy lại. Xem README.md gốc để tái lập.

Thư mục m09 chứa lần chạy thử tích hợp ngày 16/12/2026 cho hai bản OpenMP (CSV gốc, tổng hợp, scaling và biểu đồ); xem results/m09/README.md.

Thư mục matmul_omp chứa bộ đo chính thức ngày 17/12/2026 cho hai bản OpenMP rows và tiles (128 đến 2048, 1 đến 16 luồng, mốc blocked); xem results/matmul_omp/README.md, gồm speedup, so sánh rows và tiles, ảnh tách thời gian và bài đánh giá. Số liệu trong m09 chỉ còn giá trị kiểm chứng quy trình.

Thư mục matmul_seq chứa bộ đo chính thức ngày 17/12/2026 cho ba study ma trận tuần tự (`loop_order`, `block_sweep`, `simd_pair`; kích thước 256, 1024, 2048; 135 mẫu), lần đo lại riêng `ijk` ở `n = 2048` (`ijk_2048_*`; 5 mẫu), các bảng/biểu đồ speedup tuần tự (`*_speedup.csv`), biểu đồ tách thời gian (`*_stacked.png`) và bài đánh giá chi tiết; xem results/matmul_seq/README.md.
