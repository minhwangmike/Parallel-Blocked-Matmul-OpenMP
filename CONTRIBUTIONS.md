# Bàn giao tích hợp build của Giang

Hoàn thiện CMake cho thư viện và chương trình vector, ma trận tuần tự/song song;
liên kết OpenMP và đăng ký CTest. Bổ sung smoke test CLI ma trận chữ nhật,
hai chế độ SIMD và hai cách phân hoạch song song. Giữ nguyên mã C++ của nhóm.

Theo yêu cầu người dùng, công cụ chạy lặp, thống kê, biểu đồ và số đo đã thêm
ở commit trước được gỡ khỏi phiên bản hiện tại. Lịch sử commit được giữ lại.
Codex hỗ trợ tích hợp và kiểm chứng; xem nhật ký AI_USAGE.md.

## Bổ sung công cụ thí nghiệm — Giang

Ngày 14/12/2026: cập nhật từ main mới nhất trước khi bổ sung runner chung,
cấu hình vector/ma trận nhỏ, kiểm tra CSV, metadata build, thống kê median/min/max,
biểu đồ thời gian và kiểm thử Python. Giữ nguyên nguồn C++, CMake, runner ma trận
và script scaling của các thành viên khác. Số đo kiểm chứng trong results/verification.
Nhánh giang/experiment-tools chờ người dùng review, tự commit và push.
