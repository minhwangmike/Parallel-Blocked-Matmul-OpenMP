# Đóng góp của thành viên

Nhóm ba người, mỗi người phụ trách trọn một phần: cài đặt, kiểm thử, chạy đo,
tính speedup và efficiency, viết đánh giá và thiết kế PCAM cho phần của mình.
Mỗi người commit bằng tài khoản GitHub riêng; danh sách đầy đủ xem bằng
`git log --no-merges --author=<tên>`.

| Thành viên | Tài khoản GitHub | Phần phụ trách | Số commit |
| --- | --- | --- | --- |
| Nguyễn Đạt Minh | minhwangmike | Nhân ma trận song song OpenMP, công cụ speedup, tổng hợp báo cáo | 24 |
| Trần Đoàn Hoàng Anh | mizenk2508 | Nhân ma trận tuần tự và SIMD | 13 |
| Lê Hương Giang | huonggiang9105 | Tích vô hướng, hạ tầng đo và build | 12 |

Số commit đếm trên `main` đến hết ngày 25/12/2026, không tính commit gộp.

## Nguyễn Đạt Minh: nhân ma trận song song

- Khởi tạo kho mã và khung dự án (19/11/2026).
- Giao diện và cài đặt hai cách phân hoạch OpenMP: chia dải hàng (`rows`) và chia
  ô 2D (`tiles`) trong [`src/matmul_omp.cpp`](src/matmul_omp.cpp).
- Kiểm thử song song: đối chiếu trùng bit với bản tuần tự, chạy lặp, tham số sai,
  số luồng thực tế ([`tests/test_matmul_omp.cpp`](tests/test_matmul_omp.cpp),
  [`tests/test_openmp.cpp`](tests/test_openmp.cpp)).
- Phần OpenMP, chế độ tham số có tên và xuất CSV của chương trình đo
  [`apps/matmul_bench.cpp`](apps/matmul_bench.cpp) (cùng Hoàng Anh).
- Kiểm chứng kết quả ma trận bằng kiểm tra mẫu và Freivalds
  ([`src/matmul_verify.cpp`](src/matmul_verify.cpp)).
- Công cụ tính và vẽ speedup, efficiency [`scripts/scaling.py`](scripts/scaling.py)
  cùng kiểm thử [`tests/test_scaling.py`](tests/test_scaling.py).
- Bộ đo chính thức, phân tích và đánh giá
  [`results/matmul_omp`](results/matmul_omp/README.md); PCAM phần ma trận song song.
- Báo cáo tổng hợp [`docs/report.md`](docs/report.md), rà soát và sửa lỗi tích hợp.
- Slide: mục nhân ma trận song song, mục phương pháp và môi trường đo, bản rút gọn
  của mục kết quả. Báo cáo cuối kỳ: bản thảo đầu và lần rà soát, viết lại cuối.

## Trần Đoàn Hoàng Anh: nhân ma trận tuần tự

- Giao diện và cài đặt `ijk`, `ikj`, nhân chia khối, hàm tính tile dùng chung
  ([`src/matmul_seq.cpp`](src/matmul_seq.cpp), [`include/matmul_tile.hpp`](include/matmul_tile.hpp)).
- Biến thể SIMD và khảo sát [`docs/simd.md`](docs/simd.md).
- Bản đầu và tùy chọn SIMD của [`apps/matmul_bench.cpp`](apps/matmul_bench.cpp), cấu hình
  [`configs/matmul_seq.json`](configs/matmul_seq.json).
- Ca kiểm thử tính tay [`tests/matrix_cases.hpp`](tests/matrix_cases.hpp) và
  [`tests/test_matmul_seq.cpp`](tests/test_matmul_seq.cpp).
- Thống nhất mã máy nhân tile (`noinline`) để so sánh công bằng với bản song song.
- Bộ đo chính thức, đo lại `ijk` ở `n = 2048`, speedup và đánh giá
  [`results/matmul_seq`](results/matmul_seq/README.md); cơ sở thiết kế tuần tự trong PCAM.
- Slide: khung Beamer, mục giới thiệu bài toán, mục nhân ma trận tuần tự và bản thảo
  mục kết quả. Báo cáo cuối kỳ: bổ sung đánh giá bộ nhớ đệm L1, L2, L3 và mở rộng các chương.

## Lê Hương Giang: tích vô hướng và hạ tầng đo

- Giao diện đo chung, bộ sinh dữ liệu và tích vô hướng tuần tự, OpenMP
  ([`src/dot_product.cpp`](src/dot_product.cpp), [`include/input_generator.hpp`](include/input_generator.hpp)).
- Chương trình đo [`apps/dot_bench.cpp`](apps/dot_bench.cpp) và kiểm thử vector.
- Build CMake và đăng ký CTest cho toàn dự án ([`CMakeLists.txt`](CMakeLists.txt)).
- Công cụ thí nghiệm dùng chung: runner, thống kê, ghi thông tin môi trường, vẽ
  thời gian và ảnh tách thời gian ([`scripts/`](scripts/), [`tests/test_benchmark_tools.py`](tests/test_benchmark_tools.py)).
- Bộ đo chính thức, speedup, đánh giá và đo đối chứng sau tối ưu đồng bộ
  ([`results/dot`](results/dot/README.md), [`results/dot_recheck`](results/dot_recheck/README.md));
  PCAM phần tích vô hướng.
- Slide: mục thiết kế PCAM và mục tích vô hướng.

## Sử dụng AI

Mỗi việc có dùng AI được ghi trong [`AI_USAGE.md`](AI_USAGE.md): công cụ, nội dung
nhờ hỗ trợ và cách người phụ trách kiểm chứng.
