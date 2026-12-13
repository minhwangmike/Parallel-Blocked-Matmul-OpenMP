# Khảo sát SIMD trong nhân ma trận tuần tự chia block

## 1. Hai biến thể SIMD ở vòng `j`

Trong `include/matmul_tile.hpp` và `src/matmul_seq.cpp`, vòng lặp trong cùng theo `j` của phép tính tile được tách thành ba hàm rõ ràng:

| Hàm mức tile | Hàm nhân ma trận | Tùy chọn CLI (`matmul_bench`) | Hành vi vòng `j` |
| --- | --- | --- | --- |
| `matmul_tile_block` | `matmul_tile` | `--algorithm blocked --simd default` | Vòng `j` chuẩn, dùng chung cho `matmul_omp` (`rows`, `tiles`), để compiler quyết định tối ưu mặc định. |
| `matmul_tile_block_nosimd` | `matmul_tile_nosimd` | `--algorithm blocked --simd off` | Không đặt `#pragma omp simd`; tắt auto-vectorization ở vòng `j` (`#pragma loop(no_vector)` trên MSVC, `no-tree-vectorize` trên GCC, `vectorize(disable)` trên Clang). |
| `matmul_tile_block_simd` | `matmul_tile_simd` | `--algorithm blocked --simd on` | Đặt `#pragma omp simd` trực tiếp ở vòng `j` kèm con trỏ `restrict` cục bộ (`b_row`, `c_row`) để compiler xác nhận không chồng lấn vùng nhớ. |

Hàm `matmul_omp_simd_active()` trả về `true` khi binary được biên dịch kèm hỗ trợ OpenMP SIMD. Nếu binary biên dịch không bật OpenMP SIMD, `matmul_bench` sẽ từ chối `--simd on` để đảm bảo cột `simd` trong CSV phản ánh đúng biến thể thực sự chạy.

---

## 2. Cách bật báo cáo vector hóa của compiler

### GCC (MinGW / Linux)

```bash
g++ -std=c++17 -O3 -fopenmp -fopt-info-vec-optimized -fopt-info-vec-missed -I include -c src/matmul_seq.cpp
```

- Có thể thêm `-march=native` hoặc `-mavx2` để khảo sát tập lệnh vector của CPU máy đo.
- Không dùng `-ffast-math` khi đối chiếu sai số số thực `double` theo quy ước kiểm thử chung.
- Dấu hiệu vòng `j` đã được vector hóa: xuất hiện dòng `optimized: loop vectorized using ...` tại vị trí vòng `j` của `matmul_tile_block_simd`, trong khi `matmul_tile_block_nosimd` không bị vector hóa.

### Clang

```bash
clang++ -std=c++17 -O3 -fopenmp -Rpass=loop-vectorize -Rpass-missed=loop-vectorize -I include -c src/matmul_seq.cpp
```

- Dấu hiệu thành công: `remark: vectorized loop (vectorization width: ...)` ở vòng `j` của `matmul_tile_block_simd`, còn `matmul_tile_block_nosimd` bị tắt vector hóa.

### MSVC (Visual Studio 2022)

```powershell
cl /nologo /std:c++17 /EHsc /O2 /W4 /openmp:experimental /Qvec-report:2 /I include /c src/matmul_seq.cpp
```

- `/openmp:experimental` kích hoạt chỉ thị `#pragma omp simd` trên MSVC.
- `/Qvec-report:2` in đầy đủ cả các vòng lặp được vector hóa (`info C5001`) lẫn lý do không vector hóa (`info C5002`).

---

## 3. Kết quả báo cáo vector hóa đã kiểm chứng thực tế

Biên dịch `src/matmul_seq.cpp` bằng MSVC `19.43.34809` (x64) với `/std:c++17 /EHsc /O2 /W4 /WX /openmp:experimental /Qvec-report:2`:

```text
--- Analyzing function: matmul_tile_block_nosimd(...)
src\matmul_seq.cpp(142) : info C5002: loop not vectorized due to reason '1400'

--- Analyzing function: matmul_tile_block(...)
src\matmul_seq.cpp(120) : info C5001: loop vectorized

--- Analyzing function: matmul_tile_block_simd(...)
src\matmul_seq.cpp(161) : info C5001: Omp simd loop vectorized

--- Analyzing function: matmul_ijk(...)
src\matmul_seq.cpp(87) : info C5002: loop not vectorized due to reason '1203'
```

Ý nghĩa các mã báo cáo của MSVC:
- `C5001: Omp simd loop vectorized`: vòng `j` của `matmul_tile_block_simd` đã được vector hóa theo đúng chỉ thị `#pragma omp simd`.
- `C5002 reason '1400'`: vòng `j` của `matmul_tile_block_nosimd` bị tắt vector hóa chủ động bằng `#pragma loop(no_vector)`, bảo đảm phép so sánh `off` vs `on` không bị auto-vectorizer vô tình vector hóa cả hai nhánh.
- `C5002 reason '1203'`: vòng `p` của `matmul_ijk` truy cập `B[p * n + j]` theo bước nhảy cột (không liên tục) nên không vector hóa hiệu quả.

---

## 4. Chạy kiểm tra và đo cặp SIMD qua CLI

```powershell
./build/matmul_bench.exe --algorithm blocked --m 256 --k 256 --n 256 --block 64 --seed 42 --threads 1 --simd off --repeat 1
./build/matmul_bench.exe --algorithm blocked --m 256 --k 256 --n 256 --block 64 --seed 42 --threads 1 --simd on --repeat 1
```

Cấu hình đo chính thức cho vòng lặp (`ijk`, `ikj`, `blocked`), kích thước block (`16, 32, 64, 128`), cặp SIMD (`off`, `on`) và mốc tuần tự chia block cho OpenMP được khai báo trong `configs/matmul_seq.json`.
