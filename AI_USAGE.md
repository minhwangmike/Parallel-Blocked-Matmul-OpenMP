# Nhật ký sử dụng AI

## 07/12/2026 — Minh, giao diện nhân ma trận và kiểm tra OpenMP

- Công cụ và yêu cầu chính: OpenAI Codex, “Làm M01 cho mình nhé”.
- Mục đích: chuẩn bị khai báo hai hàm OpenMP và viết bài kiểm tra số luồng thực tế.
- Phần do AI soạn: `include/matmul_omp.hpp` và `tests/test_openmp.cpp`. Thứ tự A, B, C, m, k, n và kích thước tile dựa trên giao diện tuần tự của nhóm. Hai hàm trả số luồng thực tế để phần benchmark có thể ghi vào CSV.
- Kiểm chứng do Codex thực hiện: biên dịch bằng MinGW-w64 g++ 12.1 với C++17, `-O2 -Wall -Wextra -Werror -fopenmp`. Runtime mặc định của máy gặp lỗi heap khi vào vùng song song. Với `libgomp-1.dll` từ gói MSYS2 `mingw-w64-x86_64-libgomp-16.2.0-7` đặt cạnh tệp chạy, số luồng yêu cầu/thực tế lần lượt là 1/1, 2/2 và 4/4.
- Rà soát mã: chỉ luồng chính của nhóm ghi biến đếm, sau đó chương trình đọc biến khi cả nhóm đã thoát vùng song song. Bài thử không cấp phát bộ nhớ thủ công và chưa thực hiện phép nhân ma trận. Thành viên phụ trách sẽ ghi nhận việc tự chạy và rà soát sau khi thực hiện.

## 07/12/2026 — Minh, nhân ma trận OpenMP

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

## 10/12/2026 — Minh, code và kiểm thử

- Công cụ: OpenAI Codex. Prompt: “Làm M04 và M05 cho mình nhé, viết code và kiểm thử chính xác như yêu cầu, không sinh chú thích”.
- Mã do AI viết: kiểm thử hai bản OpenMP, CLI đo ma trận xuất CSV và liên kết target CMake. Dùng lại ca mẫu, thuật toán, bộ sinh dữ liệu, đồng hồ và header CSV của nhóm.
- Kiểm chứng: build trực tiếp bằng MinGW-w64 g++ 12.1, C++17, -O2 -Wall -Wextra -Werror -fopenmp và runtime MSYS2 dùng ở M01. Đạt 144/144 tổ hợp: 2 cách phân hoạch, 6 ca, 4 block, 3 mức luồng. So sánh từng phần tử và kiểm tra số luồng. Test dùng bộ nhớ quản lý bằng vector, không thêm vùng ghi chung trong mã song song.
- Chạy cả năm thuật toán qua CLI, đọc lại CSV, kiểm tra trường thuật toán, seed, block, luồng yêu cầu/thực tế, repeat, valid và phạm vi thời gian. Khi giới hạn 2 luồng, rows/tiles yêu cầu 4 đều ghi thực tế 2. Chạy lại chế độ tham số vị trí và kiểm tra từ chối block=0 cho rows. Chưa chạy CTest trên máy này.

## 11/12/2026 — Minh, cấu hình so sánh phân hoạch ma trận OpenMP

- Công cụ: OpenAI Codex. Yêu cầu: “Tiếp tục viết M06 cho mình và đối chiếu với code cũ để có thể chạy mượt mà nhé, đặt tên commit cho mình (không có mã nhiệm vụ M06)”.
- Mã do AI soạn: configs/matmul_omp.json và scripts/run_matmul_benchmarks.py. Runner chung hiện rỗng trên nhánh Minh và main. Runner ma trận dùng giao diện tham số có tên của matmul_bench và giữ nguyên các cột CSV do chương trình đo trả về.
- Kiểm chứng: cấu hình chính có 60 tổ hợp, 60 lượt làm nóng, 300 lượt đo. Chạy thử toàn bộ luồng xử lý với kích thước 33, 65, 128 và kiểm tra đủ 150 cặp rows/tiles trong 300 dòng. Chạy thêm từng thuật toán ở 512 và 1024, block 64, seed 42, 12 luồng; cả bốn lượt báo valid=1 và actual_threads=12. Đây là kiểm tra tích hợp, chưa chạy toàn bộ bộ đo chính.

## 11/12/2026 — Hoàng Anh, bổ sung hoàn thiện phần nhân ma trận tuần tự, SIMD và kiểm thử biên

- Công cụ: Antigravity. Yêu cầu chính: đối chiếu file Excel phân công công việc và bổ sung toàn bộ các phần còn thiếu của Hoàng Anh trên nền nhánh `main` mới nhất của nhóm.
- Phần hỗ trợ: cập nhật quy ước giao diện trong `include/matmul.hpp`, bổ sung hàm tính tile và cặp biến thể SIMD (`#pragma omp simd` / không SIMD) trong `include/matmul_tile.hpp` và `src/matmul_seq.cpp`, thêm ca tính tay có số âm trong `tests/matrix_cases.hpp`, mở rộng kiểm thử biên/tái sử dụng bộ đệm C/sai số tuyệt đối-tương đối trong `tests/test_matmul_seq.cpp`, nối `--simd off|on` cho `blocked` trong `apps/matmul_bench.cpp` (giữ nguyên phần OpenMP của Minh), chuẩn hóa `configs/matmul_seq.json` theo quy ước CSV và mốc `omp_baseline`, bổ sung hướng dẫn báo cáo vector hóa compiler trong `docs/simd.md` và bật cờ OpenMP SIMD cho target `matmul_seq` trong `CMakeLists.txt`.
- Kiểm chứng: biên dịch bằng MSVC 19.43 (x64, C++17, `/O2 /W4 /WX`) ở cả ba chế độ (`/openmp:experimental`, `/openmp`, không OpenMP). Báo cáo `/Qvec-report:2` xác nhận `matmul_tile_block_simd` có `info C5001: Omp simd loop vectorized`, còn `matmul_tile_block_nosimd` có `info C5002 reason '1400'`. Chạy `test_matmul_seq` đạt 297/297 kiểm tra (gồm kích thước lẻ, chữ nhật, block lớn hơn kích thước ma trận, chạy lặp trên cùng bộ đệm C, `k=0`, `tile_size=0`), chạy lại `test_matmul_omp` đạt 168/168 kiểm tra, chạy `matmul_bench` với đủ 5 thuật toán và cặp `--simd off|on`, đồng thời kiểm tra từ chối 3 trường hợp tham số CLI sai và xác thực JSON `configs/matmul_seq.json` khớp mốc `configs/matmul_omp.json`.
- Trạng thái: chưa stage, commit hay push; người dùng tự rà soát diff và thực hiện commit/PR (không ghi mã việc trong tên commit theo ghi chú nhóm). Các mục nhật ký AI trước của Minh và Giang được giữ nguyên.

## 13/12/2026 — Minh, rà soát đồng thời và kiểm thử lặp cho nhân ma trận OpenMP

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: làm M07 theo kế hoạch nhóm, sau khi đọc toàn bộ repo, file kế hoạch PDF và nhật ký phiên Codex trước đó.
- Phần do AI viết: viết lại `tests/test_matmul_omp.cpp`, không sửa `src/matmul_omp.cpp`. Giữ các ca cũ, thêm 5 ca sinh bằng `generate_matrix` (67×45×53, 1×33×17, 31×1×29, 17×9×3, 3×4×5), block 1/2/3/4/8/16/64, 1/2/3/4/8 luồng. Mỗi kết quả vừa đối chiếu `matmul_ijk` trong ngưỡng 1e-12 + 1e-9·|x|, vừa phải trùng từng bit với `matmul_tile` cùng block. Thêm 50 lượt chạy lặp trên cùng bộ đệm C đã nạp NaN hoặc giá trị rác, ca m=0, n=0, k=0, và 4 tổ hợp tham số sai (block=0, threads=0, threads=-1) phải ném `invalid_argument` mà không ghi vào C. Số luồng thực tế phải bằng số yêu cầu, trừ khi `OMP_THREAD_LIMIT` nhỏ hơn.
- Rà soát mã: mỗi lần lặp ghi một tile C rời nhau, tự đặt về 0 rồi cộng qua toàn bộ chiều k. A và B chỉ đọc, biến lặp là riêng, `actual_threads` chỉ luồng master ghi và được đọc sau barrier cuối vùng song song. Không có lock, critical hay atomic nên không có deadlock. Tham số được kiểm tra trước vùng song song, không có ngoại lệ ném trong vùng song song. Hàm không tự cấp phát bộ nhớ.
- Kiểm chứng: MinGW-w64 g++ 12.1, C++17, `-Wall -Wextra -Wpedantic -Werror -fopenmp`, runtime libgomp MSYS2 như M01. Đạt 1060/1060 kiểm tra ở `-O2` và `-O0`, chạy lại với `OMP_THREAD_LIMIT=2` vẫn đạt. Thử hai bản hỏng cố ý ngoài repo (bỏ bước đặt tile về 0; bỏ `omp for` để mọi luồng cùng ghi mọi tile): test báo lỗi ở cả hai.
- Hạn chế: không có ThreadSanitizer cho MinGW trên Windows nên phát hiện race dựa trên so sánh trùng bit và chạy lặp. Chưa chạy CTest vì máy chưa có cmake trong PATH.

## 13/12/2026 — Giang, tích hợp build và kiểm thử

- Công cụ: OpenAI Codex. Theo yêu cầu người dùng, chỉ giữ phần tích hợp build/CTest; gỡ công cụ chạy lặp, thống kê, biểu đồ và kết quả đo đã thêm ở commit trước bằng commit điều chỉnh, không viết lại lịch sử.
- Phạm vi giữ lại: cấu hình CMake liên kết các thư viện vector/ma trận với OpenMP, sửa liên kết runtime cho MinGW và smoke test CLI ma trận cho tuần tự, SIMD, rows/tiles. Không sửa nguồn hoặc test C++ của thành viên khác.
- Kiểm chứng: CMake/Ninja, GCC 15.2.0, Release; build và chạy lại CTest sau khi bỏ test Python phụ thuộc công cụ đã gỡ. Công cụ CMake/Ninja cài ở build chỉ phục vụ kiểm chứng, không được commit.
- Commit trực tiếp lên main theo yêu cầu. Thông điệp commit chỉ mô tả nội dung, không có mã đầu việc. Các nhật ký sử dụng AI đã có của nhóm được giữ nguyên.

## 14/12/2026 — Minh, tính speedup và efficiency

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: làm M08, kiểm tra Sync có tạo commit trùng không, rà soát logic toàn bộ code.
- Phần do AI viết: `scripts/scaling.py`. Script đọc một hoặc nhiều CSV gốc theo cột G01, ghép mỗi bản song song với mốc tuần tự cùng bài toán, kích thước, seed, block và cấu hình SIMD (vector: `seq`; ma trận: `blocked`). Tính median `compute_s` và `total_s`, speedup = T_tuần_tự / T_song_song, efficiency = speedup / `actual_threads`, rồi vẽ riêng một hình cho mỗi cách chia (`rows`, `tiles`, `omp`). Script từ chối dòng `valid` khác 1, lượt đo trùng cấu hình và repeat, cấu hình thiếu mốc tuần tự; cảnh báo khi có ít hơn 5 lượt. Bổ sung khóa `baseline: "blocked"` vào `configs/matmul_omp.json` và `scripts/run_matmul_benchmarks.py` để runner đo thêm mốc tuần tự cho từng kích thước và block, theo mục `omp_baseline` trong `configs/matmul_seq.json`.
- Kiểm chứng: Python 3.13.5, matplotlib 3.10.9, `matmul_bench`/`dot_bench` build bằng g++ 12.1. Chạy runner với kích thước 64/128/256, block 32, 1/2/4/8 luồng: 135 dòng (120 song song, 15 mốc), ra 24 dòng scaling và hai hình. Chạy với dữ liệu vector n=2^20. Kiểm tra thiếu mốc (thoát 1, liệt kê cấu hình), lượt trùng, dòng valid=0, cảnh báo thiếu lượt, và trường hợp yêu cầu 4 luồng nhưng thực tế 2 (efficiency chia cho 2). Xem trực tiếp các hình để kiểm tra nhãn và chú thích.
- Hạn chế: chưa chạy bộ đo chính thức đầy đủ; số liệu thử trên kích thước nhỏ chỉ dùng để kiểm tra quy trình, không dùng cho báo cáo.

## 14/12/2026 — Minh, sửa kiểm tra số luồng và chế độ tham số vị trí của matmul_bench

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: sửa hai điểm phát hiện khi rà soát logic toàn project.
- Phần do AI viết: `tests/test_openmp.cpp` chấp nhận số luồng thực tế nhỏ hơn yêu cầu khi `OMP_THREAD_LIMIT` thấp hơn, các trường hợp khác vẫn bắt buộc bằng nhau (cùng quy tắc với `tests/test_matmul_omp.cpp`). `apps/matmul_bench.cpp`: chạy không tham số in hướng dẫn thay vì tự chạy benchmark 256; chế độ tham số vị trí `N [TILE [REPEATS]]` của Hoàng Anh được giữ nguyên nhưng kiểm tra số dương, từ chối chữ, số âm, số 0, quá 3 tham số và kích thước tràn, báo lỗi ra stderr với exit code 1 thay vì dừng do ngoại lệ không được bắt. Chế độ tham số có tên và định dạng CSV không đổi.
- Kiểm chứng: g++ 12.1, `-Wall -Wextra -Wpedantic -Werror -fopenmp`. `test_openmp` đạt khi không giới hạn và khi `OMP_THREAD_LIMIT=2` (yêu cầu 4, thực tế 2). Chạy chế độ vị trí hợp lệ và 7 bộ tham số sai, chạy lại ijk/ikj/rows và block=0 ở chế độ có tên, chạy lại runner và `scaling.py` với cấu hình nhỏ.

## 14/12/2026 — Giang, chạy lặp và thống kê thời gian

- Công cụ: OpenAI Codex. Prompt chính: pull code mới nhất, hoàn thiện phần chạy lặp/lưu CSV và thống kê/vẽ thời gian, sau đó hướng dẫn tự commit bằng câu tiếng Việt có dấu.
- Phần hỗ trợ: configs/dot.json, configs/smoke.json, scripts/bench_common.py, run_benchmarks.py, summarize.py, plot_timing.py, tests/test_benchmark_tools.py, requirements.txt và tài liệu. Tái sử dụng bản công cụ từng kiểm chứng, cập nhật để nhận baseline từ cấu hình mới và CSV chuẩn của nhóm. Không thay đổi mã C++, CMake hay script scaling/runner ma trận của Minh.
- Rà soát: warmup không xuất CSV; ít nhất 5 mẫu/cấu hình; ghi mỗi mẫu và trạng thái metadata; xác minh tham số, lỗi chương trình, build và số thread thực tế. Thống kê không trộn block, SIMD, kích thước, seed, thread hoặc build. Không tạo số liệu giả.
- Kiểm chứng: GCC 15.2.0, CMake 4.5.1/Ninja 1.13.2, Windows, Release. Sáu test Python đạt; 12/12 CTest đạt sau build lại main mới. Runner tạo 60 mẫu vector và 135 mẫu ma trận nhỏ; các file CSV, summary và hình đi kèm là số đo thực. Kiểm tra khả năng dùng CSV với script scaling hiện có.
- Hạn chế: ma trận nhỏ chỉ kiểm tra quy trình; chưa đo toàn bộ study lớn. Cần bổ sung RAM/lõi vật lý vào metadata trước khi dùng báo cáo. Các kiểm tra thống kê dùng số biết trước chỉ trong test, không trộn vào kết quả thực nghiệm.
- Trạng thái: chưa stage/commit/push; người dùng tự review và commit. Thông điệp commit được hướng dẫn bằng tiếng Việt có dấu, không có mã đầu việc.

## 16/12/2026 — Minh, chạy thử tích hợp từ build đến biểu đồ

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: hoàn thành M09 và kiểm tra lại logic toàn project.
- Phần do AI làm: build bằng CMake/Ninja, chạy CTest và test công cụ Python, thêm `configs/matmul_omp_small.json`, chạy runner, summarize, plot_timing và scaling, lưu kết quả vào `results/m09/` kèm README (lệnh, môi trường, bảng truy ngược tệp). Sửa `scripts/scaling.py`: ghép cặp theo cả `build_id` của runner chung, không ghi đè CSV hoặc hình đã có, đặt tên hình theo tên CSV output, ghi tên CSV gốc và build_id trên hình, thêm cột `speedup_vs_1thread_*`. Thêm mục hướng dẫn ngắn vào `README.md` và `results/README.md`.
- Kiểm chứng: CMake 4.5.1, Ninja, MinGW-w64 g++ 12.1 Release; CTest 12/12, `tests/test_benchmark_tools.py` 6/6. Chạy 330/330 lượt đo hợp lệ (66 cấu hình), 60 dòng scaling, 3 biểu đồ; xem lại hình. Chạy lại `scaling.py` trên CSV kiểm chứng của Giang (vector và ma trận) và trường hợp trộn hai build (không ghép mốc của build khác).
- Phát hiện khi rà soát: (1) mốc `blocked` chậm hơn `rows`/`tiles` 1 luồng khoảng 1,3 lần vì GCC inline vòng lặp tile vào `matmul_tile`; đã xác nhận bằng `nm`/`objdump`, phép đo ghim một lõi P và chương trình đo trong cùng tiến trình (chênh không quá 10%); (2) ma trận nhỏ đo một lần mỗi tiến trình dao động tới 3 lần do CPU lai P/E; (3) runtime libgomp của MinGW 12.1 làm test OpenMP crash nếu không dùng DLL MSYS2. Ghi chi tiết trong `results/m09/README.md`. Không sửa mã C++ của thành viên khác.
- Hạn chế: chưa chạy bộ đo chính thức; số liệu nhỏ chỉ để kiểm chứng quy trình. CMake, Ninja và matplotlib cài trong môi trường ảo ở `build-m09/` (bị Git bỏ qua) chỉ để kiểm chứng.

## 16/12/2026 — Minh, rút ngắn bước kiểm chứng kết quả của matmul_bench

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: "Làm M10 cho mình nhé, viết code thật chuẩn".
- Phần do AI làm: tách kiểm chứng ra `include/matmul_verify.hpp`, `src/matmul_verify.cpp` (thư viện `matmul_verify`); chế độ full duyệt B theo hàng, giữ nguyên tham chiếu long double và tiêu chí cũ; chế độ sampled đối chiếu đầy đủ 8 hàng (luôn có hàng đầu, hàng cuối) và kiểm tra Freivalds 2 lần với trọng số ngẫu nhiên trong ±[1,2), ngưỡng theo cận sai số làm tròn 8(K+N)u·(|A||B|1)_i. Thêm `--verify auto|full|sampled` vào `apps/matmul_bench.cpp` (auto: full khi M·K·N <= 2^27). Thêm `tests/test_matmul_verify.cpp`, 3 test CTest cho tùy chọn mới, mục mô tả trong `docs/benchmark.md`. Không đổi cột CSV, runner hay phần đo thời gian.
- Kiểm chứng: g++ 12.1 `-Wall -Wextra -Wpedantic -Werror -Wshadow -Wconversion` ở -O2 và -O0; test mới 526/526; CMake/Ninja Release CTest 16/16; test công cụ Python 6/6. Chế độ full cho abs_error và valid trùng từng bit với cách cũ (kể cả khi có phần tử sai). Thử 7 bản cố ý làm hỏng (bỏ Freivalds, 0 lần chiếu, ngưỡng 0, mất hàng cuối, tham chiếu double, sai biên 2^27, trọng số ±1): test bắt cả 7. Siết ngưỡng chặt hơn 1000 lần vẫn chấp nhận mọi kết quả đúng của tiles/rows/blocked/ikj ở 1024 và 2048, dữ liệu dương và có dấu. Runner chung chạy 50 mẫu 256/1024 trong 12 s, mọi dòng valid=1; n=1024 giảm từ 7,2 s xuống 0,3 s mỗi tiến trình, n=2048 còn khoảng 1,3 s.
- Hạn chế: ở chế độ sampled, abs_error chỉ tính trên các hàng đã đối chiếu đầy đủ. Chưa thử với MSVC (long double bằng double; ngưỡng Freivalds đã tính theo độ chính xác double nên vẫn đúng).

## 16/12/2026 — Minh, chọn mốc và phương án so sánh trong scaling.py

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: "Làm M11 cho mình nhé, viết code chuẩn chỉ cho mình".
- Phần do AI làm: thêm vào `scripts/scaling.py` các tùy chọn `--baseline`, `--compare` (cú pháp `khóa=giá trị`, khóa problem/algorithm/block/simd/requested_threads/actual_threads/source) và `--x-axis size|block`. Mốc và phương án ghép theo bài toán, M, K, N, seed, build; mỗi cấu hình phải có đúng một mốc 1 luồng; cột efficiency chỉ xuất hiện khi có phương án nhiều luồng; biểu đồ speedup có đường bằng mốc. Kiểm tra trùng mẫu chuyển sang các dòng được dùng và gợi ý `source=` khi hai CSV đo cùng cấu hình. Chế độ mặc định giữ nguyên. Thêm `tests/test_scaling.py` và mục hướng dẫn trong `docs/benchmark.md`.
- Kiểm chứng: `tests/test_scaling.py` 13 test (15 subtest) và `tests/test_benchmark_tools.py` 6 test đều đạt. Chế độ mặc định chạy lại trên `results/m09/matmul_omp_small_raw.csv` cho CSV trùng từng byte với bản đã commit. Tỉ số trên `results/verification/matrix_raw.csv` khớp median tính độc lập. Thử 8 bản cố ý làm hỏng (đảo tỉ số, luôn in efficiency, bỏ kiểm tra trùng, bỏ kiểm tra mốc mơ hồ, bỏ kiểm tra chồng lấn, bỏ qua source=, dùng trung bình thay median, tạo thư mục hình trước khi kiểm tra): test bắt cả 8. Xem lại hình theo kích thước và theo block.
- Hạn chế: số liệu tuần tự chính thức chưa có (chờ H11); hình theo block mới thử trên dữ liệu tổng hợp.

## 16/12/2026 — Hoàng Anh, thống nhất mã máy nhân tile bằng noinline

- Công cụ: Antigravity. Yêu cầu chính: pull code mới nhất từ `main` và tiếp tục các phần việc của Hoàng Anh trong bảng Excel phân công, mỗi task 1 commit, tên commit không chứa mã việc.
- Phần hỗ trợ: thêm macro `MATMUL_NOINLINE` (`__declspec(noinline)` cho MSVC, `__attribute__((noinline, noclone))` cho GCC, `__attribute__((noinline))` cho Clang) và gắn lên định nghĩa `matmul_tile_block` trong `src/matmul_seq.cpp` để `matmul_tile`, `matmul_rows` và `matmul_tiles` dùng chung một bản mã máy thay vì bị inline khác nhau. Không đổi chữ ký hàm hay mã của thành viên khác.
- Kiểm chứng: biên dịch Release bằng MSVC 19.43.34809 (x64, C++17, `/O2 /DNDEBUG /W4 /WX`) ở cả ba chế độ `/openmp:experimental`, `/openmp` và không OpenMP (không có cảnh báo/lỗi). `dumpbin /disasm` trên `matmul_seq.obj` xác nhận `matmul_tile` gọi gián tiếp qua địa chỉ hàm `matmul_tile_block` (không inline). Chạy đủ 16 bài kiểm tra/smoke CLI tương ứng `CMakeLists.txt`: `test_dot_product` đạt, `test_matmul_seq` 297/297 (`omp_simd_active=1`), `test_matmul_omp` 1060/1060 (trùng bit với `matmul_tile`), `test_matmul_verify` 526/526, `test_openmp` đạt (1/1, 2/2, 4/4), cùng toàn bộ lệnh smoke `dot_bench` và `matmul_bench`. Đo xen kẽ 5 lượt (+1 warmup) ở `n=1024, block=64`, 1 luồng: `blocked` median 0,3996 s, `rows` 0,4222 s (lệch -5,35%), `tiles` 0,4312 s (lệch -7,32%), đều dưới ngưỡng 10%.
- Hạn chế: máy chưa có MinGW-w64/GCC 64-bit trong PATH (và `C:\MinGW\bin\g++.exe` lỗi DLL relocation khi chạy), nên chưa đo trực tiếp trên GCC; nhánh `#elif defined(__GNUC__)` dùng `__attribute__((noinline, noclone))` chuẩn GCC và cần Minh/Giang xác nhận thêm khi build trên MinGW. Các phép đo `n=1024` trên chỉ phục vụ kiểm tra chênh lệch mã máy, không phải bộ đo chính thức (máy đang dùng pin, chưa có G10/G15 của Giang).

## 16/12/2026 — Giang, tự ghi thông tin môi trường đo

- Công cụ: OpenAI Codex. Yêu cầu chính: thực hiện phần tự ghi môi trường trong bảng phân công thí nghiệm; hướng dẫn người dùng tự commit lên main bằng thông điệp tiếng Việt có dấu, không có mã hành động.
- Phần hỗ trợ: scripts/environment_info.py, tích hợp scripts/run_benchmarks.py, tests/test_benchmark_tools.py và tài liệu. Không sửa nguồn C++ hoặc các script của thành viên khác. File Excel chỉ đọc, không lưu lại.
- Kiểm chứng: 9 test Python đạt; test parser topology lõi P/E, dữ liệu sai/truncated, API không truy cập được và metadata/cleanup probe runtime. Chạy configs/smoke.json bằng binary ma trận hiện có vào build/environment-check để kiểm tra file môi trường, không dùng làm số đo chính thức.
- Môi trường thực đọc được: Intel Core i5-1235U, 10 lõi vật lý (2 lớp hiệu năng, 8 lớp tiết kiệm), RAM từ GlobalMemoryStatusEx, trạng thái nguồn qua Windows API/powercfg; macro probe OpenMP 201511. DLL libgomp không có version resource nên version null kèm lý do và SHA256, không tự gán phiên bản.
- Hạn chế: thu thập chi tiết tự động dành cho Windows. Macro/runtime từ probe cùng compiler và thư mục binary, không trích trực tiếp metadata build của benchmark; cần truyền đúng compiler thực dùng. Trạng thái nguồn chỉ chụp trước warmup.
- Trạng thái: chưa stage/commit/push; người dùng tự review và commit.

## 16/12/2026 — Giang, đo tích vô hướng trên một máy

- Công cụ: OpenAI Codex. Yêu cầu: tiếp tục bộ đo vector theo phân công và hướng dẫn người dùng tự commit bằng tiếng Việt có dấu, không có mã hành động.
- Phần hỗ trợ: configs/dot.json thêm mức 8 và 10 luồng theo 10 lõi vật lý đọc từ Windows; cập nhật số cấu hình trong test Python; sửa import argparse bị thiếu ở plot_timing.py; tạo results/dot gồm CSV gốc/môi trường/tổng hợp, biểu đồ compute và total, README tái lập.
- Kiểm chứng: build Release bằng CMake/Ninja, GCC 15.2.0; 16/16 CTest và 9 test Python đạt. Runner chạy 18 cấu hình, mỗi cấu hình 1 warmup + 5 mẫu. 90 mẫu thực đều valid=1, số luồng thực tế khớp; kiểm tra độc lập repeat 1..5 và median/min/max mọi phạm vi. Không sửa tay CSV hoặc sinh số liệu giả.
- Điều kiện chạy: i5-1235U, 10 lõi vật lý (2P/8E), 12 luồng logic, cắm sạc, pin 93%, High performance khi đo; khôi phục Balanced sau phép đo. Không tự đóng ứng dụng của người dùng, chưa xác nhận không có ứng dụng nền nặng. README nêu rõ giới hạn này và yêu cầu xác nhận/đo lại trước khi nhận số liệu chính thức.
- Trạng thái: chưa stage/commit/push phần mới; người dùng review và tự commit. Chưa thực hiện phân tích speedup và đánh giá kết quả trong phần này.

## 17/12/2026 — Minh, chạy bộ đo chính thức nhân ma trận song song

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: "Tiếp tục làm M12 cho mình nhé, kiểm thử lại toàn bộ code xem đã ổn chưa nhé".
- Phần do AI làm: build sạch Release bằng CMake/Ninja với MinGW-w64 GCC 12.1, chạy CTest và toàn bộ test Python; thêm 2048 và 16 luồng vào `configs/matmul_omp.json`; sửa `tests/test_benchmark_tools.py` để số job mong đợi tính từ cấu hình thay vì ghi cứng 66; chạy `run_benchmarks.py`, `summarize.py`, `plot_timing.py`; viết `results/matmul_omp/README.md` và thêm dòng vào `results/README.md`.
- Kiểm chứng: CTest 16/16, test Python 22/22 (15 subtest), không có cảnh báo khi build. Trước khi đo xác nhận cắm sạc và Power mode Best performance qua `environment_info.windows_power`. 520/520 mẫu valid=1, 104 cấu hình đủ repeat 1..5, actual_threads bằng requested_threads, mốc blocked 1 luồng, một build_id; summary khớp tính lại độc lập. Bộ đo chạy 314 s. Xem lại hình thời gian.
- Hạn chế: mẫu 1 luồng ở kích thước lớn chia hai cụm (nhiều khả năng do lõi P/E), ghi trong README để phân tích ở M13/M14. Chưa tính speedup (M13).

## 17/12/2026 — Minh, tính speedup và efficiency cho nhân ma trận song song

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: "Làm M13 cho mình nhé, thực hiện đúng quy trình, sau đó kiểm tra lại thật cẩn thận giúp mình".
- Phần do AI làm: chạy `scripts/scaling.py` trên `results/matmul_omp/matmul_omp_raw.csv` sinh `matmul_omp_scaling.csv` và hai hình rows/tiles; viết mục M13 trong `results/matmul_omp/README.md`. Không sửa code hay số liệu gốc.
- Kiểm chứng: tính lại độc lập 960 giá trị (speedup, efficiency, median, mốc, so với 1 luồng; compute_s và total_s), sai lệch tương đối tối đa 4,3e-9; đủ 96 dòng; median khớp summary. Xem lại hai hình. Ghim tiến trình 1 luồng vào lõi P (CPU 0, 6) và lõi E (CPU 8, 15) ở n=1024 block 64: cùng loại lõi thì blocked, rows, tiles chênh ≤ 5%, lõi E chậm hơn khoảng 1,65 lần, giải thích speedup 1 luồng lệch khỏi 1 và efficiency vượt 1. Tính thêm speedup theo min để kiểm tra độ nhạy.
- Hạn chế: mốc 1 luồng không ghim lõi nên median ở 512 dao động mạnh; kết luận chính dựa trên 1024 và 2048. Phép đo ghim lõi chỉ dùng để kiểm chứng, không thay số liệu chính thức.

## 17/12/2026 — Minh, ảnh so sánh rows và tiles

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: "Tiếp tục làm M17 cho mình nhé, thực hiện thật chuẩn chỉ các bước".
- Phần do AI làm: thêm `partition_panels` và `plot_partitions` vào `scripts/scaling.py`, chế độ mặc định tự vẽ `<output>_<problem>_partitions.png` khi bài toán có từ hai cách phân hoạch; lỗi khi vẽ ở chế độ mặc định báo gọn thay vì traceback. Thêm 4 test vào `tests/test_scaling.py`. Sinh `results/matmul_omp/matmul_omp_scaling_matmul_partitions.png`, viết mục M17 trong `results/matmul_omp/README.md` và đoạn mô tả trong `docs/benchmark.md`.
- Kiểm chứng: test Python 26 test đạt (15 subtest), gồm test so dữ liệu được vẽ với CSV scaling và test giới hạn trục của từng ô. 8 bản cố ý làm hỏng đều bị bắt (trục efficiency bị cắt, vẽ total thay compute, bỏ một phương án, mất mức luồng cuối, bỏ kiểm tra build, trục không từ 0, bỏ kiểm tra file đã có, không gọi trong CLI). Chạy lại trên dữ liệu M12: CSV scaling và hai ảnh M13 trùng từng byte với bản đã commit. Xem lại ảnh, phát hiện và sửa lỗi trục efficiency chung bị cắt ở 1,05. Đối chiếu phần giải thích trong README với `src/matmul_omp.cpp` và tính tỉ số thời gian tiles/rows độc lập với mốc.
- Hạn chế: ảnh chỉ dùng compute_s; total_s có trong ảnh M13. Không sửa số liệu đo.

## 17/12/2026 — Hoàng Anh, chạy bộ đo chính thức nhân ma trận tuần tự

- Công cụ: Antigravity. Yêu cầu chính: pull code mới nhất từ `main` và chạy bộ đo chính thức ma trận tuần tự cho 3 study `loop_order`, `block_sweep`, `simd_pair` của `configs/matmul_seq.json`, xuất CSV gốc, `.environment.json`, summary và ảnh thời gian vào `results/matmul_seq/`.
- Phần hỗ trợ: cài WinLibs MinGW-w64 GCC `16.2.0` (POSIX/UCRT, 64-bit, kèm CMake `4.4.4` và Ninja `1.13.2`) theo yêu cầu người dùng để dùng trực tiếp các script đo của nhóm mà không sửa mã nguồn C++ hay script; build sạch Release vào `build/h11-release/` (bị Git bỏ qua); chạy `scripts/run_benchmarks.py`, `scripts/summarize.py` và `scripts/plot_timing.py` (cả `compute_s` và `total_s`) cho cả 3 study; viết `results/matmul_seq/README.md` và cập nhật `results/README.md`.
- Kiểm chứng: CTest `16/16` (`1,21 s`), test Python `26/26` (`test_benchmark_tools.py` 9/9, `test_scaling.py` 17/17). Kiểm tra báo cáo vector hóa `-fopt-info-vec-optimized` trên GCC `16.2.0` xác nhận `matmul_tile_block_simd` được vector hóa (`16 byte vectors, unroll factor 2`, không aliasing versioning), `matmul_tile_block_nosimd` không vector hóa, và `nm` xác nhận không có bản clone của `matmul_tile_block`. Chạy thử 1 lượt `n=2048` trước để ước lượng thời gian. Bộ đo chính thức chạy trên Intel Core i9-13900H (14 lõi vật lý: 6P/8E, 20 luồng logic, ~15,67 GiB RAM), cắm sạc, Power mode Best Performance (`effective_mode_guid = ded574b5-45a0-4f42-8737-46345c09c238`), `_OPENMP = 202111`, tổng thời gian `649,1 s`. Kiểm tra độc lập: `135/135` dòng `valid = 1`, `actual_threads = 1`, đúng 5 lượt `repeat` `1..5` cho cả 27 cấu hình, cùng một `build_id` (`697a210f7d3902b1`), `max_abs_error = 2,88e-12`, mọi giá trị median/min/max trong 3 file summary khớp CSV gốc (`<= 1e-15`). Đã xem trực tiếp 3 ảnh `*_compute.png` và chạy thử `scripts/scaling.py` vào thư mục tạm để xác nhận tương thích cho bước tính speedup tiếp theo.
- Hạn chế: không tự đóng toàn bộ ứng dụng nền của người dùng và không ghim lõi (nên `ijk` ở `n=2048` phân tán `36,0–101,4 s` do lập lịch P/E và cache conflict miss); các lưu ý này được ghi rõ trong `results/matmul_seq/README.md`. Chưa xuất speedup hoặc bài đánh giá (để riêng cho hai task kế tiếp).

## 17/12/2026 — Hoàng Anh, đo lại riêng ijk ở n=2048 và bổ sung ghi chú phân tán

- Công cụ: Antigravity. Yêu cầu chính: xử lý góp ý rà soát bộ đo ma trận tuần tự bằng cách chạy lại riêng `ijk` ở `n = 2048` (cắm sạc, Best Performance, không dùng máy), và ghi rõ chênh lệch giữa hai lần đo `blocked (B=64, n=2048)` cũng như khác biệt máy/compiler.
- Phần hỗ trợ: chạy `scripts/run_benchmarks.py` với cùng binary `build/h11-release/matmul_bench.exe` (`build_id = 697a210f7d3902b1`) cho cấu hình riêng `ijk n = 2048` (1 warmup + 5 lượt, không ghi đè `loop_order_raw.csv`), xuất `results/matmul_seq/ijk_2048_raw.csv`, `.environment.json`, `summary.csv`, `compute.png`, `total.png`; chạy kiểm tra chẩn đoán ghim lõi P (`CPU 0`) và lõi E (`CPU 12`) ngoài CSV chính thức; cập nhật `results/matmul_seq/README.md` và `results/README.md`.
- Kiểm chứng: `5/5` mẫu `valid = 1`, `actual_threads = 1`, `repeat = 1..5`, cùng `build_id = 697a210f7d3902b1`, pin 95%, Best Performance (`ded574b5-45a0-4f42-8737-46345c09c238`), thời gian chạy `652,2 s`, summary khớp CSV gốc (`<= 1e-15`). Năm mẫu gom chặt `104,490–109,825 s` (median `107,550 s`, `max/min = 1,051`, giảm mạnh so với `2,814` của lần trước). Phép ghim lõi cho thấy `ijk 2048` chậm tương đương trên cả lõi P (`91,421 s`) và lõi E (`97,002 s`), trong khi `blocked(64) 2048` nhanh hơn `1,47×` trên lõi P (`2,086 s` so với `3,076 s`). Đã xem trực tiếp `ijk_2048_compute.png`.

## 17/12/2026 — Minh, chọn kích thước trong scaling.py

- Công cụ: Claude Code (Claude Opus 5.5). Yêu cầu: "Sửa scaling.py thêm khóa m, k, n cho mình nhé", sau khi rà soát H11 cho thấy không dùng được `ijk_2048_raw.csv` làm mốc riêng cho n=2048.
- Phần do AI làm: thêm m, k, n vào khóa chọn của `--baseline`/`--compare` trong `scripts/scaling.py` (so như số nguyên), cập nhật trợ giúp CLI; thêm 3 test và mở rộng test phân tích khóa trong `tests/test_scaling.py`; thêm lệnh mẫu dùng lần đo lại vào `docs/benchmark.md`.
- Kiểm chứng: test Python 29 test đạt (19 subtest). Trên dữ liệu `results/matmul_seq`, so `blocked` (loop_order) với `ijk` đo lại ở n=2048 cho speedup 42,94, khớp median tính độc lập và số trong README của Hoàng Anh. Chế độ mặc định cho CSV m09 trùng từng byte. Thử 3 bản cố ý làm hỏng (đọc nhầm cột n/m, k/n, không chuẩn hóa số): đều bị bắt sau khi thêm test ma trận chữ nhật.
- Hạn chế: không sửa số liệu hay README của Hoàng Anh.

## 17/12/2026 — Hoàng Anh, tính speedup các bước tối ưu nhân ma trận tuần tự

- Công cụ: Antigravity. Yêu cầu chính: pull code mới nhất từ `main` (`49e9aaf`, đã bổ sung khóa chọn `m`, `k`, `n` trong `scripts/scaling.py`) và tính speedup tuần tự (`ikj` so với `ijk`, `blocked` so với `ijk` theo từng block, `simd=on` so với `simd=off`, và đối chiếu `n=2048` với `ijk_2048_raw.csv`).
- Phần hỗ trợ: chạy 4 lệnh `scripts/scaling.py` đúng theo mẫu trong `docs/benchmark.md` (dùng `source=block_sweep_raw.csv` cho `block_speedup.csv` để tránh trùng mẫu và `source=ijk_2048_raw.csv,n=2048` cho bản đối chiếu đo lại `n=2048`), sinh 4 file CSV và 4 biểu đồ PNG trong `results/matmul_seq/`; cập nhật `results/matmul_seq/README.md` và `results/README.md`. Không sửa mã nguồn C++, script hay CSV đo gốc.
- Kiểm chứng: tính lại độc lập 138 giá trị số (23 dòng × `baseline`/`median`/`speedup` cho cả `compute_s` và `total_s`) từ CSV gốc, sai lệch tương đối tối đa `4,11e-9` (do làm tròn 9 chữ số của CSV); các median khớp `*_summary.csv` (`<= 1e-15`); xác nhận không có cột `efficiency_*`, mọi dòng đủ 5 mẫu và cùng `build_id = 697a210f7d3902b1`. Đã xem trực tiếp cả 4 biểu đồ PNG và chạy lại `tests/test_scaling.py` (20/20 test đạt).
- Hạn chế: chưa có bài đánh giá chi tiết theo bộ nhớ đệm và biểu đồ tách thời gian `init_s`/`compute_s`/`io_s` (để riêng cho bước đánh giá sau khi công cụ vẽ cột chồng hoàn tất).

## 17/12/2026 — Giang, speedup và efficiency tích vô hướng

- Công cụ: OpenAI Codex. Yêu cầu: tiếp tục tính scaling vector theo bảng phân công và hướng dẫn người dùng tự commit bằng tiếng Việt có dấu.
- Thực hiện: pull main mới nhất, dùng scripts/scaling.py hiện có với results/dot/dot_raw.csv; xuất dot_scaling.csv và dot_scaling_dot_omp.png, bổ sung giải thích/tái lập trong results/dot/README.md. Không sửa thuật toán hay mã của thành viên khác.
- Kiểm chứng: 20 test scaling đạt. Đối chiếu độc lập median từ 90 mẫu gốc, 15 cấu hình omp, mỗi cấu hình/mốc đủ 5 lượt; mọi speedup/efficiency compute và total khớp trong sai số làm tròn CSV. Đã xem ảnh để kiểm tra trục, chú giải và nguồn dữ liệu.
- Kết quả kiểm tra mốc 1 luồng: speedup compute khoảng 0.629/1.206/0.981 theo ba kích thước; không khẳng định mọi giá trị đều gần 1. Giữ nguyên số đo và nêu giới hạn; chưa cô lập nguyên nhân khác biệt và chưa xác nhận mọi ứng dụng nền lúc đo đã đóng.
- Trạng thái: chưa stage/commit/push; người dùng tự review và commit. Thông điệp commit hướng dẫn không có mã hành động.

## 17/12/2026 — Giang, biểu đồ tách thời gian

- Công cụ: OpenAI Codex. Yêu cầu: thêm công cụ cột chồng median khởi tạo/tính toán/I/O, giữ nguyên chế độ vẽ cũ và kiểm thử trước khi làm đánh giá.
- Thực hiện: scripts/plot_timing.py thêm --mode stacked, hàm kiểm tra dữ liệu và dấu median total độc lập; bổ sung tests/test_benchmark_tools.py; tạo ảnh cho summary vector/ma trận verification và bộ vector hiện tại. Giữ nguyên CSV gốc/tổng hợp và script thành viên khác.
- Kiểm chứng: 11 kiểm thử Python đạt, gồm ảnh PNG từ CLI ở cả chế độ mặc định và stacked, ca zero, NaN/Inf/âm và trường hợp tổng median khác median tổng. Đã tạo ba ảnh; khoảng lệch tương đối tối đa 5.24%, 6.27%, 5.78% tương ứng vector verification, matrix verification, vector hiện tại. Cảnh báo >5% được giữ để người đọc thấy rõ, không rescale hoặc sửa số liệu.
- Hạn chế: median không có tính cộng; total_s có overhead. I/O=0 không tạo phần cột có độ rộng. Dữ liệu verification chỉ kiểm tra công cụ, không dùng thay bộ vector hiện tại để đánh giá.
- Trạng thái: chưa stage/commit/push; người dùng tự review và commit bằng thông điệp tiếng Việt có dấu, không có mã hành động.

## 18/12/2026 — Giang, đánh giá tích vô hướng và PCAM

- Công cụ: OpenAI Codex. Yêu cầu: hoàn thiện đánh giá kết quả tích vô hướng và thiết kế PCAM, hướng dẫn người dùng tự commit với tên tiếng Việt có dấu, không có mã công việc.
- Phần hỗ trợ: results/dot/README.md bổ sung bảng 18 cấu hình median/min–max từ dot_summary.csv, ảnh, môi trường, phân tích compute/total, chi phí OpenMP, băng thông hiệu dụng, Amdahl và khả năng ảnh hưởng P/E; docs/pcam.md mô tả Partitioning, Communication, Agglomeration, Mapping theo src/dot_product.cpp.
- Kiểm chứng: đối chiếu bảng và các tỷ số với CSV gốc/tổng hợp/scaling; kiểm tra liên kết nội bộ. Dùng số đo hiện có, không chỉnh raw/summary/scaling, không chạy lại hoặc tạo số liệu. Băng thông hiệu dụng và giới hạn Amdahl là phép tính từ số liệu có nêu công thức, không nhận là phép đo counter hoặc serial fraction thực.
- Giới hạn: dữ liệu chưa xác nhận mọi ứng dụng nền nặng được đóng; khoảng min–max chồng lấn, speedup 1 luồng lệch 1 được giữ. Không khẳng định DRAM bão hòa hoặc quy thay đổi hiệu năng trực tiếp cho P/E khi chưa kiểm tra affinity/counter. Phần PCAM ma trận dành cho thành viên phụ trách.
- Trạng thái: chỉ sửa tài liệu, chưa stage/commit/push; người dùng review và tự commit.

## 18/12/2026 — Giang, đo lặp và giảm đồng bộ tích vô hướng

- Công cụ: OpenAI Codex. Yêu cầu: thêm chế độ đo lặp cùng tiến trình và warmup, tối ưu đồng bộ, kiểm thử/đo lại, giữ nguyên số liệu cũ và hướng dẫn tự commit bằng tiếng Việt có dấu.
- Mã sửa: src/dot_product.cpp thay single bằng master và omp for nowait, giữ barrier cuối parallel và reduction. apps/dot_bench.cpp giữ chế độ single và thêm repeated với samples/warmups, ghi setup_s riêng, total_s theo lần gọi sau setup. Runner hỗ trợ repeated cho vector và ghi protocol vào build_id/metadata. Cập nhật CMake smoke test, test CLI và tài liệu.
- Kiểm chứng: GCC 15.2.0 Release, CMake/Ninja; 17/17 CTest, 2 nhóm test CLI (18 tổ hợp protocol/đầu vào và 7 ca sai), test vector với OMP_THREAD_LIMIT=2, 11 test công cụ và 20 test scaling đạt. Lần đầu gọi test công cụ thiếu PYTHONPATH thư viện matplotlib, đã thiết lập lại thư viện trong build/python-deps và chạy đạt.
- Đo thật: 3 bộ control_repeated, optimized_process, optimized_repeated tại results/dot_recheck, mỗi bộ 90 mẫu (18 cấu hình, 5 mẫu sau 1 warmup), nguồn High performance và cắm sạc; khôi phục Balanced. Đối chiếu độc lập 54 dòng summary, 45 dòng scaling từ 270 mẫu. Lưu mã đối chứng đồng bộ cũ để tái lập. Không xóa kết quả chậm hơn; chưa xác nhận ứng dụng nền và các bộ không ghép cặp xen kẽ theo thời gian.
- Bảo toàn: SHA256 mọi file cũ trong results/dot trước/sau giống nhau, không sửa số liệu cũ hoặc mã ma trận/scaling. Chi phí total ở hai chế độ khác phạm vi, tài liệu giải thích không so trực tiếp để tuyên bố tăng tốc toàn chương trình. Các mẫu repeated có tương quan.
- Trạng thái: chưa stage/commit/push; người dùng tự review và commit. Không có mã hành động trong thông điệp được đề xuất.

## 18/12/2026 — Hoàng Anh, đánh giá kết quả nhân ma trận tuần tự và ảnh tách thời gian

- Công cụ: Antigravity. Yêu cầu chính: pull code mới nhất từ `main` (`435e909`, đã có công cụ vẽ cột chồng trong `scripts/plot_timing.py`), tạo ảnh tách thời gian `init_s`/`compute_s`/`io_s` và hoàn thiện bài đánh giá kết quả nhân ma trận tuần tự trong `results/matmul_seq/README.md`.
- Phần hỗ trợ: chạy `scripts/plot_timing.py --mode stacked` cho cả 3 study (`loop_order_stacked.png`, `block_sweep_stacked.png`, `simd_pair_stacked.png`), truy vấn phân cấp bộ nhớ đệm thực tế của Intel Core i9-13900H qua Windows API `GetLogicalProcessorInformationEx(RelationCache)` (`L1D 48 KiB/32 KiB`, `L2 1,25 MiB/2 MiB`, `L3 24 MiB`, line `64 B`), bổ sung bảng đầy đủ median và `min–max` từ cả 4 file `*_summary.csv`, phân tích tách thời gian, bộ nhớ đệm theo thứ tự vòng lặp và block (`B=64` tối ưu nhất), đối chiếu hiệu quả SIMD (`1,61–2,16×` với vector 16 byte SSE2 của `-O3`) với `docs/simd.md`, báo đủ speedup theo median lẫn min cho `n=2048`, nêu rõ chênh lệch `~22,7%` giữa hai lần đo `blocked(64)` và lưu ý khác máy/compiler. Cập nhật `results/README.md`. Không sửa mã C++, script hay CSV gốc/tổng hợp/speedup.
- Kiểm chứng: chạy `tests/test_benchmark_tools.py` đạt 11/11; 3 ảnh cột chồng có độ lệch tương đối giữa tổng 3 median thành phần và median tổng lần lượt `0,47%`, `1,05%`, `0,99%` (không vượt ngưỡng cảnh báo `5%`), đã mở xem trực tiếp cả 3 ảnh PNG; kiểm tra tự động toàn bộ liên kết nội bộ và đối chiếu từng giá trị trong bảng với các file `*_summary.csv` và `*_speedup.csv` hiện có.
- Hạn chế: GFLOP/s hiệu dụng tính theo công thức `2*n^3 / median(compute_s)` từ thời gian đo, không phải bộ đếm phần cứng; nhận xét nguyên nhân chênh lệch giữa hai lần đo `blocked(64)` (nhiệt độ/lập lịch P-E) và độ phân tán `ijk` ở `n=2048` dựa trên dữ liệu quan sát cùng phép ghim lõi bổ trợ đã ghi rõ. Chưa viết mục PCAM ma trận (để riêng cho bước kế tiếp).

## 18/12/2026 — Minh, sửa lỗi sau rà soát tích vô hướng và ma trận tuần tự

- Công cụ: Claude Code. Yêu cầu: sửa các lỗi tìm được khi rà soát các commit mới nhất và tạo commit.
- Phần AI viết: `scripts/run_benchmarks.py` chỉ đưa measurement_mode vào build_id khi chạy repeated, để build_id của chế độ process ghép được với dữ liệu đo trước đó; chuyển `import math` lên đầu tệp. `tests/test_dot_bench_cli.py` nhận đường dẫn chương trình qua tham số hoặc biến `DOT_BENCH_EXE`, bỏ qua khi không có, nên `pytest tests` và `unittest discover` không còn lỗi; thêm test CTest `dot_bench_cli`. Bỏ chú thích và docstring trái quy ước trong `src/dot_product.cpp`, `scripts/plot_timing.py`, `scripts/run_benchmarks.py`. Ghi rõ nguồn gốc mã đo trong `results/dot/README.md`, `docs/pcam.md` và ghi chú build_id trong `results/dot_recheck/README.md`. Trong `results/matmul_seq/README.md`: giải thích chênh lệch 42,62× và 34,73× ở n = 2048, thêm cấu hình `configs/matmul_seq_ijk_2048.json` và lệnh tái lập lần đo lại, sửa 27,7% thành 27,6%.
- Kiểm chứng: GCC 12.1 Release, CMake/Ninja, CTest 18/18. `python -m pytest -q tests` đạt 33 test, bỏ qua 2 test CLI khi không đặt biến; `unittest discover` đạt; test CLI chạy theo tham số và theo biến môi trường đều đạt. Test mới tính lại build_id của 6 bộ đo đã lưu (4 process, 2 repeated) và khớp hết; hai bản cố ý sai công thức đều bị bắt. `--dry-run` của cấu hình mới ra đúng 1 cấu hình trùng các dòng trong `ijk_2048_raw.csv`. Không sửa số đo, CSV hay ảnh kết quả.

## 18/12/2026 — Minh, đánh giá kết quả nhân ma trận song song

- Công cụ: Claude Code. Yêu cầu: viết đánh giá phần nhân ma trận OpenMP theo bảng phân công (bảng median và min–max, ảnh tách thời gian, so sánh rows/tiles và block 32/64, ảnh hưởng lõi P/E và siêu phân luồng, Amdahl, môi trường đo).
- Phần AI viết: mục "Đánh giá kết quả (M14)" trong `results/matmul_omp/README.md` gồm 7 mục; 4 ảnh `matmul_omp_stacked_<n>.png` vẽ bằng `plot_timing.py --mode stacked` của Giang từ summary lọc theo kích thước; lệnh tái lập bằng PowerShell; cập nhật `results/README.md`. Không sửa mã, CSV hay ảnh cũ.
- Kiểm chứng: mọi số liệu trong bài được tính lại bằng script từ `matmul_omp_summary.csv`, `matmul_omp_scaling.csv` và `matmul_omp_raw.csv`; đối chiếu từng con số trong văn bản với kết quả tính, sửa 9 chỗ sai lệch hoặc làm tròn trước khi bàn giao. Lệnh tái lập PowerShell cho ảnh 128 và 2048 trùng từng byte với ảnh đã lưu. Đã mở xem ảnh 128, 1024, 2048.
- Hạn chế: phân tích lõi P/E dựa trên tỉ số tốc độ lõi E/P đo ở n = 1024 và mô hình `schedule(static)`, không quan sát trực tiếp vị trí luồng; giả thuyết về xung nhịp và băng thông bộ nhớ chưa được đo.

## 18/12/2026 — Hoàng Anh, bổ sung cơ sở thiết kế tuần tự cho PCAM ma trận

- Công cụ: Antigravity. Yêu cầu chính: viết cơ sở thiết kế tuần tự (lý do chọn thứ tự vòng lặp `i–k–j` bên trong tile và kích thước tile `B = 64`) làm căn cứ cho bước Agglomeration của nhân ma trận trong `docs/pcam.md`.
- Phần hỗ trợ: giữ nguyên toàn bộ phần thiết kế `Tích vô hướng` của Giang trong `docs/pcam.md`, bổ sung mục `Ma trận` với tiểu mục `Agglomeration — gom việc (cơ sở thiết kế tuần tự)` trình bày phân tích cục bộ không gian/thời gian (`i–j–k` → `i–k–j` → `blocked`), bảng đánh đổi kích thước tile `B = 16, 32, 64, 128` so với phân cấp cache L1D/L2/L3 và chi phí gọi kernel `noinline`, cơ sở SIMD ở vòng `j`, tỷ trọng `compute_s` từ biểu đồ tách thời gian, ghi chú độ mịn khi ghép sang `configs/matmul_omp.json` (`blocks = [32, 64]`) và các giới hạn áp dụng; cập nhật mục `Kiểm chứng và liên kết`. Không sửa mã nguồn C++, script, CSV hay phần thiết kế tích vô hướng.
- Kiểm chứng: kiểm tra tự động toàn bộ liên kết nội bộ trong `docs/pcam.md` đều trỏ tới tệp tồn tại; đối chiếu toàn bộ số liệu thời gian, tỉ lệ chênh, số lời gọi kernel và speedup trong mục mới với `results/matmul_seq/*_summary.csv`, `*_speedup.csv` và mã nguồn `src/matmul_seq.cpp`, `include/matmul_tile.hpp`, `src/matmul_omp.cpp`, `docs/simd.md`.
- Hạn chế: các con số thực nghiệm chọn `B = 64` và speedup SIMD thuộc một máy đo tuần tự (Intel Core i9-13900H, GCC 16.2.0, vector 16-byte SSE2) nên không thay thế kiểm chứng trực tiếp trên máy song song; các bước `Partitioning`, `Communication`, `Mapping` và gom việc song song `rows`/`tiles` để trống đúng phạm vi cho bước ghép PCAM ma trận song song.

## 18/12/2026 — Minh, thiết kế PCAM cho nhân ma trận song song

- Công cụ: Claude Code. Yêu cầu: kiểm tra nhanh phần cơ sở tuần tự của Hoàng Anh và viết PCAM cho hai phương án `rows`, `tiles`.
- Kiểm tra phần cơ sở tuần tự: đối chiếu các median, tỉ lệ chênh giữa block, GFLOP/s, tỉ trọng khởi tạo, speedup SIMD và số lần gọi kernel với `results/matmul_seq/*.csv`, và tên hàm, thuộc tính noinline với mã nguồn; không thấy sai lệch.
- Phần AI viết: trong `docs/pcam.md`, mục Ma trận thêm Partitioning (phân rã theo đầu ra, không chia chiều k, bảng số đơn vị việc), Communication (không trao đổi giữa tác vụ, barrier ngầm, kết quả trùng bit, false sharing ở ranh giới tile), Agglomeration mục 5 (độ lớn đơn vị, giới hạn cân bằng tải của lịch tĩnh U / (p · ⌈U/p⌉) đối chiếu số đo), Mapping (num_threads, static và collapse(2), lõi P/E, phương án chưa thử, chọn cấu hình); thêm liên kết phần song song và sửa câu kết. Giữ nguyên nội dung của Hoàng Anh, chỉ đổi tiêu đề mục Agglomeration để ghép.
- Kiểm chứng: số đơn vị việc và giới hạn cân bằng tải tính bằng script; các số đo trích dẫn khớp `results/matmul_omp/matmul_omp_summary.csv`, `matmul_omp_scaling.csv`; mô tả đối chiếu với `src/matmul_omp.cpp`; mọi liên kết tương đối trong tài liệu trỏ tới tệp có thật.
- Hạn chế: ảnh hưởng false sharing ở ranh giới tile và hiệu quả của `schedule(dynamic)` chưa được đo.

## 18/12/2026 — Minh, tổng hợp báo cáo và đối chiếu yêu cầu đề

- Công cụ: Claude Code. Yêu cầu: ghép ba phần đánh giá và PCAM thành báo cáo, đối chiếu từng yêu cầu của đề, quyết định về `docs/cannon.md`, cập nhật README.md và docs/benchmark.md, xóa chú thích trong `src/matmul_omp.cpp`.
- Phần AI viết: `docs/report.md` (phân công, bảng đối chiếu yêu cầu với tệp minh chứng, môi trường ba máy đo, tóm tắt PCAM, kết quả chính ba phần, kiểm thử, hạn chế, tái lập). `docs/cannon.md`: giải thích thuật toán Cannon, chi phí, so sánh với `matmul_tiles`, ghi rõ nhóm không cài đặt. README.md: phần giới thiệu, bảng tài liệu, cây thư mục theo tệp thật, quy trình Git của nhóm, bỏ các câu về bộ khung và việc chưa làm. docs/benchmark.md: bỏ các câu "chờ M04", "CMake chưa được chạy", "dự kiến" và mã việc trong tiêu đề. `src/matmul_omp.cpp`: xóa 4 dòng chú thích, không đổi mã.
- Kiểm chứng: build lại Release, CTest 18/18 và `python -m pytest tests` đạt 33 test, bỏ qua 2 test CLI như thiết kế. Số liệu trong báo cáo lấy từ các README kết quả và đối chiếu lại với CSV; thông tin môi trường lấy từ ba tệp `.environment.json`. Ví dụ dịch khối của Cannon được kiểm tra bằng công thức chỉ số. Mọi liên kết tương đối trong report.md, pcam.md và README.md trỏ tới tệp có thật.
- Hạn chế: chưa cập nhật CONTRIBUTIONS.md; giả định về bộ số liệu tích vô hướng chính thức (results/dot) theo bài đánh giá hiện có của Giang.

## 18/12/2026 — Minh, dọn cấu trúc kho và viết lại README

- Công cụ: Claude Code. Yêu cầu: hệ thống lại thư mục, bỏ tệp và thư mục không cần thiết, viết lại README.md cho chuyên nghiệp, đối chiếu với yêu cầu nộp bài (kho Git, mã nguồn, script, kiểm thử và dữ liệu mẫu, README tái lập, kết quả CSV/JSON, AI_USAGE.md, CONTRIBUTIONS.md, ghi nguồn thư viện ngoài).
- Phần AI làm: xóa `results/m09`, `results/verification`, `configs/matmul_omp_small.json` (dữ liệu chạy thử đã được bộ đo chính thức thay thế), `scripts/run_matmul_benchmarks.py` (runner cũ, bộ đo chính thức dùng `run_benchmarks.py`) và `data/mau`; chuyển 3 test đang đọc dữ liệu chạy thử sang dữ liệu chính thức; viết `data/README.md` mô tả bộ sinh dữ liệu và dữ liệu mẫu nhỏ; viết lại `README.md`, `CONTRIBUTIONS.md`, `results/README.md`; bỏ các câu nhắc tới thư mục đã xóa trong `docs/benchmark.md`, `results/dot/README.md`, `results/matmul_omp/README.md`; thêm `.pytest_cache/` vào `.gitignore`.
- Kiểm chứng: ví dụ giá trị trong `data/README.md` lấy từ chương trình chạy thật với `generate_vector(3, 42)`; số commit trong CONTRIBUTIONS.md đếm bằng `git log --no-merges`; build lại từ đầu vào `build/release`, CTest 18/18, `python -m pytest tests` đạt 35 test (có 2 test CLI vector); `git grep` không còn tham chiếu tới tệp đã xóa ngoài nhật ký này và các tệp môi trường; mọi liên kết tương đối trong README.md, CONTRIBUTIONS.md, data/README.md, results/README.md trỏ tới tệp có thật.
- Hạn chế: tài liệu tham khảo cho PCAM, Freivalds, Cannon và giấy phép thư viện ghi theo hiểu biết chung, chưa đối chiếu lại với bản gốc; báo cáo PDF/Word và slide chưa có trong kho.

## 19/12/2026 — Minh, bỏ tài liệu Cannon

- Công cụ: Claude Code. Yêu cầu: bỏ phần Cannon khỏi project vì nhóm không cài đặt thuật toán này, chuẩn bị đổi tên repo thành `Parallel-Blocked-Matmul-OpenMP`.
- Phần AI làm: xóa `docs/cannon.md`; bỏ liên kết và tài liệu tham khảo Cannon trong `README.md`, `CONTRIBUTIONS.md`, `docs/report.md`. Các mục cũ trong nhật ký này được giữ nguyên.
- Kiểm chứng: `git grep -i cannon` không còn kết quả ngoài nhật ký này và các tệp môi trường đo (chứa đường dẫn thư mục máy).

## 19/12/2026 — Giang, soạn slide thiết kế PCAM và tích vô hướng

- Phần hỗ trợ: Giang sử dụng AI khi soạn phần 2 (thiết kế PCAM) và phần 3 (tích vô hướng) của bộ slide. Nội dung gồm cách chia việc theo dải hàng và theo khối, cách OpenMP gộp tổng riêng bằng `reduction`, phân tích hệ số tăng tốc, hiệu suất và thời gian khởi tạo.
- Công cụ rà soát: OpenAI Codex. Yêu cầu: kiểm tra nội dung và số liệu trong `TTSS_Group30_Phan_2_3.pdf` với mã nguồn và kết quả thực nghiệm của nhóm.
- Kiểm chứng: đối chiếu với `src/dot_product.cpp`, `src/matmul_omp.cpp` và `apps/dot_bench.cpp`. Tính lại trung vị từ CSV trong `results/dot/`, `results/dot_recheck/` và `results/matmul_omp/`. Với bộ đo chính ở N = 2²⁴, 4 luồng đạt hệ số tăng tốc 1,11 cho phần tính và 0,98 cho tổng thời gian.
- Hạn chế: mỗi cấu hình có 5 lần đo. Trong phép đo gọi lặp với 4 luồng, sau khi giảm đồng bộ, trung vị thời gian tính giảm ở N = 2¹⁶ và 2²⁴ nhưng tăng ở N = 2²⁰. Kết quả chưa đủ để kết luận việc giảm đồng bộ luôn giúp chương trình chạy nhanh hơn.

## 19–20/12/2026 — Hoàng Anh, soạn slide thuyết trình

- Công cụ: Antigravity. Yêu cầu chính: soạn slide thuyết trình LaTeX Beamer theo mẫu HUST Blue dựa trên mã nguồn, tài liệu PCAM và số liệu thực nghiệm của nhóm.
- Phần hỗ trợ: thiết lập tệp chính `main.tex` của bộ slide Beamer và biên soạn nội dung, bảng, hình TikZ cho Mục 1 (Giới thiệu bài toán: 3 slide), Mục 4 (Nhân ma trận tuần tự: 4 slide) và bản thảo Mục 7 (Kết quả thực nghiệm: 8 slide tổng hợp cả ba nhánh kèm biểu đồ từ `results/`). Không sửa mã nguồn C++, script hay dữ liệu CSV trong kho này.
- Kiểm chứng: đối chiếu toàn bộ số liệu, công thức, tên hàm và hình biểu đồ với `src/matmul_seq.cpp`, `src/matmul_omp.cpp`, `docs/pcam.md`, `docs/simd.md`, `docs/report.md` và các tệp `*_summary.csv`, `*_speedup.csv`, `*.environment.json` trong `results/`; biên dịch kiểm tra PDF bằng LuaLaTeX (`main.pdf`) và rà soát bố cục slide.
- Hạn chế: bộ slide lưu ngoài kho mã nguồn; bản thảo Mục 7 sau đó được Minh rút gọn và đồng bộ lại với Mục 5–6 vào ngày 20/12/2026 (như đã ghi ở mục của Minh phía dưới).

## 20/12/2026 — Minh, soạn slide thuyết trình

- Công cụ: Claude Code, dùng trong hai ngày 19–20/12. Yêu cầu: viết LaTeX Beamer cho mục 5 (nhân ma trận song song) và mục 6 (phương pháp, môi trường đo), làm gọn theo cách trình bày ít chữ của một bộ slide tham khảo; viết lại mục 7 (kết quả) cho ngắn và khớp với mục 6; sửa các slide 7.5–7.7 bị tràn khung.
- Phần AI viết: nội dung chữ, bảng và hình TikZ của mục 5 và 6; bản viết lại của mục 7 từ bản nháp có sẵn của nhóm, giữ nguyên các ảnh biểu đồ. Trong các ngày 20–21/12, AI còn giải thích nội dung slide và gợi ý câu trả lời để Minh chuẩn bị thuyết trình.
- Kiểm chứng: số liệu lấy từ `docs/report.md`, `docs/pcam.md`, `docs/benchmark.md`, các README và CSV trong `results/`; kiểm tra ngoặc và các cặp `\begin`/`\end` bằng script.
- Hạn chế: AI không biên dịch được LaTeX trên máy này, nhóm tự biên dịch và chỉnh bố cục. Slide "Kiểm tra kết quả đúng" ghi sai lệch lớn nhất khoảng 3·10⁻¹² mà không nói rõ con số này chỉ áp dụng cho ma trận; cần sửa trước khi nộp.

## 21/12/2026 — Minh, viết báo cáo cuối kỳ

- Công cụ: Claude Code. Yêu cầu: viết báo cáo LaTeX theo một mẫu báo cáo có sẵn và theo yêu cầu trong tệp chủ đề nhóm; sau đó sắp xếp lại thành 4 chương (cơ sở lý thuyết, tích vô hướng, nhân ma trận, kết luận).
- Phần AI viết: bản thảo đầy đủ của báo cáo gồm lời văn, bảng, hình TikZ, danh mục 14 tài liệu tham khảo, và phần sắp xếp lại chương. Mã nguồn, số đo và các ảnh biểu đồ lấy từ kho này, không tạo số liệu mới.
- Kiểm chứng: đối chiếu các bảng với CSV trong `results/`, sửa 2 con số ghi lệch; kiểm tra ngoặc, nhãn, trích dẫn và tên ảnh bằng script.
- Hạn chế: chưa biên dịch thử bằng LaTeX; báo cáo chưa có trong kho.

## 21/12/2026 — Hoàng Anh, bổ sung và chỉnh sửa báo cáo cuối kỳ (đánh giá cache L1, L2, L3)

- Công cụ: Antigravity. Yêu cầu chính: dựa vào bộ slide của nhóm và nhận xét của giảng viên (bổ sung đánh giá bộ nhớ đệm L1, L2, L3) để hoàn thiện, chỉnh sửa và chuẩn hóa báo cáo LaTeX cuối kỳ.
- Phần hỗ trợ: mở rộng nội dung báo cáo từ Mở đầu đến Chương 4 trên cơ sở mã nguồn và dữ liệu thực nghiệm trong kho: bổ sung bảng thông số L1/L2/L3 cho cả ba máy đo (i5-1235U, i9-13900H, i7-1260P), sơ đồ TikZ phân cấp bộ nhớ và bố trí `row-major`, phân loại lỗi cache 3C/đa nhân, lưu lượng dữ liệu (Hong–Kung) và bảng PCAM ở Chương 1; mở rộng đánh giá L1/L2/L3 kèm tốc độ đọc hiệu dụng cho tích vô hướng và sửa 2 lỗi làm tròn ở bảng tăng tốc Chương 2; bổ sung phân tích tập làm việc vòng lặp `i–p–j` theo L1D/L2/L3, bảng thời gian `n = 128, 512`, mục đánh giá L1/L2/L3 trên đa nhân lai và 5 sơ đồ TikZ đồng bộ với slide ở Chương 3; bổ sung bảng tổng hợp đối chiếu ba nhánh thực nghiệm ở Chương 4; thêm 2 tài liệu tham khảo (`hong1981`, `intel2023opt`) trong `bibliography.bib` và tinh gọn cấu hình `main.tex`. Viết script Python (`matplotlib`) sinh 3 biểu đồ cache (`dot_cache_bandwidth.png`, `matmul_seq_cache_tiers.png`, `matmul_omp_cache_gflops.png`) từ CSV gốc trong `results/`, đồng thời hỗ trợ kiểm tra lỗi trùng nhãn/trích dẫn khi biên dịch trên TeXPage. Không sửa mã nguồn C++ hay dữ liệu đo trong kho này.
- Kiểm chứng: chạy script Python tính lại độc lập các chỉ số tốc độ đọc hiệu dụng, GFLOP/s và tỉ số tăng tốc từ CSV gốc trong `results/` và đối chiếu `*.environment.json`, `src/matmul_seq.cpp`, `src/matmul_omp.cpp`; xác nhận lại phân cấp cache Máy 2 (i9-13900H) qua Windows API `GetLogicalProcessorInformationEx(RelationCache)`; biên dịch sạch từ đầu bằng MiKTeX (`pdflatex` → `biber` → `pdflatex` × 2) cho ra bản PDF 52 trang đạt 0 lỗi, 0 cảnh báo, 0 nhãn trùng/trích dẫn thiếu và kiểm tra trực tiếp ảnh kết xuất từng trang bảng, biểu đồ và hình TikZ.
- Hạn chế: đánh giá L1/L2/L3 dựa trên thông số kiến trúc phần cứng, mô hình tập làm việc và số đo thời gian/thông lượng suy ra từ CSV, chưa đo trực tiếp bằng bộ đếm phần cứng (PMU); bản báo cáo và 3 hình cache sau đó tiếp tục được Minh rà soát, chỉnh lại một số nhận định/lời văn và vẽ lại vào ngày 23/12/2026 (như đã ghi ở mục của Minh phía dưới); mã nguồn LaTeX và PDF báo cáo không lưu trong kho này.

## 23/12/2026 — Minh, rà soát và viết lại báo cáo

- Công cụ: Claude Code. Yêu cầu: kiểm tra toàn bộ bản báo cáo nhóm đã chỉnh sửa và mở rộng, sửa lỗi, viết lại những chỗ chưa ổn cho dễ hiểu, tự nhiên và bớt giọng văn AI.
- Phần AI viết: viết lại phần lớn lời văn từ Mở đầu đến Chương 4, giữ bố cục, các bảng số đo và đoạn mã; sửa một câu trong Lời cảm ơn và một dòng trong bảng phân công. Vẽ lại 3 hình về bộ nhớ đệm (`dot_cache_bandwidth.png`, `matmul_seq_cache_tiers.png`, `matmul_omp_cache_gflops.png`) từ CSV gốc bằng `scripts/plot_cache_figures.py` trong thư mục báo cáo, vì hình cũ có hai trục tung và ghi sai đơn vị.
- Lỗi nội dung đã sửa: sai số 2,9·10⁻¹² chỉ đúng với ma trận, tích vô hướng tới 4,1·10⁻⁷; mức tăng tốc khoảng 35 lần của bản chia khối đã gồm SIMD, không cộng thêm 1,6–2,2 lần; ở 12 luồng và n ≥ 1024, `tiles` nhanh hơn `rows` 6–17% theo lượt nhanh nhất; bỏ kết luận về tranh chấp L1D khi tăng từ 12 lên 16 luồng vì số liệu chưa đủ; hai vectơ dùng hạt giống 42 và 43.
- Kiểm chứng: đối chiếu số liệu trong bài với CSV, mã nguồn và các tệp `.environment.json`; xem báo cáo vector hóa của GCC 12.1 cho `ijk`, `ikj` và bản chia khối; truy vấn kích thước cache của máy đo song song từ hệ điều hành; kiểm tra cú pháp, nhãn, trích dẫn và ảnh bằng script. Không sửa số đo hay CSV trong kho.
- Hạn chế: chưa biên dịch thử bằng LaTeX; các giải thích về cache, băng thông và xung nhịp chưa được đo bằng bộ đếm phần cứng; báo cáo và script vẽ 3 hình chưa có trong kho.

## 26/12/2026 — Minh, kiểm tra cuối và hoàn thiện tài liệu

- Công cụ: Claude Code (Claude Opus 5.6). Yêu cầu: kiểm tra lại toàn bộ code, sắp xếp nhật ký này theo đúng thời gian, cập nhật `CONTRIBUTIONS.md` và `README.md`.
- Phần AI làm: chuyển hai mục của Hoàng Anh (19–20/12 và 21/12) từ cuối tệp về đúng vị trí thời gian và đổi "phía trên" thành "phía dưới" ở hai chỗ dẫn tới mục của Minh; không đổi ngày hay nội dung khác của các mục cũ. `CONTRIBUTIONS.md`: cập nhật số commit, bổ sung phần slide và báo cáo theo nhật ký, ghi đúng phần đóng góp của Minh trong `apps/matmul_bench.cpp`. `README.md`: sửa các câu kết quả về SIMD, `rows`/`tiles` và băng thông cho khớp số đo, bổ sung bước tải mã nguồn, pytest và phiên bản libgomp. Không sửa mã nguồn, script, số đo hay ảnh.
- Kiểm chứng: build lại từ đầu bằng GCC 12.1 Release, CTest 18/18, `python -m pytest tests` 35/35; bốn tệp trong `src/` không có cảnh báo với `-Wall -Wextra -Wpedantic -Wshadow -Wconversion`; `test_matmul_omp` đạt 1060/1060 khi giới hạn 1, 2 và 3 luồng. Chạy trọn quy trình trong README với `configs/smoke.json` (135 mẫu hợp lệ); chạy lại `summarize.py` và `scaling.py` trên dữ liệu ma trận song song cho CSV trùng từng byte với bản đã lưu. Tính lại các con số trong README từ CSV; ngày của từng mục nhật ký được đối chiếu với `git log`.
- Hạn chế: thời điểm soạn slide và báo cáo (19–23/12) lấy theo lời ghi của từng người vì các tệp này không nằm trong kho; nhật ký bắt đầu từ 07/12 nên không có mục cho các commit ngày 19/11 và 29/11.

## 28/12/2026 — Minh, hoàn thiện báo cáo cuối kỳ

- Công cụ: Claude Code (Claude Opus 5.6). Yêu cầu chính: kiểm tra kỹ bản PDF của báo cáo, chỉ ra điểm cần bổ sung rồi sửa trực tiếp trong LaTeX (nội dung, lập luận, trình bày); đặt đường dẫn kho mã dưới bảng đánh giá thành viên; kiểm tra lại bản PDF cuối. Mục này ghi bù cả hai việc nhỏ làm ngày 23/12 sau khi viết mục phía trên: giãn chữ bị đè ở hai hình TikZ và nhận xét bản PDF đầu tiên.
- Phần AI viết về nội dung: thêm các cấu hình `B = 32` ở `n = 512` và `n = 1024` vào bảng tăng tốc, giải thích mức cao nhất 8,48 lần (mốc một luồng dao động 34,1–58,6 ms, so theo lượt nhanh nhất chỉ còn 5,9 lần); thêm bảng tổng thời gian, tăng tốc và hiệu suất ở 16 luồng, cột tổng thời gian ở bảng tuần tự, giới hạn cân bằng tải ở `n = 128`; thêm danh mục từ viết tắt, phiên bản `libgomp`, đường dẫn kho mã và đoạn khai báo dùng AI ở Mở đầu.
- Phần AI sửa về lập luận và trình bày: chênh lệch dưới 10% chỉ coi là xu hướng; ghi rõ tỉ số lõi P/E 1,65 đo ở `n = 1024` nên chỉ là ước lượng khi dùng cho `n = 2048`; sửa điều kiện cache trong ước lượng lượng dữ liệu phải truyền của bản chia khối; thay một hình bằng bảng tỉ trọng khởi tạo; thêm câu dẫn cho các mục mở đầu bằng hình hoặc bảng; sửa lỗi in thiếu gạch ở `--simd`, `--mode`. Vẽ lại 7 biểu đồ thời gian và tăng tốc bằng tiếng Việt từ CSV gốc, dùng `scripts/plot_report_figures.py` trong thư mục báo cáo.
- Kiểm chứng: đối chiếu bằng script 152 ô của hai bảng tăng tốc và tổng thời gian với `results/matmul_omp/matmul_omp_summary.csv`, không lệch ô nào; xem lại từng biểu đồ sau khi vẽ; kiểm tra cú pháp, nhãn, trích dẫn và ảnh; xem đủ 46 trang của bản PDF nhóm đã biên dịch. Không sửa mã nguồn, số đo hay CSV trong kho.
- Hạn chế: AI không biên dịch được LaTeX trên máy này, nhóm tự biên dịch; không đo thêm số liệu mới, nên ảnh hưởng của lõi E và lịch chia việc động vẫn chưa được kiểm chứng bằng thực nghiệm; báo cáo, slide và hai script vẽ hình của báo cáo chưa có trong kho.
