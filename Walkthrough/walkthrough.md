# Walkthrough: Đồ án cuối kỳ Lý thuyết đồ thị – Giải Sudoku bằng tô màu đồ thị

<!-- markdownlint-disable MD033 MD040 MD034 MD010 MD036 -->

Cập nhật lần cuối: 2026-12-04. Tình trạng: **engine Python đã có phần nền, bộ chọn đỉnh và hai bộ giải; các gói `support`, `analysis`, GUI và báo cáo chưa xong.** Code hiện tại ở commit `1168b94`; UML ở commit `c7ce165`. Thư mục `reference/` (solver mã nguồn mở tải về để đọc) đã có, xem mục 6.

> ## 🔔 CẬP NHẬT GẦN NHẤT (2026-12-04)
>
> - **Đã cài:** `basic_types`, `model` (`Puzzle`, `SudokuGraph`, `ColorSetOps`, `Board`), `search` (`VertexSelector`, `TieBreak`, `FirstUncoloredSelector`, `MaxSaturationSelector`), `results` (`SolveLimits`, `SolveStatus`, `SearchStats`, `SolveResult`, `StepKind`, `StepEvent`), `solvers` (`Solver`, `BacktrackingSolver`, `GreedyColoringSolver`). Các phép thử nằm trong `if __name__ == '__main__'` của từng mô-đun.
> - **Quyết định thay đổi:** `BacktrackingSolver` dùng generator đệ quy `_search`, không dùng ngăn xếp tường minh. D03 cũ đã được đánh dấu thay đổi; D19 ghi quyết định mới. Xem `walkthrough-thiet-ke-engine.md` mục 8.1 và D19.
> - **Chưa làm:** `support` (`SolverFactory`, `SolutionVerifier`, `PuzzleSetReader`, `BenchmarkRunner`), `analysis` mới có khung, `gui/`, báo cáo và bộ đề thực nghiệm. Xem `walkthrough-support.md`, `walkthrough-benchmark.md`, `walkthrough-gui.md`, `walkthrough-bao-cao.md`.
> - **Ghi chú:** `Walkthrough/` không nằm trong repo (bị `.gitignore`); đây là bản ghi cục bộ, nên sao lưu khi cần.
> - **Không đổi:** mô hình đồ thị Sudoku 81 đỉnh / 810 cạnh / 27 clique; bố trí bitboard cách 3; hai hướng làm A (quay lui) và B (tham lam); trang UML https://phuc11731510.github.io/sudoku-uml-engine/.

Tài liệu này chỉ ghi những điều đã bàn và đã chốt. Mục 5 (các thuật toán giải Sudoku) nằm ở file riêng [walkthrough-thuat-toan.md](walkthrough-thuat-toan.md), và các bài thực hành Git và GitHub nằm ở file riêng [thuc-hanh-git.md](thuc-hanh-git.md). Phần bắt đầu lên kế hoạch dự án theo hướng lý thuyết đồ thị nằm ở file riêng [walkthrough-bat-dau-ke-hoach.md](walkthrough-bat-dau-ke-hoach.md), và thiết kế engine bằng UML nằm ở file riêng [walkthrough-thiet-ke-engine.md](walkthrough-thiet-ke-engine.md). Phần kế hoạch kỹ thuật chi tiết đã được tách ra: cấu trúc thư mục và thứ tự tạo tệp ở `walkthrough-bat-dau-ke-hoach.md`; kiểm tra, đọc đề và thực nghiệm ở `walkthrough-support.md`; dữ liệu và cách đo ở `walkthrough-benchmark.md`; giao diện ở `walkthrough-gui.md`; báo cáo ở `walkthrough-bao-cao.md`. Bối cảnh gốc nằm ở `ngữ cảnh dự án.txt` cùng thư mục cha.

**Đồng bộ UML:** khi sửa tên lớp, thuộc tính, phương thức hoặc quan hệ, cập nhật `uml-engine/data/classes_*.json` và `relations.json`, kiểm tra JSON hợp lệ, commit kho `uml-engine` riêng, rồi mới commit code. Trang xem: https://phuc11731510.github.io/sudoku-uml-engine/.

---

## 1. Bối cảnh

- Môn học: Lý thuyết đồ thị (LTĐT 2026-2027). Giảng viên đăng danh sách 12 đề trên Google Sheets, mỗi đề có 4 suất nhóm.
- **Đề của nhóm (đã chốt):** giải trò chơi Sudoku bằng thuật toán tô màu đồ thị.

## 2. Những điều chưa biết (cần làm rõ, chủ yếu hỏi giảng viên)

| Điều chưa biết | Vì sao quan trọng |
| --- | --- |
| Hạn nộp | Quyết định số việc làm được và mốc thời gian |
| Hình thức nộp | Có thể gồm báo cáo, code, demo; chưa xác nhận từng mục |
| Trọng số chấm của báo cáo, code, demo | Quyết định phần nào đầu tư nhiều nhất |
| Giảng viên chấm nặng thuật toán hay sản phẩm | Quyết định ưu tiên so sánh thuật toán hay giao diện |
| Có yêu cầu nào khác về sản phẩm cuối mà nhóm chưa biết | Tránh làm thiếu phần bắt buộc |
| Có giới hạn ngôn ngữ, thư viện hoặc cách demo | Ảnh hưởng đến việc dùng Python thuần (Phúc chọn 2026-10-18) hay C++ |
| Giảng viên có yêu cầu nộp qua GitHub, hoặc kho phải công khai hay riêng tư | Quyết định cách tạo kho và có bật được bảo vệ nhánh hay không (mục 7.9, 7.11) |

## 3. Mô hình đồ thị

- 81 ô của bảng là **81 đỉnh**.
- Hai ô được nối bằng một **cạnh** nếu cùng hàng, cùng cột hoặc cùng khối 3×3.
- Mỗi ô có đúng **20 ô liên quan**: 8 ô cùng hàng, 8 ô cùng cột và 4 ô cùng khối nhưng khác hàng và khác cột. Vậy đồ thị có 81 × 20 / 2 = **810 cạnh**.
- Chín chữ số 1 đến 9 là **chín màu**. Ô đề bài cho sẵn là đỉnh đã được tô màu từ trước.
- **Lời giải hợp lệ:** không có cạnh nào có hai đầu cùng màu, và mọi đỉnh đều đã có màu.

## 4. Công nghệ

### Đã chốt

- **Engine (thuật toán giải) viết bằng Python** (Phúc đổi ngày 2026-10-18; trước đó là C++). Chưa có số đo của engine thật; bản mẫu Python chậm hơn C++ khoảng 36 đến 230 lần (thiết kế engine mục 12.2).
- **Giao diện viết bằng Python.**
- **Không còn cầu nối pybind11:** engine và giao diện cùng là Python, giao diện `import` thẳng gói `sudoku_engine`. Phương án «Python cho khung, C++ chỉ cho vòng lặp nóng» (pybind11) còn được giữ để so sánh nếu đo thấy chậm.
- **(Chỉ áp dụng nếu có phần C++, hiện không còn trong kế hoạch chính.) Trình biên dịch: `g++` (MSYS2), thay cho MSVC** (Phúc chọn ngày 2026-10-08). Việc chọn này chưa được xác nhận bằng đo hiệu năng engine thật; sẽ đo và xem lại khi có engine.
- **(Chỉ áp dụng nếu có phần C++.) Công cụ build: CMake và Ninja** (Phúc chọn ngày 2026-10-08), dùng với `g++`. `mingw32-make` với `Makefile` đã chạy thử và giữ làm tham khảo. So sánh ở phần A của mục Build, Điều 6; ví dụ từ đầu đến cuối ở Điều 7.

### Nguyên tắc cho engine (đã chốt)

- Code engine phải được viết để **đạt hiệu năng cao nhất có thể**.
- **Mỗi lần thay đổi hoặc đề xuất thay đổi code, phải nêu rõ tác động tới hiệu năng** (nhanh hơn, chậm hơn hay không đổi, và vì sao). Nếu chưa đo thì nói rõ là chưa đo và nêu cách đo.
- Hiệu năng không được đánh đổi bằng tính đúng: bộ kiểm tra lời giải độc lập vẫn bắt buộc.

### Kết quả kiểm tra máy của Phúc (2026-10-07)

- Python 3.13.5 (bản python.org, 64-bit, build bằng MSVC) tại `C:\Users\7\AppData\Local\Programs\Python\Python313\`.
- Đã cài: `pybind11` 3.0.2, `PySide6` 6.9.2, `pygame` 2.6.1, `numpy` 2.2.6, `setuptools`, và `tkinter` dùng được.
- Công cụ build: `cmake` 4.1.1 và `ninja` (trong MSYS2), `g++` 15.2.0 (MSYS2), **Visual Studio 2022 Build Tools** tại `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools`.
- `git` đã có.

### Hai điểm cần nhớ

1. **Lệnh `python` trên máy này không chạy được** (nó trỏ tới lối tắt của Microsoft Store). Hãy dùng **`py`**, ví dụ `py main.py`, `py -m pip ...`.
2. **(Chỉ áp dụng nếu có phần C++.)** **Biên dịch module pybind11 bằng `g++` của MSYS2, và phải liên kết tĩnh thư viện chạy** (`-static -static-libgcc -static-libstdc++`), nếu không `import` báo `DLL load failed` (đã thử). MSVC cũng build được (phần A2), nhưng không còn là cách mặc định. CMake dùng được với cả `g++` lẫn MSVC. Công cụ build là CMake và Ninja (Phúc chọn 2026-10-08). Cách build được giải thích ở mục con "Build" ngay bên dưới.

### Build, phần A: tối thiểu cần biết để làm dự án (trình biên dịch `g++`)

> **Ghi chú 2026-10-18:** Phúc đã chọn viết engine bằng Python thuần, nên phần Build này (C++, `g++`, CMake, Ninja, pybind11) hiện **không cần để làm dự án**. Giữ lại làm tham khảo cho phương án lai trong D13, vì cả hai cách build đã được chạy thật.

Từ 2026-10-08, Phúc chọn **`g++` làm trình biên dịch** thay cho MSVC. Phúc **không** loại CMake: CMake dùng được với `g++`. Phần A trình bày hai cách điều khiển việc build, và Phúc đã **chọn Cách 2** (xem Điều 6):

- **Cách 1:** `mingw32-make` và một file `Makefile` (Điều 4). Giữ lại để tham khảo.
- **Cách 2:** CMake và Ninja với `g++` (Điều 5). **Đã chọn.** Ví dụ từ đầu đến cuối ở Điều 7.

Cả hai cách đều đã được chạy thật trên máy của bạn và đều cho ra file `.pyd` nạp được. Việc chọn `g++` thay vì MSVC có thể được xem lại sau khi đo hiệu năng engine thật (Điều 11). MSVC vẫn dùng được và được giữ ở phần A2.

Phần A là phần duy nhất của mục Build mà bạn cần đọc để làm dự án. Phần A2 và phần B nằm ngay bên dưới và không cần đọc để làm dự án. Trong phần A, mỗi thuật ngữ được giải thích ngay trước khi được dùng. Mọi lệnh và kết quả trong phần A đều đã được chạy thật với một dự án mẫu gồm ba file (`engine.h`, `engine.cpp`, `bindings.cpp`) đặt trong thư mục tạm, không phải mã của dự án.

#### Điều 1: build là gì và vì sao cần

Engine của nhóm được viết bằng C++, nhưng Python không chạy được mã C++ trực tiếp. Vì vậy ta dùng một chương trình gọi là **trình biên dịch** để biến mã C++ thành một file có đuôi `.pyd`. File `.pyd` là một module mà Python nạp được bằng lệnh `import`, giống như lệnh `import` một file `.py`. Việc biến mã C++ thành file `.pyd` gọi là **build**. Mỗi lần sửa mã C++, bạn phải build lại, nếu không Python vẫn dùng file `.pyd` cũ.

Trình biên dịch được dùng là **`g++`** (phiên bản 15.2.0, cài cùng MSYS2, nằm ở `C:\msys64\ucrt64\bin\g++.exe`). Thư mục chứa nó đã có trong `PATH` của máy bạn, nên bạn chạy được `g++` trong một cửa sổ dòng lệnh thông thường, chẳng hạn PowerShell (đã kiểm tra).

#### Điều 2: build gồm hai giai đoạn, và vì sao cần tách ra

Khi build một dự án có nhiều file `.cpp`, trình biên dịch làm hai giai đoạn khác nhau:

1. **Biên dịch:** mỗi file `.cpp` được biến thành một **file đối tượng** có đuôi `.o` (hoặc `.obj`). File này chứa mã máy của riêng file `.cpp` đó, nhưng chưa chạy được vì còn thiếu phần mã ở các file khác. Giai đoạn này chậm. Trong `g++`, tham số `-c` yêu cầu chỉ làm giai đoạn này.
2. **Liên kết:** các file đối tượng được ghép lại với nhau và với thư viện của Python thành file `.pyd`. Giai đoạn này nhanh.

Ví dụ với dự án mẫu:

| Trước | Việc làm | Sau |
| --- | --- | --- |
| `engine.cpp` | biên dịch (`-c`) | `engine.o` |
| `bindings.cpp` | biên dịch (`-c`) | `bindings.o` |
| `engine.o`, `bindings.o` | liên kết | `sudoku_engine.cp313-win_amd64.pyd` |

Lý do cần tách thành hai giai đoạn: nếu gộp thành một lệnh `g++` duy nhất thì mỗi lần build, **mọi** file `.cpp` đều bị biên dịch lại, kể cả file bạn không sửa. Khi tách ra, một file `.cpp` không thay đổi giữ nguyên file đối tượng cũ của nó, và chỉ file bị sửa phải biên dịch lại. Điều còn thiếu là một chương trình quyết định giúp bạn file nào cần biên dịch lại. Chương trình đó gọi là **công cụ build**, và Điều 3 giải thích nó hoạt động thế nào.

#### Điều 3: cơ chế công cụ build quyết định file nào cần biên dịch lại

Một công cụ build đọc một file mô tả dự án, trong đó có các **quy tắc**. Mỗi quy tắc có ba phần:

- **Đích:** file mà quy tắc tạo ra, ví dụ `engine.o`.
- **Phụ thuộc:** các file mà đích được tạo từ đó, ví dụ `engine.cpp` và `engine.h`.
- **Lệnh:** dòng lệnh dùng để tạo đích, ví dụ lệnh `g++ ... -c engine.cpp -o engine.o`.

Cơ chế quyết định chỉ có một điều kiện: **nếu đích chưa tồn tại, hoặc có một file phụ thuộc được sửa muộn hơn đích, thì chạy lệnh để tạo lại đích; ngược lại thì bỏ qua.** Thời điểm sửa của một file là thông tin mà hệ điều hành ghi sẵn cho mỗi file.

Có hai công cụ build dùng được với `g++` trên máy bạn, và cả hai dùng đúng điều kiện này:

- **`mingw32-make`** đọc file `Makefile` do bạn tự viết các quy tắc (Cách 1, Điều 4). Tên lệnh là `mingw32-make`, không phải `make`.
- **Ninja** đọc một file `build.ninja` do **CMake** tự sinh ra từ file `CMakeLists.txt` của bạn (Cách 2, Điều 5). Bạn không tự viết quy tắc.

Kết quả thật khi chạy với dự án mẫu bằng `mingw32-make` (mỗi dòng là một lần build):

| Tình huống | Điều xảy ra | Thời gian |
| --- | --- | --- |
| Build lần đầu, chưa có file `.o` nào | Biên dịch `engine.cpp`, biên dịch `bindings.cpp`, rồi liên kết | 18 giây |
| Chạy lại, không sửa gì | In `is up to date`, không làm gì cả | tức thì |
| Sửa `engine.cpp` | Chỉ biên dịch `engine.cpp`, rồi liên kết. `bindings.o` giữ nguyên | 0,6 giây |
| Sửa `engine.h` (cả `engine.cpp` và `bindings.cpp` đều include nó) | Biên dịch cả hai file, rồi liên kết | không đo riêng |

Cách 2 (CMake và Ninja) cho cùng bốn kết quả trên: 15 giây lần đầu, báo `ninja: no work to do` khi không sửa gì, 0,8 giây khi sửa `engine.cpp`, và biên dịch cả hai file khi sửa `engine.h`.

**Làm sao công cụ build biết file `.h` nào mà một file `.cpp` dùng?** Phần lớn các file `.cpp` có dòng `#include "engine.h"`. Nếu mô tả dự án chỉ ghi `engine.o` phụ thuộc `engine.cpp`, thì sửa `engine.h` sẽ không làm `engine.o` được tạo lại, và kết quả build là mã cũ. Để tránh điều này, ta yêu cầu `g++` tự ghi danh sách các file mà mỗi file `.cpp` đã include. Tham số `-MMD` (hoặc `-MD`) làm điều đó: khi biên dịch `engine.cpp`, `g++` ghi thêm một file `engine.d` có nội dung (đã xem thật với Cách 1):

```text
engine.o: engine.cpp engine.h
engine.h:
```

Dòng đầu nói `engine.o` phụ thuộc cả `engine.cpp` lẫn `engine.h`. Dòng thứ hai là một quy tắc rỗng cho `engine.h` do tham số `-MP` thêm vào; nó giúp công cụ build không báo lỗi nếu bạn xóa hoặc đổi tên một file `.h`. Ở Cách 1 bạn tự thêm các tham số này (Điều 4). Ở Cách 2 CMake tự thêm: lệnh thật mà Ninja chạy đã có sẵn `-MD -MF ...engine.cpp.obj.d` (đã xem thật).

#### Điều 4: Cách 1, `mingw32-make` và `Makefile`

*Mức: tham khảo. Phúc đã chọn Cách 2, nên bạn không cần đọc Điều 4 để làm dự án; cơ chế chung đã nằm ở Điều 3.*

**`mingw32-make`** đọc file `Makefile` rồi thực hiện các quy tắc viết trong đó. Máy bạn đã có sẵn nó (ở `C:\msys64\ucrt64\bin\mingw32-make.exe`). Đây là `Makefile` mình đã chạy thật. Đặt nó cùng thư mục với các file `.cpp` và `.h`. Các dòng thụt vào (dòng lệnh) phải bắt đầu bằng ký tự **Tab**, không phải dấu cách.

```text
PYDIR := C:/Users/7/AppData/Local/Programs/Python/Python313
CXX := g++
CXXFLAGS := -O2 -std=c++20 -I$(PYDIR)/include -I$(PYDIR)/Lib/site-packages/pybind11/include -MMD -MP
LDFLAGS := -shared -static -static-libgcc -static-libstdc++ -L$(PYDIR)/libs
TARGET := sudoku_engine.cp313-win_amd64.pyd
OBJS := engine.o bindings.o

$(TARGET): $(OBJS)
	$(CXX) $(OBJS) -o $@ $(LDFLAGS) -l:python313.lib

%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

-include $(OBJS:.o=.d)
```

**Sáu dòng đầu là các biến** (tên viết tắt cho một chuỗi, dùng lại bằng `$(TÊN)`):

- `PYDIR`: thư mục cài Python 3.13 của bạn.
- `CXX`: chương trình trình biên dịch, ở đây là `g++`.
- `CXXFLAGS`: tham số cho giai đoạn **biên dịch**.
- `LDFLAGS`: tham số cho giai đoạn **liên kết**.
- `TARGET`: tên file `.pyd` cần tạo.
- `OBJS`: danh sách các file `.o`. **Khi thêm một file `.cpp` mới vào dự án, bạn thêm `tên.o` vào dòng này và không cần sửa gì khác.**

**Ý nghĩa các tham số:**

| Tham số | Giai đoạn | Ý nghĩa |
| --- | --- | --- |
| `-O2` | biên dịch | Bật tối ưu hóa tốc độ |
| `-std=c++20` | biên dịch | Dùng chuẩn C++20, cần cho `std::popcount` trong `<bit>` |
| `-I<thư mục>` | biên dịch | Chỉ cho `g++` nơi tìm các file `.h` của Python và pybind11 |
| `-MMD -MP` | biên dịch | Ghi file `.d` liệt kê các file `.h` đã dùng (Điều 3) |
| `-c` | biên dịch | Chỉ biên dịch thành `.o`, chưa liên kết |
| `-shared` | liên kết | Tạo thư viện nạp được (file `.pyd`) thay vì chương trình chạy riêng |
| `-static -static-libgcc -static-libstdc++` | liên kết | Nhúng các thư viện chạy của `g++` vào thẳng file `.pyd`. **Thiếu nhóm này, `import` báo `DLL load failed`** (Điều 10, lỗi 1) |
| `-L<thư mục>` và `-l:python313.lib` | liên kết | Chỉ cho `g++` nơi có thư viện `python313.lib` và yêu cầu ghép nó vào |

**Hai quy tắc ở giữa.** Quy tắc đầu (`$(TARGET): $(OBJS)`) nói file `.pyd` phụ thuộc mọi file `.o`, và lệnh của nó là bước liên kết. Quy tắc thứ hai (`%.o: %.cpp`) là quy tắc chung: mỗi file `X.o` phụ thuộc `X.cpp`, và lệnh của nó là bước biên dịch. Trong dòng lệnh, `$@` là tên đích, `$<` là file phụ thuộc đầu tiên.

**Cách chạy.** Mở PowerShell hoặc cửa sổ dòng lệnh thông thường, đi tới thư mục chứa `Makefile`, rồi chạy `mingw32-make`. File `.pyd` nằm ngay trong thư mục đó.

#### Điều 5: Cách 2, CMake và Ninja với `g++`

*Mức: **cần đọc** (cách đã chọn).*

**CMake** là chương trình đọc file `CMakeLists.txt` (file mô tả dự án có những file mã nguồn nào, dùng chuẩn C++ nào, cần pybind11 không) rồi **sinh ra** file `build.ninja` cho Ninja. Bản thân CMake không biên dịch gì. **Ninja** là công cụ build đọc `build.ninja` và chạy các lệnh `g++` theo điều kiện ở Điều 3. Cả hai đã có trên máy bạn (CMake 4.1.1 và Ninja trong MSYS2).

Đây là `CMakeLists.txt` mình đã chạy thật với dự án mẫu:

```text
cmake_minimum_required(VERSION 3.20)
project(sudoku_engine LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(sudoku_engine engine.cpp bindings.cpp)

if(WIN32 AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
  target_link_options(sudoku_engine PRIVATE -static -static-libgcc -static-libstdc++)
endif()
```

**Ý nghĩa từng nhóm dòng:**

- `cmake_minimum_required` và `project`: khai báo phiên bản CMake tối thiểu và tên dự án, chỉ dùng ngôn ngữ C++.
- `CMAKE_CXX_STANDARD 20` và `..._REQUIRED ON`: dùng C++20 và báo lỗi nếu trình biên dịch không hỗ trợ.
- Khối `if(NOT CMAKE_BUILD_TYPE)`: nếu bạn không chọn kiểu build thì dùng **Release**. Kiểu Release bật tối ưu hóa; với `g++`, CMake khi đó thêm `-O3 -DNDEBUG` (đã xem trong lệnh thật).
- `find_package(pybind11 CONFIG REQUIRED)`: tìm pybind11 ở thư mục được chỉ ra bằng `pybind11_DIR` (xem lệnh bên dưới).
- `pybind11_add_module(sudoku_engine engine.cpp bindings.cpp)`: tạo module Python tên `sudoku_engine` từ hai file này. Dòng này tự thêm đường dẫn `-I`, tự đặt đuôi `.cp313-win_amd64.pyd` và tự ghép `python313.lib`. **Khi thêm một file `.cpp` mới vào dự án, bạn thêm tên file vào dòng này.**
- Khối `if(WIN32 AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")`: chỉ khi đang ở Windows **và** trình biên dịch là `g++` thì thêm nhóm tham số liên kết tĩnh (cùng nhóm ở Cách 1). Nhờ điều kiện này, cùng file vẫn dùng được với MSVC (xem bên dưới), và không áp dụng nhóm tham số đó trên Linux, nơi không cần liên kết tĩnh kiểu này (mục 7.16). Điều kiện `WIN32` được thêm ở 2026-10-08 và đã chạy thật trên máy bạn với `g++`; mình chưa thử trên Linux.

**Cách chạy.** Trong PowerShell hoặc cửa sổ dòng lệnh thông thường, tại thư mục chứa `CMakeLists.txt`, chạy hai lệnh. Lệnh thứ nhất là **cấu hình**: nó chưa biên dịch gì, chỉ tạo thư mục `build` chứa `build.ninja`. Dấu huyền (`` ` ``) cuối dòng là cách xuống dòng trong PowerShell (đã chạy thật); trong cửa sổ `cmd` dùng dấu `^`.

```text
cmake -S . -B build -G Ninja -DCMAKE_CXX_COMPILER=g++ `
  -DPYBIND11_FINDPYTHON=ON `
  -Dpybind11_DIR="C:/Users/7/AppData/Local/Programs/Python/Python313/Lib/site-packages/pybind11/share/cmake/pybind11" `
  -DPython_EXECUTABLE="C:/Users/7/AppData/Local/Programs/Python/Python313/python.exe"
cmake --build build
```

Lệnh thứ hai là **build**. Kết quả thật là ba dòng: biên dịch `engine.cpp`, biên dịch `bindings.cpp`, rồi `Linking CXX shared module sudoku_engine.cp313-win_amd64.pyd`. File `.pyd` nằm trong thư mục `build`. Lệnh cấu hình chỉ cần chạy một lần (CMake nhớ các tham số); các lần sau chỉ chạy `cmake --build build`. Ba tham số cuối chỉ cho CMake biết nơi có pybind11 và Python 3.13; thiếu chúng là lỗi 6 ở Điều 10. Điều 7 có cách lấy hai đường dẫn tự động, để lệnh này chạy được trên máy của người khác.

**Những việc CMake tự làm mà Cách 1 không làm** (đã chạy thật):

- **Đổi cờ thì tự build lại.** Chạy lại lệnh cấu hình với `-DCMAKE_CXX_FLAGS_RELEASE="-O2 -DNDEBUG"` rồi build, các file được biên dịch lại với `-O2`.
- **Sửa `CMakeLists.txt` thì tự cấu hình lại.** Sau khi thêm một dòng cờ vào `CMakeLists.txt`, lệnh `cmake --build build` tự in `Re-running CMake` rồi biên dịch lại các file bị ảnh hưởng. Khi thêm file `extra.cpp` vào danh sách, chỉ `extra.cpp` được biên dịch, các file khác giữ nguyên.
- **Không bỏ sót khi sửa liên tiếp.** Với kịch bản làm `mingw32-make` bỏ sót ở Điều 10 (lỗi 4), Ninja biên dịch lại đúng 3 lần trên 3 lần thử.
- **Cùng một `CMakeLists.txt` dùng được cho MSVC.** Đã chạy: trong cửa sổ "x64 Native Tools" (phần A2), CMake báo `The CXX compiler identification is MSVC 19.44.35217.0`, build thành công và `import` cho kết quả 3. Nhờ vậy, đổi sang MSVC sau này không cần viết lại file mô tả.

#### Điều 6: so sánh hai cách, và lựa chọn của Phúc

Bảng dưới ghi những khác biệt mình đã quan sát thật.

| Tiêu chí | Cách 1: `mingw32-make` và `Makefile` | Cách 2: CMake và Ninja |
| --- | --- | --- |
| Số file mô tả phải viết | một `Makefile` (khoảng 12 dòng) | một `CMakeLists.txt` (khoảng 15 dòng) |
| Số lệnh để build | một lệnh | hai lệnh: cấu hình (một lần) rồi build |
| Khai báo đường dẫn Python và pybind11 | ghi cứng trong `Makefile` | truyền qua ba tham số của lệnh cấu hình; thiếu thì CMake chọn nhầm Python (lỗi 6) |
| Build lần đầu (dự án mẫu) | 18 giây | 15 giây, cộng 4 giây cấu hình |
| Sửa một file `.cpp` | 0,6 giây | 0,8 giây |
| Sửa một file `.h` | biên dịch lại các file include nó, nhờ `-MMD -MP` tự ghi | giống vậy, CMake tự thêm cờ |
| Đổi cờ biên dịch | **không** tự build lại; phải xóa các file `.o` (lỗi 5) | tự build lại các file bị ảnh hưởng |
| Sửa nhiều lần liên tiếp trong cùng một giây | từng bỏ sót 3 trên 3 lần thử (lỗi 4) | không bỏ sót trong 3 lần thử |
| Cờ Release mặc định | tự ghi trong `Makefile` (mẫu dùng `-O2`) | `-O3 -DNDEBUG`, và `-std=gnu++20` thay cho `-std=c++20` |
| Đổi sang MSVC về sau | phải viết lại mô tả | dùng lại cùng `CMakeLists.txt`, chỉ đổi cửa sổ dòng lệnh |
| Cần hiểu thêm | cú pháp `Makefile` (biến, quy tắc, Tab) | cú pháp `CMakeLists.txt` và ba tham số đường dẫn |

**Đã chọn:** Phúc chọn Cách 2 (CMake và Ninja) ngày 2026-10-08. Điều 7 là ví dụ từ đầu đến cuối với cách này. Cách 1 được giữ lại để tham khảo. Điều 8 trở đi đúng cho cả hai cách, trừ các lỗi được ghi rõ là chỉ của một cách.

#### Điều 7: ví dụ từ đầu đến cuối với CMake và Ninja

*Mức: **cần đọc**, vì đây là quy trình làm việc hằng ngày với cách bạn đã chọn.*

Tình huống của ví dụ: bạn đang có một thư mục chứa mã nguồn engine và **chưa build lần nào**. Để có số liệu thật, mình dựng một dự án mẫu giống engine và chạy đúng các bước bên dưới trong PowerShell. Tên file và tên hàm trong dự án mẫu chỉ để minh họa, không phải thiết kế của engine thật. Hàm `chon_o_it_ung_vien_nhat` thể hiện ý tưởng chọn ô có ít ứng viên nhất ở mục 5.2.

| File | Nội dung | File `.h` mà nó include |
| --- | --- | --- |
| `bitops.h` | khai báo hàm `dem_ung_vien` | không |
| `bitops.cpp` | định nghĩa `dem_ung_vien` bằng `std::popcount` | `bitops.h` |
| `solver.h` | khai báo hàm `chon_o_it_ung_vien_nhat` | không |
| `solver.cpp` | định nghĩa hàm đó; nó gọi `dem_ung_vien` | `solver.h`, `bitops.h` |
| `bindings.cpp` | dùng pybind11 để đưa hai hàm cho Python | `bitops.h`, `solver.h`, cùng các file `.h` của pybind11 |
| `CMakeLists.txt` | mô tả dự án như ở Điều 5, với dòng `pybind11_add_module(sudoku_engine bitops.cpp solver.cpp bindings.cpp)` | không áp dụng |

Từ cột thứ ba bạn thấy trước được điều sẽ xảy ra ở các lần build sau: file `.h` nào thay đổi thì mọi file `.cpp` include nó phải biên dịch lại.

##### Lần đầu tiên: ba bước

**Bước 1: cấu hình (chạy một lần).**

*Trước:* thư mục chỉ có sáu file ở bảng trên.

*Thao tác:* mở PowerShell, đi tới thư mục đó, rồi chạy ba lệnh. Hai lệnh đầu lưu vào hai biến (`$PY` và `$PB`) kết quả in ra của lệnh `py`. `$PY` là đường dẫn tới `python.exe` mà lệnh `py` đang dùng, và `$PB` là thư mục chứa cấu hình CMake của pybind11. Nhờ vậy lệnh thứ ba không ghi cứng đường dẫn của máy bạn, và một thành viên khác trong nhóm chạy y hệt được trên máy của họ.

```text
$PY = py -c "import sys; print(sys.executable)"
$PB = py -m pybind11 --cmakedir
cmake -S . -B build -G Ninja -DCMAKE_CXX_COMPILER=g++ -DPYBIND11_FINDPYTHON=ON -Dpybind11_DIR="$PB" -DPython_EXECUTABLE="$PY"
```

Trên máy bạn, hai lệnh đầu in ra `C:\Users\7\AppData\Local\Programs\Python\Python313\python.exe` và `C:\Users\7\AppData\Local\Programs\Python\Python313\Lib\site-packages\pybind11\share\cmake\pybind11`.

Ý nghĩa từng phần của lệnh `cmake`:

| Phần | Ý nghĩa |
| --- | --- |
| `-S .` | Mã nguồn và `CMakeLists.txt` nằm ở thư mục hiện tại |
| `-B build` | Mọi file CMake và Ninja sinh ra được đặt trong thư mục `build` (tạo mới nếu chưa có), để không lẫn với mã nguồn |
| `-G Ninja` | Dùng Ninja làm công cụ build |
| `-DCMAKE_CXX_COMPILER=g++` | Dùng `g++` làm trình biên dịch. Chữ `-D` có nghĩa là đặt giá trị cho một biến cấu hình |
| `-DPYBIND11_FINDPYTHON=ON` | Bảo pybind11 tìm Python theo cách mới |
| `-Dpybind11_DIR=...` | Chỉ cho CMake nơi có cấu hình của pybind11 |
| `-DPython_EXECUTABLE=...` | Chỉ cho CMake dùng Python 3.13, không dùng Python 3.12 của MSYS2 |

*Sau:* lệnh chạy 3,7 giây và in ra các dòng sau (đã lược bớt vài dòng phụ):

```text
-- The CXX compiler identification is GNU 15.2.0
-- Found Python: C:\Users\7\AppData\Local\Programs\Python\Python313\python.exe (found suitable version "3.13.5", ...)
-- Found pybind11: .../Python313/Lib/site-packages/pybind11/include (found version "3.0.2")
-- Configuring done (3.5s)
-- Generating done (0.0s)
-- Build files have been written to: .../mau/build
```

Thư mục `build` được tạo ra và chứa bốn mục: `build.ninja`, `CMakeCache.txt`, `cmake_install.cmake` và thư mục `CMakeFiles`. **Chưa có file `.obj` hay `.pyd` nào**, tức là chưa biên dịch gì cả.

**Bản chất của bước 1.** CMake làm ba việc, theo đúng thứ tự các dòng in ra ở trên:

1. **Xác định trình biên dịch.** Dòng `The CXX compiler identification is GNU 15.2.0` cho biết CMake đã dùng `g++` 15.2.0. Nếu dòng này ghi sai trình biên dịch, mọi bước sau đều sai, nên đây là dòng đáng kiểm tra đầu tiên.
2. **Tìm Python và pybind11**, bằng đường dẫn bạn đã truyền ở lệnh trên.
3. **Đọc `CMakeLists.txt` và viết file `build.ninja`.** Đây là kết quả chính của bước 1. File `build.ninja` của ví dụ dài 176 dòng và gồm các quy tắc đúng theo cơ chế ở Điều 3: *đích, các file phụ thuộc, và lệnh*. Có bốn quy tắc quan trọng. Ba quy tắc đầu tạo ba file `.obj`, mỗi quy tắc nói file `.obj` được tạo từ một file `.cpp`. Quy tắc thứ tư tạo file `.pyd` từ ba file `.obj` đó. Hai quy tắc tiêu biểu (đã lược bớt các đường dẫn dài):

```text
build CMakeFiles/sudoku_engine.dir/solver.cpp.obj: CXX_COMPILER__... .../mau/solver.cpp
  FLAGS = -O3 -DNDEBUG -std=gnu++20 -fvisibility=hidden
  DEP_FILE = CMakeFiles\sudoku_engine.dir\solver.cpp.obj.d

build sudoku_engine.cp313-win_amd64.pyd: CXX_MODULE_LIBRARY_LINKER__... bitops.cpp.obj solver.cpp.obj bindings.cpp.obj | .../libs/python313.lib
  LINK_FLAGS = -shared -static -static-libgcc -static-libstdc++
  LINK_LIBRARIES = .../libs/python313.lib ...
```

Lệnh thật mà mỗi quy tắc dùng nằm trong file `build/CMakeFiles/rules.ninja`. Lệnh biên dịch là `g++ $DEFINES $INCLUDES $FLAGS -MD -MT $out -MF $DEP_FILE -o $out -c $in`, trong đó `$in` là file `.cpp` và `$out` là file `.obj`. Bạn nhận ra các tham số quen thuộc: `-c` (chỉ biên dịch), `-MD -MF` (ghi danh sách file `.h` đã dùng, Điều 3), và các cờ `FLAGS` ở trên. Lệnh liên kết dùng `$LINK_FLAGS` (có nhóm liên kết tĩnh) và `$LINK_LIBRARIES` (có `python313.lib`). Sau lệnh liên kết còn một bước `strip.exe` để bỏ thông tin gỡ lỗi khỏi file `.pyd`.

Như vậy bước 1 chỉ chuyển `CMakeLists.txt` (bạn viết) thành `build.ninja` (Ninja đọc). Các giá trị bạn truyền được ghi nhớ trong `CMakeCache.txt` (đã xem thật, ví dụ dòng `CMAKE_CXX_COMPILER:STRING=C:/msys64/ucrt64/bin/g++.exe`), nên ở các lần sau bạn **không** phải gõ lại lệnh `cmake` dài ở trên.

**Bước 2: build (chạy mỗi lần cần biên dịch).**

*Trước:* thư mục `build` có `build.ninja` nhưng chưa có file `.obj` hay `.pyd`.

*Thao tác:* chạy lệnh sau. Lệnh này gọi Ninja, và các dòng in ra là của Ninja.

```text
cmake --build build
```

*Sau:* lệnh chạy 15,2 giây và in ra bốn dòng:

```text
[1/4] Building CXX object CMakeFiles/sudoku_engine.dir/bitops.cpp.obj
[2/4] Building CXX object CMakeFiles/sudoku_engine.dir/solver.cpp.obj
[3/4] Building CXX object CMakeFiles/sudoku_engine.dir/bindings.cpp.obj
[4/4] Linking CXX shared module sudoku_engine.cp313-win_amd64.pyd
```

Thư mục `build` có thêm file `sudoku_engine.cp313-win_amd64.pyd` (355.840 byte), và thư mục `build/CMakeFiles/sudoku_engine.dir` có ba file `.obj`: `bitops.cpp.obj` (748 byte), `solver.cpp.obj` (911 byte) và `bindings.cpp.obj` (292.789 byte). File của `bindings.cpp` lớn hơn hàng trăm lần vì nó mang theo mã từ pybind11 (Điều 8 giải thích vì sao đây cũng là file chậm nhất).

**Bản chất của bước 2.** Ninja đọc `build.ninja`, và với mỗi đích nó áp dụng điều kiện ở Điều 3. Ở lần đầu, không có file `.obj` nào tồn tại, nên cả ba lệnh biên dịch đều phải chạy. Lệnh liên kết cần cả ba file `.obj` nên chỉ chạy sau khi ba lệnh trên xong. Ninja còn ghi nhớ hai thứ cho các lần sau:

- **`.ninja_log`:** mỗi dòng ghi thời điểm bắt đầu, thời điểm kết thúc (tính bằng mili giây), thời điểm sửa của file tạo ra, tên file và một mã băm của lệnh đã chạy. Bốn dòng của lần build này (lược bớt mã băm):

```text
7      262    ...  CMakeFiles/sudoku_engine.dir/bitops.cpp.obj
11     609    ...  CMakeFiles/sudoku_engine.dir/solver.cpp.obj
14     14608  ...  CMakeFiles/sudoku_engine.dir/bindings.cpp.obj
14613  15066  ...  sudoku_engine.cp313-win_amd64.pyd
```

  Từ các con số này thấy hai điều. Một là ba lệnh biên dịch bắt đầu ở mili giây 7, 11 và 14 trong khi chưa lệnh nào kết thúc, nên **Ninja chạy chúng cùng lúc**. Hai là lệnh liên kết bắt đầu ở mili giây 14613, ngay sau khi `bindings.cpp.obj` xong ở 14608, và `bindings.cpp` một mình tốn 14,6 trong 15,1 giây của cả lần build.
- **`.ninja_deps`:** danh sách file `.h` mà mỗi file `.obj` đã dùng. Lệnh biên dịch có tham số `-MD -MF ...obj.d` nên `g++` ghi danh sách này ra file `.d`; quy tắc của Ninja có dòng `deps = gcc` để Ninja đọc file `.d` đó rồi cất vào `.ninja_deps`. Thư mục `CMakeFiles/sudoku_engine.dir` sau build không còn file `.d` nào, đúng như vậy.

**Bước 3: dùng kết quả.**

*Trước:* file `.pyd` đang nằm trong thư mục `build`.

*Thao tác:* đặt file `.pyd` cạnh các file Python của giao diện (hoặc, để thử nhanh, chạy Python ngay trong thư mục `build`), rồi gọi:

```text
py -c "import sudoku_engine as s; print(s.dem_ung_vien(0b1011)); print(s.chon_o_it_ung_vien_nhat([0b000000111, 0b000000011, 0b100001011]))"
```

*Sau:* in ra hai dòng `3` và `1`. Dòng đầu là số bit 1 của `0b1011`. Dòng sau là chỉ số của ô có ít ứng viên nhất trong ba ô có 3, 2 và 4 ứng viên; ô thứ hai (chỉ số 1) có 2 ứng viên nên được chọn.

##### Các lần sau: chỉ một lệnh

Ở mọi lần sau bạn chỉ chạy `cmake --build build`. Bước 1 không chạy lại. Bảng dưới là các lần mình chạy thật liên tiếp trên dự án mẫu, mỗi lần sau một thao tác sửa:

| Lần | Việc bạn làm | File được biên dịch lại | Thời gian |
| --- | --- | --- | --- |
| 2 | không sửa gì | không có; Ninja in `ninja: no work to do.` | 0,1 giây |
| 3 | sửa `solver.cpp` | `solver.cpp`, rồi liên kết | 1,1 giây |
| 4 | sửa `bitops.h` | `bitops.cpp`, `solver.cpp`, `bindings.cpp`, rồi liên kết | 15,2 giây |
| 5 | sửa `solver.h` | `solver.cpp`, `bindings.cpp`, rồi liên kết | 14,8 giây |
| 6 | sửa `bindings.cpp` | `bindings.cpp`, rồi liên kết | 16,0 giây |
| 7 | thêm file `kiem_tra.cpp` và ghi tên nó vào `CMakeLists.txt` | CMake tự chạy lại; chỉ `kiem_tra.cpp`, rồi liên kết | 1,2 giây |
| 8 | thêm dòng `target_compile_options(sudoku_engine PRIVATE -march=native)` vào `CMakeLists.txt` | CMake tự chạy lại; cả bốn file `.cpp`, rồi liên kết | 16,0 giây |
| 9 | xóa cả thư mục `build` và làm lại từ bước 1 | cấu hình lại, rồi cả bốn file `.cpp` | 20,1 giây |

**Vì sao mỗi lần ra kết quả như vậy** (bản chất, áp dụng điều kiện ở Điều 3 cho từng dòng):

- **Lần 2.** Không file nào mới hơn đích, nên Ninja không làm gì.
- **Lần 3.** `solver.cpp` mới hơn `solver.cpp.obj`, nên chỉ `solver.cpp` được biên dịch lại. `bitops.cpp.obj` và `bindings.cpp.obj` giữ nguyên. File `.pyd` phụ thuộc vào `solver.cpp.obj` vừa đổi nên được liên kết lại. Đây là lần build nhanh nhất có thay đổi (1,1 giây), và là kiểu build bạn sẽ làm nhiều nhất khi sửa thuật toán.
- **Lần 4 và 5.** Ninja dùng danh sách file `.h` đã cất trong `.ninja_deps` để biết file `.obj` nào dùng `bitops.h` hoặc `solver.h`, đúng như cột thứ ba của bảng file ở đầu Điều 7. Vì `bindings.cpp` include cả hai file `.h` này, mỗi lần một trong hai file đổi thì `bindings.cpp` phải biên dịch lại, và thời gian lên gần 15 giây.
- **Lần 6.** Sửa `bindings.cpp` tốn gần 16 giây vì file này kéo theo pybind11.
- **Lần 7 và 8.** File `build.ninja` cũng là một đích trong chính `build.ninja`, với `CMakeLists.txt` là file phụ thuộc (quy tắc `RERUN_CMAKE` ở dòng 151 của file). Vì vậy khi `CMakeLists.txt` mới hơn, Ninja chạy lại CMake (log in `Re-running CMake...`, mất 0,3 giây) để viết lại `build.ninja`, rồi mới tiếp tục. Ở lần 7, `build.ninja` mới có thêm một quy tắc cho `kiem_tra.cpp` nên chỉ file đó được biên dịch. Ở lần 8, lệnh biên dịch của cả bốn file đã thay đổi (có thêm `-march=native`) nên cả bốn file được biên dịch lại, dù nội dung `.cpp` không đổi. Điều này khớp với việc Ninja lưu mã băm của lệnh trong `.ninja_log`; mình chưa kiểm tra cách Ninja tính mã băm đó. Dòng `-march=native` ở lần 8 chỉ để minh họa việc đổi cờ; có nên dùng nó cho engine hay không là câu hỏi hiệu năng ở Điều 11.
- **Lần 9.** Xóa thư mục `build` là xóa mọi thứ Ninja và CMake đã lưu, nên phải làm lại từ bước 1. Việc này tốn 20,1 giây (khoảng 4 giây cấu hình và 16 giây biên dịch).

**Điều rút ra về tốc độ build** (suy ra từ lần 4 và 5): file `bindings.cpp` chậm mỗi lần nó phải biên dịch lại, và nó biên dịch lại mỗi khi bất kỳ file `.h` nào mà nó include thay đổi. Vì vậy `bindings.cpp` nên include càng ít file `.h` của engine càng tốt, lý tưởng là một file `.h` nhỏ và ít thay đổi chỉ khai báo các hàm đưa cho Python. Khi đó phần lớn thay đổi trong engine chỉ làm biên dịch lại các file engine, mỗi file mất dưới 1,5 giây. Cách tổ chức này mình chưa thử trên dự án mẫu.

##### Khi nào cần làm lại bước 1

- **Máy mới hoặc thành viên mới của nhóm.** Thư mục `build` là sản phẩm sinh ra trên từng máy, không chia sẻ giữa các máy. Mỗi người chạy bước 1 một lần trên máy của mình; hai lệnh `$PY` và `$PB` lo phần đường dẫn khác nhau giữa các máy.
- **Đổi trình biên dịch hoặc đổi phiên bản Python.** Xóa thư mục `build` rồi làm lại từ bước 1, vì `CMakeCache.txt` đang nhớ trình biên dịch và Python cũ. Mình chưa thử trường hợp đổi mà không xóa.
- **Gặp lỗi 6 ở Điều 10.** Cũng xóa thư mục `build` rồi cấu hình lại.

##### Điểm dừng của Điều 7

Bạn hiểu đủ Điều 7 khi tự trả lời được hai câu, không cần nhìn lại:

1. Lần đầu tiên bạn chạy những lệnh nào, và sau mỗi lệnh trong thư mục có thêm gì?
2. Từ lần sau, bạn chạy lệnh nào, và vì sao sửa `solver.cpp` mất khoảng một giây còn sửa `bitops.h` mất khoảng mười lăm giây?

Bạn **không cần** đọc nội dung file `build.ninja`, `.ninja_log` hay `.ninja_deps`. Chúng chỉ được trình bày ở đây để bạn thấy các bước dựa trên cái gì.

#### Điều 8: vì sao `bindings.cpp` phải đứng riêng

Trong lần build đầu (15 đến 18 giây tùy cách), gần như toàn bộ thời gian là để `g++` đọc các file `.h` của pybind11 khi biên dịch `bindings.cpp`. Dấu hiệu: cùng một máy, biên dịch module `hello` chỉ chứa pybind11 mất khoảng 16 giây, còn biên dịch lại riêng `engine.cpp` (không dùng pybind11) cùng bước liên kết chỉ mất 0,6 giây. Vì vậy có một quy tắc cho dự án, đúng cho cả hai cách: **chỉ `bindings.cpp` được `#include <pybind11/pybind11.h>`; các file engine thì không.** Khi đó mỗi lần bạn sửa thuật toán, chỉ file engine phải biên dịch lại, và bước chậm khoảng 16 giây của `bindings.cpp` chỉ xảy ra khi bạn sửa chính `bindings.cpp` (hoặc một file `.h` mà nó include).

Sau khi build, hãy đặt file `.pyd` cạnh các file Python của giao diện, hoặc thêm thư mục chứa nó vào đường dẫn tìm module. Khi chạy chương trình bằng `py`, lệnh `import sudoku_engine` sẽ nạp file này. Đã chạy thật với cả hai cách: `sudoku_engine.dem_ung_vien(0b1011)` cho kết quả 3.

#### Điều 9: viết phần nối C++ với Python (`bindings.cpp`)

File `bindings.cpp` chỉ gồm ba kiểu dòng, như trong dự án mẫu đã chạy thật:

```cpp
#include <pybind11/pybind11.h>   // kiểu 1: khai báo dùng pybind11
#include "engine.h"              // kiểu 1: khai báo hàm của engine (nằm trong engine.cpp)

PYBIND11_MODULE(sudoku_engine, m) {                 // kiểu 3: tạo module Python tên "sudoku_engine"
    m.def("dem_ung_vien", &dem_ung_vien);           // cho Python gọi hàm này bằng tên "dem_ung_vien"
}
```

Hàm `dem_ung_vien` (kiểu 2: hàm C++ bình thường) nằm trong `engine.cpp`, được khai báo trong `engine.h`:

```cpp
// engine.h
#pragma once
#include <cstdint>
int dem_ung_vien(std::uint32_t x);

// engine.cpp
#include "engine.h"
#include <bit>
int dem_ung_vien(std::uint32_t x) { return std::popcount(x); }
```

Có một quy tắc: tên trong `PYBIND11_MODULE(sudoku_engine, m)` phải khớp với phần đầu của tên file `.pyd` (`sudoku_engine`). Bạn **không cần** biết pybind11 làm gì bên trong để viết file này.

#### Điều 10: các lỗi hay gặp và cách xử lý

**Lỗi chung cho cả hai cách**

- **Lỗi 1: `import` báo `ImportError: DLL load failed while importing ...`.** Nguyên nhân là file `.pyd` cần ba DLL của MSYS2 (`libstdc++-6.dll`, `libgcc_s_seh-1.dll`, `libwinpthread-1.dll`) mà Python không tìm thấy, vì Python từ bản 3.8 không dùng `PATH` để tìm DLL của module mở rộng. Cách xử lý: kiểm tra nhóm `-static -static-libgcc -static-libstdc++` còn có trong `LDFLAGS` (Cách 1) hoặc trong `target_link_options` (Cách 2), rồi xóa file `.pyd` và build lại. Chỉ cần xóa `.pyd` là đủ, vì tham số này thuộc giai đoạn liên kết.

**Chỉ với Cách 1 (`Makefile`)**

- **Lỗi 2: PowerShell báo không tìm thấy lệnh `make`.** Tên lệnh đúng là `mingw32-make`.
- **Lỗi 3: `mingw32-make` báo lỗi khó hiểu ngay ở dòng lệnh của một quy tắc.** Nguyên nhân thường gặp là dòng lệnh bắt đầu bằng dấu cách thay vì Tab. Đã thử thật: thay Tab bằng dấu cách trong `Makefile` mẫu cho ra `Makefile_bad:9: *** multiple target patterns.  Stop.`, một câu không nhắc gì tới Tab. Cách xử lý: sửa lại thành Tab (trong VS Code, gõ phím Tab và kiểm tra trình soạn thảo không tự đổi thành dấu cách).
- **Lỗi 4: sửa file mà build không cập nhật (hiếm gặp).** Đã gặp thật: nếu bạn sửa `engine.h` **trong cùng một giây** với lúc `engine.o` vừa được ghi, thì lần chạy ngay sau đó không biên dịch lại `engine.cpp` (tái hiện 3 lần trên 3 lần thử; còn khi cách nhau vài giây thì build lại đúng). Mình nghi `mingw32-make` so thời điểm theo giây nhưng **chưa kiểm chứng nguyên nhân**. Thao tác tay của bạn hầu như luôn cách nhau hơn một giây nên khó gặp. Nếu gặp, xóa các file `.o` rồi build lại.
- **Lỗi 5: đổi cờ trong `Makefile` mà kết quả không đổi.** `Makefile` không nằm trong danh sách phụ thuộc của bất kỳ quy tắc nào (Điều 3), nên sửa tham số trong `Makefile` không làm `mingw32-make` biên dịch lại. Đã chạy thật: đổi `-O2` thành `-O3` rồi chạy `mingw32-make`, kết quả vẫn là `up to date`. Cách xử lý: xóa các file `.o` rồi build lại. Đây là điều dễ nhầm khi đo hiệu năng giữa các cờ: nếu không xóa `.o`, bạn đang đo mã build bằng cờ cũ.

**Chỉ với Cách 2 (CMake)**

- **Lỗi 6: lệnh cấu hình dừng với `Python libraries not found` hoặc các lỗi về `FindPythonLibsNew.cmake`.** Nguyên nhân là máy có hai Python (3.13 của bạn và 3.12 trong MSYS2), và thư mục MSYS2 đứng trước trong `PATH` nên CMake chọn nhầm. Đã chạy thật với `g++` khi bỏ ba tham số đường dẫn: CMake báo `Found PythonInterp: C:/msys64/ucrt64/bin/python3.exe (found suitable version "3.12.11", ...)` rồi dừng với `CMake Error`. Cách xử lý: chạy lại đúng lệnh cấu hình ở Điều 5 với đủ ba tham số, sau khi xóa thư mục `build`.

#### Điều 11: tác động tới hiệu năng của engine

- **Cờ tối ưu mặc định khác nhau giữa hai cách.** `Makefile` mẫu dùng `-O2`, còn CMake ở kiểu Release dùng `-O3 -DNDEBUG`. Hai mức này cho mã khác nhau và **mình chưa đo** cái nào nhanh hơn cho engine. Khi so sánh hiệu năng, bạn phải dùng cùng một mức cờ cho mọi thuật toán, nếu không so sánh không công bằng. Liên kết tĩnh chỉ đổi cách thư viện chạy được nạp, nên không có lý do để nó làm chậm vòng lặp giải, nhưng cũng chưa đo.
- **Tách thành nhiều file có thể làm mất tối ưu giữa các file.** Khi hàm A ở `a.cpp` gọi hàm B ở `b.cpp`, `g++` biên dịch riêng từng file nên không thể chép nội dung B vào A (gọi là **inline**), và mỗi lần gọi phải nhảy sang một hàm khác. Nếu vòng lặp nóng của thuật toán gọi các hàm nhỏ nằm ở file khác thì có thể chậm đi. Hai cách tránh: (1) đặt các hàm nhỏ và hay gọi trong file `.h` dưới dạng `inline`, (2) thêm tham số `-flto` ở cả giai đoạn biên dịch lẫn liên kết, lúc đó `g++` tối ưu qua nhiều file ở bước liên kết (đổi lại bước liên kết chậm hơn). Chưa đo hai cách này vì engine chưa tồn tại. Lưu ý với Cách 2: khi cấu hình, pybind11 tự tắt LTO của nó với MinGW (log in `pybind11::lto disabled (problems with undefined symbols for MinGW for now)`), nên muốn dùng `-flto` bạn phải tự thêm vào `CMakeLists.txt` và tự kiểm tra build có chạy được không; mình chưa thử.
- **Các cờ cần đo thêm khi có engine:** `-O3` so với `-O2`, và `-march=native` (cho `g++` dùng mọi lệnh mà CPU máy bạn có). File build bằng `-march=native` có thể không chạy trên CPU của máy khác trong nhóm. Việc so sánh `g++` với MSVC trên engine thật cũng chưa làm; bài viết của Tdoku cho thấy trình biên dịch nào cho mã nhanh nhất phụ thuộc vào từng solver.

#### Điểm dừng: hiểu tới đâu là đủ

Bạn đủ để làm dự án khi tự trả lời được ba câu hỏi sau, không cần nhìn lại:

1. Công cụ build dựa vào điều gì để quyết định file `.cpp` nào phải biên dịch lại?
2. Với Cách 2, lần đầu và các lần sau bạn chạy những lệnh nào để build, và file kết quả nằm ở đâu?
3. Vì sao chỉ `bindings.cpp` được include pybind11, và gặp lỗi 1 ở Điều 10 thì làm gì?

Bạn **không cần** hiểu các nội dung sau để làm dự án: cú pháp `Makefile` hoặc `CMakeLists.txt` ngoài việc sao chép mẫu và thêm tên file mới vào danh sách (`OBJS` hoặc dòng `pybind11_add_module`); Python C API và các hàm như `PyLong_FromSsize_t`, `PyModuleDef_Init`; thư viện nhập `.lib`; DLL, bảng xuất và bảng nhập; tiến trình và không gian địa chỉ.

**Bản đồ các phần còn lại.** Phần A2 và phần B được gắn mức, ghi ngay dưới tiêu đề của mỗi phần:

- **Cần đọc khi bắt đầu viết engine:** phần B.8 (các hàm đếm bit, vì engine dùng chúng liên tục).
- **Chỉ đọc nếu dùng MSVC:** phần A2, và các phần B.5, B.9, B.10.
- **Đọc khi muốn biết vì sao `g++` cần liên kết tĩnh:** phần B.7.
- **Tham khảo, tra khi gặp từ lạ:** phần B.1, B.2, B.3, B.4, B.11.
- **Không cần cho dự án, chỉ để hiểu sâu:** phần B.3b, B.3c, B.6.

### Build, phần A2: phương án thay thế bằng MSVC (đã chạy thử, không còn là cách mặc định)

*Mức: chỉ đọc nếu sau này đổi sang MSVC. Phần này là cách build bằng MSVC mà tài liệu mô tả trước 2026-10-08, và mọi lệnh trong đó đã được chạy thật. Nó dùng CMake, và `CMakeLists.txt` ở phần A, Điều 5 dùng được cho cả cách này.*

**MSVC** là trình biên dịch C++ của Microsoft, đã cài sẵn trên máy bạn trong "Visual Studio 2022 Build Tools". Điểm khác `g++`: nó cần một cửa sổ dòng lệnh riêng đã thiết lập sẵn đường dẫn tới nó. Nếu mở cửa sổ thông thường thì CMake sẽ chọn `g++` thay vì MSVC (đã chạy thật). Với `CMakeLists.txt` của phần A, Điều 5 (có khối liên kết tĩnh cho `g++`), việc mở nhầm cửa sổ không còn gây lỗi nạp mà chỉ khiến build bằng `g++`; vì vậy hãy luôn kiểm tra dòng `The CXX compiler identification is ...` khi cấu hình. Lỗi 2 ở A2.2 bên dưới mô tả trường hợp `CMakeLists.txt` cũ không có khối liên kết tĩnh.

#### A2.1: ba việc để build bằng MSVC và CMake

Bạn làm ba việc sau, theo đúng thứ tự.

**Việc 1: mở đúng cửa sổ dòng lệnh.** Từ menu Start, mở cửa sổ có tên "x64 Native Tools Command Prompt for VS 2022". Đây là một cửa sổ dòng lệnh mà đường dẫn tới MSVC đã được thiết lập sẵn. Nếu bạn mở một cửa sổ dòng lệnh thông thường thì máy sẽ dùng nhầm một trình biên dịch khác (là `g++` cài kèm MSYS2), và file `.pyd` build ra sẽ không nạp được vào Python (lỗi 2 ở A2.2).

**Việc 2: cấu hình.** Trong cửa sổ đó, đi tới thư mục chứa file `CMakeLists.txt` của engine rồi chạy lệnh dưới đây. **CMake** là chương trình đọc file `CMakeLists.txt` (file mô tả dự án có những file mã nguồn nào) rồi tạo ra hướng dẫn build. Lệnh này chưa biên dịch gì cả; nó chỉ tạo thư mục `build` chứa hướng dẫn. Dấu `^` ở cuối dòng nghĩa là lệnh còn tiếp ở dòng sau.

```text
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DPYBIND11_FINDPYTHON=ON ^
  -Dpybind11_DIR="C:\Users\7\AppData\Local\Programs\Python\Python313\Lib\site-packages\pybind11\share\cmake\pybind11" ^
  -DPython_EXECUTABLE="C:\Users\7\AppData\Local\Programs\Python\Python313\python.exe"
```

Hai tham số cuối chỉ cho CMake biết nơi có pybind11 và Python 3.13. Việc chỉ rõ này bắt buộc, vì máy bạn có hai Python (bản 3.13 của bạn và bản 3.12 trong MSYS2), và nếu không chỉ rõ thì CMake có thể chọn nhầm bản 3.12. Tham số `-DCMAKE_BUILD_TYPE=Release` yêu cầu build kiểu **Release**, tức là bật các tối ưu hóa tốc độ. **pybind11** là thư viện C++ giúp Python gọi được các hàm C++; nó được giải thích ở phần A, Điều 9.

**Việc 3: build.** Chạy lệnh sau trong cùng cửa sổ.

```text
cmake --build build
```

Kết quả là một file có tên dạng `tên_module.cp313-win_amd64.pyd` trong thư mục `build`. Với module thử `hello` mình đã chạy thật, lệnh này in hai dòng báo hai giai đoạn: `Building CXX object ...` rồi `Linking CXX shared module hello.cp313-win_amd64.pyd`.

**Sau khi build.** Chép file `.pyd` vào cạnh các file Python của giao diện. Khi chạy chương trình Python bằng `py`, lệnh `import tên_module` sẽ nạp file đó.

#### A2.2: bốn lỗi hay gặp với cách này

- **Lỗi 1: CMake báo `Python libraries not found`.** Nguyên nhân là CMake chọn nhầm Python 3.12 của MSYS2. Cách xử lý là chạy lại đúng lệnh ở Việc 2, đặc biệt hai tham số cuối.
- **Lỗi 2: `import` báo `ImportError: DLL load failed while importing ...`.** Nguyên nhân thường gặp là bạn quên mở đúng cửa sổ ở Việc 1, nên CMake dùng `g++` thay vì MSVC. Cách kiểm tra: khi chạy lệnh cấu hình, CMake in một dòng `The CXX compiler identification is ...`. Dòng đó phải ghi `MSVC`. Nếu ghi `GNU` thì phải đóng cửa sổ, mở đúng cửa sổ ở Việc 1, xóa thư mục `build`, rồi làm lại từ Việc 2.
- **Lỗi 3: `error C3861: '__builtin_popcount': identifier not found`.** Nguyên nhân là hàm `__builtin_popcount` chỉ có trong trình biên dịch GCC và Clang, không có trong MSVC. Cách xử lý là dùng `std::popcount` trong header `<bit>` của C++20, và đặt `set(CMAKE_CXX_STANDARD 20)` trong `CMakeLists.txt`.
- **Lỗi 4: đo tốc độ ra kết quả chậm bất thường.** Nguyên nhân thường là build kiểu Debug thay vì Release. Cách xử lý là kiểm tra lệnh cấu hình có tham số `-DCMAKE_BUILD_TYPE=Release`.

### Build, phần B: giải thích sâu (tùy chọn, không cần đọc để làm dự án)

Phần B giải thích toàn bộ quá trình build từ gốc, và là chỗ nhiều thuật ngữ nhất. Bạn **không cần** đọc phần B để làm dự án; chỉ đọc khi tò mò hoặc khi cần tra khi gặp lỗi. Mỗi phần bên dưới có một dòng nghiêng ghi mức cần đọc. Nếu một phần quá khó, hãy bỏ qua và sang phần khác.

Phần B vẫn giữ nguyên nội dung, và được viết khi MSVC còn là cách build đề xuất, nên nhiều mục nói về MSVC và CMake; riêng mục 7 giải thích `g++`. Cách trình bày trong phần B có chỗ nêu bức tranh tổng quát trước rồi mới giải thích chi tiết ở các phần sau, nên một số đoạn nhắc tới thuật ngữ sẽ được giải thích ở phần sau của phần B.

Mục này giải thích toàn bộ quá trình build từ đầu. Để có số liệu thật, mình đã **chạy thử trên máy của Phúc** một module rất nhỏ tên `hello`, đặt trong thư mục tạm (không phải mã của dự án). Mọi kết quả ghi "đã chạy" là kết quả thật; chỗ nào chưa chạy thì được ghi rõ.

#### 1. Bức tranh tổng thể

*Mức: tham khảo. Đã gói gọn trong phần A, Điều 1.*

Python không đọc được mã C++. Để `import` được engine viết bằng C++, mã C++ phải đi qua ba giai đoạn:

```text
mã nguồn C++ (các file .cpp và .hpp)
        |
        |  giai đoạn 1: BIÊN DỊCH, do trình biên dịch cl.exe làm.
        |  Mỗi file .cpp được dịch thành một file .obj chứa mã máy.
        v
các file đối tượng (.obj)
        |
        |  giai đoạn 2: LIÊN KẾT, do trình liên kết link.exe làm.
        |  Ghép các file .obj với nhau, và nối với thư viện bên ngoài (python313.lib).
        |  Chi tiết ở phần 3b.
        v
module Python (một file .pyd)
        |
        |  giai đoạn 3: NẠP, do Python làm khi chạy lệnh import.
        v
hàm C++ được gọi từ Python, ví dụ engine.solve(...)
```

Hai giai đoạn đầu gọi chung là **build**. Giai đoạn 3 xảy ra mỗi lần chạy chương trình Python. Mỗi lần sửa mã C++ thì phải build lại, vì Python chỉ nạp file `.pyd` đã build, không đọc mã C++.

Trong thực tế, ta không gõ lệnh `cl` và `link` bằng tay (mục 4 cho thấy lệnh đó dài thế nào). Ta viết một file mô tả ngắn gọn (`CMakeLists.txt`), rồi hai công cụ làm tiếp: **CMake** đọc file mô tả và tạo ra danh sách việc cần làm, **Ninja** chạy danh sách đó, tức là gọi `cl` và `link` đúng thứ tự.

#### 2. Ví dụ nhỏ đã chạy: module `hello`

*Mức: tham khảo. Ví dụ này dùng MSVC; phần A, Điều 9 có bản dùng cho dự án.*

Module `hello` chỉ có hai hàm, dùng đúng hai phép toán bit mà thuật toán 5.1 cần: đếm số phần tử của một tập hợp lưu bằng bit, và tìm chữ số ứng với bit thấp nhất đang bật. Đây là toàn bộ mã nguồn (file `hello.cpp`):

```cpp
#include <pybind11/pybind11.h>
#include <bit>
#include <cstdint>

namespace py = pybind11;

int dem_ung_vien(std::uint32_t x) { return std::popcount(x); }
int chu_so_thap_nhat(std::uint32_t x) { return std::countr_zero(x) + 1; }

PYBIND11_MODULE(hello, m) {
    m.def("dem_ung_vien", &dem_ung_vien);
    m.def("chu_so_thap_nhat", &chu_so_thap_nhat);
}
```

Từng phần của mã này làm gì:

- `#include <pybind11/pybind11.h>` chèn nội dung của một file khai báo (header) của pybind11, để mã dùng được các thành phần của pybind11 như `PYBIND11_MODULE`.
- `#include <bit>` chèn header của C++20 chứa `std::popcount` (đếm số bit bằng 1) và `std::countr_zero` (đếm số bit 0 liên tiếp ở cuối bên phải, tức là chỉ số của bit 1 thấp nhất).
- `dem_ung_vien` và `chu_so_thap_nhat` là hai hàm C++ bình thường. Chúng chưa liên quan gì đến Python.
- `PYBIND11_MODULE(hello, m) { ... }` tạo ra một module Python tên `hello`. Các dòng `m.def("tên", &hàm)` đăng ký từng hàm C++ để Python gọi được bằng tên đó.
- Tên `hello` trong `PYBIND11_MODULE` phải khớp với tên file `.pyd`. Khi chạy `import hello`, Python tìm file có tên bắt đầu bằng `hello` và kết thúc bằng `.pyd`, rồi gọi một hàm có tên `PyInit_hello` trong file đó; macro `PYBIND11_MODULE` tạo ra hàm này.

Sau khi build, file tạo ra có tên `hello.cp313-win_amd64.pyd`. Phần `cp313-win_amd64` cho biết file này chỉ dùng được với Python 3.13 bản 64-bit trên Windows (đã kiểm tra: lệnh `sysconfig.get_config_var('EXT_SUFFIX')` của Python trên máy báo đúng `.cp313-win_amd64.pyd`). Dùng trong Python:

```python
import hello
hello.dem_ung_vien(0b1011)        # kết quả: 3
hello.chu_so_thap_nhat(0b1000)    # kết quả: 4
```

Cả hai kết quả trên đã được chạy thật và đúng: `0b1011` là tập {1, 2, 4} có 3 phần tử, và `0b1000` có bit thấp nhất đang bật là bit 3, ứng với chữ số 4.

#### 3. Các thuật ngữ, từng cái một

*Mức: tham khảo, dùng để tra khi gặp từ lạ.*

- **Header (file khai báo, đuôi `.h` hoặc `.hpp`, hoặc không đuôi như `<bit>`).** Header chứa khai báo của hàm và kiểu dữ liệu để trình biên dịch biết chúng tồn tại. Khi mã có `#include <bit>`, trình biên dịch tìm file `bit` trong một danh sách thư mục. Danh sách đó có thể cho trình biên dịch biết bằng tùy chọn `/I` hoặc bằng biến môi trường `INCLUDE` (mục 5).
- **Trình biên dịch (`cl.exe`).** Chương trình dịch một file `.cpp` thành mã máy, lưu trong một file **đối tượng** `.obj`. Mỗi file `.cpp` được dịch riêng và độc lập.
- **Trình liên kết (`link.exe`).** Chương trình ghép các file `.obj` thành một sản phẩm cuối, và nối các lời gọi hàm giữa chúng. Nếu mã gọi một hàm nằm trong thư viện bên ngoài, trình liên kết cần biết hàm đó nằm ở đâu.
- **Thư viện `.lib` và `python313.lib`.** File `.lib` ở đây là **thư viện nhập** (import library): nó không chứa mã, chỉ ghi lại danh sách hàm mà một file DLL cung cấp. File `python313.lib` ghi danh sách hàm của `python313.dll`, chính là phần lõi của Python 3.13. Trình liên kết dùng nó để biết các lời gọi Python từ module (tạo số nguyên, báo lỗi...) sẽ được nối tới `python313.dll` lúc chạy. Phần 3b giải thích kỹ hơn, kèm thí nghiệm.
- **DLL và `.pyd`.** DLL (thư viện liên kết động) là một file chứa mã máy mà một chương trình đang chạy có thể nạp vào bộ nhớ của chính nó. File `.pyd` thực chất là một DLL, chỉ khác đuôi tên, để Python nhận ra đó là module mở rộng. Phần 3c giải thích kỹ hơn, từ góc nhìn của hệ điều hành.
- **pybind11.** Một thư viện C++ chỉ gồm các file header. Nó cung cấp `PYBIND11_MODULE` và `m.def` để đăng ký hàm C++ cho Python. Không phải build riêng: nó được chèn vào qua `#include`. Trên máy, pybind11 phiên bản 3.0.2 nằm ở `...\Python313\Lib\site-packages\pybind11`.
- **Windows SDK.** Bộ header và thư viện của chính Windows. MSVC chỉ có thư viện chuẩn của C++ (như `<vector>`, `<bit>`); phần thư viện chuẩn của ngôn ngữ C (như `<stdio.h>`, `<math.h>`) và các hàm gọi hệ điều hành nằm trong Windows SDK. Bằng chứng trên máy: sau khi vào môi trường MSVC, danh sách thư mục header (`INCLUDE`, mục 5) có hai thư mục thuộc MSVC và năm thư mục nằm trong `Windows Kits\10\include\10.0.26100.0`, đó là Windows SDK phiên bản 10.0.26100.0. Nếu thiếu Windows SDK thì `cl` chạy được nhưng không biên dịch được mã có `#include <stdio.h>`.
- **CMake.** Một chương trình đọc file `CMakeLists.txt` (mô tả: có những file mã nguồn nào, dùng chuẩn C++ nào, cần pybind11 không) và **tạo ra** các file hướng dẫn build cho một công cụ khác. Bản thân CMake không biên dịch gì cả. Ưu điểm: cùng một file `CMakeLists.txt` dùng được cho nhiều trình biên dịch khác nhau, và CMake tự tìm ra đường dẫn của pybind11 và Python (như mục 9 cho thấy, đôi khi nó tìm nhầm).
- **Ninja.** Một chương trình đọc file `build.ninja` do CMake tạo, rồi chạy `cl` và `link` đúng thứ tự, có thể chạy song song. Sau khi đã build một lần, Ninja chỉ biên dịch lại các file `.cpp` đã thay đổi, nên các lần build sau nhanh hơn. Ninja và CMake không cùng một chương trình; chúng phối hợp: CMake tạo file hướng dẫn, Ninja thực hiện file đó. CMake cũng có thể tạo file hướng dẫn cho Visual Studio thay vì Ninja (`Visual Studio 17 2022`); cả hai đều dùng được trên máy này.
- **Visual Studio Build Tools.** Bản chỉ gồm công cụ build (không có trình soạn thảo) của Visual Studio. Bản 2022 trên máy gồm MSVC và Windows SDK.

#### 3b. Giai đoạn liên kết và "thư viện bên ngoài" là gì

*Mức: **không cần cho dự án**, chỉ để hiểu sâu cơ chế liên kết và pybind11.*

Phần 3 chỉ nói ngắn rằng liên kết là ghép các file `.obj` với "thư viện bên ngoài". Phần này giải thích kỹ ý đó, bằng các thí nghiệm thật đã chạy trên `hello.cpp`.

**Trước hết: các tên `PyModuleDef_Init`, `PyLong_FromSsize_t` và macro `PYBIND11_MODULE` là gì.** Các đoạn dưới đây nhắc nhiều đến những tên này, nên cần giải thích chúng trước. Mọi chi tiết ở đây lấy từ file thật trên máy của Phúc, và phần kết quả bộ tiền xử lý đã được rút gọn cho dễ đọc.

**Python C API là gì.** Chính chương trình Python được viết bằng ngôn ngữ C. Python cung cấp một bộ hàm C để mã C hoặc C++ bên ngoài tạo và thao tác các giá trị Python. Bộ hàm này gọi là **Python C API**, và tên của mọi hàm trong đó đều bắt đầu bằng `Py`. Mọi giá trị Python, như một số nguyên, một danh sách hay một module, được lưu trong bộ nhớ dưới dạng một cấu trúc gọi là `PyObject`. Cấu trúc này chứa cả những thông tin mà chỉ Python quản lý, chẳng hạn bộ đếm cho biết còn bao nhiêu nơi đang giữ đối tượng đó. Vì vậy mã C++ không tự tạo `PyObject` được một cách an toàn, mà phải nhờ một hàm của Python C API làm việc đó.

**`PyLong_FromSsize_t` làm gì.** Hàm này nhận một số nguyên C có dấu (kiểu `Py_ssize_t`, là kiểu rộng bằng một địa chỉ bộ nhớ, ở đây là 64 bit) và trả về một đối tượng số nguyên của Python có cùng giá trị. Trong tên hàm, `PyLong` là tên mà Python dùng bên trong cho kiểu `int`, `From` nghĩa là "tạo từ", và `Ssize_t` là kiểu của giá trị đầu vào. Hàm ngược lại là `PyLong_AsUnsignedLong`, nhận một số nguyên Python và trả về một số C không dấu.

**Ví dụ về `PyLong_FromSsize_t` trong module `hello`.** Ví dụ này cho thấy vì sao một hàm C++ không hề nhắc đến Python vẫn cần hàm của Python. Hàm `dem_ung_vien` trả về một `int` của C++, ví dụ số 3. Python không hiểu số 3 của C++; nó chỉ làm việc với đối tượng số nguyên. Vì vậy, sau khi `dem_ung_vien` trả về 3, một đoạn mã của pybind11 gọi `PyLong_FromSsize_t(3)` để tạo ra đối tượng số nguyên Python có giá trị 3, rồi trả đối tượng đó cho chương trình Python. Bằng chứng trong file thật: pybind11 có một dòng `#define PYBIND11_LONG_FROM_SIGNED(o) PyLong_FromSsize_t((ssize_t) (o))` (file `pybind11\detail\common.h`, dòng 341). Dòng này đổi số nguyên có dấu của C++ thành số nguyên Python. Ví dụ này cho thấy mỗi giá trị đi từ C++ sang Python đều phải qua một hàm của Python C API.

**`PyModuleDef_Init` làm gì.** Hàm này nhận một con trỏ tới một cấu trúc `PyModuleDef`, là cấu trúc mô tả một module: tên của nó (ở đây là `"hello"`) và các bước cần chạy để thiết lập nó. Hàm trả về một đối tượng mà Python dùng để tạo module thật từ mô tả đó. Hàm này được gọi bên trong hàm khởi tạo `PyInit_hello` mà Python chạy khi thực hiện `import hello` (phần 3c).

**Khai báo khác định nghĩa.** Hai khái niệm này quyết định vì sao có các tên chưa tìm thấy ở giai đoạn liên kết. Một **khai báo** cho trình biên dịch biết tên một hàm cùng kiểu của các tham số và kết quả, nhưng không có thân hàm, và kết thúc bằng dấu chấm phẩy. Một **định nghĩa** là phần có thân hàm, tức là các lệnh mà hàm thực hiện.

**Ví dụ về khai báo và định nghĩa, lấy từ file thật.** Ví dụ này đặt hai dòng cạnh nhau để thấy sự khác biệt. Trong file `Python313\include\longobject.h` dòng 19 có:

```cpp
PyAPI_FUNC(PyObject *) PyLong_FromSsize_t(Py_ssize_t);
```

Đây là một khai báo, vì nó chỉ cho biết hàm nhận một `Py_ssize_t` và trả về một `PyObject *`, và không có thân hàm. Ngược lại, trong `hello.cpp` có:

```cpp
int dem_ung_vien(std::uint32_t x) { return std::popcount(x); }
```

Đây là một định nghĩa, vì nó có thân hàm là `{ return std::popcount(x); }`. Trình biên dịch chỉ cần khai báo để kiểm tra một lời gọi có hợp lệ không, ví dụ truyền đúng số tham số. Thân hàm của `PyLong_FromSsize_t` không có trong header. Nó nằm trong file `python313.dll`, và trình liên kết nối tới nó ở giai đoạn liên kết (phần 3b bên dưới).

**Macro là gì, và `PYBIND11_MODULE` làm gì.** Một **macro** là một cái tên được định nghĩa bằng `#define`, và **bộ tiền xử lý** thay cái tên đó bằng một đoạn văn bản khác trước khi trình biên dịch dịch mã. Bộ tiền xử lý là bước đầu tiên của quá trình biên dịch. Nó cũng thực hiện lệnh `#include` bằng cách dán toàn bộ nội dung của file được nêu vào chỗ đó. `PYBIND11_MODULE(hello, m)` là một macro nhận hai tham số: tên module là `hello`, và `m` là tên biến mà bạn dùng để đăng ký hàm.

**Ví dụ về kết quả của bộ tiền xử lý.** Ví dụ này cho thấy macro biến một dòng thành cả hàm nào. Mình chạy riêng bộ tiền xử lý (lệnh `cl /P`) trên `hello.cpp`. Kích thước của file `hello.cpp` là 512 byte, còn kết quả sau tiền xử lý là 5.301.540 byte với 171.465 dòng, vì các lệnh `#include` đã dán vào toàn bộ nội dung của `Python.h`, của pybind11 và của các header chuẩn. Trong kết quả đó, dòng `PYBIND11_MODULE(hello, m) { ... }` đã biến thành đoạn sau (rút gọn):

```cpp
extern "C" __declspec(dllexport) PyObject *PyInit_hello() {
    // kiểm tra phiên bản Python đang chạy có khớp với phiên bản đã build không,
    // bằng Py_GetVersion(); nếu lệch thì gọi PyErr_Format(...) và trả về lỗi
    ...
    static PyModuleDef def{ ..., "hello", ... };
    return PyModuleDef_Init(&def);
}

void pybind11_init_hello(pybind11::module_ & m) {
    m.def("dem_ung_vien", &dem_ung_vien);
    m.def("chu_so_thap_nhat", &chu_so_thap_nhat);
}
```

Ví dụ này cho thấy ba điều. Thứ nhất, macro tạo ra hàm `PyInit_hello`, chính là hàm mà phần 3c nói Python tìm trong bảng xuất của file `.pyd`. Thứ hai, hàm đó có từ khóa `__declspec(dllexport)`, nghĩa là nó được đưa vào bảng xuất. Thứ ba, hàm này gọi ba hàm của Python C API là `Py_GetVersion`, `PyErr_Format` và `PyModuleDef_Init`, dù bạn không viết dòng nào gọi chúng. Hai dòng `m.def(...)` bạn viết trong dấu ngoặc nhọn nằm nguyên vẹn trong hàm `pybind11_init_hello`.

**Vấn đề: mã của bạn gọi những hàm mà chính nó không viết ra.** Trong `hello.cpp`, không có dòng nào viết nội dung của hàm `PyModuleDef_Init` hay `PyLong_FromSsize_t`, nhưng macro `PYBIND11_MODULE` và pybind11 gọi chúng để tạo module Python và đổi số nguyên giữa C++ và Python. Nội dung (thân) của các hàm này nằm trong chính chương trình Python, cụ thể là file `python313.dll`. Header `Python.h` chỉ cung cấp **khai báo** của chúng (tên hàm và kiểu tham số), đủ để trình biên dịch kiểm tra rằng lời gọi hợp lệ.

**Điều trình biên dịch làm với những lời gọi đó.** Khi dịch `hello.cpp` thành `hello.obj`, trình biên dịch chưa biết hàm nằm ở đâu. Nó ghi vào `hello.obj` một lời gọi tới một cái tên, và ghi chú rằng tên này **chưa được định nghĩa trong file này** (gọi là *ký hiệu ngoài chưa định nghĩa*, tiếng Anh là *undefined external symbol*). Mình đã xem file `hello.obj` bằng công cụ `dumpbin /symbols`: nó chứa **119 tên chưa định nghĩa là hàm hoặc biến của Python**. Ngoài ra còn một số tên khác, như `memcpy`, được giải quyết bằng thư viện chạy của C và C++ (xem bên dưới). Ví dụ các tên của Python: `__imp_PyModuleDef_Init`, `__imp_PyLong_FromSsize_t`, `__imp_PyErr_SetString`, `__imp_PyTuple_New`. Tiền tố `__imp_` là cách MSVC đặt tên cho một hàm sẽ được **nhập** từ một DLL lúc chạy.

**Vì sao `hello.obj` chứa những tên của Python dù `hello.cpp` chỉ có vài dòng.** Câu hỏi này có câu trả lời cụ thể. pybind11 là thư viện **chỉ gồm header**, nghĩa là toàn bộ mã của nó nằm trong các file header. Khi bộ tiền xử lý dán các header đó vào `hello.cpp`, trình biên dịch dịch luôn cả mã của pybind11 và đưa vào `hello.obj`. Mã của pybind11 gọi rất nhiều hàm của Python C API, vì nhiệm vụ của nó là đổi giá trị giữa C++ và Python.

**Ví dụ về nguồn gốc của 119 tên.** Ví dụ này cho thấy các lời gọi Python nằm trong mã nào. Từ các thông báo lỗi liên kết ở thí nghiệm 2 bên dưới, mình đếm được nơi chứa lời gọi của 119 tên này.

- **3 tên** nằm trực tiếp trong hàm `PyInit_hello`, là hàm do macro `PYBIND11_MODULE` tạo ra. Ba tên đó là `Py_GetVersion`, `PyErr_Format` và `PyModuleDef_Init`.
- **116 tên** còn lại nằm trong các hàm của pybind11 (như hàm đổi số, hàm đổi chuỗi, hàm ném lỗi sang Python).
- **0 tên** nằm trong hai hàm `dem_ung_vien` và `chu_so_thap_nhat` mà bạn tự viết, vì hai hàm đó chỉ gọi `std::popcount` và `std::countr_zero`.

**Ví dụ về hai hàm của bạn và các lời gọi Python sinh ra quanh chúng.** Ví dụ này cho thấy chuyện gì xảy ra với một lời gọi cụ thể. Khi Python chạy `hello.dem_ung_vien(0b1011)`, các bước diễn ra như sau.

1. Trước bước này, chương trình Python có một đối tượng số nguyên giá trị 11 (là `0b1011`), và gọi hàm bọc (wrapper) mà pybind11 đã tạo cho `dem_ung_vien`.
2. Hàm bọc đổi đối tượng số nguyên Python thành số `unsigned` của C++, bằng cách gọi `PyLong_AsUnsignedLong`. Sau bước này, hàm bọc có số 11 của C++.
3. Hàm bọc gọi hàm `dem_ung_vien(11)` do bạn viết. Hàm này dùng `std::popcount` và trả về số 3 của C++.
4. Hàm bọc đổi số 3 của C++ thành đối tượng số nguyên Python, bằng cách gọi `PyLong_FromSsize_t(3)`, rồi trả đối tượng đó cho Python. Sau bước này, chương trình Python nhận được số 3.

Bằng chứng cho các bước 2 và 4 là thông báo lỗi liên kết thật: `PyLong_FromSsize_t` được tham chiếu trong hàm `pybind11::cpp_function::initialize<int (*&)(unsigned int), int, unsigned int, ...>`. Đây là hàm pybind11 sinh ra cho các hàm có dạng nhận một `unsigned int` và trả một `int`, đúng dạng của hai hàm của bạn. Còn `PyLong_AsUnsignedLong` được tham chiếu trong hàm `pybind11::detail::as_unsigned<unsigned long>`. Thứ tự các bước trên là suy ra từ các tham chiếu này và từ tên hàm, mình chưa theo dõi từng bước bằng trình gỡ lỗi.

**Kết luận cho phần này.** Dù `hello.cpp` chỉ có vài dòng, `hello.obj` chứa mã của pybind11 và mã đó cần 119 hàm hoặc biến của Python. Những hàm hoặc biến đó không nằm trong dự án của bạn, nên trình liên kết phải tìm chúng ở nơi khác. Nơi đó là `python313.dll`, thông qua file `python313.lib`.

**Liên kết là giải quyết những tên chưa định nghĩa đó.** Trình liên kết đi qua từng tên chưa định nghĩa và tìm nó ở hai nơi: trong các file `.obj` khác đang được ghép cùng, và trong các **thư viện** được chỉ định. Nếu thấy, nó nối lời gọi tới nơi định nghĩa. Nếu không thấy, nó báo lỗi. Đây chính là nghĩa của hai nửa câu "ghép các file `.obj` với nhau và với thư viện bên ngoài":

- **Ghép các file `.obj` với nhau:** khi dự án có nhiều file `.cpp`, ví dụ `solver_dsatur.cpp` gọi hàm viết trong `graph.cpp`. Lời gọi này là tên chưa định nghĩa trong `solver_dsatur.obj`, và định nghĩa nằm trong `graph.obj`. Trình liên kết nối chúng với nhau.
- **Với thư viện bên ngoài:** những tên mà không file `.obj` nào của dự án định nghĩa, ví dụ 119 hàm của Python ở trên. Định nghĩa của chúng nằm ngoài dự án, và được tìm trong các file thư viện `.lib`.

**Hai loại thư viện `.lib`.** Hai loại này có cùng đuôi `.lib` nhưng hành xử khác nhau:

- **Thư viện tĩnh** là file `.lib` chứa **mã máy thật**. Khi liên kết, trình liên kết **chép** phần mã cần thiết vào file kết quả. Ví dụ trong lần chạy thật: file `hello.obj` có ghi chỉ thị cho trình liên kết nạp thêm thư viện `LIBCMT` và `libcpmt`, là thư viện chạy của C và C++ ở dạng tĩnh. Phần mã cần dùng của chúng (như xử lý ngoại lệ, hàm `memcpy`) được chép vào file kết quả.
- **Thư viện nhập** (import library) là file `.lib` **không chứa mã**. Nó chỉ chứa danh sách các hàm mà một file DLL cung cấp, kèm tên file DLL đó. Khi liên kết, trình liên kết **không chép gì cả**. Nó ghi vào file kết quả một **bảng nhập** (import table): "file này cần hàm X và hàm Y từ DLL tên Z". Đến lúc chạy, Windows đọc bảng này và nối lời gọi tới hàm thật trong DLL đang chạy.

`python313.lib` thuộc loại thứ hai. Bằng chứng trên máy: file `python313.lib` nặng 368.882 byte, còn `python313.dll` nặng 6.110.416 byte, nên nó không thể chứa mã của Python. Danh sách của nó khớp với phần xuất của DLL: `dumpbin /exports python313.dll` báo DLL có 1.655 hàm, và `python313.lib` liệt kê các tên như `PyModuleDef_Init` và `PyLong_FromSsize_t`.

**Vì sao Python cung cấp DLL thay vì thư viện tĩnh.** Module `.pyd` chạy bên trong tiến trình `python.exe`, nơi `python313.dll` đã được nạp và đang giữ trạng thái của chương trình Python hiện tại (các kiểu dữ liệu đã tạo, danh sách module đã nạp, khóa GIL). Nếu mã của Python được chép vào `.pyd` thì module sẽ có một bản Python thứ hai, tách rời với bản đang chạy, và các lời gọi của module sẽ không tác động đến chương trình Python thật. Nối tới DLL đảm bảo mọi lời gọi như `PyLong_FromSsize_t` chạy trong chính Python đang chạy.

**Thí nghiệm 1: thiếu thư viện nhập.** Mình dịch `hello.cpp` thành `hello.obj` (lệnh `cl /c`), rồi chạy trình liên kết mà không chỉ cho nó thư mục chứa `python313.lib`:

```text
LINK : fatal error LNK1104: cannot open file 'python313.lib'
```

Trình liên kết tìm `python313.lib` vì chính `hello.obj` yêu cầu: header `Python.h` có một chỉ thị `#pragma comment(lib, "python313.lib")`. Trình biên dịch chép chỉ thị này vào `hello.obj` dưới dạng `/DEFAULTLIB:python313.lib`, và mình đã nhìn thấy dòng đó khi chạy `dumpbin /directives hello.obj`. Trình liên kết tìm file này trong các thư mục của biến `LIB` (mục 5) và các thư mục chỉ định bằng `/LIBPATH`. Thư mục `...\Python313\libs` **không** nằm trong `LIB`, nên phải thêm `/LIBPATH`.

**Thí nghiệm 2: bỏ thư viện nhập, xem các tên chưa tìm thấy.** Mình cố ý bảo trình liên kết bỏ qua `python313.lib` bằng tùy chọn `/NODEFAULTLIB:python313.lib`. Kết quả là **119 dòng lỗi** có dạng sau, rồi một dòng tổng kết:

```text
hello.obj : error LNK2019: unresolved external symbol __imp_PyModuleDef_Init referenced in function PyInit_hello
hello.obj : error LNK2019: unresolved external symbol __imp_PyErr_Format referenced in function PyInit_hello
...
khong_lib.pyd : fatal error LNK1120: 119 unresolved externals
```

Số 119 khớp đúng số tên của Python mà `dumpbin` đã đếm là chưa định nghĩa trong `hello.obj`. Như vậy, thư viện nhập chính là thứ "trả lời" cho 119 tên này.

**Thí nghiệm 3: liên kết đúng.** Khi thêm `/LIBPATH:"...\Python313\libs"`, liên kết thành công và tạo ra `hello.cp313-win_amd64.pyd`. Mình xem bảng nhập của file này bằng `dumpbin /imports`: nó ghi rằng file cần **119 hàm và biến** từ `python313.dll` (như `PyInstanceMethod_Type`, `PyModule_Type`, `PyExc_RuntimeError`), và một số hàm hệ thống từ `KERNEL32.dll` (như `CloseHandle`, `HeapReAlloc`). Phần `KERNEL32.dll` cũng được giải quyết bằng một thư viện nhập: file `kernel32.lib` nằm trong Windows SDK (thư mục `Windows Kits\10\lib\10.0.26100.0\um\x64`, đã kiểm tra có tồn tại), nên `INCLUDE` và `LIB` của Windows SDK ở mục 5 cũng cần cho bước liên kết này.

**Lúc chạy.** Khi Python chạy `import hello` (phần 6), Windows đọc bảng nhập của file `.pyd`, thấy cần `python313.dll`. DLL này đã được nạp sẵn trong `python.exe`, nên Windows dùng lại bản đó và điền địa chỉ thật của từng hàm vào bảng. Từ đó mỗi lời gọi như `PyLong_FromSsize_t` trong module chạy thẳng vào hàm tương ứng của Python đang chạy.

**Tóm tắt hai loại thư viện, với ví dụ trong lần build này:**

| | Thư viện tĩnh | Thư viện nhập |
| --- | --- | --- |
| Có chứa mã máy | Có | Không, chỉ chứa tên hàm và tên DLL |
| Điều trình liên kết làm | Chép mã cần dùng vào file kết quả | Ghi vào bảng nhập của file kết quả, không chép mã |
| File kết quả có cần DLL lúc chạy | Không (với phần đã chép) | Có, DLL phải có mặt lúc chạy |
| Ví dụ trong `hello` | `LIBCMT`, `libcpmt` (thư viện chạy C và C++, khi build tay bằng lệnh ở phần 4) | `python313.lib` (nối tới `python313.dll`), `kernel32.lib` (nối tới `KERNEL32.dll`) |

Hệ quả cho dự án: với engine nhiều file `.cpp`, trình liên kết ghép tất cả các `.obj` của dự án và nối với `python313.lib` để module nói chuyện được với Python. File CMake sẽ lo việc chỉ đúng `python313.lib`, nhưng như mục 10 cho thấy, CMake có thể tìm nhầm Python nếu không được chỉ rõ.

#### 3c. DLL và `.pyd` ở mức hệ điều hành

*Mức: **không cần cho dự án**, chỉ để hiểu sâu kiến thức hệ điều hành.*

Phần 3 định nghĩa DLL ngắn gọn. Phần này giải thích đầy đủ DLL là gì và `.pyd` khác DLL ở điểm nào, bắt đầu từ những khái niệm của hệ điều hành mà các định nghĩa đó dựa vào. Mọi con số trong phần này lấy từ lần chạy thật trên máy của Phúc, với module `hello` đã build ở phần 2 bằng CMake.

##### Bước 1: chương trình, tiến trình và không gian địa chỉ

**Một chương trình là một file trên đĩa.** File `python.exe` chứa mã máy, là các lệnh mà CPU thực hiện, cùng với dữ liệu mà chương trình cần. Khi file này chỉ nằm trên đĩa thì nó chưa chạy.

**Tiến trình là một chương trình đang chạy.** Khi bạn chạy `py chuongtrinh.py`, hệ điều hành Windows tạo ra một **tiến trình** (process) từ file `python.exe`. Tiến trình là một đối tượng do hệ điều hành quản lý, có danh sách các luồng đang thực hiện lệnh và có vùng bộ nhớ riêng. Mỗi tiến trình được gán một số định danh gọi là PID. Trong lần chạy thật, tiến trình Python có PID là 6540.

**Không gian địa chỉ là vùng bộ nhớ riêng của một tiến trình.** Bộ nhớ của máy được chia thành các byte, và mỗi byte có một số gọi là **địa chỉ**. Hệ điều hành cho mỗi tiến trình một dải địa chỉ riêng, gọi là **không gian địa chỉ**. Một địa chỉ chỉ có nghĩa bên trong tiến trình sở hữu nó, và tiến trình này không đọc được bộ nhớ của tiến trình khác bằng cách dùng địa chỉ của riêng mình.

**Ví dụ về địa chỉ trong một tiến trình.** Ví dụ này cho thấy nhiều file khác nhau cùng nằm trong một không gian địa chỉ. Trong tiến trình 6540, Windows đã đặt `python.exe` ở địa chỉ `0x7ff7d67f0000` và đặt `python313.dll` ở địa chỉ `0x7ffc81f60000`. Hai file này nằm ở hai vùng khác nhau của cùng một không gian địa chỉ, nên mã trong file này có thể gọi mã trong file kia bằng một lời gọi hàm thông thường.

##### Bước 2: nạp một file vào tiến trình nghĩa là gì

**Trình nạp của hệ điều hành đặt nội dung file vào không gian địa chỉ.** Khi cần dùng một file chứa mã máy, phần của Windows gọi là **trình nạp** (loader) đọc file đó từ đĩa và đặt các phần của nó vào một vùng còn trống trong không gian địa chỉ của tiến trình. Sau đó, trình nạp đọc bảng nhập của file để tìm các DLL khác mà file cần, và nạp tiếp các DLL đó nếu chúng chưa có trong tiến trình.

**Ví dụ về việc nạp khi chạy `import hello`.** Ví dụ này cho thấy file `.pyd` được nạp vào tiến trình đang chạy ở đúng thời điểm lệnh `import` được thực hiện, chứ không phải lúc `python.exe` khởi động. Ba bước diễn ra như sau.

1. Trước lệnh `import hello`, tiến trình 6540 đã nạp 28 file mã máy theo danh sách của lệnh `tasklist /m`, và danh sách này không có file `hello`.
2. Lệnh `import hello` yêu cầu Windows nạp file `hello.cp313-win_amd64.pyd`. Trình nạp đặt file này vào không gian địa chỉ ở địa chỉ `0x7ffce0a20000`, rồi thấy bảng nhập của nó cần `MSVCP140.dll` và `VCRUNTIME140_1.dll`, hai file chưa có trong tiến trình, nên nạp thêm cả hai. Ngoài ra, nó cần `python313.dll` và `VCRUNTIME140.dll`, nhưng hai file này đã được nạp từ lúc `python.exe` khởi động, nên trình nạp dùng lại bản có sẵn mà không nạp lần nữa.
3. Sau lệnh `import hello`, tiến trình có 31 file, tức là thêm đúng ba file là `hello.cp313-win_amd64.pyd`, `MSVCP140.dll` và `VCRUNTIME140_1.dll`.

Ví dụ trên cho thấy hai điều. Điều thứ nhất, file `.pyd` được nạp vào chính tiến trình `python.exe` đang chạy, chứ không chạy ở tiến trình riêng. Điều thứ hai, một DLL đã có trong tiến trình thì được dùng chung, nên module mới chỉ kéo thêm các DLL còn thiếu.

##### Bước 3: DLL là gì

**DLL là một file mã máy được thiết kế để nạp vào tiến trình khác, không tự chạy được.** Chữ DLL là viết tắt của "dynamic-link library", nghĩa là thư viện liên kết động. File `.exe` và file DLL có cùng định dạng file trong Windows, và khác nhau ở chỗ `.exe` có điểm bắt đầu mà hệ điều hành dùng để khởi chạy thành một tiến trình mới, còn DLL thì không dùng để khởi chạy riêng. Công cụ `dumpbin /headers` cho biết loại file ghi trong chính file. Ví dụ này cho thấy loại file của ba file trong tiến trình Python. File `python.exe` có loại `EXECUTABLE IMAGE`, file `python313.dll` có loại `DLL`, và file `hello.cp313-win_amd64.pyd` cũng có loại `DLL`. Kết quả cho thấy file `.pyd` được hệ điều hành coi là DLL.

**DLL có hai bảng ghi tên hàm: bảng xuất và bảng nhập.**

- **Bảng xuất** (export table) liệt kê tên các hàm mà DLL này cung cấp cho file khác dùng, kèm vị trí của từng hàm bên trong file.
- **Bảng nhập** (import table) liệt kê tên các hàm mà DLL này cần từ DLL khác, kèm tên DLL cung cấp chúng. Phần 3b đã cho thấy bảng nhập của `hello...pyd` có 119 tên từ `python313.dll`.

**Ví dụ về bảng xuất của một file `.pyd`.** Ví dụ này cho thấy file `.pyd` cung cấp rất ít tên ra bên ngoài. Lệnh `dumpbin /exports` trên `hello.cp313-win_amd64.pyd` báo rằng bảng xuất chỉ có một hàm là `PyInit_hello`, nằm ở vị trí tương đối `0xDEA0` trong file. Hai hàm `dem_ung_vien` và `chu_so_thap_nhat` mà mã C++ định nghĩa không có trong bảng xuất. Như vậy, từ bên ngoài, DLL này chỉ có thể được gọi vào qua đúng một cái tên.

**Cách một chương trình gọi hàm của DLL theo tên.** Windows có một hàm tên `GetProcAddress`. Hàm này nhận một DLL đã được nạp và một tên hàm, tra tên đó trong bảng xuất của DLL, rồi trả về địa chỉ của hàm trong không gian địa chỉ của tiến trình. Chương trình sau đó gọi hàm bằng địa chỉ đó. Ví dụ tiếp theo cho thấy điều này với `hello...pyd`. Mình dùng thư viện `ctypes` của Python để nạp file `.pyd` như một DLL bình thường, không qua lệnh `import`. Việc nạp thành công. Khi hỏi tên `PyInit_hello`, `ctypes` tìm thấy hàm, còn khi hỏi tên `dem_ung_vien` và `chu_so_thap_nhat`, `ctypes` báo không tìm thấy. Kết quả cho thấy file `.pyd` đúng là một DLL thông thường, và hai hàm C++ không thể gọi trực tiếp theo tên mà phải đi qua `PyInit_hello`.

##### Bước 4: vì sao hệ điều hành có DLL

Có hai lý do. Hai lý do này là kiến thức chung về hệ điều hành, mình chưa đo trên máy của Phúc.

- **Nhiều chương trình dùng chung một bản mã.** Một file DLL nằm một chỗ trên đĩa, và hệ điều hành có thể đặt phần mã không thay đổi của nó vào bộ nhớ vật lý một lần rồi cho nhiều tiến trình dùng chung, thay vì mỗi tiến trình giữ một bản riêng. Điều này giải thích vì sao Windows có các DLL như `KERNEL32.dll` được hầu hết chương trình dùng.
- **Chương trình có thể nạp thêm mã khi đang chạy.** Chương trình không cần biết trước mọi đoạn mã mà nó sẽ dùng lúc khởi động. Ví dụ ở Bước 2 cho thấy điều này: `python.exe` khởi động với 28 file, và chỉ nạp thêm `hello...pyd` khi chạy lệnh `import hello`.

##### Bước 5: file `.pyd` khác DLL thường ở đâu

**File `.pyd` là một DLL tuân theo ba quy ước của Python.** Về cấu trúc bên trong, `.pyd` là DLL, nên trình nạp của Windows đối xử với nó như mọi DLL khác. Ba quy ước dưới đây là thứ biến một DLL thành module Python.

1. **Quy ước về tên file.** Python tìm module `hello` bằng cách tìm file có tên bắt đầu bằng `hello` và kết thúc bằng đuôi mà Python 3.13 bản 64 bit trên Windows chấp nhận, trong đó có `.cp313-win_amd64.pyd`. Đuôi này ghi rõ phiên bản Python mà file được build cho.
2. **Quy ước về hàm khởi tạo.** File phải xuất một hàm tên `PyInit_` cộng với tên module, ở đây là `PyInit_hello`. Macro `PYBIND11_MODULE(hello, m)` ở phần 2 tạo ra hàm này.
3. **Quy ước về cách nói chuyện với Python.** Mã trong file gọi các hàm của Python qua bảng nhập từ `python313.dll`, như phần 3b đã mô tả, để tạo module và đổi dữ liệu giữa C++ và Python.

**Diễn biến khi Python chạy `import hello`, tóm tắt theo từng bước.** Ví dụ này gom các điều ở trên vào một chuỗi, với trạng thái trước và sau mỗi bước.

1. Trước bước này, Python chưa biết module `hello` ở đâu. Python tìm trong các thư mục tìm module và thấy file `hello.cp313-win_amd64.pyd`.
2. Python yêu cầu Windows nạp file này. Sau bước này, file nằm trong không gian địa chỉ của tiến trình, cùng với hai DLL còn thiếu mà nó cần.
3. Python gọi `GetProcAddress` với tên `PyInit_hello` để lấy địa chỉ hàm khởi tạo. Sau bước này, Python có địa chỉ của hàm.
4. Python gọi hàm đó. Hàm chạy mã của pybind11 và đăng ký các hàm `dem_ung_vien` và `chu_so_thap_nhat` vào module. Sau bước này, module `hello` tồn tại trong Python và có hai hàm.
5. Khi mã Python gọi `hello.dem_ung_vien(0b1011)`, Python đổi số Python thành số C++, rồi thực hiện một lời gọi hàm bình thường vào mã máy đã nạp, trong cùng không gian địa chỉ. Kết quả là 3, đúng với lần chạy thật.

**Điều này liên quan thế nào đến việc build.** Vì file `.pyd` được nạp vào tiến trình Python, nó phải tìm thấy mọi DLL mà nó cần (phần 6), và trình nạp của Windows chỉ tìm chúng ở những nơi Windows quy định. Đó là lý do bản `g++` dùng runtime động ở phần 7 không nạp được, dù các DLL của MSYS2 có tồn tại trên máy: chúng không nằm ở nơi trình nạp tìm.

#### 4. Build tay bằng `cl`, rồi so với CMake

*Mức: tham khảo.*

Lệnh sau đã chạy thật trong môi trường MSVC (mục 5), trong thư mục chứa `hello.cpp`, và tạo ra module nạp được:

```text
cl /nologo /std:c++20 /O2 /EHsc /LD /I"C:\Users\7\AppData\Local\Programs\Python\Python313\include" /I"C:\Users\7\AppData\Local\Programs\Python\Python313\Lib\site-packages\pybind11\include" hello.cpp /link /LIBPATH:"C:\Users\7\AppData\Local\Programs\Python\Python313\libs" /OUT:hello.cp313-win_amd64.pyd
```

Ý nghĩa các phần: `/std:c++20` chọn chuẩn C++20 (cần cho `<bit>`); `/O2` bật tối ưu hóa; `/EHsc` bật xử lý ngoại lệ C++; `/LD` bảo tạo DLL thay vì chương trình chạy; hai tùy chọn `/I` thêm thư mục header của Python và pybind11; phần sau `/link` là tùy chọn của trình liên kết: `/LIBPATH` chỉ thư mục chứa `python313.lib`, `/OUT` đặt tên file đầu ra. Lệnh này tạo ra thêm các file phụ `hello.obj`, `hello.lib` và `hello.exp`.

**Một khác biệt giữa lệnh tay và CMake.** Lệnh tay ở trên không có tùy chọn `/MD`, nên MSVC dùng mặc định là chép (liên kết **tĩnh**) thư viện chạy của C và C++ vào file `.pyd` (đó là lý do `hello.obj` chứa chỉ thị `LIBCMT` và `libcpmt` ở phần 3b). Đã kiểm tra bằng `dumpbin /dependents`: file `hello2...pyd` build bằng lệnh tay chỉ cần `python313.dll` và `KERNEL32.dll`. Ngược lại, CMake với pybind11 dùng `/MD`, tức là liên kết **động** thư viện chạy: file `hello...pyd` build bằng CMake cần thêm `VCRUNTIME140.dll`, `MSVCP140.dll` và các DLL `api-ms-win-crt-*` (phần 6). Cả hai cách đều đã `import` và chạy đúng trên máy này.

Với CMake, ta thay lệnh dài đó bằng một file `CMakeLists.txt` gồm sáu dòng (đã chạy thật):

```text
cmake_minimum_required(VERSION 3.20)
project(hello_engine LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
find_package(pybind11 CONFIG REQUIRED)
pybind11_add_module(hello hello.cpp)
```

Khi dự án có nhiều file `.cpp` (ví dụ `graph.cpp`, `validator.cpp`, `solver_dsatur.cpp`, `bindings.cpp`), lệnh `cl` tay sẽ dài thêm nhiều, còn `CMakeLists.txt` chỉ thêm tên file vào dòng cuối.

#### 5. Môi trường MSVC: PATH, INCLUDE, LIB và `vcvars64.bat`

*Mức: chỉ đọc nếu dùng MSVC (phần A2). Phần này giải thích vì sao phải mở cửa sổ "x64 Native Tools".*

Câu hỏi "vì sao `cl` không có trong PATH" cần ba khái niệm.

**Dòng lệnh và biến môi trường PATH.** Khi bạn gõ một tên lệnh như `cl` hay `py` vào cửa sổ dòng lệnh, Windows không biết file chương trình nằm ở đâu. Nó tìm tên đó lần lượt trong một danh sách thư mục. Danh sách này được lưu trong một **biến môi trường** tên `PATH`. Biến môi trường là một cặp tên và giá trị mà mỗi cửa sổ dòng lệnh giữ riêng. Chương trình `cl.exe` của MSVC nằm sâu trong thư mục của bộ cài, và thư mục đó **không** có sẵn trong `PATH`. Vì vậy, nếu gõ `cl` trong một cửa sổ bình thường thì Windows báo không tìm thấy. Đã chạy: `where cl` trong cửa sổ thường trả về `INFO: Could not find files for the given pattern(s).`

**Hai biến môi trường khác: `INCLUDE` và `LIB`.** `INCLUDE` là danh sách thư mục mà trình biên dịch tìm header (`#include <vector>`, `#include <stdio.h>`). `LIB` là danh sách thư mục mà trình liên kết tìm các file `.lib`. Hai biến này cũng chưa có giá trị trong cửa sổ thường.

**`vcvars64.bat`.** Đây là một script của MSVC. Khi chạy, nó đặt giá trị cho `PATH`, `INCLUDE` và `LIB` **trong cửa sổ dòng lệnh hiện tại**, và các giá trị mất khi đóng cửa sổ. File nằm ở:

`C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat`

Sau khi chạy nó, mình đã kiểm tra: `where cl` trả về

`C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe`

và các biến được đặt như sau (mỗi dòng là một thư mục):

| Biến | Các thư mục được thêm vào | Thuộc về |
| --- | --- | --- |
| `INCLUDE` | `...\MSVC\14.44.35207\include` và `...\VC\Auxiliary\VS\include` | MSVC |
| `INCLUDE` | `...\Windows Kits\10\include\10.0.26100.0\ucrt`, `\um`, `\shared`, `\winrt`, `\cppwinrt` | Windows SDK |
| `LIB` | `...\MSVC\14.44.35207\lib\x64` | MSVC |
| `LIB` | `...\Windows Kits\10\lib\10.0.26100.0\ucrt\x64` và `\um\x64` | Windows SDK |

Các thư mục trong `INCLUDE` cho biết trình biên dịch tìm `<vector>` và `<bit>` trong thư mục của MSVC, và `<stdio.h>` trong thư mục `ucrt` của Windows SDK.

**Vì sao MSVC không tự có trong PATH.** Mình không có tài liệu nào ghi lý do chính thức. Cách giải thích hợp lý là một máy có thể cài nhiều phiên bản MSVC và nhiều kiến trúc (x86, x64, ARM), mỗi cái có thư mục riêng, nên Microsoft cung cấp script để chọn đúng bộ cho từng cửa sổ thay vì ghi cố định vào `PATH`.

**Cách vào môi trường MSVC.** Có hai cách:

- Mở một trong các lối tắt trong menu Start, thư mục "Visual Studio 2022": "x64 Native Tools Command Prompt for VS 2022" hoặc "Developer PowerShell for VS 2022". Cả hai lối tắt đã được kiểm tra có tồn tại trên máy.
- Hoặc mở một cửa sổ dòng lệnh thường rồi chạy file `vcvars64.bat` ở trên.

**Điều gì xảy ra nếu quên vào môi trường MSVC.** Đã chạy thử: trong một cửa sổ thường, CMake không tìm thấy `cl` và chọn trình biên dịch `g++` của MSYS2 (báo `The CXX compiler identification is GNU 15.2.0`). Việc build vẫn thành công, nhưng file `.pyd` tạo ra **không nạp được** vào Python (xem mục 7). Vì vậy, luôn kiểm tra dòng `The CXX compiler identification is MSVC ...` khi CMake chạy. Trong môi trường MSVC, CMake tự chọn đúng: đã chạy thử, nó báo `MSVC 19.44.35217.0` mà không cần chỉ rõ trình biên dịch.

#### 6. Vì sao file `.pyd` phải hợp với Python

*Mức: **không cần cho dự án**, chỉ để hiểu sâu.*

Câu mình viết trước đây ("file `.pyd` được nạp vào cùng tiến trình `python.exe`...") ngắn nên khó hiểu. Dưới đây là diễn biến cụ thể.

**Tiến trình.** Khi bạn chạy `py chuongtrinh.py`, Windows tạo một **tiến trình** (process) cho `python.exe`: một chương trình đang chạy với vùng bộ nhớ riêng. Mọi mã Python chạy trong tiến trình này.

**Điều xảy ra khi chạy `import hello`:**

1. Python tìm file `hello.cp313-win_amd64.pyd` trong các thư mục tìm module.
2. Python nhờ Windows nạp file đó như một DLL vào **chính bộ nhớ của tiến trình `python.exe`**. Mã máy trong file nằm cạnh mã của Python trong cùng không gian bộ nhớ.
3. Windows nạp tiếp mọi DLL mà `hello...pyd` phụ thuộc. Bảng bên dưới cho biết những DLL đó.
4. Python gọi hàm `PyInit_hello` trong file. Hàm này đăng ký các hàm `dem_ung_vien` và `chu_so_thap_nhat` vào module `hello`.
5. Từ lúc đó, mỗi lần Python gọi `hello.dem_ung_vien(...)`, chương trình thực hiện một lời gọi hàm bình thường vào mã máy đã nạp, trong cùng tiến trình. Không có bước nào gửi dữ liệu qua mạng hay qua tiến trình khác.

Vì module nằm trong cùng bộ nhớ và dùng chung một số thư viện chạy với Python, nó phải **hợp với môi trường của tiến trình đó**: cùng kiến trúc 64 bit, cùng phiên bản Python (đuôi `cp313`), và các DLL phụ thuộc của nó phải tìm thấy và hoạt động được cùng các DLL mà Python đã nạp.

**Các DLL mà các file cần.** Đã kiểm tra bằng công cụ `dumpbin` (của MSVC) và `objdump` (của MSYS2):

| File | Các DLL phụ thuộc |
| --- | --- |
| `python313.dll` (phần lõi của Python 3.13.5) | `VCRUNTIME140.dll`, các DLL `api-ms-win-crt-*` (thư viện chạy ngôn ngữ C của Windows, gọi là UCRT), và một số DLL hệ thống |
| `hello...pyd` build bằng MSVC qua CMake (`/MD`, runtime động) | `python313.dll`, `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll`, `MSVCP140.dll` (thư viện chuẩn C++ của MSVC), và các DLL `api-ms-win-crt-*` |
| `hello2...pyd` build bằng MSVC, lệnh `cl` tay (không có `/MD`, runtime tĩnh) | `python313.dll` và `KERNEL32.dll` |
| `hello...pyd` build bằng `g++`, runtime động | `python313.dll`, `libstdc++-6.dll`, `libgcc_s_seh-1.dll`, `libwinpthread-1.dll` (ba file này nằm ở `C:\msys64\ucrt64\bin`), và các DLL `api-ms-win-crt-*` |
| `hello...pyd` build bằng `g++`, runtime tĩnh | `python313.dll` và các DLL `api-ms-win-crt-*` |

**Vì sao "cùng bộ công cụ với Python" là cấu hình đơn giản nhất.** Một module build bằng MSVC cần `VCRUNTIME140.dll`, và `python313.dll` đã cần đúng DLL đó (thư mục Python cũng có sẵn file `vcruntime140.dll` và `vcruntime140_1.dll`). Cả hai cùng dùng UCRT. Nên module dùng chung các DLL sẵn có. Ngoài ra, các công cụ và tài liệu về module mở rộng của Python trên Windows (như pybind11) giả định MSVC.

**Một điểm cần lưu ý cho máy khác.** Module build bằng MSVC cần thêm `MSVCP140.dll`, DLL này **không** nằm trong thư mục Python. Nó đến từ "Microsoft Visual C++ Redistributable" cài trong Windows. Trên máy của Phúc thì có sẵn (vì import chạy được). Mình chưa kiểm tra trên máy khác; nếu thiếu, `import` sẽ báo lỗi không tìm thấy `MSVCP140.dll`. Đây là điều cần kiểm tra khi chia sẻ file `.pyd` cho người khác. Bản build tay có runtime tĩnh (phần 4) không có phụ thuộc này, nhưng mình chưa đánh giá ưu nhược điểm của việc dùng runtime tĩnh cho engine thật.

#### 7. Không dùng MSVC có được không? Đã thử với `g++` của MSYS2

*Mức: đọc nếu muốn biết vì sao `g++` phải liên kết tĩnh; kết quả của mục này được dùng trong phần A, Điều 10 (lỗi 1).*

**Trả lời ngắn: được, nhưng có điều kiện.** Bảng sau ghi kết quả các lần thử, tất cả đều đã chạy thật với cùng mã `hello.cpp` (và thêm `hello2.cpp` có `std::string`, `std::vector` và ngoại lệ C++):

| Lần thử | Cách build | Kết quả |
| --- | --- | --- |
| 1 | MSVC, dùng CMake và Ninja | Build thành công trong 2 bước. `import` thành công, kết quả đúng (3 và 4) |
| 2 | MSVC, gõ lệnh `cl` bằng tay (`hello2`) | `import` thành công. Hàm trả chuỗi, trả danh sách và ném ngoại lệ đều chạy đúng; ngoại lệ C++ biến thành `RuntimeError` trong Python |
| 3 | `g++` của MSYS2, runtime động (mặc định) | Build thành công, nhưng `import` **lỗi**: `ImportError: DLL load failed while importing hello: The specified module could not be found.` |
| 4 | `g++` với tùy chọn `-static -static-libgcc -static-libstdc++` | Build thành công. `import` thành công. `hello` và `hello2` chạy đúng |
| 5 | CMake trong cửa sổ thường (quên vào môi trường MSVC) | CMake chọn `g++` và build thành công, nhưng file `.pyd` bị lỗi nạp như lần thử 3 |

**Vì sao lần thử 3 lỗi.** File `.pyd` build bằng `g++` mặc định cần ba DLL: `libstdc++-6.dll`, `libgcc_s_seh-1.dll` và `libwinpthread-1.dll`. Chúng nằm ở `C:\msys64\ucrt64\bin`. Thư mục này **có** trong `PATH` của máy, nhưng Python (từ phiên bản 3.8) không dùng `PATH` để tìm các DLL mà một module mở rộng cần. Vì vậy Windows báo không tìm thấy dù file có tồn tại. Lỗi không phải do `g++` không tương thích với Python, mà do ba DLL đó không tìm thấy.

**Vì sao lần thử 4 thành công.** Tùy chọn `-static` nhúng các thư viện chạy của `g++` vào chính file `.pyd`. File kết quả chỉ cần `python313.dll` và UCRT, hai thứ Python đã có. Cái giá là file lớn hơn: 963.906 byte so với 137.728 byte của bản MSVC. Hai con số này chưa so sánh công bằng được vì cờ biên dịch của hai lần build không giống nhau.

**Tại sao `g++` của MSYS2 tương thích ở đây.** Phiên bản `g++` trên máy thuộc môi trường UCRT64 của MSYS2 (các DLL `api-ms-win-crt-*` xuất hiện trong danh sách phụ thuộc), nên dùng cùng thư viện chạy ngôn ngữ C với Python. Một môi trường MinGW khác dùng `msvcrt.dll` cũ hơn có thể không tương thích như vậy; mình chưa thử.

**Điều mình chưa kiểm chứng:**

- Các thử nghiệm trên chỉ là module nhỏ chạy vài hàm. Mình chưa kiểm tra độ ổn định khi chạy lâu, chạy nhiều luồng, hay khi truyền các cấu trúc dữ liệu lớn qua lại.
- Mình chưa so sánh **hiệu năng** của MSVC và `g++` trên một solver thật. Bài viết của Tdoku cho thấy kết quả phụ thuộc vào trình biên dịch: với Tdoku, Clang cho code nhanh nhất; với FSSS2, GCC cho code nhanh nhất. Vì nguyên tắc của dự án là hiệu năng cao nhất có thể, việc chọn MSVC hay `g++` nên được quyết định bằng cách đo trên engine thật, khi đã có code.
- Câu trước đây trong tài liệu này nói dùng `g++` "dễ lỗi khi nạp hoặc bị crash" là diễn đạt quá mạnh. Kết quả thật: lỗi nạp chỉ xảy ra khi runtime động, và tránh được bằng liên kết tĩnh.

Vì vậy: từ 2026-10-08 Phúc chọn `g++` với liên kết tĩnh làm trình biên dịch chính (phần A); MSVC là phương án thay thế (phần A2). Quyết định cuối vẫn nên dựa trên việc đo hiệu năng engine thật.

#### 8. Các hàm đếm bit khác nhau giữa các trình biên dịch

*Mức: **cần đọc khi bắt đầu viết engine**, vì engine dùng các hàm này liên tục.*

Câu mình viết trước ("`__builtin_popcount` là của GCC và Clang, không có trong MSVC...") cần được giải thích từng phần.

**`popcount` là gì.** Đây là phép đếm số bit bằng 1 trong một số nguyên. Với `x = 0b001011` thì `popcount` bằng 3. Thuật toán ở mục 5.1 và 5.2 dùng nó để đếm số ứng viên của một ô (mỗi bit 1 là một ứng viên). Hầu hết CPU hiện đại có một lệnh riêng thực hiện phép đếm này (tên lệnh là POPCNT).

**Hàm "builtin" là gì.** `__builtin_popcount` là một hàm do **trình biên dịch** tự cung cấp, không thuộc thư viện chuẩn của C++. Mỗi trình biên dịch có bộ hàm riêng. GCC và Clang có `__builtin_popcount`; MSVC không có. Mã của Tdoku (`reference/tdoku/src/bitutil.h`) dùng các hàm này.

**Điều xảy ra khi dùng nó trong MSVC.** Đã chạy: biên dịch một file chỉ có `return __builtin_popcount(x);` bằng `cl` cho lỗi

`error C3861: '__builtin_popcount': identifier not found`

nghĩa là trình biên dịch không biết tên hàm đó. Mã của Tdoku vì vậy không biên dịch được bằng MSVC nếu chép nguyên.

**Hàm thay thế: `<bit>` của C++20.** Từ C++20, thư viện chuẩn có các hàm tương đương, dùng được trên MSVC, GCC và Clang. Bảng sau liệt kê các hàm trong `bitutil.h` của Tdoku và tương đương:

| Hàm trong `bitutil.h` của Tdoku (dùng hàm GCC) | Việc nó làm | Tương đương trong `<bit>` | Lưu ý |
| --- | --- | --- | --- |
| `NumBitsSet(x)` = `__builtin_popcount(x)` | Đếm số bit bằng 1 | `std::popcount(x)` | `x` phải là số nguyên **không dấu**. Đã chạy: `std::popcount(0b1011u)` bằng 3 |
| `LowOrderBitIndex(x)` = `__builtin_ffs(x) - 1` | Chỉ số của bit 1 thấp nhất (tính từ 0) | `std::countr_zero(x)` | `std::countr_zero(0)` trả về 32 (số bit của kiểu), không phải −1. Chỉ gọi khi `x` khác 0. Đã chạy: `std::countr_zero(0b1000u)` bằng 3 |
| `HighOrderBitIndex(x)` = `32 - __builtin_clz(x) - 1` | Chỉ số của bit 1 cao nhất | `std::bit_width(x) - 1` | Chỉ gọi khi `x` khác 0. Chưa chạy thử |
| `GetLowBit(x)` = `x & -x` | Lấy riêng bit 1 thấp nhất | `x & (0u - x)` | Xem phần cảnh báo ngay bên dưới |
| `ClearLowBit(x)` = `x & (x - 1)` | Bỏ bit 1 thấp nhất | giữ nguyên `x & (x - 1)` | Không phụ thuộc trình biên dịch |

**Cảnh báo C4146 với `x & -x`.** Trên số không dấu, MSVC cảnh báo khi dùng dấu âm. Đã chạy: biên dịch `x & (-x)` với `x` là `std::uint32_t` và mức cảnh báo `/W3` cho ra

`warning C4146: unary minus operator applied to unsigned type, result still unsigned`

Cách viết `x & (0u - x)` cho cùng kết quả và **không còn cảnh báo** (đã chạy với mức `/W4`). Mã vẫn đúng với cách viết cũ; đây chỉ là cảnh báo.

**Vì sao nên dùng `<bit>` thay cho hàm riêng của MSVC.** MSVC cũng có hàm riêng như `__popcnt` (trong `<intrin.h>`) và `_BitScanForward`. Chúng chỉ chạy trên MSVC, nên nếu sau này nhóm đổi sang `g++` hoặc Clang thì phải sửa lại code. `<bit>` là chuẩn nên không phụ thuộc trình biên dịch.

**Điều chưa kiểm chứng.** Mình chưa kiểm tra `std::popcount` có biên dịch thành đúng một lệnh POPCNT hay không. Với MSVC, việc này có thể phụ thuộc vào cờ kiến trúc như `/arch:AVX2`. Theo nguyên tắc hiệu năng của dự án, điểm này cần được đo khi đã có code.

#### 9. Quy trình build dự kiến cho engine (các lệnh đã chạy thử trên `hello`)

*Mức: chỉ đọc nếu dùng MSVC; các lệnh rút gọn nằm ở phần A2.1.*

Mình đã chạy thử các lệnh sau trên module `hello`, và chúng tạo ra file `.pyd` nạp được. Lệnh viết theo kiểu cửa sổ lệnh Windows (`cmd`); dấu `^` cuối dòng nghĩa là lệnh còn tiếp ở dòng sau.

**Bước 0: vào môi trường MSVC** (mục 5). Dùng lối tắt "x64 Native Tools Command Prompt for VS 2022" trong menu Start.

**Bước 1: tạo file hướng dẫn build bằng CMake.**

```text
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DPYBIND11_FINDPYTHON=ON ^
  -Dpybind11_DIR="C:\Users\7\AppData\Local\Programs\Python\Python313\Lib\site-packages\pybind11\share\cmake\pybind11" ^
  -DPython_EXECUTABLE="C:\Users\7\AppData\Local\Programs\Python\Python313\python.exe"
```

**Bước 2: build.**

```text
cmake --build build
```

Kết quả thật của hai bước trên với `hello` là hai dòng:

```text
[1/2] Building CXX object CMakeFiles\hello.dir\hello.cpp.obj
[2/2] Linking CXX shared module hello.cp313-win_amd64.pyd
```

Dòng thứ nhất là giai đoạn biên dịch, dòng thứ hai là giai đoạn liên kết.

Ý nghĩa các tham số: `-S .` là thư mục chứa `CMakeLists.txt`; `-B build` là thư mục chứa các file sinh ra khi build, để không lẫn với mã nguồn; `-G Ninja` chọn Ninja; `-DCMAKE_BUILD_TYPE=Release` chọn kiểu Release (bật tối ưu hóa, MSVC dùng `/O2`), kiểu Debug không tối ưu và có thể chậm hơn nhiều lần, nên mọi phép đo hiệu năng phải dùng Release. Hai tham số `-D...` còn lại cần giải thích ở mục 10.

**Bước 3: đặt file `.pyd` ở nơi Python tìm được rồi dùng.** Đặt `build\hello.cp313-win_amd64.pyd` cạnh các file Python (hoặc thêm thư mục chứa nó vào đường dẫn tìm module), rồi chạy `py -c "import hello"`.

#### 10. Các lỗi mình đã gặp khi thử, và cách xử lý

*Mức: chỉ đọc nếu dùng MSVC; bản rút gọn ở phần A2.2. Các lỗi của cách build bằng `g++` nằm ở phần A, Điều 10.*

**Lỗi 1: CMake chọn nhầm Python của MSYS2.** Lần đầu mình chạy CMake mà không chỉ rõ Python. CMake báo `Found PythonInterp: C:/msys64/ucrt64/bin/python3.exe (found suitable version "3.12.11")` rồi dừng với lỗi `Python libraries not found`. Nguyên nhân: trên máy có hai Python (Python 3.13.5 của bạn và Python 3.12.11 của MSYS2); thư mục của MSYS2 đứng **trước** thư mục Python 3.13 trong `PATH` nên CMake tìm thấy nó trước. Cách xử lý: chỉ rõ Python bằng `-DPython_EXECUTABLE="...\Python313\python.exe"` và bật chế độ tìm Python mới bằng `-DPYBIND11_FINDPYTHON=ON`; sau đó CMake báo `Found Python: ...\Python313\python.exe (found suitable version "3.13.5")`. Cách khác cũng đã chạy thử: dùng `-DPYTHON_EXECUTABLE=...` (viết hoa toàn bộ), đúng nhưng có cảnh báo về chế độ cũ.

**Lỗi 2: CMake chọn `g++` thay vì MSVC.** Xảy ra khi quên vào môi trường MSVC (mục 5). CMake vẫn build thành công, nhưng file `.pyd` không nạp được (mục 7). Cách tránh: luôn bắt đầu từ cửa sổ đã vào môi trường MSVC và kiểm tra dòng báo trình biên dịch.

**Lỗi 3: `__builtin_popcount` không có trong MSVC.** Mục 8. Dùng `<bit>`.

**Cảnh báo 4: C4146.** Mục 8. Viết `x & (0u - x)`.

#### 11. Những điều chưa kiểm chứng và chưa bàn về build

*Mức: tham khảo.*

- Cấu trúc thư mục `engine/` và nội dung `Makefile` hoặc `CMakeLists.txt` thật của dự án (phần A mới chỉ chạy trên dự án mẫu ba file).
- Việc chọn MSVC hay `g++` (hay Clang) dựa trên đo hiệu năng engine thật.
- Cờ tối ưu cho engine với `g++`: `-O3`, `-march=native`, `-flto` (phần A, Điều 11). Với MSVC: `/O2`, `/arch:AVX2` (file build chỉ chạy được trên CPU có AVX2; chưa biết CPU của các máy trong nhóm có AVX2 hay không), `/GL` (tối ưu toàn chương trình). Chưa thử.
- Ai build file `.pyd` và chia sẻ cho nhóm thế nào; việc `MSVCP140.dll` có sẵn trên các máy khác (mục 6).
- Cách kiểm tra sau mỗi lần build, ví dụ chạy bộ kiểm tra lời giải độc lập.

---

## 5. Các kiểu thuật toán giải Sudoku

Mục này đã được chuyển sang file riêng [`walkthrough-thuat-toan.md`](walkthrough-thuat-toan.md) vào 2026-10-12, vì walkthrough.md đã quá dài (mục 5 chiếm khoảng 159 KB). Nội dung và cách đánh số từ 5.0 đến 5.8.4 được giữ nguyên, nên các chỗ khác trong file này nhắc "5.1", "5.2", "5.8.3" đều chỉ vào file đó. Danh sách các mục con, mỗi mục là một liên kết nhảy tới đúng chỗ:

- [5.0. Các từ dùng chung](walkthrough-thuat-toan.md#50-các-từ-dùng-chung)
- [5.1. Quay lui thuần với bitmask](walkthrough-thuat-toan.md#51-quay-lui-thuần-với-bitmask)
- [5.2. Quay lui chọn ô ít ứng viên nhất (MRV) và liên hệ với DSATUR](walkthrough-thuat-toan.md#52-quay-lui-chọn-ô-ít-ứng-viên-nhất-mrv-và-liên-hệ-với-dsatur)
- [5.3. Lan truyền ràng buộc: hai luật suy luận (kiểu Norvig)](walkthrough-thuat-toan.md#53-lan-truyền-ràng-buộc-hai-luật-suy-luận-kiểu-norvig)
- [5.4. Ứng viên bị khóa (locked candidates)](walkthrough-thuat-toan.md#54-ứng-viên-bị-khóa-locked-candidates)
- [5.5. Phủ chính xác và Dancing Links (Knuth) (tham khảo, không cần đọc cho dự án)](walkthrough-thuat-toan.md#55-phủ-chính-xác-và-dancing-links-knuth-tham-khảo-không-cần-đọc-cho-dự-án)
- [5.6. SAT và DPLL (tham khảo, không cần đọc cho dự án)](walkthrough-thuat-toan.md#56-sat-và-dpll-tham-khảo-không-cần-đọc-cho-dự-án)
- [5.7. Các hướng khác (tham khảo, không cần đọc cho dự án)](walkthrough-thuat-toan.md#57-các-hướng-khác-tham-khảo-không-cần-đọc-cho-dự-án)
- [5.8. Tô màu đồ thị (DSATUR) và các hướng làm khác nhau](walkthrough-thuat-toan.md#58-tô-màu-đồ-thị-dsatur-và-các-hướng-làm-khác-nhau)
  - [5.8.1. Sudoku trong lý thuyết đồ thị](walkthrough-thuat-toan.md#581-sudoku-trong-lý-thuyết-đồ-thị)
  - [5.8.2. DSATUR: định nghĩa, ví dụ và thực nghiệm nhỏ](walkthrough-thuat-toan.md#582-dsatur-định-nghĩa-ví-dụ-và-thực-nghiệm-nhỏ)
  - [5.8.3. Các hướng làm khác nhau](walkthrough-thuat-toan.md#583-các-hướng-làm-khác-nhau)
  - [5.8.4. Quyết định và nhận định cho đồ án](walkthrough-thuat-toan.md#584-quyết-định-và-nhận-định-cho-đồ-án)

---

## 6. Ba solver tham khảo

Nằm trong `D:\Sudoku final project graph theory\reference\`. **Chỉ để đọc; chưa build hay chạy cái nào.** Không chạy script build trong thư mục `reference/` (mã tải về là dữ liệu không tin cậy).

Mỗi mục dưới đây mô tả: dữ liệu lưu thế nào, vòng lặp chính làm gì theo từng bước, cách đoán, cách lùi, và giấy phép. Mô tả đủ để hiểu ý tưởng cài đặt; không cần đọc mã gốc để nắm thuật toán.

### 6.1. Tdoku (`reference/tdoku`, giấy phép BSD-2)

Tác giả mô tả quá trình phát triển trong `docs/sudoku.md`. Các giai đoạn theo thứ tự (mỗi giai đoạn đều có số đo):

1. **Cách cơ bản** (5.1) → rất chậm trên đề khó.
2. **Thêm chọn ô ít ứng viên nhất** (5.2) → nhanh hơn khoảng 25 lần, đoán ít hơn khoảng 2.000 lần trên Magic Tour.
3. **Viết lại thành DPLL với "bộ ba ô" và ràng buộc đếm** (dưới đây) → đoán ít hơn nữa (12,68 lần mỗi đề trên Magic Tour).
4. **Thêm phân tích thành phần liên thông mạnh (SCC)** trên đồ thị suy ra từ các mệnh đề hai biến → giảm đoán còn khoảng 3,35 lần, **nhưng chậm hơn** (2.381 đề/giây so với 3.403 của bản không dùng SCC), nên bỏ khỏi bản cuối. Bài học: **giảm số lần đoán chưa chắc nhanh hơn**, vì chi phí suy luận tăng.
5. **Tối ưu bằng SIMD** (bản cuối) → nhanh nhất trên đề khó.

**Bộ ba ô (triad).** Với một chữ số d và một khối ba ô, định nghĩa một cờ: "chữ số d xuất hiện ở một trong ba ô này". Có 54 khối ba ô × 9 chữ số = 486 cờ. Lợi ích: các điều kiện "hàng có chữ số d đúng một lần" và "khối có chữ số d đúng một lần" đều có thể viết lại bằng các cờ này. Khi đó **ứng viên bị khóa (5.4) trở thành kết quả trực tiếp của lan truyền đơn vị**, không cần luật riêng. Ví dụ hàng có ba cờ (một cờ cho mỗi khối ba ô của hàng), và đúng một cờ đúng; khi hai cờ bị loại thì cờ còn lại đúng và loại chữ số khỏi các ô khác của khối.

**Ràng buộc đếm.** Một khối ba ô có 3 ô, mỗi ô một chữ số, nên trong 9 cờ của khối ba ô đó có **đúng 3 cờ đúng**. Thay vì viết 36 + 126 = 162 mệnh đề thông thường, dùng hai ràng buộc: "ít nhất 3 cờ đúng" và "ít nhất 6 cờ sai". Quy tắc suy luận: khi số cờ còn khả dĩ bằng 3 thì cả 3 đều đúng; khi đã có 3 cờ đúng thì mọi cờ còn lại sai.

**Biểu diễn trong bộ nhớ (bản SIMD).**

- Với **mỗi khối 3×3**: một ma trận 4×4 gồm **16 ô nhớ, mỗi ô 16 bit** (tổng 256 bit, vừa một thanh ghi vector AVX2). Dùng 9 ô nhớ cho 9 ô của khối (mỗi ô nhớ giữ 9 bit ứng viên, 7 bit trên không dùng), 6 ô nhớ cho 6 cờ khối ba ô (3 ngang, 3 dọc), 1 ô nhớ không dùng.
- Khi điền một chữ số vào một ô của khối: **một lệnh AND-NOT duy nhất** với mặt nạ tính sẵn loại các ứng viên bị ảnh hưởng trong cả 9 ô và 6 cờ của khối. Không cần vòng lặp.
- Với **mỗi dải** và mỗi chữ số: 9 cờ khối ba ô của dải xếp thành lưới 3×3 (3 hàng × 3 khối). Vì mỗi hàng của dải và mỗi khối của dải chứa chữ số đó đúng một lần, nên trong lưới này mỗi hàng có đúng một cờ đúng và mỗi cột có đúng một cờ đúng. Vậy cách đặt có thể là một trong 3! = **6 cấu hình**. Solver lưu cho mỗi chữ số chỉ 6 bit "cấu hình nào còn khả dĩ" thay vì 9 cờ.
- Khối và dải **trao đổi thông tin bằng thông điệp:** khi một khối loại ứng viên, nó gửi thông điệp cho dải chứa nó, dải cập nhật các cấu hình và gửi thông điệp ngược lại cho các khối còn lại. Hai bên lặp đến khi không còn thay đổi.

**Khởi tạo.** Thay vì áp từng ô cho sẵn một, solver gom tất cả ô cho sẵn thành **6 thông điệp loại bỏ theo dải** (3 ngang, 3 dọc) rồi áp từng thông điệp. Tác giả đo thấy nhanh nhất.

**Chọn chỗ đoán.** Không chọn ô, mà chọn **dải có ít cấu hình khả dĩ nhất** (tính trên mọi chữ số), rồi trong dải chọn **chữ số có ít cấu hình nhất**, đoán một cấu hình của nó. Tác giả đo thấy cách này nhanh nhất.

**Số đo của tác giả** (đề khó nhất `forum_hardest_1106`, 376 đề, tìm tối đa 2 lời giải để kiểm tra duy nhất): Tdoku **12.908 đề/giây, 113,26 lần đoán mỗi đề**; FSSS2 6.391 đề/giây, 276,70 lần đoán; JCZSolve 6.596 đề/giây, 366,46 lần đoán. Trên Magic Tour: Tdoku 117.068 đề/giây, JCZSolve 77.888 đề/giây. **Nhưng Tdoku chậm hơn FSSS2 và JCZSolve ở đề dễ** (đề Kaggle: FSSS2 khoảng 1,48 triệu đề/giây).

**Yêu cầu và hạn chế:** chạy tốt nhất với AVX2 (SSE4.1 vẫn tạm ổn); chậm hơn khi dùng gcc so với clang; không dễ mang sang CPU khác.

**Nên đọc mã theo thứ tự:** `src/solver_basic.cc` (149 dòng, chính là 5.1 và 5.2) → `docs/sudoku.md` (bài viết thiết kế) → `src/solver_dpll_triad_simd.cc` (828 dòng).

### 6.2. FSSS2 (`reference/fsss2`, **không khai báo giấy phép: chỉ đọc**)

Tác giả: Mladen Dobrichev. Cách tiếp cận: **mỗi chữ số một bảng 81 bit**, mọi thao tác chạy trên cả bảng cùng lúc bằng phép toán bit.

**Dữ liệu** (`fsss2.h`):

- `grid[0..8]`: với mỗi chữ số d, một số 128 bit. **Bit 0 đến 80:** bằng 1 nghĩa là d còn là ứng viên của ô đó. **Bit 96 đến 122:** 27 cờ "nhóm này chưa giải xong" (9 hàng, 9 cột, 9 khối).
- `solved`: số 128 bit; bit i bằng 1 nghĩa là ô i đã được điền (cho sẵn hoặc giải được).
- Các bảng mặt nạ tính sẵn: `visibleCells[81]` (mỗi ô: 20 ô liên quan + chính nó + 3 cờ nhóm), `bitsForHouse[27]` (các ô của từng nhóm).
- Ngăn xếp `contexts[81][11]` để lưu trạng thái khi đoán.

**Vòng lặp chính** (`doEliminations`):

1. **Tìm ô chỉ còn một ứng viên (naked single), cho cả 81 ô cùng lúc.** Dùng hai số tích lũy: `all` (ô có ít nhất một ứng viên) và `duplicates` (ô có từ hai ứng viên trở lên). Với mỗi chữ số d từ 0 đến 8: `duplicates |= grid[d] & all; all |= grid[d]`. Cuối vòng: ô có ít nhất một ứng viên là `all`, ô có đúng một ứng viên là `all & ~duplicates`. Nếu `all` (hợp với `solved`) không phủ đủ 81 ô thì có ô không còn ứng viên: ngõ cụt. Tất cả ô có đúng một ứng viên được điền cùng lúc.
2. **Tìm chữ số chỉ còn một chỗ trong nhóm (hidden single).** Với mỗi chữ số d và mỗi nhóm chưa giải: `tmp = grid[d] & bitsForHouse[nhóm]`. Nếu `tmp` có đúng một bit: điền ô đó. Nếu `tmp` không có bit nào: ngõ cụt. Nếu có hơn một bit: bỏ qua.
3. **Khi điền ô p với chữ số d:** đặt bit p trong `solved`; `grid[d].clearBits(visibleCells[p])` loại d khỏi 20 ô liên quan và đánh dấu 3 nhóm của p là đã giải. Rồi gọi lại bước 1 để dọn các chữ số khác trong ô p và bắt các ô một ứng viên mới.
4. **Ứng viên bị khóa (5.4)**, có hàm riêng `doLockedCandidatesForDigit` dùng 54 bộ ba mặt nạ tính sẵn, mỗi bộ gồm `self`, `adjacentLine`, `adjacentBox` (theo tên trong mã: các ô của khối ba ô, các ô cùng hàng/cột với nó, các ô cùng khối với nó; **mình suy ra ý nghĩa từ tên, chưa đọc kỹ hàm này**). Ý nghĩa của luật giống 5.4. Nếu có loại bỏ, quay lại bước 1.
5. **Bộ nhớ đệm:** với mỗi chữ số, solver nhớ trạng thái `grid[d]` ngay sau lần tìm hidden single (hoặc locked candidates) không ra kết quả; nếu `grid[d]` chưa đổi so với lần đó thì bỏ qua chữ số này. Tránh làm lại việc vô ích.
6. **Mã cho "cặp" (subsets)** có trong tệp nhưng **tắt theo mặc định** (`USE_SUBSETS` bị đóng).

**Chọn chỗ đoán** (`findLeastPopulatedCells`, mã của một thành viên diễn đàn tên Blue): đếm số ứng viên của **cả 81 ô cùng lúc** mà không có vòng lặp theo ô. Làm như phép cộng nhị phân: coi 9 bảng `grid[0..8]` là 9 số hạng, mỗi ô là một "cột" bit; cộng dồn bằng các phép XOR (bit tổng) và AND (bit nhớ) vào 4 số `sum0, sum1, sum2, sum3`, lần lượt là bit 0, 1, 2, 3 của số ứng viên của mỗi ô. Sau đó, từ `sum3` xuống `sum0`, giữ lại những ô có bit đó bằng 0 (nếu còn ô như vậy) để tìm ô có tổng nhỏ nhất. Kết quả: tập các ô có ít ứng viên nhất và số ứng viên đó. Ưu tiên ô có 2 ứng viên; trong các ô tốt nhất, chọn **chữ số nhỏ nhất** rồi **ô đầu tiên**.

**Cách lùi.** Trước mỗi lần đoán, solver sao chép toàn bộ trạng thái hiện tại (các bảng ứng viên, bảng ô đã giải) vào một ô của ngăn xếp `contexts`, ở vị trí ứng với độ sâu của lần đoán. Khi gặp ngõ cụt, solver chép trạng thái đã lưu ở độ sâu đó ngược lại vào trạng thái hiện tại, rồi thử chữ số khác của ô đã đoán. Vì trạng thái được chép nguyên vẹn nên mọi chữ số điền sau lần đoán, kể cả chữ số điền bằng suy luận, đều tự biến mất mà không cần mã để xóa từng ô. Solver không có mã hoàn tác từng thao tác.

**Điểm mạnh:** nhanh nhất trên đề thừa dữ kiện (nhiều ô cho sẵn hơn mức tối thiểu), vì suy luận chạy trên cả bảng cùng lúc. Theo tác giả Tdoku, kém hơn Tdoku trên đề khó nhất.

### 6.3. JCZSolve và bản Rust (`reference/rust_sudoku`, **AGPL-3.0: chỉ đọc**)

JCZSolve do nhiều người trên diễn đàn Sudoku Players (zhouyundong, champagne, JasonLion) viết; bản Rust của Emerentius port từ đó, theo ghi chú của người này nhanh hơn bản C gốc 10 đến 30%. File chính: `rust_sudoku/src/solver.rs`.

**Dữ liệu:**

- Bảng được chia thành **3 dải ngang** (hàng 0 đến 2, 3 đến 5, 6 đến 8). Mỗi dải có **27 ô**; mỗi bit trong một số 27 bit ứng với một ô của dải (9 bit đầu = hàng thứ nhất của dải, 9 bit giữa = hàng thứ hai, 9 bit cuối = hàng thứ ba).
- `poss_cells[digit × 3 + band]` (27 số): với mỗi chữ số và mỗi dải, các ô của dải mà chữ số đó **còn có thể đứng**.
- `unsolved_cells[3]`: ô chưa giải của từng dải.
- `pairs[3]`: ô có đúng 2 ứng viên của từng dải (tính sẵn để chọn chỗ đoán).
- `prev_poss_cells[27]`: bản `poss_cells` ở lần cập nhật trước, để biết số nào đã đổi.
- Toàn bộ trạng thái chỉ khoảng 250 byte, nên **sao chép trạng thái là rẻ**.

**Vòng lặp chính** (`_solve`): lặp "cập nhật ứng viên bị khóa" rồi "tìm ô chỉ còn một ứng viên", đến khi không có thay đổi.

**Bước A – tìm ô chỉ còn một ứng viên** (`find_naked_singles`), làm cho từng dải:

1. Với 9 chữ số, tích lũy ba số: `cells1` (ô có ≥ 1 ứng viên), `cells2` (≥ 2), `cells3` (≥ 3), bằng `cells3 |= cells2 & m; cells2 |= cells1 & m; cells1 |= m` với `m` là `poss_cells` của chữ số đó.
2. Nếu `cells1` không phủ đủ 27 ô: có ô không còn ứng viên: ngõ cụt.
3. Ô có đúng một ứng viên là `(cells1 ^ cells2)` còn chưa giải; ô có đúng hai ứng viên là `cells2 ^ cells3`, lưu vào `pairs`.
4. Với mỗi ô có một ứng viên: tìm chữ số của nó và điền. Điền ở đây chỉ loại chữ số khỏi các ô cùng hàng và cùng khối trong cùng dải bằng bảng tra tính sẵn (81 mặt nạ); **cột ở hai dải còn lại cố tình để bước B xử lý** vì làm ngay thì tốn.

**Bước B – cập nhật ứng viên bị khóa** (`find_locked_candidates_and_update`), đây là **chỗ tốn thời gian nhất (hơn 80%)**. Lặp qua 27 cặp (chữ số, dải); chỉ xử lý cặp nào `poss_cells` đã đổi:

1. **Nén mỗi hàng 9 bit thành 3 bit** (3 bit = 3 khối ba ô của hàng) bằng bảng tra 512 mục. Ghép 3 hàng thành khóa 9 bit.
2. **Tra bảng thứ hai** bằng khóa đó để lấy mặt nạ các ô vẫn còn hợp lệ theo luật ứng viên bị khóa (cả loại "chỉ vào" lẫn "chiếm" của 5.4). Nếu một hàng hoặc khối của dải không còn khối ba ô nào khả dĩ thì bảng trả 0: ngõ cụt. Áp mặt nạ vào `poss_cells`.
3. **Xử lý cột:** gom các cột còn khả dĩ của dải, tra bảng: nếu trong một khối của dải chữ số chỉ còn nằm ở một cột thì cột đó chứa chữ số ở dải này, nên **loại chữ số khỏi cột đó ở hai dải còn lại**.
4. **Ô được giải:** nếu một khối ba ô khóa và khối chỉ còn một cột thì ô đó chắc chắn có chữ số này; loại các chữ số khác khỏi ô đó.

Ý chính của kỹ thuật: **thay vòng lặp bằng bảng tra tính sẵn** (nén 9 bit thành 3, tra mặt nạ), nên mỗi bước chỉ là vài phép tra bảng và phép AND.

**Đoán** (`guess`):

1. Nếu không còn ô chưa giải: ghi nhận lời giải.
2. Ưu tiên **ô có đúng 2 ứng viên** (lấy từ `pairs`, gần như luôn có): thử chữ số thứ nhất trên **bản sao** trạng thái, rồi thử chữ số thứ hai trên chính trạng thái hiện tại.
3. Nếu không có ô nào có 2 ứng viên: xét **tối đa 3 ô** (ô chưa giải đầu tiên của mỗi dải), chọn ô có ít ứng viên nhất, thử lần lượt từng chữ số.
4. Mỗi nhánh gọi lại vòng lặp chính trên bản sao rồi đệ quy `guess`.

**Cách lùi.** Solver không có mã hoàn tác. Trước mỗi lần đoán, nó sao chép toàn bộ trạng thái hiện tại (khoảng 250 byte) thành một bản sao riêng, điền chữ số đoán và chạy suy luận trên bản sao đó. Nếu nhánh đó gặp ngõ cụt, bản sao bị bỏ đi, và solver quay về trạng thái gốc vẫn còn nguyên để thử chữ số khác. Vì trạng thái rất nhỏ nên việc sao chép rẻ.

**Điểm mạnh:** nhanh nhất hoặc ngang nhanh nhất trên **đề dễ tối thiểu** (ví dụ đề 17 ô: JCZSolve khoảng 291.800 đề/giây, 3,4 µs mỗi đề, ít khi phải đoán). Yếu hơn Tdoku trên đề khó nhất (nhiều lần đoán hơn: 366 so với 113 trên `forum_hardest_1106`).

**Bản Rust** dùng `crunchy::unroll!` để trải vòng lặp và hàm `find_locked_candidates_and_update` được đánh dấu `#[inline(always)]`; các thủ thuật này thuộc phần tối ưu, chưa cần quan tâm khi đang tìm hiểu thuật toán.

### 6.4. Điểm chung của ba solver

Cả ba đều làm cùng một khung việc, chỉ khác cách biểu diễn:

1. **Lưu ứng viên bằng bitset**, không dùng danh sách hay mảng chữ số. Loại ứng viên là phép AND, kiểm tra tồn tại là phép so sánh với 0, đếm là `popcount`.
2. **Suy luận trước, đoán sau:** luật ô chỉ còn một ứng viên (5.3 luật 1), luật chữ số chỉ còn một chỗ trong nhóm (5.3 luật 2), luật ứng viên bị khóa (5.4). Cả ba luật chạy lặp đến khi không đổi.
3. **Đoán ở nơi ít nhánh nhất:** ô có ít ứng viên (FSSS2, JCZSolve) hoặc dải có ít cấu hình (Tdoku).
4. **Lùi bằng sao chép trạng thái.** Trước mỗi lần đoán, cả ba solver lưu một bản sao nguyên vẹn của trạng thái. Khi gặp ngõ cụt, chúng quay về bản sao đó thay vì viết mã để hoàn tác từng ô đã điền. Cách này đơn giản và ít lỗi, và nhanh khi trạng thái nhỏ như ở các solver này.
5. **Dùng bảng tra tính sẵn** hoặc mặt nạ tính sẵn để thay vòng lặp bằng phép toán bit.
6. **Phát hiện mâu thuẫn sớm:** ô không còn ứng viên, hoặc nhóm không còn chỗ cho một chữ số, dừng ngay nhánh đó.

Quyết định áp dụng kỹ thuật nào cho engine của nhóm **chưa được bàn** và sẽ được chốt sau.

---

## 7. Git và GitHub: nhiều người làm chung một dự án

Mục này dạy cách nhiều người cùng làm một dự án thông qua Git và GitHub, từ cơ bản đến nâng cao. Mục được chia thành ba cấp, và mỗi cấp có một điểm dừng riêng để bạn biết mình cần hiểu tới đâu.

**Những gì đã được chạy thật và những gì chưa.** Mọi lệnh Git trong mục này đã được chạy thật trên Git 2.51.0 của máy bạn, trong các thư mục tạm, với hai người giả định tên là Phuc và An (địa chỉ email của họ là giả định, không phải email thật của ai). Các thí nghiệm dùng một dự án mẫu giống engine gồm `bitops.cpp`, `solver.cpp`, `bindings.cpp` và các file đi kèm, không phải mã thật của dự án. Kho từ xa trong thí nghiệm là một kho Git đặt ngay trên ổ đĩa. Về mặt thao tác, các lệnh `git push` và `git fetch` đối xử với nó giống như đối xử với kho trên GitHub. Các tính năng trên trang web của GitHub (tạo kho, mời thành viên, pull request, bảo vệ nhánh, Actions) **chưa được thực hành**, vì dự án chưa có tài khoản hay kho nào. Những tính năng này được mô tả theo tài liệu của GitHub, và mỗi chỗ chưa thực hành được đánh dấu *(chưa thực hành)*. Các con số về giới hạn và gói dịch vụ đã được đối chiếu với trang tài liệu của GitHub trong phiên làm việc này, và nguồn được ghi ở nơi dùng.

**Trạng thái dự án:** kho của dự án chưa được tạo, vì bạn đang ở giai đoạn lập kế hoạch. Những gì mục này đề xuất cho dự án (cấu trúc kho, quy trình, cách gộp) là **đề xuất, chưa chốt**.

**Bài thực hành:** để tự gõ lệnh và hiểu từng bước, hãy làm các bài trong [thuc-hanh-git.md](thuc-hanh-git.md) (48 bài, khoảng 11 giờ nếu làm hết, và một "đường học ngắn nhất" khoảng 3,3 giờ). Mục 7 này giải thích khái niệm; file bài tập cho bạn làm. Mọi lệnh Git trong bài tập đã được chạy thật; riêng Phần D (GitHub thật) chưa chạy thử vì cần tài khoản của bạn.

### 7.0. Bản đồ và điểm dừng

| Cấp | Nội dung | Ai cần đọc | Hiểu tới đâu là đủ |
| --- | --- | --- | --- |
| 1 | 7.1 đến 7.8: commit, nhánh, kho từ xa, gộp và xung đột, quy trình hằng ngày, chọn file đưa vào kho | Mọi thành viên | Tự thực hiện được vòng lặp hằng ngày ở 7.7 và tự xử lý được một xung đột đơn giản ở 7.6 |
| 2 | 7.9 đến 7.12: tạo kho trên GitHub, mời thành viên, pull request, bảo vệ nhánh, issues, cấu trúc kho | Người quản lý kho (dự kiến là Phúc) | Dựng được kho, mời được thành viên, và chọn được cách gộp pull request |
| 3 | 7.13 đến 7.18: hoàn tác, rebase, cherry-pick, tag, bisect, Actions, sự cố | Tùy chọn, đọc khi cần | Biết các công cụ này tồn tại và biết tra ở đâu khi gặp tình huống |

Nếu bạn chỉ đọc Cấp 1 thì bạn đã đủ để làm việc chung trong dự án. Cấp 2 chỉ cần với người dựng và quản lý kho. Cấp 3 không cần để làm dự án.

### Cấp 1: mọi thành viên

### 7.1. Vấn đề cần giải quyết

Khi hai người cùng làm một dự án, mỗi người có một bản sao của các file trên máy của mình, và hai bản sao này cần được gộp lại thành một. Cách đơn giản nhất là gửi file cho nhau qua tin nhắn hoặc ổ đĩa chung. Cách này có ba vấn đề cụ thể.

Vấn đề thứ nhất là ghi đè. Giả sử Phuc và An cùng bắt đầu từ một bản `solver.cpp`. Phuc đổi dòng `int so = dem_ung_vien(tap_ung_vien[i]);` thành `int so = dem_ung_vien(tap_ung_vien.at(i));`, còn An đổi cũng dòng đó thành `const int so = dem_ung_vien(tap_ung_vien[i]);`. Nếu An gửi file của mình sau, thì file của An thay hoàn toàn file của Phuc, và thay đổi của Phuc biến mất mà không ai hay biết.

Vấn đề thứ hai là không có lịch sử. Khi một lỗi xuất hiện, không có cách nào biết thay đổi nào gây ra lỗi, ai đã thực hiện nó, và nội dung trước đó là gì.

Vấn đề thứ ba là không biết bản nào là bản mới nhất. Sau vài lần gửi qua lại, nhóm có nhiều bản `solver.cpp` với tên khác nhau và không ai chắc bản nào đúng.

Git và GitHub giải quyết ba vấn đề này: Git ghi lại lịch sử và gộp thay đổi của nhiều người, còn GitHub giữ một bản chung mà mọi người cùng lấy về và đẩy lên. Các mục sau trình bày cơ chế đó từng bước.

### 7.2. Git và GitHub là gì

**Git** là một chương trình chạy trên máy của mỗi người, có nhiệm vụ ghi lại lịch sử các thay đổi của một thư mục dự án. Máy của bạn đã cài Git phiên bản 2.51.0. Toàn bộ lịch sử được lưu trong một thư mục ẩn tên `.git` nằm ngay trong thư mục dự án. Một thư mục dự án có thư mục `.git` như vậy được gọi là một **kho** (repository, viết tắt là repo). Git hoạt động hoàn toàn trên máy, không cần mạng.

**GitHub** là một dịch vụ web giữ một bản sao của kho Git trên máy chủ, để nhiều người cùng lấy về và đẩy lên. GitHub còn thêm các tính năng mà Git không có: tài khoản và quyền truy cập, pull request (đề xuất gộp thay đổi và xem xét nó), issues (danh sách việc cần làm), và GitHub Actions (chạy kiểm tra tự động). Git và GitHub là hai thứ riêng. Có thể dùng Git mà không có GitHub, và cũng có những dịch vụ khác giữ kho Git. Mục này gọi bản sao trên máy chủ là **kho từ xa**.

**Ba cách điều khiển Git.** Máy của bạn có ba công cụ để điều khiển Git: dòng lệnh (`git ...`), bảng Source Control trong VS Code, và ứng dụng GitHub Desktop (có trong thư mục `C:\Users\7\AppData\Local\GitHubDesktop`). Cả ba cùng thực hiện các thao tác Git như nhau. Mục này dạy bằng dòng lệnh vì mỗi lệnh gọi đúng tên của thao tác Git, nên khi bạn đọc một thông báo lỗi bằng bất kỳ công cụ nào, bạn vẫn hiểu nó. Cấu hình Git for Windows hiện có trên máy bạn (phiên bản 2.51.0): tên và email đã khai báo, nhánh mặc định khi tạo kho mới là `main`, `core.autocrlf=true`, Git LFS đã được cấu hình, và **Git Credential Manager** (phiên bản 2.6.1) đã bật và đã lưu một tài khoản GitHub (đã kiểm tra bằng `git credential-manager github list`). Git Credential Manager là chương trình đi kèm Git for Windows lo việc đăng nhập GitHub cho Git: lần đầu nó mở trình duyệt để bạn đăng nhập, rồi lưu mã truy cập cho các lần sau. Windows chưa có công cụ dòng lệnh `gh` của GitHub; cài được bằng `winget install --id GitHub.cli`.

**Môi trường đã chọn (2026-10-12): Git for Windows, gõ lệnh trong Git Bash, cho cả luyện tập lẫn dự án thật.** Máy bạn còn có WSL (Ubuntu) với `git` 2.53.0 và `gh` 2.46.0 đã đăng nhập GitHub, nên mình đã so sánh hai bản Git trên ổ `D:`, mỗi phép đo chạy một lần. Với kho 200 file, `add` rồi `commit` mất 1,1 giây trên Git Windows và 10,9 giây trên Git WSL; với kho 3.000 file, `add` mất 6,5 giây so với 57 giây, `commit` mất 0,15 giây so với 21 giây. Git WSL chậm hơn vì mọi thao tác file trên ổ `D:` phải đi qua lớp nối giữa Linux và Windows. Git Windows còn có lợi thế là bảng Source Control của VS Code dùng được ngay và nằm cùng môi trường với công cụ build của dự án (Python 3.13, `g++` của MSYS2). Dùng luân phiên hai bản Git trên cùng một kho vẫn an toàn nếu Git trong WSL đặt `core.autocrlf` là `input` (đã thử: `git status` luôn sạch). Chi tiết và số đo nằm ở đầu file [thuc-hanh-git.md](thuc-hanh-git.md).

### 7.3. Commit và ba vùng của Git

Một **commit** là một lần ghi lại toàn bộ nội dung của thư mục dự án vào lịch sử, kèm tên người ghi, thời điểm và một dòng mô tả. Lịch sử của một kho là chuỗi các commit nối nhau, mỗi commit trỏ tới commit đứng trước nó.

Git lưu các file ở ba nơi, gọi là ba vùng. **Thư mục làm việc** là các file thật mà bạn đang sửa. **Vùng chuẩn bị** (staging area, còn gọi là index) là danh sách các thay đổi bạn đã chọn để đưa vào commit kế tiếp. **Lịch sử** là chuỗi các commit đã ghi. Vòng đi của một thay đổi là: bạn sửa file trong thư mục làm việc, lệnh `git add` chuyển thay đổi vào vùng chuẩn bị, rồi lệnh `git commit` ghi vùng chuẩn bị vào lịch sử.

**Ví dụ 1: tạo kho và commit lần đầu.** Ví dụ này cho thấy trạng thái của từng file thay đổi thế nào qua các lệnh. Phuc có sáu file mã nguồn của dự án mẫu và một thư mục `build/` chứa file `.pyd` đã build ở mục 4. Phuc chạy `git init -b main`, và thư mục `.git` được tạo ra với các mục `config description HEAD hooks info objects refs`. Lệnh `git status --short` liệt kê mọi thứ với dấu `??`, nghĩa là Git thấy file nhưng chưa theo dõi:

```text
?? CMakeLists.txt
?? bindings.cpp
?? bitops.cpp
?? bitops.h
?? build/
?? solver.cpp
?? solver.h
```

Phuc không muốn đưa thư mục `build/` vào kho, vì nó là sản phẩm sinh ra trên từng máy (mục 4, phần A, Điều 7). Vì vậy Phuc tạo file `.gitignore` với bốn dòng `build/`, `__pycache__/`, `*.pyd`, `*.obj`. Sau đó `git status --short` không còn nhắc tới `build/`, và `git check-ignore -v build/sudoku_engine.cp313-win_amd64.pyd` trả lời `.gitignore:1:build/`, nghĩa là dòng 1 của `.gitignore` đã loại file này. Phuc chạy `git add -A` rồi `git commit -m "Khoi tao engine mau: bitops, solver, bindings"`, và `git log --oneline` in ra `0036fdf Khoi tao engine mau: bitops, solver, bindings`. Chuỗi `0036fdf` là bảy ký tự đầu của mã băm của commit, giải thích ở dưới. Ví dụ cho thấy `.gitignore` quyết định file nào Git bỏ qua, và `add` rồi `commit` mới là thao tác ghi vào lịch sử.

**Ví dụ 2: một thay đổi đi qua ba vùng.** Ví dụ này cho thấy lệnh nào xem được vùng nào. Phuc đổi tên biến `tot_nhat` thành `vi_tri_tot_nhat` trong `solver.cpp`. Lúc này thay đổi mới chỉ nằm ở thư mục làm việc. Bảng sau cho thấy từng lệnh nói gì:

| Bước | Lệnh | Kết quả thật | Ý nghĩa |
| --- | --- | --- | --- |
| Sau khi sửa file | `git status --short` | ` M solver.cpp` (chữ M ở cột thứ hai) | Đã sửa, chưa chuẩn bị |
| | `git diff --stat` | dòng thống kê của `solver.cpp` có `6 +++---`, rồi `1 file changed, 3 insertions(+), 3 deletions(-)` | So thư mục làm việc với vùng chuẩn bị |
| Sau `git add solver.cpp` | `git status --short` | `M  solver.cpp` (chữ M ở cột thứ nhất) | Đã chuẩn bị, chưa commit |
| | `git diff --cached --stat` | cùng kết quả như trên | So vùng chuẩn bị với lịch sử |
| Sau `git commit` | `git log --format='%h %an %s'` | `5424a84 Phuc Doi ten bien tot_nhat thanh vi_tri_tot_nhat` | Đã ghi vào lịch sử |

Ví dụ cho thấy chữ M ở cột thứ nhất hay thứ hai của `git status --short` cho biết thay đổi đang ở vùng chuẩn bị hay mới ở thư mục làm việc. Lệnh `git diff` in từng dòng thay đổi, ví dụ `-    int tot_nhat = 0;` và `+    int vi_tri_tot_nhat = 0;`.

**Bản chất của một commit.** Lệnh `git cat-file -p HEAD` in ra nội dung thật của commit mới nhất (`HEAD` là tên chỉ commit hiện tại). Kết quả trong thí nghiệm:

```text
tree 2934cb0749a9cefd67b86ef74b9bd0f1e27a3939
parent 0036fdff1ded02c2196eb39aef7a056d80906435
author Phuc <phuc@example.com> 1791448082 +0700
committer Phuc <phuc@example.com> 1791448082 +0700

Doi ten bien tot_nhat thanh vi_tri_tot_nhat
```

Mỗi dòng có một ý nghĩa. Dòng `tree` trỏ tới danh sách đầy đủ các file của thư mục dự án tại thời điểm commit. Dòng `parent` trỏ tới commit đứng trước, và đây là chỗ các commit nối thành chuỗi. Hai dòng `author` và `committer` ghi tên, email và thời điểm. Cuối cùng là dòng mô tả. Chuỗi 40 chữ số thập lục phân đi sau mỗi từ khóa là **mã băm**: một mã do Git tính ra từ nội dung, nên cùng nội dung thì cùng mã băm, và đổi một ký tự thì mã băm khác hẳn.

Lệnh `git cat-file -p 'HEAD^{tree}'` in danh sách file của commit, mỗi file kèm mã băm nội dung của nó (ví dụ `solver.cpp` có mã `4f83ba98f430...`). Điều này cho thấy mỗi commit là một ảnh chụp đầy đủ của thư mục, không phải chỉ phần khác biệt. Tuy vậy file không đổi không bị lưu hai lần: file `bitops.h` có cùng mã băm `5439529` ở hai commit liên tiếp, nên Git chỉ lưu nội dung đó một lần (đã kiểm tra thật với `bitops.h`, `solver.h` và `CMakeLists.txt`).

**Viết dòng mô tả commit.** Dòng mô tả nên nói **điều gì đã thay đổi và vì sao**, trong một câu ngắn, để người đọc `git log` hiểu mà không cần mở file. Ví dụ tốt: `solver: dung at(i) de bat loi chi so`. Ví dụ không tốt: `sua loi`, `update`, `lan 2`, vì sau một tuần không ai biết chúng nói về thay đổi nào.

### 7.4. Nhánh

Một **nhánh** là một con trỏ có tên, trỏ tới một commit, và tự dời sang commit mới mỗi khi bạn commit trên nhánh đó. Nhánh cho phép mỗi người làm một việc riêng mà không động tới việc của người khác, cho tới khi việc đó xong và được gộp lại.

Bản chất của nhánh rất đơn giản. Mỗi nhánh là một file nhỏ trong `.git/refs/heads/`, và nội dung file chỉ là mã băm 40 ký tự của commit mà nhánh trỏ tới, cộng ký tự xuống dòng, tổng cộng đúng 41 byte (đã kiểm tra với `wc -c`). File `.git/HEAD` ghi nhánh hiện tại, ví dụ `ref: refs/heads/main`.

**Ví dụ: tạo nhánh và commit trên nhánh đó.** Ví dụ này cho thấy nhánh mới ban đầu trỏ cùng commit với `main`, rồi tách ra sau commit đầu tiên. Trước hết `git branch` in `* main`, nghĩa là chỉ có nhánh `main` và dấu `*` đánh dấu nhánh hiện tại. Lệnh `git switch -c an/chon-o-mrv` in `Switched to a new branch 'an/chon-o-mrv'`. Hai nhánh lúc này cùng trỏ vào commit `36914b5`. Sau khi commit một thay đổi, `git log --oneline --decorate --graph --all` in:

```text
* 0ac4d6b (HEAD -> an/chon-o-mrv) solver: bat dau MRV
* 36914b5 (origin/main, main) Doi ten bien tot_nhat thanh vi_tri_tot_nhat
* 826217e Khoi tao engine mau: bitops, solver, bindings
```

Nhánh `an/chon-o-mrv` đã dời tới `0ac4d6b`, còn `main` vẫn ở `36914b5`. Khi chạy `git switch main`, nội dung file `solver.cpp` trong thư mục làm việc quay về bản cũ (dòng cuối là `}`), và khi `git switch an/chon-o-mrv` thì dòng cuối trở lại `// MRV`. Ví dụ cho thấy chuyển nhánh làm thư mục làm việc đổi theo commit mà nhánh trỏ tới.

**Đặt tên nhánh.** Tên nhánh nên cho biết ai làm và làm gì, ví dụ `an/chon-o-mrv`. Dấu `/` trong tên được phép. Đây là đề xuất, chưa chốt.

### 7.5. Kho từ xa: clone, push, fetch, pull

**Kho từ xa** (remote) là một kho Git khác mà kho trên máy bạn biết địa chỉ. Tên mặc định của kho từ xa mà bạn lấy về là `origin`. Lệnh `git remote -v` liệt kê chúng. Trên GitHub, kho từ xa có địa chỉ dạng `https://github.com/<tài khoản>/<tên kho>.git`.

Có bốn thao tác chính.

- **`git clone <địa chỉ>`** tải toàn bộ kho từ xa, kể cả mọi lịch sử, về một thư mục mới trên máy, và tự đặt tên `origin` cho kho từ xa đó. Thao tác này chỉ làm một lần ở mỗi máy.
- **`git push`** đẩy các commit mới của nhánh hiện tại lên kho từ xa.
- **`git fetch`** tải về các commit mới có trên kho từ xa nhưng **không** thay đổi nhánh hay file của bạn. Các commit tải về được ghi vào một nhánh phụ có tên dạng `origin/main`, gọi là **nhánh theo dõi từ xa** (remote-tracking branch). Nhánh `origin/main` là bản ghi nhớ của Git về nơi nhánh `main` trên kho từ xa đang đứng vào lần `fetch` hoặc `push` gần nhất.
- **`git pull`** là `git fetch` rồi gộp nhánh theo dõi từ xa vào nhánh hiện tại của bạn. Trên Git 2.51.0 của máy bạn, khi lịch sử hai bên đã rẽ ra, `git pull` không cần cấu hình thêm và tự thực hiện gộp (merge). Có thể đổi sang rebase bằng `git pull --rebase` (xem 7.14).

**Ví dụ: kết nối kho và đẩy lần đầu.** Ví dụ này cho thấy các thông báo thật. Phuc chạy `git remote add origin ../remote.git` rồi `git remote -v`, và kết quả là:

```text
origin	../remote.git (fetch)
origin	../remote.git (push)
```

Lệnh `git push -u origin main` đẩy nhánh `main` lên `origin` và in `* [new branch] main -> main` cùng `branch 'main' set up to track 'origin/main'`. Tham số `-u` nghĩa là ghi nhớ rằng nhánh `main` ở máy gắn với `origin/main`, nên từ lần sau chỉ cần gõ `git push` và `git pull`. An chạy `git clone remote.git an`, rồi `git log --oneline` in hai commit giống hệt của Phuc, và `git branch -a` in:

```text
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
```

Ví dụ cho thấy sau khi clone, An có đầy đủ lịch sử, cùng nhánh `main` ở máy, và nhánh theo dõi từ xa `origin/main`. Trên GitHub, bạn sẽ dùng địa chỉ HTTPS hoặc SSH của kho thay cho `../remote.git`. Việc đăng nhập nói ở 7.9.

### 7.6. Hai người sửa cùng lúc: gộp tự động và xung đột

Phần này trả lời câu hỏi cốt lõi của làm việc chung: điều gì xảy ra khi hai người cùng sửa. Kho từ xa chỉ chấp nhận một lần `push` lên nhánh `main` nếu commit mà nhánh `main` đang đứng trên kho từ xa là **tổ tiên** (nằm trong chuỗi `parent`) của commit bạn đẩy lên. Nói cách khác, lịch sử chỉ được nối dài thêm, không được rẽ. Quy tắc này gọi là **fast-forward** (tiến thẳng).

**Ví dụ 1: hai người sửa hai file khác nhau.** Ví dụ này cho thấy quy tắc trên từ chối `push` của người đến sau, và Git tự gộp được. Trước hết, cả Phuc và An cùng ở commit `64c8f13`. Phuc sửa `solver.cpp` và commit (`cb77d02`), An sửa `bitops.cpp`, commit (`cfeec40`) và `git push` thành công. Sau đó Phuc chạy `git push origin main` và nhận:

```text
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '.../remote.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally.
```

Git từ chối vì `main` trên kho từ xa đang ở `cfeec40`, không phải tổ tiên của `cb77d02` của Phuc. Phuc chạy `git fetch`, và `git log --oneline --graph --all` cho thấy lịch sử đã rẽ thành hai nhánh từ `64c8f13`:

```text
* cfeec40 bitops: ghi chu khoang gia tri
| * cb77d02 solver: dung front() thay cho [0]
|/
* 64c8f13 Doi ten bien tot_nhat thanh vi_tri_tot_nhat
* 69c30fc Khoi tao engine mau: bitops, solver, bindings
```

Phuc chạy `git merge origin/main -m "Merge origin/main: gop thay doi cua An"`, và Git in `Merge made by the 'ort' strategy` rồi `bitops.cpp | 2 +-`. Lịch sử bây giờ có một **commit gộp** (merge commit) `eb96514` với hai `parent`:

```text
*   eb96514 Merge origin/main: gop thay doi cua An
|\
| * cfeec40 bitops: ghi chu khoang gia tri
* | cb77d02 solver: dung front() thay cho [0]
|/
* 64c8f13 Doi ten bien tot_nhat thanh vi_tri_tot_nhat
```

Sau đó `git push` thành công. Ví dụ cho thấy khi bị từ chối, quy trình là lấy thay đổi của người kia về, gộp, rồi đẩy lại. Câu hỏi còn lại là Git đã gộp hai phiên bản bằng cách nào mà không hỏi ai; phần ngay bên dưới trả lời câu hỏi đó.

#### Git gộp hai phiên bản như thế nào

Git gộp bằng cách so sánh **ba** phiên bản chứ không phải hai: phiên bản của bạn, phiên bản của người kia, và phiên bản **gốc** mà cả hai cùng xuất phát. Với ba phiên bản, Git xác định được mỗi bên đã thay đổi gì so với lúc xuất phát, rồi giữ lại thay đổi của cả hai bên. Phần này đi qua từng bước bằng chính dữ liệu của Ví dụ 1. Mọi kết quả trong phần này đã được chạy thật.

**Bước 0: tìm phiên bản gốc.** **Commit gốc** (tiếng Anh: merge base) là commit gần nhất mà cả hai nhánh cùng có trong lịch sử. Lệnh `git merge-base cb77d02 cfeec40` in ra `64c8f13`, đúng commit mà Phuc và An cùng ở lúc bắt đầu sửa. Từ đây mục này gọi ba phiên bản như sau. Phiên bản **gốc** là `64c8f13`. Phiên bản **của bạn** (tiếng Anh: ours) là commit mới nhất của nhánh bạn đang đứng, ở đây là `cb77d02` của Phuc. Phiên bản **của người kia** (tiếng Anh: theirs) là commit mới nhất của nhánh được gộp vào, ở đây là `cfeec40` của An trên `origin/main`.

Vì sao cần phiên bản gốc? Hãy xem file `bitops.cpp`. Ở phiên bản của Phuc, nó có mã băm `12bde2c`, còn ở phiên bản của An, nó có mã băm `621ec96`. Hai phiên bản khác nhau, nhưng nếu chỉ nhìn hai phiên bản này thì Git không thể biết ai đã sửa và ai giữ nguyên. Khi nhìn thêm phiên bản gốc, file ở đó cũng có mã băm `12bde2c`. Điều này cho thấy bản của Phuc giống hệt bản gốc, nên người sửa là An, và bản đúng cần giữ là bản của An.

**Bước 1: quyết định cho từng file bằng mã băm.** Với mỗi file, Git lấy mã băm nội dung của file ở ba phiên bản. Hai file có cùng mã băm khi và chỉ khi nội dung giống hệt nhau (mục 7.3). Bảng sau là kết quả thật của Ví dụ 1, với bảy ký tự đầu của mã băm:

| File | Gốc | Của Phuc | Của An | Sau khi gộp |
| --- | --- | --- | --- | --- |
| `.gitignore` | `234ee0e` | `234ee0e` | `234ee0e` | `234ee0e` |
| `CMakeLists.txt` | `0a6132e` | `0a6132e` | `0a6132e` | `0a6132e` |
| `bindings.cpp` | `4f2fed8` | `4f2fed8` | `4f2fed8` | `4f2fed8` |
| `bitops.cpp` | `12bde2c` | `12bde2c` | `621ec96` | `621ec96` |
| `bitops.h` | `5439529` | `5439529` | `5439529` | `5439529` |
| `solver.cpp` | `4f83ba9` | `445837d` | `4f83ba9` | `445837d` |
| `solver.h` | `4c3bc85` | `4c3bc85` | `4c3bc85` | `4c3bc85` |

Mỗi hàng của bảng áp dụng đúng một trong các quy tắc sau:

| Tình huống của một file | Quyết định của Git | Hàng tương ứng ở bảng trên |
| --- | --- | --- |
| Cả ba phiên bản giống nhau | Giữ nguyên | `.gitignore`, `CMakeLists.txt`, `bindings.cpp`, `bitops.h`, `solver.h` |
| Chỉ phiên bản của người kia khác bản gốc | Lấy phiên bản của người kia | `bitops.cpp`: `12bde2c` đổi thành `621ec96` |
| Chỉ phiên bản của bạn khác bản gốc | Lấy phiên bản của bạn | `solver.cpp`: `4f83ba9` đổi thành `445837d` |
| Hai bên cùng đổi và đổi ra **giống hệt nhau** | Lấy một trong hai, không xung đột | Không có trong Ví dụ 1 (xem thí nghiệm ở Bước 2) |
| Hai bên cùng đổi và đổi ra **khác nhau** | Cần so từng đoạn dòng (Bước 2) | Không có trong Ví dụ 1 |

Trong Ví dụ 1, Git chỉ cần Bước 1. Phuc chỉ sửa `solver.cpp` và An chỉ sửa `bitops.cpp`, nên với mỗi file chỉ có một bên khác bản gốc. Vì vậy ở ví dụ này Git quyết định xong mà không cần so sánh nội dung bên trong file.

**Bước 2: file mà cả hai bên cùng sửa, Git so từng đoạn dòng.** Khi một file khác bản gốc ở cả hai phiên bản và hai bên khác nhau, Git tính hai danh sách "đoạn thay đổi" (tiếng Anh: hunk): một danh sách so bản gốc với bản của bạn, một danh sách so bản gốc với bản của người kia. Nếu các đoạn của hai danh sách không chạm nhau thì Git áp dụng cả hai danh sách lên bản gốc. Nếu có đoạn chạm nhau thì Git báo xung đột.

*Ví dụ này cho thấy hai người sửa cùng một file nhưng ở hai chỗ khác nhau.* Ở một thí nghiệm riêng với cùng dự án mẫu, Phuc và An cùng bắt đầu từ một `solver.cpp`. Phuc đổi dòng 5, và An đổi dòng 14. Lệnh `git diff -U0` cho thấy hai danh sách đoạn thay đổi:

```text
bản gốc -> bản của Phuc:
@@ -5 +5 @@
-    int vi_tri_tot_nhat = 0;
+    int vi_tri_tot_nhat = -1;

bản gốc -> bản của An:
@@ -14 +14 @@
-    return vi_tri_tot_nhat;
+    return vi_tri_tot_nhat; // chi so o
```

Đoạn của Phuc nằm ở dòng 5, đoạn của An nằm ở dòng 14, hai đoạn không chạm nhau. Git áp dụng cả hai lên bản gốc và in `Merge made by the 'ort' strategy`. Lệnh `git diff -U0` so bản gốc với kết quả cho ra đúng hai đoạn ở trên. Ví dụ này cho thấy Git gộp theo từng đoạn dòng chứ không theo từng file, nên hai người sửa cùng một file vẫn gộp được khi sửa ở các chỗ cách nhau.

Ranh giới giữa "không chạm nhau" và "chạm nhau" nằm ở đâu? Bảng sau ghi các lần thử thật trên cùng file `solver.cpp` với Git 2.51.0:

| Hai bên sửa | Kết quả thật |
| --- | --- |
| Dòng 5 và dòng 14 | Gộp tự động |
| Dòng 5 và dòng 7 (cách nhau một dòng) | Gộp tự động |
| Dòng 5 và dòng 6 (hai dòng liền kề nhau) | `CONFLICT (content): Merge conflict in solver.cpp` |
| Cùng một dòng, nội dung khác nhau | `CONFLICT (content): Merge conflict in solver.cpp` |
| Cùng một dòng, nội dung giống hệt nhau | Gộp tự động, không xung đột |

Bảng cho thấy hai dòng liền kề nhau đã bị coi là chạm nhau. Mình chỉ xác nhận các trường hợp trong bảng; quy tắc chính xác của Git cho các đoạn gần nhau là chi tiết cài đặt mà mình chưa tìm hiểu thêm.

**Bước 3: khi các đoạn chạm nhau, Git dừng lại và để người quyết định.** Git không biết nên giữ bên nào, nên nó ghi cả hai vào file với các dấu hiệu xung đột (Ví dụ 2 bên dưới trình bày cách xử lý). Kiểu hiển thị mặc định chỉ có hai phần: phiên bản của bạn và phiên bản của người kia. Git còn có một kiểu hiển thị ba phần, bật bằng `git config merge.conflictStyle diff3`, hiển thị thêm cả phiên bản gốc ở giữa. Cùng một xung đột như Ví dụ 2, kiểu ba phần cho ra:

```text
<<<<<<< HEAD
        int so = dem_ung_vien(tap_ung_vien.at(i));
||||||| 6277b02
        int so = dem_ung_vien(tap_ung_vien[i]);
=======
        const int so = dem_ung_vien(tap_ung_vien[i]);
>>>>>>> origin/main
```

Phần giữa dấu `<<<<<<<` và `|||||||` là phiên bản của bạn. Phần giữa `|||||||` và `=======` là phiên bản gốc `6277b02`. Phần giữa `=======` và `>>>>>>>` là phiên bản của người kia. Khi nhìn cả ba, bạn thấy ngay Phuc đã thêm `.at(i)` còn An đã thêm `const`, nên biết cần giữ cả hai ý. Với kiểu hai phần mặc định, bạn không thấy bản gốc nên phải tự suy ra điều đó.

**Bước 4: ghi commit gộp.** Kết quả của các bước trên là một cây thư mục hoàn chỉnh. Git ghi một commit mới gắn với cây đó, và commit này khác mọi commit thường ở chỗ có **hai** dòng `parent` thay vì một. Lệnh `git cat-file -p HEAD` trên commit gộp `eb96514` cho ra (đã rút gọn mã băm và bỏ email):

```text
tree 2a2b6bc...
parent cb77d02...
parent cfeec40...
author Phuc
committer Phuc

Merge origin/main: gop thay doi cua An
```

Dòng `parent` thứ nhất là `cb77d02`, commit của nhánh bạn đang đứng. Dòng `parent` thứ hai là `cfeec40`, commit của người kia. Hai commit cũ này **không bị sửa gì**: mã băm của chúng vẫn là `cb77d02` và `cfeec40`, và cả hai vẫn nằm trong lịch sử. Phép gộp chỉ thêm một commit mới nối chúng lại. Lệnh `git log --first-parent` đi theo `parent` thứ nhất của mỗi commit và cho ra `eb96514`, `cb77d02`, `64c8f13`, `69c30fc`, tức là đường đi nhìn từ nhánh `main` mà không đi vào các commit của An.

**Khi không cần gộp: tiến thẳng (fast-forward).** Nếu nhánh của một bên chưa có commit nào mới, thì không có gì để gộp. *Ví dụ này cho thấy trường hợp đó.* Sau khi Phuc đẩy commit gộp `eb96514` lên kho từ xa, An chạy `git pull`. Nhánh `main` của An đang ở `cfeec40`, và `cfeec40` là tổ tiên của `eb96514`. Git in `Updating cfeec40..eb96514` rồi `Fast-forward`, và chỉ dời nhánh `main` của An tới `eb96514`. Không có commit mới nào được tạo. Ví dụ này cho thấy commit gộp chỉ xuất hiện khi lịch sử đã rẽ thành hai nhánh.

**Giới hạn: Git gộp theo dòng chữ, không hiểu mã.** Git so sánh các dòng văn bản và không biết chúng có nghĩa gì. *Ví dụ này cho thấy một lần gộp sạch nhưng làm hỏng build.* Phuc đổi tên hàm `dem_ung_vien` thành `dem_so_bit` ở mọi nơi đang dùng nó (`bitops.h`, `bitops.cpp`, `solver.cpp`, `bindings.cpp`). Cùng lúc, An thêm một file **mới** `kiem_tra.cpp` có gọi `dem_ung_vien`. Hai bên sửa các file khác nhau, nên Git gộp mà không báo xung đột: nó in `Merge made by the 'ort' strategy` và `create mode 100644 kiem_tra.cpp`, và `git status` sạch. Nhưng lệnh `g++ -std=c++20 -c kiem_tra.cpp` báo:

```text
kiem_tra.cpp:3:59: error: 'dem_ung_vien' was not declared in this scope
```

Lý do là tên `dem_ung_vien` đã không còn tồn tại, còn `kiem_tra.cpp` của An vẫn gọi tên cũ. Ví dụ cho thấy "gộp sạch" chỉ có nghĩa là hai bên không sửa những dòng chạm nhau, không có nghĩa là kết quả đúng. Vì vậy sau mỗi lần gộp bạn nên build lại và chạy kiểm tra (mục 4, phần A, Điều 7). Đây cũng là lý do để dùng pull request có người xem xét (7.10) và kiểm tra tự động (7.16).

**Ví dụ 2: hai người sửa cùng một dòng, tạo ra xung đột.** Ví dụ này cho thấy khi Git không tự quyết được thì nó dừng lại và nhờ người quyết. Phuc đổi dòng `int so = dem_ung_vien(tap_ung_vien[i]);` thành dùng `.at(i)`, và An đổi chính dòng đó thành `const int so = ...`, rồi An `push` trước. Khi Phuc chạy `git pull`, Git in:

```text
Auto-merging solver.cpp
CONFLICT (content): Merge conflict in solver.cpp
Automatic merge failed; fix conflicts and then commit the result.
```

Một **xung đột** (conflict) xảy ra khi hai bên đã sửa cùng một chỗ theo hai cách khác nhau, nên Git không biết chọn bên nào. Git dừng giữa chừng, và `git status` cho biết `You have unmerged paths` và `both modified: solver.cpp`. Trong file `solver.cpp`, Git đặt dấu hiệu xung đột quanh đoạn tranh chấp:

```text
<<<<<<< HEAD
        int so = dem_ung_vien(tap_ung_vien.at(i));
=======
        const int so = dem_ung_vien(tap_ung_vien[i]);
>>>>>>> f4e4c51069da11b601ed3c4da46ac717f6570853
```

Phần giữa `<<<<<<< HEAD` và `=======` là phiên bản của bạn (nhánh hiện tại), phần giữa `=======` và `>>>>>>>` là phiên bản đến từ phía kia, cùng mã băm của commit đó. Đây là kiểu hiển thị hai phần mặc định; kiểu ba phần có thêm phiên bản gốc được trình bày ở Bước 3 của phần "Git gộp hai phiên bản như thế nào" ngay trên. Để giải quyết, bạn làm bốn việc theo thứ tự:

1. Mở file và sửa đoạn tranh chấp thành phiên bản cuối cùng mà bạn muốn, đồng thời xóa ba dòng dấu hiệu (`<<<<<<<`, `=======`, `>>>>>>>`). Phuc chọn giữ cả hai ý và viết `const int so = dem_ung_vien(tap_ung_vien.at(i));`.
2. Chạy `git add solver.cpp` để báo đã xử lý xong file này.
3. Chạy `git commit` để ghi commit gộp. Phuc dùng dòng mô tả `Gop: dung at(i) va const`.
4. Chạy `git push`.

Kết quả là lịch sử có một commit gộp `decc9e2` nối hai phiên bản. Nếu giữa chừng bạn không muốn tiếp tục, `git merge --abort` hủy lần gộp và đưa thư mục về đúng trạng thái trước khi gộp (đã chạy thật: `git status --short` không in gì, và `git log` vẫn ở commit cũ). Trong VS Code, trình soạn thảo thường hiển thị các nút chọn phiên bản ngay trên đoạn có dấu hiệu xung đột, nhưng bản chất vẫn là sửa file rồi `add` và `commit`.

**Xung đột ít xảy ra hơn khi mỗi người sửa file khác nhau.** Ví dụ 1 và bảng ở Bước 2 cho thấy cách giảm xung đột trong thực tế: các thành viên nên làm trên các file khác nhau khi có thể, và `git pull` thường xuyên để thay đổi của người khác tới sớm, lúc chúng còn nhỏ.

### 7.7. Quy trình làm việc hằng ngày

Quy trình này dùng một nhánh riêng cho mỗi việc, và chỉ đưa việc đó vào `main` khi nó đã xong và đã được xem. Nguyên tắc đi kèm là nhánh `main` luôn ở trạng thái build được và chạy được, vì mọi người đều bắt đầu việc mới từ nó. Đây là **đề xuất**; việc chọn quy trình là quyết định của nhóm.

| Bước | Lệnh | Việc làm | Thay đổi gì |
| --- | --- | --- | --- |
| 1 | `git switch main` | Về nhánh `main` | Thư mục làm việc đổi theo `main` |
| 2 | `git pull` | Lấy thay đổi mới của người khác | `main` ở máy bạn tiến tới bản mới nhất |
| 3 | `git switch -c ten-ban/viec-can-lam` | Tạo nhánh riêng cho việc mới | Nhánh mới trỏ cùng commit với `main` |
| 4 | sửa file, build, kiểm tra | Làm việc | Chỉ thư mục làm việc đổi |
| 5 | `git status`, `git diff` | Xem mình đã sửa gì | Không đổi gì |
| 6 | `git add <file>` | Chọn thay đổi đưa vào commit | Vùng chuẩn bị |
| 7 | `git commit -m "..."` | Ghi vào lịch sử | Nhánh của bạn dời lên một commit |
| 8 | `git push -u origin ten-ban/viec-can-lam` (lần đầu), `git push` (các lần sau) | Đẩy nhánh lên kho từ xa | Nhánh xuất hiện trên GitHub |
| 9 | mở pull request trên GitHub | Đề xuất gộp vào `main` (xem 7.10) | |
| 10 | sau khi đã gộp: `git switch main`, `git pull`, `git branch -d ten-ban/viec-can-lam` | Dọn dẹp | Xóa nhánh đã xong |

Ở bước 8, lần `git push -u` đầu tiên của một nhánh mới in `* [new branch] an/chon-o-mrv -> an/chon-o-mrv` và `branch 'an/chon-o-mrv' set up to track 'origin/an/chon-o-mrv'` (đã chạy thật). Sau đó `git status` báo `Your branch is up to date with 'origin/an/chon-o-mrv'`. Ở bước 10, `git branch -d` xóa nhánh ở máy và chỉ chạy được khi nhánh đã được gộp; thí nghiệm in `Deleted branch tinh-nang (was 532cd84)`.

**Hai thói quen quan trọng.** Thói quen thứ nhất là chạy `git status` trước mỗi lệnh `add` và `commit`, để biết chính xác mình sắp ghi gì. Thói quen thứ hai là commit thường xuyên với những phần nhỏ, mỗi commit làm một việc, để khi cần hoàn tác hay tìm lỗi (7.13 và 7.15), bạn chỉ phải xử lý một việc.

### 7.8. Chọn file nào đưa vào kho

Không phải mọi file trong thư mục dự án đều nên vào kho. Bảng sau đưa ra đề xuất cho dự án này, kèm lý do bám vào những gì đã tìm hiểu ở các mục trước:

| Loại file | Có đưa vào kho không | Lý do |
| --- | --- | --- |
| Mã nguồn `.cpp`, `.h`, `.py` | Có | Đây là sản phẩm chính |
| `CMakeLists.txt`, `README.md`, tài liệu | Có | Cần để người khác build và hiểu dự án |
| Thư mục `build/`, file `.obj`, file `.pyd` | **Không** | Sinh ra từ mã nguồn trên từng máy. Tên file `.pyd` còn gắn với phiên bản Python và hệ điều hành (`cp313-win_amd64`), nên file build ở máy này có thể không dùng được ở máy khác |
| `__pycache__/` | Không | Python tự sinh ra |
| Thư mục `reference/` (kho của Tdoku, FSSS2, Rust sudoku) | **Không**, đề xuất | Xem bẫy 2 bên dưới |
| Tập dữ liệu lớn như `data.zip` (73 MB) | Không, đề xuất | Xem bẫy 3 bên dưới |

Các bẫy dưới đây đều đã được tái hiện thật trong thư mục tạm.

**Bẫy 1: thêm `.gitignore` sau khi file đã được commit.** Ví dụ này cho thấy `.gitignore` chỉ ảnh hưởng tới file chưa được theo dõi. Một người commit nhầm cả thư mục `build/` ở lần đầu, rồi mới tạo `.gitignore` với dòng `build/`. Sau đó sửa file trong `build/`, `git status --short` vẫn in ` M build/sudoku_engine.pyd`, nghĩa là Git vẫn theo dõi nó. Cách gỡ là `git rm -r --cached build` (bỏ khỏi sự theo dõi nhưng không xóa file trên đĩa), rồi commit; sau đó `git ls-files` chỉ còn `a.cpp`. Vì vậy hãy tạo `.gitignore` **trước** commit đầu tiên.

**Bẫy 2: kho Git lồng trong kho Git.** Ba thư mục `reference/tdoku`, `reference/fsss2`, `reference/rust_sudoku` trên máy bạn đều có thư mục `.git` riêng, vì chúng là các kho đã `clone`. Khi chạy `git add reference` trong kho cha, Git in (đã chạy thật với một kho giả lập cùng cấu trúc):

```text
warning: adding embedded git repository: reference/tdoku
hint: You've added another git repository inside your current repository.
hint: Clones of the outer repository will not contain the contents of
hint: the embedded repository and will not know how to obtain it.
```

`git ls-files -s reference` cho thấy Git chỉ ghi một mục có kiểu `160000` và một mã băm commit, không có file nào bên trong. Hậu quả là các thành viên khác `clone` kho dự án sẽ nhận một thư mục `reference/tdoku` rỗng. Có hai hướng xử lý. Hướng thứ nhất là thêm dòng `reference/` vào `.gitignore` và ghi vào `README.md` địa chỉ ba kho gốc để ai cần thì tự `clone`. Hướng thứ hai là dùng **submodule** (7.17), nhưng nó phức tạp hơn. Ngoài ra, walkthrough ở mục 6 đã ghi rằng FSSS2 không khai báo giấy phép và Rust sudoku dùng AGPL-3.0, và cả hai chỉ để đọc; đưa mã của chúng vào kho của nhóm là điều cần tránh. Hướng thứ nhất vừa đơn giản vừa phù hợp.

**Bẫy 3: file lớn đã commit thì không xóa sạch được khỏi lịch sử.** Ví dụ này cho thấy kích thước thư mục `.git` sau khi thêm rồi xóa một file 20 MB:

| Thời điểm | Kích thước `.git` |
| --- | --- |
| Sau commit đầu (một file `a.cpp` nhỏ) | 73 KB |
| Sau khi commit `data.bin` 20 MB | 19.615 KB |
| Sau khi `git rm data.bin` và commit | 19.616 KB |
| Sau `git gc` (dọn kho) | 19.625 KB |

Sau khi xóa file, thư mục làm việc không còn `data.bin`, nhưng lệnh `git show HEAD~1:data.bin` vẫn lấy ra đủ 20.000.000 byte từ commit cũ. Lý do là mọi commit cũ vẫn giữ file đó, và mỗi người `clone` kho sẽ tải về cả file ấy. Vì vậy với mọi file lớn, hãy quyết định **trước khi** commit. Về giới hạn của GitHub, tài liệu của GitHub ghi: GitHub cảnh báo khi một file lớn hơn 50 MiB nhưng vẫn cho đẩy lên, chặn file lớn hơn 100 MiB, giới hạn file tải lên bằng trình duyệt là 25 MiB, và khuyến nghị kho nhỏ hơn 1 GB (nguồn: [About large files on GitHub](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)). File `data.zip` của Tdoku nặng 73 MB nên nằm giữa mức cảnh báo và mức chặn. Với dự án này, đề xuất là không đưa nó vào kho; ghi cách tải vào `README.md`.

**Bẫy 4: kết thúc dòng trên Windows.** Mỗi dòng trong file văn bản kết thúc bằng một ký tự xuống dòng, và Windows thường dùng hai ký tự (CRLF) còn Linux và macOS dùng một ký tự (LF). Máy bạn có cấu hình `core.autocrlf=true`, nghĩa là Git đổi CRLF thành LF khi bạn commit, và đổi lại LF thành CRLF khi bạn lấy về. Thí nghiệm với cấu hình đó, khi `git add` một file `a.cpp` viết bằng LF, Git in `warning: in the working copy of 'a.cpp', LF will be replaced by CRLF the next time Git touches it`. Đây là cảnh báo, không phải lỗi. Nhưng nếu hai thành viên có cài đặt `autocrlf` khác nhau, thì cùng một file có thể được lưu thành hai dãy byte khác nhau: thí nghiệm cho thấy bản LF có mã băm `4cce7f6...` còn bản CRLF của cùng nội dung có mã băm `30197d7...`, và `git ls-files --eol` ghi `i/crlf` cho bản CRLF. Mình đã gặp đúng hiện tượng này khi dựng thí nghiệm: bản `clone` được tạo khi `autocrlf=true` rồi đổi cấu hình giữa chừng, và kết quả là năm file trong kho đều hiện ra là đã bị sửa, dù không ai đổi một chữ nào. Cách phòng là thêm file `.gitattributes` vào kho để quy tắc là chung cho mọi máy, ví dụ:

```text
* text=auto
*.sh text eol=lf
*.bat text eol=crlf
```

Dòng đầu bảo Git tự nhận biết file văn bản và chuẩn hóa chúng; hai dòng sau ép kiểu kết thúc dòng cho script. Thí nghiệm xác nhận `git ls-files --eol .gitattributes` hiện `attr/text=auto`. Mình chưa thử cấu hình này giữa hai máy thật nên đây là đề xuất, chưa chốt.

**Điểm dừng của Cấp 1.** Bạn hiểu đủ Cấp 1 khi tự trả lời được ba câu hỏi sau mà không cần nhìn lại: (1) Lệnh nào chuyển một thay đổi từ thư mục làm việc vào vùng chuẩn bị, và lệnh nào ghi nó vào lịch sử? (2) Vì sao lệnh `git push` của người đến sau bị từ chối, và bạn làm gì để đẩy được? (3) Một xung đột xảy ra khi nào, và bạn làm bốn việc nào để giải quyết nó? Bạn **không cần** hiểu bên trong của mã băm hay cách Git nén dữ liệu.

### Cấp 2: người quản lý kho

Các mục trong Cấp 2 mô tả những việc làm trên trang web của GitHub. Vì dự án chưa có tài khoản hay kho nào, các thao tác trên trang web đều được mô tả theo tài liệu của GitHub và đánh dấu *(chưa thực hành)*. Riêng các lệnh Git trong đó đã được chạy thật.

### 7.9. Tạo kho trên GitHub và mời thành viên

**Tài khoản.** Mỗi thành viên cần một tài khoản GitHub. Mình chưa kiểm tra xem các thành viên đã có tài khoản chưa. Tên và email dùng cho commit là cấu hình của Git trên từng máy, độc lập với tài khoản GitHub: mỗi người chạy `git config --global user.name "Tên"` và `git config --global user.email "email"` một lần. Máy bạn đã khai báo hai giá trị này. Email được ghi vào mọi commit, và nếu kho công khai thì ai cũng đọc được nó; GitHub có cho dùng một địa chỉ email đại diện để không lộ email thật *(chưa thực hành)*.

**Tạo kho.** Trên trang web của GitHub, bạn chọn tạo kho mới, đặt tên, rồi chọn kho là **công khai** (public) hay **riêng tư** (private). Nếu bạn định đẩy lên một kho đã có sẵn trên máy, hãy **không** tích chọn việc tạo sẵn `README`, `.gitignore` hay giấy phép trên GitHub. Lý do là các file đó sẽ tạo một commit đầu tiên trên GitHub mà kho trên máy bạn chưa có, nên lần `git push` đầu tiên sẽ bị từ chối giống Ví dụ 1 ở 7.6 *(chưa thực hành)*.

**Nối kho trên máy với GitHub.** Sau khi tạo kho trống, GitHub hiển thị địa chỉ của nó. Bạn chạy các lệnh sau trong thư mục dự án (các lệnh `init`, `add`, `commit`, `remote add` và `push -u` đã chạy thật ở 7.3 và 7.5, chỉ thay địa chỉ):

```text
git init -b main
git add -A
git commit -m "Khoi tao du an"
git remote add origin https://github.com/<tai-khoan>/<ten-kho>.git
git push -u origin main
```

Hãy tạo `.gitignore` và `.gitattributes` (7.8) **trước** lệnh `git add -A` đầu tiên.

**Đăng nhập khi push.** Máy bạn đã bật Git Credential Manager (`credential.helper=manager`) và nó đã lưu sẵn một tài khoản GitHub (đã kiểm tra). Khi dùng địa chỉ HTTPS, nếu mã truy cập đã lưu còn hiệu lực thì `git push` chạy thẳng, còn nếu không thì lần `push` đó mở trình duyệt để bạn đăng nhập GitHub một lần rồi nhớ cho các lần sau. Mình chưa biết mã đã lưu còn hiệu lực hay không *(chưa thực hành)*; bạn không cần đăng nhập trước. Cách thứ hai là SSH: máy bạn có OpenSSH 10.0 nhưng thư mục `~/.ssh` hiện chưa có khóa nào, nên bạn cần tạo khóa bằng `ssh-keygen -t ed25519` rồi thêm khóa công khai vào phần cài đặt tài khoản GitHub *(chưa thực hành)*. Với Windows, cách HTTPS cộng Git Credential Manager ít bước hơn, nên mình đề xuất cách này.

**Quyền của thành viên.** Tài liệu của GitHub nêu rõ: một kho thuộc tài khoản cá nhân chỉ có hai mức quyền, là chủ kho và cộng tác viên (collaborator). Cộng tác viên đọc được và đẩy được lên kho. Trong kho riêng tư của tài khoản cá nhân, chủ kho **chỉ** cấp được quyền ghi và không thể cấp quyền chỉ đọc (theo trang tài liệu "Permission levels for a personal account repository" của GitHub mà mình đã tra trong phiên này). Các mức quyền chi tiết hơn (Read, Triage, Write, Maintain, Admin) thuộc về kho của một **tổ chức** (organization) trên GitHub; kết quả tra cứu của mình chỉ xác nhận rằng kho cá nhân chỉ có hai mức, còn danh sách năm mức của tổ chức là hiểu biết của mình, chưa kiểm tra lại. Với dự án này, hai lựa chọn là: một kho đặt dưới tài khoản của một người và mời các thành viên làm cộng tác viên, hoặc tạo một tổ chức và đặt kho dưới đó. Mình chưa thực hành cả hai và chưa kiểm tra giới hạn của gói miễn phí cho tổ chức.

**Mời cộng tác viên.** Trong phần cài đặt của kho có mục quản lý cộng tác viên. Chủ kho nhập tên tài khoản hoặc email của từng người để gửi lời mời, và người được mời phải chấp nhận thì mới có quyền *(chưa thực hành)*.

**Công khai hay riêng tư.** Kho công khai cho phép bất kỳ ai xem và `clone` mã, còn kho riêng tư chỉ cho người được mời. Sự khác biệt ảnh hưởng tới hai điều khác. Thứ nhất, theo tài liệu của GitHub, việc dùng GitHub Actions với máy chạy tiêu chuẩn của GitHub là miễn phí cho kho công khai, còn kho riêng tư có hạn mức theo gói (xem 7.16). Thứ hai, tính năng bảo vệ nhánh (7.11) có trên kho công khai ở gói Free, và có trên cả kho riêng tư ở các gói trả phí như Pro và Team. GitHub Student Developer Pack cho sinh viên đã xác minh dùng gói Pro miễn phí trong thời gian còn đi học, với điều kiện sinh viên từ 13 tuổi trở lên, đang theo một chương trình cấp bằng hoặc chứng chỉ, và có email của trường hoặc giấy tờ chứng minh đang học (nguồn: [GitHub Student Developer Pack](https://github.blog/developer-skills/career-growth/get-over-100k-worth-of-tools-with-the-github-student-developer-pack/)). Câu hỏi "giảng viên có yêu cầu mã phải riêng tư hay phải công khai không" đang thuộc mục 2 (những điều chưa biết), vì nó quyết định lựa chọn này.

**Theo dõi đóng góp.** Git ghi tác giả của từng commit và từng dòng. Lệnh `git shortlog -sn` đếm số commit theo người; thí nghiệm với ba commit của Phuc và một của An cho ra `4 Phuc` và `1 An`. Lệnh `git blame` cho biết mỗi dòng của một file do ai sửa lần cuối, ví dụ `64c8f130 (Phuc 2026-10-08 5)     int vi_tri_tot_nhat = 0;`. Hãy hiểu đây chỉ là số commit và số dòng, không đo được chất lượng đóng góp. Thông tin này chỉ có ích khi mỗi người commit bằng đúng tên và email của mình.

### 7.10. Pull request và review

Một **pull request** (viết tắt là PR) là một yêu cầu trên GitHub để gộp một nhánh vào một nhánh khác, thường là vào `main`. Mỗi PR có một trang riêng hiển thị các thay đổi, cho phép mọi người thảo luận, cho phép người khác xem xét (review) trước khi gộp, và hiển thị kết quả kiểm tra tự động nếu có. Pull request không phải là tính năng của Git mà là của GitHub, nên mục này gồm các thao tác trên trang web *(chưa thực hành)*; các kiểu gộp mà nó dùng thì đã được mô phỏng thật bằng lệnh Git ở dưới.

**Vòng đời của một PR.**

| Bước | Ai làm | Việc làm |
| --- | --- | --- |
| 1 | Tác giả | Làm trên nhánh riêng và `git push -u origin <nhánh>` (7.7). Sau lần đẩy, GitHub thường hiển thị nút để tạo PR cho nhánh vừa đẩy |
| 2 | Tác giả | Điền tiêu đề và mô tả: đã sửa gì, vì sao, đã kiểm tra thế nào. Chọn người xem xét |
| 3 | Người xem xét | Mở thẻ hiển thị các file thay đổi, đọc từng dòng, bình luận vào dòng cụ thể. Kết thúc bằng một trong ba lựa chọn: chấp thuận, yêu cầu sửa, hoặc chỉ bình luận |
| 4 | Tác giả | Nếu được yêu cầu sửa thì commit thêm vào **cùng nhánh** rồi `git push`; PR tự cập nhật theo nhánh |
| 5 | Một người có quyền | Bấm gộp, chọn kiểu gộp (xem dưới) |
| 6 | Tác giả | Xóa nhánh đã gộp (nút trên GitHub và `git branch -d` ở máy, 7.7) |

Mô tả PR có thể chứa cụm như `Fixes #12`. Theo hiểu biết của mình về GitHub (chưa kiểm tra lại trong phiên này), khi PR chứa cụm này được gộp vào nhánh mặc định thì issue số 12 tự đóng *(chưa thực hành)*.

**PR có xung đột.** Nếu `main` đã thay đổi cùng chỗ với nhánh của bạn, GitHub báo PR có xung đột. Bạn xử lý ngay trên máy theo đúng cách ở 7.6: chuyển sang nhánh của bạn, gộp `origin/main` vào (hoặc rebase, xem 7.14), sửa xung đột, `add`, `commit` và `push`. PR tự cập nhật.

**Ba kiểu gộp.** GitHub cho chọn ba kiểu gộp một PR có ba commit, và mỗi kiểu để lại một lịch sử khác nhau trên `main`. Mình đã mô phỏng cả ba bằng lệnh Git trên cùng một tình huống: nhánh `tinh-nang` có ba commit, trong khi `main` đã có thêm một commit khác từ lúc rẽ nhánh.

*Kiểu 1: tạo commit gộp (`git merge --no-ff`).* Lịch sử giữ nguyên ba commit của nhánh và thêm một commit gộp:

```text
*   05d7a92 Merge pull request: tinh-nang
|\
| * 532cd84 tinh-nang: buoc 3
| * 3c29d22 tinh-nang: buoc 2
| * d3eb71a tinh-nang: buoc 1
* | 5a4a3a8 main: sua solver
|/
* 8e3d8e5 Doi ten bien tot_nhat thanh vi_tri_tot_nhat
```

*Kiểu 2: gộp nén (`git merge --squash` rồi commit).* Ba commit được nén thành **một** commit mới trên `main`, và ba commit gốc không đi vào `main`:

```text
* c0ee598 tinh-nang (gop 3 commit thanh 1)
* 352066a main: sua solver
* 86a6de8 Doi ten bien tot_nhat thanh vi_tri_tot_nhat
```

*Kiểu 3: rebase rồi gộp.* Ba commit được phát lại lên đầu `main` với mã băm mới, và lịch sử thẳng:

```text
* 7752774 tinh-nang: buoc 3
* 64be9f6 tinh-nang: buoc 2
* 9bc9b3e tinh-nang: buoc 1
* edc74f9 main: sua solver
* 8a422ac Doi ten bien tot_nhat thanh vi_tri_tot_nhat
```

| | Commit gộp | Gộp nén | Rebase rồi gộp |
| --- | --- | --- | --- |
| Tên nút trên GitHub | Create a merge commit | Squash and merge | Rebase and merge |
| Số commit đi vào `main` | 3 cộng 1 commit gộp | 1 | 3 |
| Còn thấy từng commit của người làm | Có | Không | Có, nhưng mã băm đổi |
| Hình dạng lịch sử | Có chỗ rẽ nhánh | Thẳng, ngắn nhất | Thẳng |

Việc chọn kiểu nào là **quyết định của nhóm, chưa chốt**. Gộp nén cho lịch sử ngắn nhất và mỗi PR thành một dòng, nhưng làm mất từng commit nhỏ của người làm. Hai kiểu còn lại giữ từng commit, hữu ích khi `bisect` (7.15) cần khoanh vùng nhỏ, hoặc khi nhóm muốn đếm đóng góp theo commit.

### 7.11. Bảo vệ nhánh `main`, issues và phân việc

**Bảo vệ nhánh.** Mặc định, người có quyền ghi có thể `push` thẳng lên `main`, bỏ qua mọi bước xem xét. Một **quy tắc bảo vệ nhánh** (branch protection rule) ngăn điều đó. Theo tài liệu của GitHub, một quy tắc có thể yêu cầu: gộp qua pull request, có số lượng chấp thuận nhất định, các kiểm tra tự động phải đạt, các cuộc thảo luận trong PR phải được giải quyết, commit phải được ký, lịch sử phải thẳng; và có thể cấm đẩy ép (force push) và cấm xóa nhánh (nguồn: [About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)). GitHub còn có một cơ chế mới hơn gọi là **ruleset**, cho phép áp dụng nhiều bộ quy tắc cùng lúc cho một nhánh và bật tắt chúng mà không phải xóa (nguồn: [About rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)).

**Gói dịch vụ quyết định có dùng được hay không.** Tài liệu GitHub ghi rằng bảo vệ nhánh có trên kho công khai ở gói Free, và có trên cả kho công khai lẫn kho riêng tư ở các gói GitHub Pro, Team và Enterprise. Trang "About rulesets" mô tả ruleset cho khách hàng của gói Team và Enterprise; mình **chưa xác nhận** ruleset có dùng được trên kho của một tài khoản cá nhân gói Free hay không. Vì vậy, nếu kho là riêng tư và tài khoản chủ kho là gói Free thì rất có thể không bật được bảo vệ nhánh, và nhóm sẽ phải dựa vào thỏa thuận: không ai `push` thẳng lên `main`, mọi thay đổi đi qua PR. Cách khác là đặt kho ở chế độ công khai, hoặc dùng gói Pro qua Student Developer Pack (7.9). Cả ba hướng đều chưa thực hành.

**Cấu hình bảo vệ đề xuất, nếu có thể bật (đề xuất, chưa chốt):** yêu cầu gộp qua pull request; yêu cầu ít nhất một chấp thuận từ người khác tác giả; yêu cầu kiểm tra tự động đạt (khi đã có Actions, 7.16); cấm đẩy ép và cấm xóa nhánh `main`.

**Issues.** Một **issue** là một mục trong danh sách việc của kho, có tiêu đề, mô tả, người được giao, nhãn và hạn mốc. Issue dùng để ghi lại việc cần làm hoặc lỗi cần sửa, để nhóm thấy việc nào chưa ai nhận. Mỗi issue có một số, ví dụ `#12`, và có thể được nhắc trong commit hay PR. GitHub cũng có bảng Projects để xếp issue theo cột như "cần làm", "đang làm", "xong" *(chưa thực hành)*. Việc phân công từng người làm gì là quyết định riêng của bạn, nên mục này chỉ nêu công cụ, không đề xuất cách chia.

**Chủ sở hữu theo đường dẫn (CODEOWNERS).** Đây là một file trong kho ghi rằng thư mục nào thuộc về ai. Khi một PR sửa file thuộc đường dẫn đó, GitHub tự đề nghị người sở hữu xem xét, và nếu bật tùy chọn yêu cầu xem xét của chủ sở hữu trong quy tắc bảo vệ thì PR không gộp được khi thiếu họ. Mô tả này là hiểu biết của mình về GitHub, chưa kiểm tra lại trong phiên này *(chưa thực hành)*. Nó chỉ có ích khi nhóm đã chia thư mục theo người.

### 7.12. Cấu trúc kho đề xuất cho dự án

Mục "cấu trúc thư mục" của dự án chưa được bàn (mục 8). Phần này chỉ trình bày một đề xuất dựa trên những gì đã học ở các thí nghiệm, để bạn có cái so sánh khi bàn. **Cập nhật 2026-10-18:** vì engine nay viết bằng Python, đề xuất chi tiết và khớp sơ đồ UML nằm ở [walkthrough-bat-dau-ke-hoach.md mục 5](walkthrough-bat-dau-ke-hoach.md#5-gợi-ý-kiến-trúc-tệp-và-thư-mục-engine-và-giao-diện-đều-bằng-python); cây dưới đây (có `engine/` C++) chỉ còn đúng cho phương án lai.

```text
.
├── README.md        cách build, cách chạy, địa chỉ ba kho tham khảo, phiên bản Python cần dùng
├── .gitignore       build/, *.pyd, *.obj, __pycache__/, reference/
├── .gitattributes   quy tắc kết thúc dòng (7.8)
├── engine/          mã C++ và CMakeLists.txt (mục 4)
├── gui/             mã Python của giao diện
├── tests/           bộ kiểm tra lời giải độc lập
├── docs/            walkthrough, báo cáo
└── data/            chỉ các tập đề nhỏ
```

Lý do cho từng quyết định. Chia thư mục theo mảng việc làm giảm xung đột, vì các thí nghiệm ở 7.6 cho thấy hai người sửa hai file khác nhau thì Git tự gộp. Thư mục `reference/` và các file build bị loại bởi `.gitignore` (7.8). `README.md` cần ghi **phiên bản Python**, vì tên file `.pyd` chứa thẻ phiên bản (`cp313` nghĩa là Python 3.13), nên một module build cho Python 3.13 không dùng được với phiên bản Python khác (đây là suy luận từ cách đặt tên của Python; mình chưa thử chạy module `cp313` trên Python khác). Cuối cùng, vì mỗi máy build riêng (mục 4, phần A, Điều 7), `README.md` nên chứa đúng các lệnh cấu hình và build đó.

**Điểm dừng của Cấp 2.** Bạn hiểu đủ Cấp 2 khi trả lời được: (1) Vì sao nên tạo kho trống trên GitHub rồi mới đẩy kho trên máy lên, thay vì tạo sẵn `README` trên GitHub? (2) Ba kiểu gộp pull request khác nhau ở chỗ nào trong lịch sử của `main`? (3) Bảo vệ nhánh phụ thuộc vào những yếu tố nào, và nếu không bật được thì nhóm thay bằng gì? Bạn **không cần** thuộc các tùy chọn trên trang cài đặt của GitHub; chúng thay đổi theo thời gian, nên hãy đọc tài liệu hiện hành khi cấu hình.

### Cấp 3: nâng cao (tùy chọn)

Cấp 3 không cần để làm dự án. Các mục dưới đây là công cụ để xử lý tình huống khó hoặc để tự động hóa. Mỗi mục nêu rõ khi nào cần dùng, để bạn biết nên tra mục nào khi gặp tình huống đó.

### 7.13. Hoàn tác và cứu dữ liệu

Mục này dành cho lúc bạn muốn bỏ hoặc sửa thứ đã làm. Trước hết cần hai khái niệm. `HEAD` là tên chỉ commit hiện tại, và `HEAD~1` là commit đứng ngay trước nó (một bước theo chuỗi `parent`). Bảng sau tổng hợp các lệnh, mỗi dòng đều đã chạy thật:

| Tình huống | Lệnh | Kết quả thật | Dữ liệu có mất không |
| --- | --- | --- | --- |
| Bỏ các thay đổi chưa commit của một file | `git restore solver.cpp` | `git status --short` từ ` M solver.cpp` thành không in gì | **Có**: các thay đổi chưa commit không lấy lại được bằng Git |
| Cất tạm việc đang làm dở để chuyển sang việc khác | `git stash push -m "dang thu y tuong A"` | Thư mục sạch; `git stash list` in `stash@{0}: On main: dang thu y tuong A`; `git stash pop` đưa thay đổi trở lại | Không |
| Lùi một commit, giữ thay đổi **trong vùng chuẩn bị** | `git reset --soft HEAD~1` | `git log` mất commit cuối; `git status --short` in `M  solver.cpp` | Không |
| Lùi một commit, giữ thay đổi **trong thư mục làm việc** | `git reset --mixed HEAD~1` (mặc định) | `git status --short` in ` M solver.cpp`; dòng `// c3` vẫn còn trong file | Không |
| Lùi một commit và **bỏ luôn** thay đổi | `git reset --hard HEAD~1` | In `HEAD is now at b3d5229 commit 2`; file mất dòng `// c3` | Có với thay đổi chưa commit; commit thì cứu được bằng `reflog` |
| Lấy lại commit vừa mất | `git reflog` rồi `git reset --hard <mã băm>` | `reflog` in `e259dec HEAD@{1}: commit: commit 3 (lai)`; sau `reset --hard e259dec`, `git log` có lại commit đó | Không |
| Tạo commit mới để **đảo ngược** một commit cũ | `git revert --no-edit HEAD` | In `[main 21020f3] Revert "commit 3 (lai)"` | Không |
| Sửa dòng mô tả hoặc thêm file quên vào commit **cuối cùng** | `git commit --amend` | Mã băm đổi: `365b6ed` thành `7b95bf6`, rồi thành `fa68ad7` sau khi thêm `quen.txt` | Không |

Có ba điều cần hiểu rõ.

**Điều thứ nhất: `reset` ba kiểu khác nhau ở chỗ giữ lại cái gì.** Cả ba đều dời nhánh hiện tại lùi về một commit cũ hơn. `--soft` giữ lại thay đổi ở vùng chuẩn bị, `--mixed` giữ ở thư mục làm việc nhưng bỏ khỏi vùng chuẩn bị, `--hard` bỏ cả hai. Ví dụ thí nghiệm có ba commit `commit 1`, `commit 2`, `commit 3` mỗi commit thêm một dòng ghi chú vào `solver.cpp`; sau `--hard HEAD~1` dòng cuối của file là `// c2`.

**Điều thứ hai: `reflog` là nhật ký di chuyển của `HEAD` trên máy của bạn.** Nó ghi mọi lần `HEAD` đổi chỗ, nên sau khi lỡ `reset --hard` bạn vẫn tìm được mã băm của commit đã mất. `reflog` chỉ nằm trên máy bạn, không được đẩy lên GitHub, và không ghi những thay đổi chưa từng được commit. Bạn không nên trông chờ nó giữ dữ liệu mãi mãi; mình chưa kiểm tra thời hạn lưu mặc định.

**Điều thứ ba: `revert` an toàn hơn `reset` khi commit đã được đẩy lên.** `reset` làm lịch sử của bạn khác với lịch sử của người khác, nên lần `push` sau sẽ bị từ chối hoặc phải đẩy ép (7.14). `revert` chỉ **thêm** một commit mới, nên lịch sử chỉ dài ra và người khác `pull` được bình thường. Lưu ý `revert` cũng có thể xung đột: khi mình thử đảo ngược một commit nằm giữa hai commit cùng sửa dòng cuối file, Git in `CONFLICT (content): Merge conflict in solver.cpp` và `error: could not revert b3d5229... commit 2`. Lệnh `git revert --abort` hủy nó.

**Quy tắc chọn lệnh.** Việc chưa đẩy lên: `reset` hoặc `amend` đều dùng được. Việc đã đẩy lên và người khác có thể đã lấy về: dùng `revert`.

### 7.14. Rebase và đẩy ép

**Rebase** là thao tác lấy các commit của nhánh bạn và **phát lại** chúng lên đầu của một nhánh khác, như thể bạn bắt đầu công việc từ commit mới nhất của nhánh đó. Kết quả là lịch sử thẳng, không có commit gộp.

**Ví dụ: `git pull --rebase`.** Ví dụ này dùng lại tình huống Ví dụ 1 ở 7.6: Phuc có commit `f7e90a5 solver: front()` trên máy, còn An đã đẩy commit `a7d893c bitops: ghi chu` lên trước. Phuc chạy `git pull --rebase` và Git in `Rebasing (1/1)` rồi `Successfully rebased and updated refs/heads/main.` Lịch sử khi đó là một đường thẳng, không có commit gộp:

```text
* 52c1b42 solver: front()
* a7d893c bitops: ghi chu
* a81eb28 Doi ten bien tot_nhat thanh vi_tri_tot_nhat
* 28ec806 Khoi tao engine mau: bitops, solver, bindings
```

Commit của Phuc trước đó là `f7e90a5`, bây giờ là `52c1b42`: nội dung thay đổi như cũ nhưng mã băm đã khác. Lý do là mã băm của một commit được tính từ cả commit đứng trước nó (dòng `parent`), và commit `parent` đã đổi, nên commit này thành một commit mới.

**Ví dụ: đẩy lại một nhánh sau khi rebase.** Ví dụ này cho thấy vì sao rebase nhánh đã đẩy cần đẩy ép. Phuc đã đẩy nhánh `tinh-nang` có commit `5b004e9`, sau đó rebase nó lên `main` mới, khiến commit đổi thành `1174715`. Lệnh `git push origin tinh-nang` bị từ chối với `! [rejected] tinh-nang -> tinh-nang (non-fast-forward)`, vì `5b004e9` trên kho từ xa không phải tổ tiên của `1174715`. Lệnh `git push --force-with-lease origin tinh-nang` thành công và in `+ 5b004e9...1174715 tinh-nang -> tinh-nang (forced update)`, nghĩa là kho từ xa bị ghi đè bằng lịch sử mới. Tham số `--force-with-lease` chỉ đẩy ép khi nhánh trên kho từ xa vẫn đúng như lần cuối bạn thấy, và dừng lại nếu có người khác vừa đẩy thêm commit mà bạn chưa lấy về. Lệnh `--force` thuần không kiểm tra điều đó, nên có thể xóa mất commit của người khác.

**Quy tắc.** Chỉ rebase các commit **chưa ai khác dùng**, nghĩa là nhánh riêng của bạn. Đừng rebase `main` hay nhánh mà người khác đang làm trên đó. Khi không chắc, dùng gộp bình thường (7.6), vì nó không bao giờ viết lại commit đã có.

| | Gộp (merge) | Rebase |
| --- | --- | --- |
| Hình dạng lịch sử | Có chỗ rẽ nhánh và commit gộp | Thẳng |
| Mã băm của commit đã có | Giữ nguyên | Đổi |
| Cần đẩy ép nếu nhánh đã đẩy | Không | Có |
| Khi xung đột | Giải quyết một lần cho cả lần gộp | Có thể phải giải quyết lại ở từng commit được phát lại |

### 7.15. Cherry-pick, tag và bisect

**Cherry-pick** sao chép **đúng một commit** từ nhánh khác sang nhánh hiện tại, không kéo theo các commit trước nó. Ví dụ này cho thấy một thay đổi tách khỏi nhánh thử nghiệm. Nhánh `thu-nghiem` có hai commit riêng: `e46b9e1 y tuong B: them file ghi chu` và `281e6a5 solver: doi ten bien so_it_nhat`. Phuc ở `main` chạy `git cherry-pick 281e6a5`, và Git in `[main 9b9d05a] solver: doi ten bien so_it_nhat`. Commit được sao chép với mã băm mới `9b9d05a`, còn file `y_tuong_b.txt` của commit đầu **không** theo sang (`ls` báo không tìm thấy). Cherry-pick dùng khi bạn cần một sửa lỗi nhỏ từ một nhánh đang dở mà không muốn lấy cả nhánh.

**Tag** là một cái tên cố định gắn vào một commit, dùng để đánh dấu phiên bản quan trọng, ví dụ bản nộp bài. Khác với nhánh, tag không tự dời đi khi có commit mới. Lệnh `git tag -a v0.1 -m "Ban dau tien chay duoc"` tạo tag, và `git log --oneline --decorate` in `9b9d05a (HEAD -> main, tag: v0.1) solver: doi ten bien so_it_nhat`. Mặc định `git push` không đẩy tag; muốn đẩy một tag thì chạy `git push origin v0.1` (mình chưa chạy lệnh này thật). Trên GitHub có tính năng Releases gắn tag với tệp đính kèm, ví dụ file `.pyd` đã build hay bản PDF báo cáo *(chưa thực hành)*.

**Bisect** là cách tìm ra commit đầu tiên gây ra một lỗi, bằng tìm kiếm nhị phân trên lịch sử: mỗi lần kiểm tra, Git chuyển thư mục làm việc tới commit ở giữa đoạn còn nghi ngờ, rồi bạn (hoặc một script) báo commit đó tốt hay xấu, và đoạn nghi ngờ giảm một nửa. **Ví dụ thật:** kho thí nghiệm có 9 commit, trong đó commit 5 đổi giá trị `so_buoc=100` trong file `cau_hinh.txt` thành `so_buoc=900`. Script `kiem_tra.sh` thoát với mã 0 nếu `so_buoc` không lớn hơn 500, và thoát với mã khác 0 nếu lớn hơn. Lệnh sau chỉ rõ commit xấu (`HEAD`) và commit tốt (commit đầu tiên) rồi để Git tự chạy script:

```text
git bisect start HEAD <ma-bam-commit-dau>
git bisect run sh kiem_tra.sh
```

Git chạy script đúng **hai lần** (chuyển tới `commit 4`, rồi `commit 5`) và kết luận `6edecfda1e07... is the first bad commit` với dòng mô tả `commit 5`. Sau đó `git bisect reset` đưa thư mục về nhánh cũ. Số lần kiểm tra tăng theo logarit của số commit, nên một lịch sử 1.000 commit cần khoảng 10 lần.

Bisect hợp với nguyên tắc hiệu năng của dự án (mục 4): khi engine đã tồn tại, script kiểm tra có thể giải một bộ đề cố định và thoát với mã khác 0 nếu thời gian giải vượt một ngưỡng. Khi đó `bisect` chỉ ra commit làm engine chậm đi. Mình chưa thử trên engine thật vì chưa có engine; thí nghiệm ở trên chỉ chứng minh cơ chế.

### 7.16. GitHub Actions: kiểm tra tự động

**GitHub Actions** là tính năng cho phép GitHub tự chạy các lệnh mỗi khi có một sự kiện trên kho, ví dụ có người `push` hoặc mở pull request. Một **workflow** là một file văn bản định dạng YAML đặt trong thư mục `.github/workflows/` của kho, mô tả sự kiện nào kích hoạt nó, và các **job** gồm những bước nào. Mỗi job chạy trên một **runner**, là một máy do GitHub cung cấp. Với dự án này, workflow hữu ích nhất là build engine và chạy bộ kiểm tra lời giải mỗi khi có PR, để lỗi bị phát hiện trước khi gộp vào `main`.

**Ví dụ workflow.** Đoạn dưới đây đã được kiểm tra là YAML hợp lệ bằng trình phân tích của Python, nhưng **chưa được chạy trên GitHub**, và cũng chưa chạy trên Linux vì Docker trên máy bạn hiện không hoạt động:

```text
name: build-and-test
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - name: Cai cong cu
        run: python -m pip install pybind11 cmake ninja
      - name: Cau hinh
        run: cmake -S . -B build -G Ninja -DPYBIND11_FINDPYTHON=ON -Dpybind11_DIR="$(python -m pybind11 --cmakedir)" -DPython_EXECUTABLE="$(which python)"
      - name: Build
        run: cmake --build build
      - name: Kiem tra
        run: python tests/chay_kiem_tra.py
```

Ý nghĩa của từng phần: `on` nói workflow chạy khi có `push` lên `main` hoặc khi có pull request nhắm vào `main`. `runs-on: ubuntu-latest` chọn runner Linux. Mỗi mục `uses` dùng một bước dựng sẵn: `actions/checkout` lấy mã của kho về runner, và `actions/setup-python` cài Python. Các mục `run` chạy lệnh thường, và ba lệnh `cmake` giống các lệnh ở mục 4, phần A, Điều 7. Phiên bản `@v4` và `@v5` của hai bước dựng sẵn là phiên bản mình nhớ; bạn cần kiểm tra phiên bản hiện hành trên trang của từng action trước khi dùng. File `tests/chay_kiem_tra.py` chưa tồn tại, nó là chỗ giữ cho bộ kiểm tra sau này.

**Điều cần sửa để workflow chạy được trên Linux.** Khi chuẩn bị ví dụ này mình nhận ra khối liên kết tĩnh trong `CMakeLists.txt` ở mục 4, Điều 5, từng áp dụng cho mọi `g++`, kể cả `g++` trên Linux, nơi không cần và có thể gây lỗi. Mình đã sửa điều kiện thành `if(WIN32 AND CMAKE_CXX_COMPILER_ID STREQUAL "GNU")`, và đã kiểm tra trên máy bạn rằng build với `g++` trên Windows vẫn cho cờ `-shared -static -static-libgcc -static-libstdc++` và `import` vẫn đúng. Mình **chưa thử trên Linux**.

**Chi phí.** Theo tài liệu của GitHub, việc dùng Actions với runner tiêu chuẩn của GitHub là miễn phí trong kho công khai. Với kho riêng tư, mỗi tài khoản gói Free có 2.000 phút mỗi tháng và 500 MB lưu trữ, và các job chạy trên runner Windows tiêu thụ phút gấp 2 lần, macOS gấp 10 lần so với Linux (nguồn: [How use of GitHub Actions is measured](https://docs.github.com/en/billing/concepts/product-billing/github-actions)). Vì vậy workflow ở trên chọn Linux. Hệ quả: workflow này chỉ kiểm tra rằng mã **build được và qua bộ kiểm tra** trên Linux; nó không tạo ra file `.pyd` cho Windows để dùng.

**Liên hệ với bảo vệ nhánh.** Khi workflow đã chạy ổn, bạn có thể đặt nó làm kiểm tra bắt buộc trong quy tắc bảo vệ nhánh (7.11), để PR không gộp được khi build hoặc kiểm tra hỏng *(chưa thực hành)*.

### 7.17. Fork, submodule và Git LFS

Ba khái niệm này chỉ cần biết tên và việc chúng làm. Chúng không cần cho dự án.

- **Fork** là một bản sao của kho GitHub của người khác, nằm dưới tài khoản của bạn. Fork cho phép bạn đề xuất thay đổi cho kho mà bạn không có quyền ghi, bằng cách làm trên bản fork rồi mở pull request về kho gốc. Cách làm này dành cho dự án mã nguồn mở có người ngoài đóng góp. Khi mọi thành viên đã có quyền ghi vào một kho chung (7.9) thì không cần fork.
- **Submodule** là cách một kho chứa một kho khác, gắn vào một commit cố định của kho đó. Trong Bẫy 2 (7.8), mục có kiểu `160000` mà `git ls-files -s` cho thấy chính là cách Git ghi một kho lồng nhau; submodule là dạng có khai báo địa chỉ để người khác tải lại được. Người `clone` kho chứa submodule phải thêm một bước để lấy nội dung của nó *(chưa thực hành)*.
- **Git LFS** là cách để file lớn nằm ngoài lịch sử Git thông thường, trong khi kho chỉ giữ một file con trỏ nhỏ. Máy của bạn đã cấu hình bộ lọc `filter.lfs` trong `~/.gitconfig`. Mình chưa tìm hiểu hạn mức lưu trữ LFS của GitHub, nên không đề xuất dùng nó cho `data.zip`.

### 7.18. Sự cố thường gặp

Bảng sau liệt kê các triệu chứng, cột cuối ghi chỗ trong mục này đã mô tả hoặc đã chạy thật.

| Triệu chứng | Nguyên nhân | Cách xử lý | Đã chạy thật ở |
| --- | --- | --- | --- |
| `! [rejected] main -> main (fetch first)` khi `push` | Có người đã đẩy lên trước | `git fetch`, `git merge origin/main` (hoặc `git pull`), giải quyết xung đột nếu có, rồi `push` lại | 7.6, Ví dụ 1 |
| `CONFLICT (content): Merge conflict in <file>` | Hai bên sửa cùng một chỗ | Sửa file, bỏ ba dòng dấu hiệu, `add`, `commit`; hoặc `git merge --abort` để hủy | 7.6, Ví dụ 2 |
| Lỡ commit lên `main` (chưa `push`) mà đáng ra phải ở nhánh riêng | Quên chuyển nhánh trước khi commit | `git switch -c nhanh-moi` giữ commit trên nhánh mới, rồi `git branch -f main origin/main` đưa `main` về lại bản của kho từ xa | Thí nghiệm riêng: sau đó `main` ở `97f2991` và nhánh `phuc/viec-a` giữ `365b6ed` |
| `HEAD detached at 97f2991` | Chuyển tới một commit chứ không phải một nhánh | `git switch main` (hoặc `git switch -c <tên>` để giữ công việc) | Thí nghiệm riêng với `git switch --detach HEAD~1` |
| `warning: ... LF will be replaced by CRLF` | `core.autocrlf=true` trên Windows | Chỉ là cảnh báo. Dùng `.gitattributes` (7.8) để thống nhất | 7.8, Bẫy 4 |
| `warning: adding embedded git repository` | Thư mục trong kho có `.git` riêng | Đưa thư mục đó vào `.gitignore` (hoặc dùng submodule) | 7.8, Bẫy 2 |
| Đã commit một file lớn hoặc file chứa mật khẩu, khóa bí mật | Quên kiểm tra trước khi `add` | Xóa file trong commit mới là **chưa đủ**, vì lịch sử vẫn giữ nó (7.8, Bẫy 3). Với khóa hay mật khẩu, việc đầu tiên là thu hồi và đổi chúng ngay. Viết lại lịch sử là việc riêng, chưa bàn ở đây | 7.8, Bẫy 3 |
| Thay đổi trong `.gitignore` không có tác dụng với một file | File đã được theo dõi từ trước | `git rm -r --cached <đường dẫn>` rồi commit | 7.8, Bẫy 1 |

### 7.19. Những điều Phúc cần quyết định về Git và GitHub

**Đã chốt (2026-10-12):** dùng Git for Windows, gõ lệnh trong Git Bash, cho cả luyện tập lẫn dự án thật (xem 7.2). Mười quyết định còn lại, đã xuất hiện ở mục 7, chưa được chốt:

1. **Kho công khai hay riêng tư**, và liệu giảng viên có yêu cầu gì (liên quan mục 2).
2. **Kho dưới tài khoản cá nhân hay dưới một tổ chức** (7.9).
3. **Kiểu gộp pull request**: commit gộp, gộp nén hay rebase (7.10).
4. **Có bật bảo vệ nhánh không**, và nếu không bật được thì quy ước thay thế là gì (7.11).
5. **Cấu trúc thư mục của kho** (7.12), gắn với mục "cấu trúc thư mục" chưa bàn.
6. **Có dùng GitHub Actions không** (7.16).
7. **Ai xem xét pull request của ai**, và mỗi PR cần mấy chấp thuận.
8. **Quy ước đặt tên nhánh và dòng mô tả commit** (7.3, 7.4).
9. **`reference/` và `data.zip`** không đưa vào kho, như đề xuất ở 7.8, hay cách khác.
10. **Phiên bản Python chung của nhóm** (7.12).

**Điểm dừng của Cấp 3.** Bạn hiểu đủ Cấp 3 khi biết tên và công dụng của từng công cụ để tra khi cần: `reset`, `revert` và `reflog` để hoàn tác (7.13), rebase cùng `--force-with-lease` (7.14), `cherry-pick`, tag và `bisect` (7.15), và Actions (7.16). Bạn **không cần** nhớ cú pháp; mục 7.18 là bảng tra theo triệu chứng.

---

## 8. Trạng thái

**Đã chốt:** đề tài, mô hình đồ thị, công nghệ (C++ cho engine, Python cho giao diện, pybind11 để nối, trình biên dịch `g++`, công cụ build CMake và Ninja, Git for Windows gõ trong Git Bash cho luyện tập và dự án thật), dùng `py` thay cho `python`, nguyên tắc hiệu năng cho engine, **hướng làm là A và B ở mục 5.8.3** (trong `walkthrough-thuat-toan.md`; quay lui chính xác với DSATUR, và tô màu tham lam không quay lui làm mốc so sánh).

**Đã chốt về build (2026-10-08):** trình biên dịch là `g++` của MSYS2, liên kết tĩnh thư viện chạy; chỉ `bindings.cpp` include pybind11. MSVC là phương án thay thế (phần A2). **Công cụ build:** CMake và Ninja (Phúc chọn 2026-10-08); `mingw32-make` với `Makefile` giữ làm tham khảo (phần A, Điều 4 và Điều 6). **Chưa đo:** hiệu năng của `g++` so với MSVC trên engine thật, `-O2` so với `-O3`, và tác động của việc tách nhiều file lên tốc độ.

**Đã tìm hiểu:** các kiểu thuật toán giải Sudoku và chi tiết từng bước (mục 5, nằm trong `walkthrough-thuat-toan.md`); ba solver mã nguồn mở nhanh nhất (mục 6). Các số đo trong mục 5 và 6.1 đã được đối chiếu trực tiếp với `reference/tdoku/docs/sudoku.md`. Số đo của JCZSolve và FSSS2 lấy từ cùng bài viết đó; chưa tự chạy lại. Mục 7 ghi cách làm việc chung bằng Git và GitHub: các lệnh Git đã chạy thật trên Git 2.51.0 của máy Phúc, còn các tính năng trên trang web GitHub chưa thực hành (mỗi chỗ được đánh dấu).

**Giấy phép:** Tdoku BSD-2 (được dùng lại nếu giữ thông báo bản quyền), FSSS2 chưa khai báo giấy phép (chỉ đọc), Rust sudoku AGPL-3.0 (chỉ đọc). `reference/tdoku/data.zip` (70 MB) chứa các tập đề dùng cho benchmark, có thể hữu ích cho thực nghiệm; **chưa kiểm tra giấy phép của từng tập đề**.

**Câu hỏi đang mở:** đồ án bắt buộc so sánh quay lui thông thường với quay lui DSATUR, còn engine cần nhanh nhất có thể. Hai mục tiêu cùng tồn tại được nếu cả hai cách giải đều dùng bitmask (5.1, 5.2). Chưa quyết định có thêm **một chế độ giải nhanh kiểu Tdoku hoặc JCZSolve** (6.1, 6.3) bên cạnh hai cách giải bắt buộc hay không.

**Chưa chốt về Git và GitHub:** danh sách mười quyết định ở mục 7.19 (kho công khai hay riêng tư, tài khoản cá nhân hay tổ chức, kiểu gộp pull request, bảo vệ nhánh, cấu trúc kho, Actions, người xem xét, quy ước đặt tên, xử lý `reference/` và `data.zip`, phiên bản Python chung). Kho của dự án đã được tạo (công khai, tài khoản cá nhân); Phúc cho biết đã bật bảo vệ nhánh `main` (chủ kho được miễn); chưa kiểm chứng bằng một thử nghiệm đẩy thẳng lên `main` của cộng tác viên.

**Đã bàn hoặc đã có tài liệu riêng:** cấu trúc thư mục và thứ tự tạo tệp (`walkthrough-bat-dau-ke-hoach.md`), thiết kế engine và UML (`walkthrough-thiet-ke-engine.md`), kiểm tra/đọc đề/thực nghiệm (`walkthrough-support.md`), dữ liệu và cách đo (`walkthrough-benchmark.md`), giao diện (`walkthrough-gui.md`), báo cáo (`walkthrough-bao-cao.md`).

**Yêu cầu hiện tại của Phúc (2026-12-04):** engine Python đã chạy được phần nền và hai bộ giải; tiếp theo là `support`, sau đó GUI và báo cáo. Trang Google Doc báo cáo đã có sườn 5 chương; xem `walkthrough-bao-cao.md`.
