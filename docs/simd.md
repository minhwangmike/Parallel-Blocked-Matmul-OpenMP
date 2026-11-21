# Khảo Sát SIMD trong Nhân Ma Trận Tuần Tự

## 1. SIMD là gì?

**SIMD** (Single Instruction, Multiple Data) là kỹ thuật ở cấp phần cứng cho phép CPU thực hiện cùng một phép tính trên nhiều phần tử dữ liệu cùng lúc chỉ với **một lệnh máy duy nhất**.

- **Không dùng SIMD (vô hướng - scalar):**
  - Cần 4 chu kỳ lệnh riêng lẻ để cộng 4 cặp số `double`.
- **Dùng SIMD (AVX2 - 256-bit):**
  - Thanh ghi SIMD chứa được 4 số `double` (64-bit × 4 = 256-bit).
  - CPU cộng cả 4 cặp số chỉ trong 1 chu kỳ lệnh → Về mặt lý thuyết tăng tốc lên đến 4 lần.

---

## 2. Auto-vectorization của Trình biên dịch (GCC/Clang)

Trình biên dịch hiện đại có khả năng tự phát hiện vòng lặp độc lập dữ liệu để sinh mã SIMD tự động.

| Cờ biên dịch | Mức độ tối ưu SIMD |
|-------------|---------------------|
| `-O2` | Bật tối ưu hóa cơ bản, chưa bật mạnh auto-vectorization. |
| `-O3` | Bật tính năng tự động vector hóa các vòng lặp phù hợp. |
| `-O3 -march=native -mavx2` | Tối ưu hóa sâu nhất cho vi kiến trúc CPU máy đang chạy, bắt buộc sinh lệnh AVX2. |

---

## 3. Tại sao `ikj` tận dụng SIMD tốt hơn `ijk`?

- **Thuật toán `ijk`:** Vòng lặp trong cùng nhảy bước qua các hàng của ma trận `B` (`B[p][j]`), tức là truy cập theo cột (bước nhảy lớn). Kiểu truy cập này không liên tục (stride access) khiến bộ nạp vector (vector load) hoạt động kém hiệu quả và dễ gây Cache Miss.
- **Thuật toán `ikj`:** Vòng lặp trong cùng duyệt `j` liên tục trên một hàng của `B` và `C`. Vì dữ liệu nằm kề nhau trên bộ nhớ (contiguous memory), trình biên dịch rất dễ dàng gom 4 phần tử liên tiếp nạp vào thanh ghi AVX2 để nhân cộng song song.

---

## 4. Bảng Kết Quả Khảo Sát Thực Nghiệm

*(Dữ liệu sẽ được cập nhật sau khi nhóm chạy thực nghiệm đo thời gian trên máy tính)*

| Kích thước (N) | Thuật toán | Thời gian -O2 (ms) | Thời gian -O3 (ms) | Thời gian -mavx2 (ms) | Hệ số tăng tốc (Speedup) |
|---|---|---|---|---|---|
| 256 | ijk | _ | _ | _ | _ |
| 256 | ikj | _ | _ | _ | _ |
| 256 | tile(64) | _ | _ | _ | _ |
| 512 | ikj | _ | _ | _ | _ |
| 512 | tile(64) | _ | _ | _ | _ |