# Dữ liệu sinh nhỏ — G05

Ví dụ `parallel::generate_vector(3,42)`:

| Chỉ số | Giá trị double |
| --- | --- |
| 0 | 0.75515553295453897 |
| 1 | 0.63903139385469743 |
| 2 | 0.7521452007480266 |

`generate_matrix(1,3,42)` trả cùng vector, lưu theo hàng.
Cùng kích thước/seed tạo lại cùng dữ liệu; thuật toán dùng mt19937_64 và ánh xạ
53 bit cao sang [0,1). Test sinh dữ liệu nằm trong tests/test_dot_product.cpp.
Các giá trị ví dụ lấy từ binary C++ chạy thực tế, không phải số minh họa đặt tay.
