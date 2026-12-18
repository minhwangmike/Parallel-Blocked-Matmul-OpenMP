# Kết quả đo

Mỗi thư mục là một bộ đo chính thức, chạy trên một máy với một bản build. Thư mục
gồm CSV từng lượt (`*_raw.csv`), thông tin môi trường (`*_raw.environment.json`),
thống kê median/min/max (`*_summary.csv`), speedup và efficiency (`*_scaling.csv`
hoặc `*_speedup.csv`), ảnh và một README có bài đánh giá cùng lệnh tái lập.

| Thư mục | Nội dung | Máy đo |
| --- | --- | --- |
| [dot](dot/README.md) | Tích vô hướng: `N = 2^16, 2^20, 2^24`; seq và OpenMP 1, 2, 4, 8, 10 luồng; 90 mẫu | Intel Core i5-1235U |
| [dot_recheck](dot_recheck/README.md) | Đối chứng tích vô hướng sau khi bỏ barrier dư; đo một lần mỗi tiến trình và gọi lặp trong một tiến trình; 270 mẫu | Intel Core i5-1235U |
| [matmul_seq](matmul_seq/README.md) | Nhân ma trận tuần tự: thứ tự vòng lặp, kích thước block, SIMD; `n = 256, 1024, 2048`; 140 mẫu | Intel Core i9-13900H |
| [matmul_omp](matmul_omp/README.md) | Nhân ma trận song song `rows`, `tiles`: `n = 128` đến `2048`, 1 đến 16 luồng, block 32 và 64; 520 mẫu | Intel Core i7-1260P |

Mọi dòng trong các bộ đo có `valid=1` và mỗi cấu hình đúng 5 mẫu sau warmup. Các công
cụ không ghi đè số liệu cũ: khi chạy lại, đặt tên output mới. Tổng hợp kết quả của cả
ba phần nằm trong [docs/report.md](../docs/report.md).
