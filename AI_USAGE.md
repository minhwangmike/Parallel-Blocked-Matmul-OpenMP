# Nhật ký sử dụng AI

## 07/12/2026 — M01, giao diện nhân ma trận và kiểm tra OpenMP

- Công cụ và yêu cầu chính: OpenAI Codex, “Làm M01 cho mình nhé”.
- Mục đích: chuẩn bị khai báo hai hàm OpenMP và viết bài kiểm tra số luồng thực tế.
- Phần do AI soạn: `include/matmul_omp.hpp` và `tests/test_openmp.cpp`. Thứ tự A, B, C, m, k, n và kích thước tile dựa trên giao diện tuần tự của nhóm. Hai hàm trả số luồng thực tế để phần benchmark có thể ghi vào CSV.
- Kiểm chứng do Codex thực hiện: biên dịch bằng MinGW-w64 g++ 12.1 với C++17, `-O2 -Wall -Wextra -Werror -fopenmp`. Runtime mặc định của máy gặp lỗi heap khi vào vùng song song. Với `libgomp-1.dll` từ gói MSYS2 `mingw-w64-x86_64-libgomp-16.2.0-7` đặt cạnh tệp chạy, số luồng yêu cầu/thực tế lần lượt là 1/1, 2/2 và 4/4.
- Rà soát mã: chỉ luồng chính của nhóm ghi biến đếm, sau đó chương trình đọc biến khi cả nhóm đã thoát vùng song song. Bài thử không cấp phát bộ nhớ thủ công và chưa thực hiện phép nhân ma trận. Thành viên phụ trách sẽ ghi nhận việc tự chạy và rà soát sau khi thực hiện.

## 07/12/2026 — M02 và M03, nhân ma trận OpenMP

- Công cụ: OpenAI Codex. Yêu cầu chính: “Tiếp tục làm M02, M03 nhé”.
- Phần do AI viết: hai hàm trong `src/matmul_omp.cpp`. M02 phân phối các dải hàng của C. M03 phân phối từng cặp chỉ số tile hàng và cột bằng `collapse(2)`. Cả hai dùng `schedule(static)` và hàm `matmul_tile_block` có sẵn trong dự án.
- Rà soát: một luồng khởi tạo và ghi mỗi tile C qua toàn bộ chiều k. A và B chỉ được đọc. Luồng chính ghi số luồng thực tế một lần, hàm trả kết quả sau khi kết thúc vùng song song. Hai hàm không cấp phát bộ nhớ thủ công.
- Kiểm chứng do Codex thực hiện bằng chương trình kiểm tra tạm: dùng 5 ca mẫu của nhóm và 6 ca tạo thêm có kích thước chữ nhật, lẻ hoặc chiều bằng 0. Đối chiếu từng phần tử với đáp án mẫu hoặc `matmul_ijk`, kiểm tra ghi đè C và giá trị canh biên. Mỗi lượt chạy đạt 330/330 tổ hợp (2 thuật toán, 11 ca, 5 kích thước tile, 3 mức yêu cầu luồng) và xử lý đúng 6 trường hợp tham số không hợp lệ. Lặp lại toàn bộ với `OMP_THREAD_LIMIT=2` cho cùng kết quả, bao gồm kiểm tra số luồng thực tế.
- Môi trường kiểm tra: Windows, MinGW-w64 g++ 12.1, C++17, `-O2 -Wall -Wextra -Werror -fopenmp`. Đặt thư mục bin của MinGW đầu PATH cho tiến trình chạy và đặt DLL libgomp MSYS2 16.2.0-7 đã dùng ở M01 cạnh tệp thực thi. Đây là kiểm tra tính đúng, chưa đo hiệu năng.

## 07/12/2026 — Giang, G01–G03

- Công cụ: OpenAI Codex. Yêu cầu: code G01 đến G03, sau đó hướng dẫn tự commit lên nhánh khác.
- Phần hỗ trợ: include/bench_config.hpp, include/dot_product.hpp, src/dot_product.cpp, CMakeLists.txt, docs/benchmark.md và .gitignore. Giữ nguyên tên file có sẵn; không sửa mã ma trận.
- Kiểm chứng: GCC 15.2.0, C++17, -O3 -Wall -Wextra -Wpedantic -Werror -fopenmp. Chương trình kiểm tra tạm trong build/ kiểm tra tích vô hướng bằng 32, dữ liệu âm/rỗng, độ dài không khớp, thread không hợp lệ và validation cấu hình. Chạy với yêu cầu 1/2/4 luồng; chạy lại OMP_THREAD_LIMIT=2 xác nhận yêu cầu 4 nhưng ghi thực tế 2. Tất cả đạt.
- Hạn chế: chưa chạy CMake do không có cmake trong PATH. CLI/runner theo hợp đồng là phần bàn giao cho G06/H08/M05, chưa được cài trong G01–G03. Chưa thực hiện G04–G09.
- Trạng thái: người dùng tự review và commit; Codex chưa stage, commit hoặc push. Nhật ký AI của Minh được giữ nguyên.

## 10/12/2026 — Giang, G04–G06

- Công cụ: OpenAI Codex. Yêu cầu chính: tiếp tục G04, G05, G06 theo kế hoạch Excel, hướng dẫn tự commit lên nhánh giang/...
- Phần hỗ trợ: tests/test_dot_product.cpp, include/input_generator.hpp, include/bench_time.hpp, apps/dot_bench.cpp; đăng ký target/test vector vào CMake và bổ sung tài liệu benchmark, ví dụ dữ liệu nhỏ. Không đổi tên file có sẵn.
- Kiểm chứng: GCC 15.2.0, C++17, -O3 -Wall -Wextra -Wpedantic -Werror -fopenmp. Test vector và generator đạt, kể cả OMP_THREAD_LIMIT=2. Kiểm tra CLI/CSV với 16 cấu hình seq/omp và 11 trường hợp tham số sai. Ví dụ seed=42 được lấy bằng chương trình C++ chạy thực tế.
- Rà soát: a,b chỉ đọc; dot_omp dùng reduction từ G03. Bộ nhớ vector quản lý tự động; validation số luồng và độ dài xảy ra trước vùng parallel. Có ngưỡng sai số tuyệt đối/tương đối và tham chiếu long double ngoài vùng đo. Không phát sinh khóa tự quản lý.
- Hạn chế: CMake/CTest chưa chạy do cmake chưa có trong PATH. G07–G09 chưa thực hiện trong nhánh này; đây là kiểm tra tính đúng, không phải bộ thí nghiệm hiệu năng đầy đủ.
- Trạng thái: Codex không stage, commit hoặc push; người dùng tự review và commit. Các mục nhật ký AI trước được giữ nguyên.


## 10/12/2026 — M04 và M05

- Công cụ: OpenAI Codex. Prompt: “Làm M04 và M05 cho mình nhé, viết code và kiểm thử chính xác như yêu cầu, không sinh chú thích”.
- Mã do AI viết: kiểm thử hai bản OpenMP, CLI đo ma trận xuất CSV và liên kết target CMake. Dùng lại ca mẫu, thuật toán, bộ sinh dữ liệu, đồng hồ và header CSV của nhóm.
- Kiểm chứng: build trực tiếp bằng MinGW-w64 g++ 12.1, C++17, -O2 -Wall -Wextra -Werror -fopenmp và runtime MSYS2 dùng ở M01. Đạt 144/144 tổ hợp: 2 cách phân hoạch, 6 ca, 4 block, 3 mức luồng. So sánh từng phần tử và kiểm tra số luồng. Test dùng bộ nhớ quản lý bằng vector, không thêm vùng ghi chung trong mã song song.
- Chạy cả năm thuật toán qua CLI, đọc lại CSV, kiểm tra trường thuật toán, seed, block, luồng yêu cầu/thực tế, repeat, valid và phạm vi thời gian. Khi giới hạn 2 luồng, rows/tiles yêu cầu 4 đều ghi thực tế 2. Chạy lại chế độ tham số vị trí và kiểm tra từ chối block=0 cho rows. Chưa chạy CTest trên máy này.


## 11/12/2026 — Cấu hình so sánh phân hoạch ma trận OpenMP

- Công cụ: OpenAI Codex. Yêu cầu: “Tiếp tục viết M06 cho mình và đối chiếu với code cũ để có thể chạy mượt mà nhé, đặt tên commit cho mình (không có mã nhiệm vụ M06)”.
- Mã do AI soạn: configs/matmul_omp.json và scripts/run_matmul_benchmarks.py. Runner chung hiện rỗng trên nhánh Minh và main. Runner ma trận dùng giao diện tham số có tên của matmul_bench và giữ nguyên các cột CSV do chương trình đo trả về.
- Kiểm chứng: cấu hình chính có 60 tổ hợp, 60 lượt làm nóng, 300 lượt đo. Chạy thử toàn bộ luồng xử lý với kích thước 33, 65, 128 và kiểm tra đủ 150 cặp rows/tiles trong 300 dòng. Chạy thêm từng thuật toán ở 512 và 1024, block 64, seed 42, 12 luồng; cả bốn lượt báo valid=1 và actual_threads=12. Đây là kiểm tra tích hợp, chưa chạy toàn bộ bộ đo chính.


## 11/12/2026 — Hoàng Anh, bổ sung hoàn thiện phần nhân ma trận tuần tự, SIMD và kiểm thử biên

- Công cụ: Antigravity. Yêu cầu chính: đối chiếu file Excel phân công công việc và bổ sung toàn bộ các phần còn thiếu của Hoàng Anh trên nền nhánh `main` mới nhất của nhóm.
- Phần hỗ trợ: cập nhật quy ước giao diện trong `include/matmul.hpp`, bổ sung hàm tính tile và cặp biến thể SIMD (`#pragma omp simd` / không SIMD) trong `include/matmul_tile.hpp` và `src/matmul_seq.cpp`, thêm ca tính tay có số âm trong `tests/matrix_cases.hpp`, mở rộng kiểm thử biên/tái sử dụng bộ đệm C/sai số tuyệt đối-tương đối trong `tests/test_matmul_seq.cpp`, nối `--simd off|on` cho `blocked` trong `apps/matmul_bench.cpp` (giữ nguyên phần OpenMP của Minh), chuẩn hóa `configs/matmul_seq.json` theo quy ước CSV và mốc `omp_baseline`, bổ sung hướng dẫn báo cáo vector hóa compiler trong `docs/simd.md` và bật cờ OpenMP SIMD cho target `matmul_seq` trong `CMakeLists.txt`.
- Kiểm chứng: biên dịch bằng MSVC 19.43 (x64, C++17, `/O2 /W4 /WX`) ở cả ba chế độ (`/openmp:experimental`, `/openmp`, không OpenMP). Báo cáo `/Qvec-report:2` xác nhận `matmul_tile_block_simd` có `info C5001: Omp simd loop vectorized`, còn `matmul_tile_block_nosimd` có `info C5002 reason '1400'`. Chạy `test_matmul_seq` đạt 297/297 kiểm tra (gồm kích thước lẻ, chữ nhật, block lớn hơn kích thước ma trận, chạy lặp trên cùng bộ đệm C, `k=0`, `tile_size=0`), chạy lại `test_matmul_omp` đạt 168/168 kiểm tra, chạy `matmul_bench` với đủ 5 thuật toán và cặp `--simd off|on`, đồng thời kiểm tra từ chối 3 trường hợp tham số CLI sai và xác thực JSON `configs/matmul_seq.json` khớp mốc `configs/matmul_omp.json`.
- Trạng thái: chưa stage, commit hay push; người dùng tự rà soát diff và thực hiện commit/PR (không ghi mã việc trong tên commit theo ghi chú nhóm). Các mục nhật ký AI trước của Minh và Giang được giữ nguyên.


## 13/12/2026 — Giang, build và công cụ thí nghiệm

- Công cụ: OpenAI Codex. Yêu cầu: pull code mới nhất, hoàn thiện build/kiểm thử, chạy lặp, CSV, thống kê và biểu đồ; để người dùng tự commit lên nhánh giang/benchmark-tools. Không dùng mã đầu việc trong tên nhánh, thông điệp commit hoặc nội dung bổ sung.
- Phần hỗ trợ: CMakeLists.txt, cấu hình vector và smoke ma trận, scripts/bench_common.py, run_benchmarks.py, summarize.py, plot_timing.py, tests/test_benchmark_tools.py, requirements.txt và tài liệu. Giữ nguyên tên các file sẵn có và nhật ký AI của các thành viên.
- Kiểm chứng: CMake 4.5.1, Ninja 1.13.2, GCC 15.2.0, Windows; Release -O3 -DNDEBUG, OpenMP -fopenmp; matmul_seq có -fopenmp-simd và MATMUL_ENABLE_OMP_SIMD=1. Build thành công, 13/13 CTest đạt, gồm vector, ma trận tuần tự/song song, smoke thuật toán/SIMD và Python. Sửa link OpenMP cho MinGW; dùng Ninja vì MinGW Makefiles lỗi với đường dẫn tiếng Việt.
- Số đo thực: 60 mẫu vector (12 cấu hình), 120 mẫu ma trận nhỏ (24 cấu hình), mỗi cấu hình 5 lượt sau warmup; runner sinh CSV, summary và hình. Kiểm tra nhóm/thống kê có test, không tạo số liệu giả. Không nhận kết quả ma trận nhỏ là khảo sát hiệu năng đầy đủ.
- Hạn chế: cần người dùng bổ sung RAM/số lõi vật lý, xác nhận cờ build trên máy đo và chạy cấu hình ma trận lớn khi cần. Chưa thực hiện script scaling thuộc thành viên khác.
- Trạng thái: sau khi review, người dùng yêu cầu commit và push trực tiếp lên main; đã đồng bộ thay đổi mới của nhóm và chạy lại toàn bộ CTest trước khi đưa lên.


## 13/12/2026 — Rà soát đồng thời và kiểm thử lặp cho nhân ma trận OpenMP

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: làm M07 theo kế hoạch nhóm, sau khi đọc toàn bộ repo, file kế hoạch PDF và nhật ký phiên Codex trước đó.
- Phần do AI viết: viết lại `tests/test_matmul_omp.cpp`, không sửa `src/matmul_omp.cpp`. Giữ các ca cũ, thêm 5 ca sinh bằng `generate_matrix` (67×45×53, 1×33×17, 31×1×29, 17×9×3, 3×4×5), block 1/2/3/4/8/16/64, 1/2/3/4/8 luồng. Mỗi kết quả vừa đối chiếu `matmul_ijk` trong ngưỡng 1e-12 + 1e-9·|x|, vừa phải trùng từng bit với `matmul_tile` cùng block. Thêm 50 lượt chạy lặp trên cùng bộ đệm C đã nạp NaN hoặc giá trị rác, ca m=0, n=0, k=0, và 4 tổ hợp tham số sai (block=0, threads=0, threads=-1) phải ném `invalid_argument` mà không ghi vào C. Số luồng thực tế phải bằng số yêu cầu, trừ khi `OMP_THREAD_LIMIT` nhỏ hơn.
- Rà soát mã: mỗi lần lặp ghi một tile C rời nhau, tự đặt về 0 rồi cộng qua toàn bộ chiều k. A và B chỉ đọc, biến lặp là riêng, `actual_threads` chỉ luồng master ghi và được đọc sau barrier cuối vùng song song. Không có lock, critical hay atomic nên không có deadlock. Tham số được kiểm tra trước vùng song song, không có ngoại lệ ném trong vùng song song. Hàm không tự cấp phát bộ nhớ.
- Kiểm chứng: MinGW-w64 g++ 12.1, C++17, `-Wall -Wextra -Wpedantic -Werror -fopenmp`, runtime libgomp MSYS2 như M01. Đạt 1060/1060 kiểm tra ở `-O2` và `-O0`, chạy lại với `OMP_THREAD_LIMIT=2` vẫn đạt. Thử hai bản hỏng cố ý ngoài repo (bỏ bước đặt tile về 0; bỏ `omp for` để mọi luồng cùng ghi mọi tile): test báo lỗi ở cả hai.
- Hạn chế: không có ThreadSanitizer cho MinGW trên Windows nên phát hiện race dựa trên so sánh trùng bit và chạy lặp. Chưa chạy CTest vì máy chưa có cmake trong PATH.
