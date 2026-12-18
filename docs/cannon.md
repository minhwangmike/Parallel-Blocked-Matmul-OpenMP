# Thuật toán Cannon và quan hệ với cách chia ô 2D

Tài liệu này giải thích thuật toán Cannon cho nhân ma trận trên bộ nhớ phân tán và so sánh với phương án `matmul_tiles` của đồ án. Đồ án **không cài đặt** Cannon: cả nhóm dùng OpenMP trên một máy bộ nhớ chung, còn Cannon cần nhiều tiến trình trao đổi dữ liệu (thường dùng MPI).

## Ý tưởng

Có `p = q × q` tiến trình xếp thành lưới `q × q`. Ma trận `A`, `B`, `C` kích thước `n × n` được chia thành `q × q` khối, mỗi khối `(n/q) × (n/q)`. Tiến trình `P(i, j)` chịu trách nhiệm khối `C(i, j) = Σ_s A(i, s) · B(s, j)` và tại mọi thời điểm chỉ giữ **một** khối `A` và **một** khối `B`.

Để `P(i, j)` lần lượt có đúng cặp `A(i, s)`, `B(s, j)` mà không ai phải giữ cả hàng hay cả cột, Cannon dịch vòng các khối:

1. **Căn chỉnh ban đầu:** dịch hàng khối thứ `i` của `A` sang trái `i` vị trí, dịch cột khối thứ `j` của `B` lên trên `j` vị trí (dịch vòng). Sau bước này `P(i, j)` giữ `A(i, (i + j) mod q)` và `B((i + j) mod q, j)`: hai chỉ số giữa trùng nhau, nên tích của chúng là một số hạng đúng của `C(i, j)`.
2. **Lặp `q` bước:** ở mỗi bước, `P(i, j)` cộng `A_local · B_local` vào `C(i, j)`, rồi gửi khối `A` sang trái một vị trí và khối `B` lên trên một vị trí. Sau bước `s` (đếm từ 0), `P(i, j)` giữ `A(i, (i + j + s) mod q)` và `B((i + j + s) mod q, j)`, nên `q` bước đi qua đủ mọi `s` đúng một lần.

Ví dụ `q = 3`, khối mỗi tiến trình giữ sau bước căn chỉnh (`A` / `B`):

| | Cột 0 | Cột 1 | Cột 2 |
| --- | --- | --- | --- |
| Hàng 0 | `A00` / `B00` | `A01` / `B11` | `A02` / `B22` |
| Hàng 1 | `A11` / `B10` | `A12` / `B21` | `A10` / `B02` |
| Hàng 2 | `A22` / `B20` | `A20` / `B01` | `A21` / `B12` |

Ví dụ `P(1, 2)` giữ `A10` và `B02`, đóng góp `A(1,0) · B(0,2)` vào `C(1,2)`; sau hai lần dịch tiếp theo nó nhận `A11, B12` rồi `A12, B22`.

## Chi phí

- **Bộ nhớ:** mỗi tiến trình giữ 3 khối, tức `3n²/p` số, không nhân bản dữ liệu. Cách đơn giản là gửi cho `P(i, j)` cả hàng khối của `A` và cả cột khối của `B` cần `2n²/q` số mỗi tiến trình.
- **Tính toán:** mỗi tiến trình làm `n³/p` phép nhân–cộng, chia đều.
- **Trao đổi:** mỗi bước, mỗi tiến trình gửi và nhận một khối `A` và một khối `B` (`n²/p` số mỗi khối) với hàng xóm trên lưới. Với `q` bước cộng bước căn chỉnh, lượng dữ liệu gửi mỗi tiến trình vào cỡ `2n²/√p` số, qua cỡ `2√p` lần gửi.

## So sánh với phương án `tiles` của đồ án

| Khía cạnh | Cannon (bộ nhớ phân tán) | `matmul_tiles` (OpenMP, bộ nhớ chung) |
| --- | --- | --- |
| Phân chia `C` | Lưới `q × q` khối, mỗi tiến trình một khối | Lưới tile `B × B`, nhiều tile hơn số luồng, chia tĩnh |
| Ai ghi `C(i, j)` | Đúng một tiến trình | Đúng một luồng |
| Lấy khối `A`, `B` | Nhận qua tin nhắn, dịch vòng giữa hàng xóm | Đọc trực tiếp từ bộ nhớ chung |
| Đồng bộ | Mỗi bước chờ nhận khối từ hàng xóm | Chỉ barrier cuối vòng lặp |
| Bộ nhớ thêm | Bộ đệm nhận cho khối `A`, `B` | Không có |

Hai cách giống nhau ở bước Partitioning: chia theo khối của `C`, mỗi khối do một bên tính trọn qua chiều `k`, nên không cần reduction. Khác biệt nằm ở Communication: trong bộ nhớ chung, mọi luồng đọc được mọi khối `A`, `B`, nên bước dịch vòng không cần thiết và chi phí trao đổi chuyển thành truy cập bộ nhớ đệm cấp 3 và RAM dùng chung (xem [PCAM ma trận](pcam.md)).

Một ý tưởng mượn từ Cannon có thể thử trong OpenMP: cho tile `(r, c)` bắt đầu vòng `k` tại khối `(r + c) mod ⌈k/B⌉` thay vì khối 0, để các luồng không cùng đọc một khối `A`, `B` ở cùng thời điểm. Cách này đổi thứ tự cộng nên kết quả không còn trùng bit với `matmul_tile`; nhóm chưa cài đặt hay đo.
