# Đối chứng tích vô hướng sau tối ưu đồng bộ

Ngày 18/12/2026. Toàn bộ tệp đã có trong results/dot giữ nguyên (đã đối chiếu SHA256).
Mỗi bộ mới có 90 mẫu valid=1, 18 cấu hình, đúng 5 mẫu/cấu hình và 1 warmup.
N=65536/1048576/16777216, seq và omp 1/2/4/8/10. Các bộ dùng một máy i5-1235U,
GCC 15.2, cắm sạc và High performance trước warmup; Balanced được khôi phục sau đo.
Không đóng ứng dụng người dùng nên chưa chứng nhận không có tác vụ nền nặng.

## Các bộ dữ liệu

- control_repeated_*: đồng bộ cũ (single và barrier cuối for), dùng CLI đo lặp mới.
  Mã đối chứng được chụp từ HEAD trước sửa và lưu control_dot_product.cpp.
- optimized_process_*: đồng bộ mới (master + for nowait), mỗi mẫu một tiến trình;
  cùng cách định nghĩa init/compute/total như bộ cũ results/dot.
- optimized_repeated_*: đồng bộ mới, warmup và lấy mẫu trong cùng tiến trình.

Mỗi tiền tố có raw.csv, raw.environment.json, summary.csv, scaling.csv và
scaling_dot_omp.png. Các ảnh optimized_repeated_compute.png và
optimized_process_total.png vẽ thời gian tương ứng. Metadata chứa SHA256 binary,
flags, protocol/build_id, nguồn điện, CPU/RAM và runtime probe. Không gộp các
build_id hoặc protocol để tính tỷ số. Mỗi speedup dùng seq của chính bộ đó.

build_id 560737cc14976804 của optimized_process được tính khi runner còn đưa
measurement_mode vào build_id ở cả chế độ process. Runner hiện chỉ đưa vào ở chế độ
repeated, nên chạy lại cùng binary ở chế độ process sẽ cho build_id khác. Hai bộ
repeated không đổi.

## Thời gian tính toán đối chứng

Đơn vị ms, median từ các file *_summary.csv. Không lấy giá trị tốt nhất trong các lượt.

| N | Thuật toán/luồng | Đồng bộ cũ, gọi lặp | Đồng bộ mới, tiến trình mới | Đồng bộ mới, gọi lặp |
| ---: | --- | ---: | ---: | ---: |
| 65536 | seq/1 | 0.0387 | 0.0365 | 0.0329 |
| 65536 | omp/1 | 0.0367 | 0.0547 | 0.0363 |
| 65536 | omp/2 | 0.1117 | 0.7272 | 0.0408 |
| 65536 | omp/4 | 0.1405 | 0.8821 | 0.0548 |
| 65536 | omp/8 | 0.1778 | 1.2826 | 0.0588 |
| 65536 | omp/10 | 0.1734 | 1.3560 | 0.0632 |
| 1048576 | seq/1 | 0.8891 | 1.5576 | 0.8614 |
| 1048576 | omp/1 | 1.2254 | 1.3427 | 0.8941 |
| 1048576 | omp/2 | 1.1509 | 1.8644 | 1.1691 |
| 1048576 | omp/4 | 1.1774 | 2.3925 | 2.4217 |
| 1048576 | omp/8 | 0.8870 | 2.7761 | 0.7202 |
| 1048576 | omp/10 | 1.4574 | 2.5154 | 0.7563 |
| 16777216 | seq/1 | 20.6975 | 23.2351 | 19.3745 |
| 16777216 | omp/1 | 23.0950 | 20.8266 | 28.2754 |
| 16777216 | omp/2 | 18.7031 | 19.5946 | 17.6151 |
| 16777216 | omp/4 | 18.5843 | 19.7254 | 18.2467 |
| 16777216 | omp/8 | 19.1322 | 19.1757 | 19.6378 |
| 16777216 | omp/10 | 17.1865 | 19.2270 | 17.6596 |

## Diễn giải và giới hạn

Các mẫu xác nhận loại barrier có lợi rõ nhất trong một số ca nhỏ gọi lặp:
N=65536, omp 4 giảm median compute từ 0,1405 ms (control_repeated) xuống
0,0548 ms (optimized_repeated). Tuy nhiên vẫn chậm hơn seq của bộ mới khoảng
0,0329 ms. Với binary mới, omp 2 ở N nhỏ từ 0,7272 ms (process) xuống 0,0408 ms
(repeated); hai protocol thay cả trạng thái runtime/cache và cách lấy mẫu,
không thể gán toàn bộ chênh lệch chỉ cho chi phí tạo thread.

Không cải thiện đồng đều: N=1048576, omp 4 repeated mới khoảng 2,4217 ms so với
control 1,1774 ms; N=16777216, seq cũng khác giữa hai phiên đo (20,6975 và
19,3745 ms). Các bộ chạy nối tiếp, không xen kẽ ghép cặp theo thời gian; còn
ảnh hưởng lịch OS, cache, tần số và tải nền. Chưa đủ cơ sở khẳng định cải thiện
có ý nghĩa thống kê ở mọi kích thước. Không sửa/xóa các kết quả không thuận lợi.

Cần phân biệt rõ total: process gồm sinh vector, repeated chỉ tính một lần gọi
sau khi sinh/warmup. Repeated ghi setup_s riêng trên từng dòng như nhãn của cùng
một lần khởi tạo, init_s=0. Không cộng setup_s của mọi dòng hoặc tuyên bố repeated
cải thiện thời gian chạy trọn chương trình bằng so trực tiếp hai total khác phạm vi.
Trong mỗi bộ repeated, seq và omp cùng phạm vi nên speedup/efficiency vẫn có nghĩa
cho ứng dụng gọi lặp. Các mẫu cùng tiến trình có tương quan, không tương đương
năm tiến trình độc lập. Warmup và kiểm chứng không nằm trong mẫu CSV.

## Tái lập

Build bình thường bằng CMake/Ninja Release. Chạy runner cùng cấu hình dot.json,
chọn output mới và --mode process hoặc --mode repeated. Ví dụ:

```powershell
python scripts/run_benchmarks.py --config configs/dot.json --exe build/verification/dot_bench.exe --output results/repeated_new_raw.csv --mode repeated --build-flags="CMake Release: -O3 -DNDEBUG -fopenmp; master + for nowait"
python scripts/summarize.py results/repeated_new_raw.csv --output results/repeated_new_summary.csv
python scripts/scaling.py results/repeated_new_raw.csv --output results/repeated_new_scaling.csv --plot-dir results
```

Đối chứng đồng bộ cũ, cùng CLI và compiler:

```powershell
g++ -std=c++17 -O3 -DNDEBUG -fopenmp -I include results/dot_recheck/control_dot_product.cpp apps/dot_bench.cpp -o build/control_sync.exe
```

Chạy runner với binary này và --mode repeated vào output riêng, sửa --build-flags
đúng lệnh build. Không tự sửa nguồn hiện tại để tái tạo bản cũ.
Các lệnh runner không tự chọn nguồn; cắm sạc/chọn High performance và đảm bảo
máy rảnh trước phép đo chính thức. Xem docs/benchmark.md về phạm vi thời gian.

Kiểm chứng: 17/17 CTest, test CLI cả hai protocol và giới hạn thread đạt;
11 test công cụ Python và 20 test scaling đạt. Đối chiếu độc lập toàn bộ median,
min,max, speedup, efficiency của ba bộ với 270 mẫu gốc; tất cả khớp.
