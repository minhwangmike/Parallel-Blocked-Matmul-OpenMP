# Thiết kế PCAM

## Tích vô hướng

Đầu vào là hai vector double cùng độ dài N; kết quả là
`s = Σ a[i] × b[i]`. Thiết kế dưới đây mô tả đúng triển khai
[`dot_omp`](../src/dot_product.cpp), không giả định GPU hoặc bộ nhớ phân tán.
Hai vector khác độ dài hoặc số luồng không dương bị từ chối trước vùng song song.
N=0 có kết quả 0.

### Partitioning — phân chia

Chia miền chỉ số [0,N) thành các phần độc lập. Tác vụ nguyên thủy tại i đọc
a[i],b[i], tính tích và cộng vào tổng của luồng sở hữu i. Mỗi chỉ số được xử lý
một lần. Có N phép nhân và xấp xỉ N phép cộng; dữ liệu đầu vào được lưu liên tiếp.
Không chia thành N tác vụ OpenMP riêng vì mỗi tích quá nhỏ để bù chi phí quản lý.

### Communication — trao đổi và đồng bộ

A và B là dữ liệu chung chỉ đọc. `reduction(+:sum)` tạo tổng riêng cho các luồng
rồi gộp thành kết quả; không có cập nhật tổng chung chưa được bảo vệ trong vòng lặp.
Luồng master lấy `omp_get_num_threads()` trong vùng parallel bằng `master`, không
cần barrier ngay sau đó vì luồng khác không đọc biến này trong vùng. Vòng for dùng
`nowait` để bỏ barrier lặp dư; barrier cuối vùng parallel vẫn bảo đảm reduction
hoàn tất. Kết quả và số luồng chỉ được dùng sau khi vùng song song kết thúc.

Không có truyền thông MPI, lock tự quản lý hay yêu cầu thứ tự cập nhật giữa các i.
Thứ tự reduction không nhất thiết giống tuần tự nên tổng double có thể khác bit.
Test dùng sai số tuyệt đối + tương đối, không yêu cầu bằng bit. Không khẳng định
runtime gộp theo cây hay có chi phí O(log p), vì cách gộp do triển khai OpenMP quyết định.

### Agglomeration — gom việc

Gom nhiều chỉ số liên tiếp cho mỗi luồng bằng `omp for schedule(static)` không
chỉ định chunk size. Chi phí mỗi chỉ số gần như đồng đều, nên lịch tĩnh có chi
phí điều phối thấp và giữ truy cập liên tiếp. Cách chia ranh giới cụ thể do
runtime quyết định; không mặc định i/p hoặc một công thức ranh giới riêng.
Mỗi luồng nhận cỡ N/p phần tử, có thể rỗng khi N<p. Bộ nhớ chính là 2N double,
tức 16N byte; reduction cần cỡ p tổng riêng, không tạo bản sao vector cho từng luồng.

### Mapping — ánh xạ

`num_threads(requested_threads)` đề nghị số luồng; nhóm luồng thực tế được ghi
trong `DotResult.threads` và CSV. `dot_bench` tắt dynamic bằng omp_set_dynamic(0),
nhưng giới hạn môi trường vẫn có thể làm số luồng thực tế nhỏ hơn yêu cầu.
Các mức đo 1,2,4,8,10 lấy từ máy i5-1235U có 10 lõi vật lý và 12 luồng logic.
Thread OpenMP không tương đương một lõi vật lý cố định; việc ánh xạ lên lõi P/E,
di chuyển thread và xung nhịp do runtime/hệ điều hành quản lý. Chưa đặt affinity,
OMP_PLACES hoặc OMP_PROC_BIND; vì vậy không suy ra 2 thread chắc chắn chạy trên 2 lõi P.

Chọn số luồng từ dữ liệu đo, không mặc định nhiều nhất là tốt nhất. Bộ hiện tại
cho thấy N nhỏ có thể dùng seq; với N lớn, omp 4 có median compute tốt nhất trong
các mức đã thử nhưng khoảng thời gian chồng lấn, còn total tốt nhất ở omp 8.
Đây là nhận xét của một máy/bộ đo, chưa đủ để đặt ngưỡng tự động cho mọi máy.

## Kiểm chứng và liên kết

- [Test vector và generator](../tests/test_dot_product.cpp): ca tính tay, âm,
  zero, lẻ, rỗng, sai độ dài, nhiều mức thread và tham chiếu long double.
- [Chương trình đo](../apps/dot_bench.cpp): init/compute/total tách biệt;
  kiểm tra tham chiếu và xuất CSV ngoài vùng đo.
- [Kết quả và đánh giá](../results/dot/README.md): bảng median/min–max,
  speedup/efficiency và giới hạn phép đo. Bộ này đo với mã đồng bộ cũ
  (`single` và barrier cuối `for`).
- [Đối chứng sau tối ưu đồng bộ](../results/dot_recheck/README.md): số đo với
  mã `master` + `nowait` mô tả ở trên.

Tài liệu này chỉ bổ sung thiết kế tích vô hướng; phần thiết kế ma trận do các
thành viên phụ trách ma trận tiếp tục ghép vào cùng tài liệu.
