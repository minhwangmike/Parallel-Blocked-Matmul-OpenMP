# Quy ước benchmark – phần Giang

## Giao diện bàn giao

C++17, OpenMP, namespace `parallel`. `dot_seq(a,b)` trả double;
`dot_omp(a,b,p)` trả `{value, threads}` với số luồng thực tế lấy trong vùng parallel.
Vector khác độ dài hoặc p < 1 gây invalid_argument; vector rỗng trả 0.
`generate_vector(n,seed)` sinh double [0,1); `generate_matrix(rows,cols,seed)`
trả vector liên tiếp theo hàng. Minh và Hoàng Anh có thể dùng chung Timer,
parse_unsigned và bộ sinh dữ liệu; giao diện ma trận do hai bạn quyết định.

CLI: `dot_bench seq|omp N threads seed`. Bản seq yêu cầu threads=1.
stdout chỉ có header CSV và một dòng; lỗi ra stderr, exit code khác 0.
CSV: algorithm,n,seed,requested_threads,actual_threads,init_s,compute_s,io_s,total_s,
result,reference,abs_error,valid. Runner thêm repeat (bắt đầu từ 1).

## PCAM cho tích vô hướng

- Partitioning: mỗi tác vụ tính a[i]*b[i].
- Communication: các tổng cục bộ được gộp bằng reduction cộng.
- Agglomeration: gom các chỉ số liên tiếp thành dải để giảm chi phí quản lý.
- Mapping: OpenMP for schedule(static) phân dải cho các luồng; đầu vào chỉ đọc,
  tổng là biến reduction nên không có cập nhật chung chưa đồng bộ.
  Không có khóa tự quản lý hay cấp phát bên trong vòng lặp.

## Phạm vi thời gian

steady_clock đo giây. init_s bao gồm cấp phát và sinh hai vector; compute_s
bao gồm lời gọi thuật toán, tạo nhóm luồng và reduction. total_s đo từ trước
khởi tạo đến sau tính toán, có chi phí điều phối nhỏ. io_s=0 vì không đọc file
trong vùng đo. Kiểm tra tham chiếu long double và in CSV nằm ngoài total_s;
total_s không phải thời gian tồn tại của tiến trình. Dùng compute_s để so thuật toán.

Mỗi mẫu chạy một tiến trình mới. Warmup trong runner cũng là tiến trình riêng,
chỉ làm nóng môi trường máy/cache hệ thống, không loại chi phí tạo nhóm luồng
trong mẫu. Trộn thứ tự các mẫu bằng seed cố định. Không dùng -ffast-math.
Không chạy tác vụ nặng khác đồng thời; dùng cùng máy, nguồn điện và compiler.

## Độ đúng và sai số

Tham chiếu tích lũy long double, phép nhân cũng được nâng kiểu trước khi tính.
Chấp nhận abs_error <= 1e-9 * max(1,abs(reference)); ngưỡng dành cho dữ liệu
không âm [0,1) do bộ sinh tạo ra. Đổi dữ liệu có triệt tiêu mạnh cần xem lại ngưỡng.
Reduction có thể thay thứ tự cộng nên không yêu cầu bằng bit với tuần tự.

## Thí nghiệm và thống kê

configs/dot.json: N=100000,1000000,10000000; 1,2,4 luồng; 5 lần/cấu hình,
1 warmup. Hai vector double tại N lớn nhất chiếm khoảng 160 MB (chưa gồm overhead).
Điều chỉnh N theo RAM và số luồng theo CPU. Runner ghi từng mẫu ngay khi hoàn tất,
không ghi đè file cũ, dừng nếu chương trình thất bại hoặc valid khác 1.
summarize nhóm theo thuật toán,N,seed,số luồng yêu cầu/thực tế; xuất median,min,max
cho từng phạm vi thời gian. Nhóm thiếu 5 mẫu phải chạy lại trước khi báo cáo.

Speedup = median compute tuần tự / median compute song song cùng N,seed;
efficiency = speedup / số luồng thực tế. Script scaling.py thuộc Minh, chưa triển khai.
Không kết luận có speedup chỉ từ số luồng hoặc một lần chạy.

Runner ghi OS, CPU, số CPU logic, compiler, flags do người chạy khai báo và biến OMP
vào file .environment.json. Người chạy phải bổ sung RAM, số lõi vật lý và xác nhận
flags đúng với binary. Các file giang_dot_* là số đo thực, không phải số liệu minh họa.

## Trạng thái kiểm chứng

GCC 15.2.0, -std=c++17 -O3 -Wall -Wextra -Wpedantic -fopenmp đã build thành công.
Các test tính tay, rỗng, âm, zero, sai độ dài, số luồng sai và dữ liệu ngẫu nhiên
100003 phần tử đã chạy qua. 60 mẫu thực tế đã được thu và tổng hợp thành 12 nhóm.
CMake chưa chạy vì máy chưa có cmake trong PATH. Truy vấn RAM/lõi vật lý bằng CIM
bị hệ điều hành từ chối; cần bổ sung hai thông tin này trước khi nộp báo cáo.
