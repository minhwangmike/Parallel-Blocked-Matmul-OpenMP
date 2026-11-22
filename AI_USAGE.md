# Nhật ký sử dụng AI

Ngày: 22/11/2026 (Asia/Saigon). Công cụ: OpenAI Codex.
Prompt chính: “rồi đấy, làm những công việc của Giang”, theo phân công README.
Mục đích: hỗ trợ triển khai tích vô hướng và hạ tầng benchmark phần Giang.
Kết quả tiếp nhận: mã C++/Python, CMake, cấu hình, tài liệu và script PowerShell
liệt kê trong CONTRIBUTIONS.md. Không triển khai thuật toán ma trận của hai bạn khác.

Cách kiểm chứng: GCC biên dịch với cảnh báo; chạy test tính tay và long-double
reference, input sai, dữ liệu rỗng/âm/ngẫu nhiên, chạy seq/omp thực tế. Runner chạy
60 mẫu và summarize tính 12 nhóm từ CSV. Số liệu do chương trình chạy trên máy
tạo ra, không do AI đặt. Không có đoạn mã ngoài được chép vào dự án.

Hạn chế: CMake chưa chạy; thông tin RAM/lõi vật lý còn phải bổ sung. Sinh viên
cần tự rà soát, chạy lại và bảo vệ mã; nhật ký này ghi sự hỗ trợ của AI, không
thay thế việc hiểu mã hoặc lịch sử commit cá nhân.
