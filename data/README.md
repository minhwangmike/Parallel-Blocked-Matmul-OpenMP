# Dữ liệu đầu vào

Dự án không lưu tệp dữ liệu lớn. Mọi vector và ma trận đầu vào được sinh trong
bộ nhớ bằng [`include/input_generator.hpp`](../include/input_generator.hpp): cùng
kích thước và seed luôn cho cùng dữ liệu, nên mọi lần đo đều tái lập được chỉ từ
tham số `--n`, `--m`, `--k` và `--seed` ghi trong CSV.

## Bộ sinh

- `parallel::generate_vector(n, seed)`: `std::mt19937_64` khởi tạo bằng `seed`,
  lấy 53 bit cao của mỗi số và ánh xạ vào `[0, 1)`.
- `parallel::generate_matrix(rows, cols, seed)`: gọi `generate_vector(rows * cols, seed)`
  và lưu theo hàng.
- `matmul_bench` sinh `A` bằng `--seed` và `B` bằng `--seed + 1`.

Ví dụ `generate_vector(3, 42)` (chạy thực tế, in với 17 chữ số):

| Chỉ số | Giá trị |
| --- | --- |
| 0 | 0.75515553295453897 |
| 1 | 0.63903139385469743 |
| 2 | 0.7521452007480266 |

`generate_matrix(1, 3, 42)` trả về đúng ba giá trị trên.

## Dữ liệu mẫu nhỏ cho kiểm thử

- [`tests/matrix_cases.hpp`](../tests/matrix_cases.hpp): các ca nhân ma trận nhỏ
  có đáp án tính tay (1×1, vuông, chữ nhật, nhân với ma trận đơn vị), dùng chung
  cho bản tuần tự và song song.
- [`tests/test_dot_product.cpp`](../tests/test_dot_product.cpp): ca tích vô hướng
  có đáp án biết trước và kiểm tra tính tất định của bộ sinh.
- [`configs/smoke.json`](../configs/smoke.json): bộ đo nhỏ chạy trong vài giây để
  kiểm tra trọn quy trình đo, thống kê và vẽ ảnh.
