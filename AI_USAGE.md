# Nhật ký sử dụng AI

## 07/12/2026 — M01, giao diện nhân ma trận và kiểm tra OpenMP

- Công cụ và yêu cầu chính: OpenAI Codex, “Làm M01 cho mình nhé”.
- Mục đích: chuẩn bị khai báo hai hàm OpenMP và viết bài kiểm tra số luồng thực tế.
- Phần do AI soạn: `include/matmul_omp.hpp` và `tests/test_openmp.cpp`. Thứ tự A, B, C, m, k, n và kích thước tile dựa trên giao diện tuần tự của nhóm. Hai hàm trả số luồng thực tế để phần benchmark có thể ghi vào CSV.
- Kiểm chứng do Codex thực hiện: biên dịch bằng MinGW-w64 g++ 12.1 với C++17, `-O2 -Wall -Wextra -Werror -fopenmp`. Runtime mặc định của máy gặp lỗi heap khi vào vùng song song. Với `libgomp-1.dll` từ gói MSYS2 `mingw-w64-x86_64-libgomp-16.2.0-7` đặt cạnh tệp chạy, số luồng yêu cầu/thực tế lần lượt là 1/1, 2/2 và 4/4.
- Rà soát mã: chỉ luồng chính của nhóm ghi biến đếm, sau đó chương trình đọc biến khi cả nhóm đã thoát vùng song song. Bài thử không cấp phát bộ nhớ thủ công và chưa thực hiện phép nhân ma trận. Thành viên phụ trách sẽ ghi nhận việc tự chạy và rà soát sau khi thực hiện.
