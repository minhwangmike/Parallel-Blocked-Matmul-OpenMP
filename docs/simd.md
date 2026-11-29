# Khảo Sát SIMD trong Nhân Ma Trận Tuần Tự

## 1. SIMD là gì?
SIMD (Single Instruction, Multiple Data) là kỹ thuật phần cứng cho phép CPU thực hiện cùng một phép tính trên nhiều phần tử dữ liệu cùng lúc chỉ với một lệnh máy duy nhất (ví dụ AVX2 xử lý cùng lúc 4 số `double` 64-bit trong thanh ghi 256-bit).

## 2. Auto-vectorization
| Cờ biên dịch | Tối ưu SIMD |
|---|---|
| `-O2` | Tối ưu cơ bản |
| `-O3` | Tự động vector hóa vòng lặp (Auto-vectorization) |
| `-O3 -march=native -mavx2` | Tối ưu hóa sâu cho CPU hiện tại, dùng AVX2 |

## 3. Tại sao ikj nhanh hơn ijk?
- `ijk`: Duyệt cột ma trận B, bộ nhớ nhảy bước (stride access) gây Cache Miss, không nạp SIMD liên tục được.
- `ikj`: Duyệt hàng liên tục (contiguous memory), CPU nạp thẳng 4 số liên tiếp vào thanh ghi AVX2 để nhân cộng song song.