# Walkthrough: Đồng bộ giao diện PySide6 vào dự án

Cập nhật: 2026-12-20 (tái cấu trúc lớn giao diện: QSS tập trung `theme.qss`, bố cục thẻ ba cột, công tắc SVG rõ ràng, bỏ nền pastel theo từng chữ số và đổi bảng màu theo trạng thái; thêm làm nổi ứng viên trùng số và bấm lại để tắt tô sáng; bảng thống kê chuyển ra cửa sổ nhỏ riêng; thay toàn bộ hộp thoại mặc định bằng `ThongBaoDialog` và thêm biểu tượng ứng dụng). Trạng thái: **đã kéo commit `776ed41` (“Add Sudoku GUI”), đã sửa mục 3.1 trong Google Doc, đã đồng bộ dữ liệu UML, đã sửa nhóm lỗi giao diện 1–7, đã tái cấu trúc giao diện và đã chạy thử lại.**

Tài liệu này ghi lại đợt chỉnh sửa khi bạn của bạn thêm gói `gui/`, đồng thời là hướng dẫn chạy **chương trình chính** (`gui/main.py`) để dùng cho báo cáo và demo. Bản thiết kế ban đầu vẫn nằm ở `Walkthrough/walkthrough-gui.md`; khi hai tài liệu khác nhau thì bản thực tế trong `gui/` và tài liệu này đúng hơn.

## 1. Đợt kéo về đã thay đổi gì

Lệnh đã chạy:

```powershell
git fetch origin
git pull --ff-only origin main
```

Kết quả: fast-forward `c25c499` → `776ed41` (tác giả Thanh Phương, 2026-12-16), không xung đột. Thay đổi cục bộ đang có ở `Walkthrough/walkthrough-bao-cao.md` được giữ nguyên.

| Tệp | Thay đổi |
|---|---|
| `gui/__init__.py` | Tệp rỗng, đánh dấu gói Python |
| `gui/main.py` | `MainWindow`, điểm chạy chương trình (`if __name__ == "__main__"`) |
| `gui/board_view.py` | `BoardView`: vẽ bàn cờ 9×9 và xử lý chuột, phím |
| `gui/control_panel.py` | `ControlPanel`: ô nhập đề, chọn thuật toán/độ khó, các nút điều khiển |
| `gui/number_pad.py` | `NumberPad`: bảng số 1–9 và nút xóa |
| `gui/stats_panel.py` | `StatsPanel`: bảng thống kê bộ giải |
| `.gitignore` | Thêm `!gui/` và `!gui/**/*.py` để theo dõi mã giao diện |

Không có tệp Markdown nào trong `Walkthrough/` được thêm bởi commit này.

## 2. Trạng thái mới của gói `gui`

Trước đây báo cáo ghi “Gói giao diện là phần dự kiến, chưa cài đặt”. Nay gói `gui` đã có mã thật và là gói thứ sáu của dự án.

### 2.1. Các lớp thực tế

| Lớp | Kế thừa | Vai trò |
|---|---|---|
| `MainWindow` | `QMainWindow` | Cửa sổ chính; ghép các widget, nối nút bấm với engine, giữ bộ giải và timer |
| `BoardView` | `QWidget` | Tự vẽ bàn cờ bằng `QPainter`, chọn ô, nhập/xóa số, tô đỏ ô trùng |
| `ControlPanel` | `QScrollArea` | Ô nhập đề, nút New Game/Nhập đề, chọn độ khó, chọn thuật toán, các nút quá trình giải |
| `NumberPad` | `QWidget` | Lưới 3×3 các nút số 1–9 và nút “Xóa số” |
| `StatsPanel` | `QWidget` | Hiển thị trạng thái và các bộ đếm trong cửa sổ thống kê riêng |
| `ThongBaoDialog` | `QDialog` | Hộp thoại thông báo đồng bộ QSS cho các loại info/success/warning/error, thay toàn bộ `QMessageBox` mặc định |

### 2.2. Phụ thuộc thực tế của gói `gui`

Các tệp trong `gui/` chỉ import PySide6 và các phần của engine như sau:

- `gui/main.py` import:
  - `sudoku_engine.support.puzzle_bank.PuzzleBank`
  - `sudoku_engine.support.solver_factory.SolverFactory`, `SolverKind`
  - `sudoku_engine.support.puzzle_generator.PuzzleGenerator`, `Difficulty`
  - `sudoku_engine.model.puzzle.Puzzle`
  - `sudoku_engine.results.solve_result.SolveLimits`, `SolveStatus`
- `gui/control_panel.py` import thêm `sudoku_engine.search.vertex_selector.TieBreak` để gắn hai lựa chọn phá hòa vào `combo_pha_hoa`.
- Ba tệp widget còn lại (`board_view.py`, `number_pad.py`, `stats_panel.py`) chỉ import PySide6, không import engine.
- Không tệp nào trong `sudoku_engine/` import `gui/`.

Vì vậy chiều phụ thuộc thực tế là: **gói giao diện dùng gói hỗ trợ, gói chọn đỉnh, gói mô hình bài toán và gói kết quả** (không import trực tiếp gói bộ giải; bộ giải được tạo qua `SolverFactory` của gói hỗ trợ).

### 2.3. Chức năng đang có trên giao diện

Bố cục mới: thanh tiêu đề trên cùng (tên chương trình, dòng phụ đề, nút ☰ mở cửa sổ thống kê); bên trái là thẻ bàn cờ; cột giữa gồm thẻ “Quá trình giải” và thẻ bảng chọn số; bên phải là thẻ điều khiển dạng cuộn. Bảng thống kê mở trong một cửa sổ nhỏ riêng, không chiếm chỗ cột phải.

| Chức năng | Cách hoạt động |
|---|---|
| Bàn cờ khởi động | Nền trắng trung tính, hiển thị sẵn đề mẫu 30 ô cho sẵn của chương 2 (cùng đề trong `BoardView.__init__`); không còn nền pastel theo từng chữ số |
| Chọn ô | Hàng, cột, khối 3×3 tô xanh rất nhạt `#F1F6FF`; ô đang chọn nền xanh đậm `#2563EB`, chữ trắng, viền `#1E3A8A`; nếu ô đang chọn có số `d` thì **mọi ô cùng số `d` được tô vàng `#FFD43B`**, chữ đậm tối, đồng thời **các ô trống có `d` là ứng viên được tô nền nhẹ `#FFF9E8`**; nếu công tắc ứng viên đang bật thì chữ `d` trong ứng viên có nền vàng nhạt `#FFE8A3`. **Bấm lại đúng ô đang chọn** (hoặc nhấn `Esc` / bấm ngoài bàn cờ) sẽ bỏ chọn và tắt toàn bộ tô sáng |
| Nhập số | Bấm nút số trên `NumberPad` hoặc gõ phím 1–9 khi bàn cờ đang có focus |
| Xóa số | Nút “Xóa số” hoặc phím Backspace/Delete; chỉ xóa được ô người dùng tự nhập |
| Ô cho sẵn | Nền trắng, chữ đậm `#0F172A`; không cho nhập đè |
| Ô người dùng nhập | Chữ xanh `#1D4ED8` để phân biệt với số cho sẵn |
| Ô của bộ giải | Nền xanh rất nhạt `#ECFDF5`, chữ xanh `#047857`; không cho người dùng sửa |
| Ô gợi ý | Nền cam rất nhạt `#FFF7ED`, chữ nâu cam `#C2410C`; không cho người dùng sửa |
| Ô trùng số | Nền đỏ `#DC2626`, chữ trắng đậm ở mọi ô có số trùng trong hàng, cột hoặc khối 3×3 |
| Ứng viên (công tắc) | Công tắc “Hiện số ứng viên” dạng pill switch (SVG + QSS) trong `ControlPanel`, **mặc định tắt**; khi bật, mỗi ô trống hiển thị các chữ số nhỏ 1–9 còn hợp lệ, xếp vào 9 vị trí lưới 3×3; tự tính lại mỗi lần vẽ nên cập nhật ngay sau mọi thao tác |
| Nhập đề | Gõ chuỗi 81 ký tự (`0`–`9` và dấu `.`) vào ô “ĐỀ SUDOKU” rồi bấm “Nhập đề Sudoku”; sai độ dài/ký tự sẽ báo lỗi |
| New Game | Đọc `data/puzzle_bank.txt` (nếu chưa có) rồi chọn ngẫu nhiên một đề trong toàn bộ layer 1–33 |
| Chọn thuật toán | Ô chọn được nạp từ `SolverFactory.allKinds()`: 4 thuật toán |
| Kiểu phá hòa (DSATUR) | Khung “KIỂU PHÁ HÒA” tự hiện khi chọn thuật toán có DSATUR (Quay lui DSATUR hoặc Tham lam DSATUR) và tự ẩn với hai thuật toán còn lại; hai lựa chọn: “Chỉ số nhỏ nhất” (`TieBreak.LOWEST_INDEX`) và “Nhiều ô kề chưa tô nhất” (`TieBreak.MOST_UNCOLORED_NEIGHBORS`) |
| Step | Mỗi lần bấm gọi `begin()` ở lần đầu rồi `step()` một lần; cập nhật bàn cờ và thống kê |
| Auto | `QTimer` 300 ms gọi lặp `buoc_tiep_theo()` cho đến khi bộ giải kết thúc |
| Pause | Dừng timer, giữ nguyên trạng thái giải hiện tại |
| Reset | Dừng timer, xóa bộ giải, đưa bàn cờ về đề ban đầu, xóa thống kê và mở khóa nút/ô chọn |
| Kiểm tra kết quả | Báo nếu còn ô trống, nếu có số trùng hàng/cột/khối, hoặc chúc mừng nếu bàn cờ đủ 81 ô hợp lệ |
| Gợi ý | Dừng Auto, xóa trạng thái giải cũ; kiểm tra trùng và còn ô trống trước; giải bàn cờ hiện tại bằng quay lui DSATUR (`SolverKind.DSATUR_BACKTRACKING`) rồi điền ô trống đầu tiên và tô vàng ô đó. Nếu bàn cờ đủ 81 ô thì báo không còn ô trống mà không gọi `solve()` |
| Độ khó | Chọn Dễ / Trung bình / Khó / Chuyên gia rồi bấm nút “Độ khó”; `PuzzleGenerator` sinh đề mới theo dải layer tương ứng |
| Bảng thống kê | Nút ☰ mở/đóng một cửa sổ nhỏ riêng (`QDialog` không chặn) chứa `StatsPanel`; lần đầu căn giữa cửa sổ chính; không chiếm chỗ hay làm co cột điều khiển bên phải; hiển thị trạng thái, số nút, số lần lùi, số ô đã tô, số lần chọn, số bước bắt buộc, số ngõ cụt, độ sâu tối đa |

Các nhãn trong ô chọn thuật toán (theo `SolverFactory.displayName`): “Quay lui thường”, “Quay lui DSATUR”, “Tham lam thứ tự cố định”, “Tham lam DSATUR”. Hai lựa chọn trong ô “KIỂU PHÁ HÒA”: “Chỉ số nhỏ nhất” và “Nhiều ô kề chưa tô nhất”; lựa chọn này chỉ có tác dụng khi thuật toán là DSATUR.

### 2.4. Luồng chạy chính trong mã

```text
MainWindow.__init__
  → tạo BoardView, ControlPanel, NumberPad, StatsPanel
  → nạp SolverFactory.allKinds() vào combo_thuat_toan
  → nối currentIndexChanged của combo_thuat_toan với cap_nhat_tuy_chon_pha_hoa để ẩn/hiện khung_pha_hoa
  → nối tín hiệu các nút với phương thức của MainWindow

Người dùng bấm Step lần đầu (hoặc Auto)
  → buoc_tiep_theo()
  → ghép 81 ô của BoardView thành chuỗi qua _chuoi_de_hien_tai()
  → Puzzle.fromString(chuoi_de)
  → SolverFactory.create(loai, combo_pha_hoa.currentData())
  → solver.begin(puzzle, SolveLimits.defaults())
  → nếu solver.board() is None: _xoa_trang_thai_giai(); báo “Đề Sudoku không hợp lệ!”
  → solver.step()
  → đọc solver.board().colorArray() đưa lại vào BoardView
  → cập nhật tập solver_cells và StatsPanel
  → _cap_nhat_nut_dieu_khien(): khóa ô chọn thuật toán/kiểu phá hòa và khóa nhập bàn cờ khi đang giải
  → nếu solver.isFinished(): hiển thị trạng thái theo SolveStatus, dừng timer, khóa Step/Auto

Người dùng bấm Gợi ý
  → goi_y_sudoku()
  → _xoa_trang_thai_giai() (dừng Auto, bỏ bộ giải cũ)
  → kiểm tra ô trùng; nếu đủ 81 ô thì báo và dừng
  → tạo bộ giải DSATUR riêng, gọi solve(puzzle, SolveLimits.defaults())
  → nếu SolveStatus.SOLVED: điền ô trống đầu tiên vào BoardView, đánh dấu hint_cells

Người dùng bấm Độ khó
  → tao_de_theo_do_kho()
  → PuzzleBank.fromFile("data/puzzle_bank.txt") (đọc một lần rồi giữ lại)
  → PuzzleGenerator(bank).generate(Difficulty tương ứng)
  → đưa chuỗi đề mới lên BoardView, xóa bộ giải cũ và thống kê

Người dùng bấm Reset
  → reset_tat_ca()
  → _xoa_trang_thai_giai(): dừng timer, solver = None, xóa thống kê, cập nhật nút
  → board.reset_board()
```

Đường dẫn ngân hàng đề được tính từ vị trí tệp `gui/main.py`: `Path(__file__).resolve().parent.parent / "data" / "puzzle_bank.txt"`, nên không phụ thuộc thư mục đang đứng khi chạy.

### 2.5. Sửa lỗi trạng thái và khóa thao tác (2026-12-20)

| Vấn đề trước khi sửa | Cách đã sửa |
|---|---|
| Bấm Độ khó trước rồi bấm NEW GAME báo “Lỗi nạp đề: Cannot choose from an empty sequence” | `nap_de_mau()` luôn gọi `nap_ngan_hang_de()` và nạp `cac_de_mau` nếu danh sách còn rỗng; dùng chung logic đọc ngân hàng đề |
| NEW GAME / Nhập đề không xóa bộ giải, timer, thống kê cũ | Thêm `_xoa_trang_thai_giai()`: dừng timer, `solver = None`, xóa bảng thống kê, cập nhật nút; gọi sau khi đổi đề và trong Reset, Độ khó |
| Auto với đề không hợp lệ lặp hộp thoại mãi | `buoc_tiep_theo()` gọi `_xoa_trang_thai_giai()` khi đề không hợp lệ; `chay_tu_dong()` gọi `tam_dung()` khi `solver is None` hoặc đã kết thúc; mọi lỗi đều dừng timer |
| Gợi ý khi đang Auto làm nút Auto/Pause kẹt trạng thái | `goi_y_sudoku()` gọi `_xoa_trang_thai_giai()` đầu vào nên dừng timer và đưa nút về trạng thái đúng; gợi ý cũng không bị bước giải cũ ghi đè |
| Kết thúc giải luôn ghi “Đã hoàn tất” | Thêm `_mo_ta_ket_qua(status)`: hiển thị đúng Đã giải xong / Vô nghiệm / Bị kẹt / Chạm giới hạn / Đề không hợp lệ trên bảng thống kê và hộp thoại; khóa Step/Auto khi xong |
| Đổi thuật toán giữa chừng không có tác dụng | `_cap_nhat_nut_dieu_khien()` khóa `combo_thuat_toan` và `combo_pha_hoa` khi bộ giải hoặc Auto đang chạy; mở khóa khi Reset/nạp đề/đổi đề hoặc khi giải xong |
| Sửa ô của người dùng giữa chừng bị bước `step()` ghi đè | Thêm `BoardView.khoa_nhap`; `MainWindow` bật khóa khi giải/Auto; `nhap_so_tu_ban_phim()`, `xoa_so_dang_chon()` báo trạng thái và chặn; `BoardView.keyPressEvent()` bỏ qua phím khi khóa |
| Bàn cờ đủ 81 ô vẫn gọi `solve()` khi bấm Gợi ý | Kiểm tra trùng và kiểm tra còn ô trống trước; đủ 81 ô thì báo “Bàn cờ đã đủ 81 ô, không còn ô trống để gợi ý!” ngay |
| Chuỗi tiếng Việt trong hộp thoại thiếu dấu | Sửa toàn bộ thông báo/hộp thoại và hai thông báo kiểm tra đề trong `BoardView`; giữ nguyên các nhãn tiếng Anh (NEW GAME, Step, Auto, Pause, Reset, tiêu đề cửa sổ) theo yêu cầu |

Các nút và ô chọn được cập nhật tập trung bởi `_cap_nhat_nut_dieu_khien()`:

| Trạng thái | Step | Auto | Pause | Chọn thuật toán / kiểu phá hòa | Nhập bàn cờ |
|---|---:|---:|---:|---:|---:|
| Trước khi giải / sau Reset, nạp đề mới | Bật | Bật | Tắt | Bật | Cho phép |
| Đang từng bước (không Auto) | Bật | Bật | Tắt | Khóa | Khóa |
| Đang Auto | Tắt | Tắt | Bật | Khóa | Khóa |
| Đã kết thúc | Tắt | Tắt | Tắt | Mở | Cho phép (chỉ sửa ô người dùng) |

### 2.6. Công tắc hiển thị ứng viên dạng switch và bảng màu theo trạng thái (2026-12-20)

**Công tắc ứng viên:**

- `ControlPanel` có hàng `QFrame#switchRow` gồm nhãn **“Hiện số ứng viên”**, dòng phụ “Các chữ số còn hợp lệ trong ô trống”, nhãn trạng thái “Tắt”/“Bật” và `QCheckBox#candidateSwitch`; `chk_ung_vien` **mặc định tắt**.
- `QCheckBox::indicator` được tạo kiểu bằng QSS với 4 SVG trong `gui/assets/`: bật/tắt thường và khi rê chuột; kích thước 48×28, nút gạt tròn, dễ nhận ra là công tắc. Nhãn trạng thái đổi theo dynamic property `bat` để đổi màu nền/chữ.
- `MainWindow` nối `toggled` với `cap_nhat_hien_ung_vien(bat)` để đặt `BoardView.hien_ung_vien` và gọi `board.update()`.
- `BoardView._tinh_ung_vien()` trả về ma trận 9×9: ô đã điền là `()`, ô trống là tuple các chữ số 1–9 chưa xuất hiện trong hàng, cột hoặc khối 3×3 chứa ô; tính bằng ba mảng bitmask hàng/cột/khối, $O(81)$, đo thử khoảng **0,21 ms/lần tính**.
- Trong `paintEvent`, chỉ khi `hien_ung_vien` đúng mới gọi `_tinh_ung_vien()` và vẽ ứng viên theo lưới 3×3, cỡ `max(7, int(o * 0.19))`, màu `#64748B` (trong ô đang chọn màu `#DBEAFE`). Khi tắt không tính và không vẽ ứng viên.
- Vì tính lại từ `self.board` mỗi lần vẽ, ứng viên tự cập nhật sau mọi thay đổi bàn cờ; trạng thái công tắc được giữ khi đổi đề/đặt lại.

**Bảng màu theo trạng thái (bỏ `bang_mau` pastel theo chữ số):**

| Trạng thái ô | Nền | Chữ | Ghi chú |
|---|---|---|---|
| Trống / cho sẵn | `#FFFFFF` | cho sẵn `#0F172A` đậm | Không còn 9 màu pastel theo chữ số |
| Người dùng nhập | `#FFFFFF` | `#1D4ED8` semi-bold | Phân biệt với số cho sẵn |
| Bộ giải điền | `#ECFDF5` | `#047857` semi-bold | Ưu tiên khi không trùng nhóm tô sáng |
| Gợi ý | `#FFF7ED` | `#C2410C` semi-bold | |
| Hàng/cột/khối đang chọn | `#F1F6FF` | giữ màu chữ | Nền xanh rất nhạt |
| **Cùng số với ô đang chọn (ô đã điền)** | **`#FFD43B`** | **`#0F172A` đậm** | Ghi đè nền bộ giải/gợi ý để thấy rõ |
| Ô trống có số đang chọn là ứng viên | `#FFF9E8` | — | Tô nền rất nhẹ, kể cả khi công tắc ứng viên tắt |
| Chữ số ứng viên trùng số đang chọn (khi bật ứng viên) | nền viên thuốc `#FFE8A3` | `#92400E` đậm | Làm nổi nhẹ chữ ứng viên trùng số |
| **Ô đang chọn** | **`#2563EB`** | **`#FFFFFF` đậm** | Viền `#1E3A8A` vẽ sau lưới, luôn hiện kể cả ô bộ giải/gợi ý; bấm lại để bỏ chọn |
| Trùng số | `#DC2626` | `#FFFFFF` đậm | Ưu tiên cuối cùng |
| Ứng viên (khi bật) | theo nền ô | `#64748B` / `#DBEAFE` | Cỡ nhỏ |

Các màu, kích thước và bo góc của widget được gom về `gui/theme.qss`; bảng màu canvas của bàn cờ định nghĩa bằng hằng số ở đầu `gui/board_view.py`.

### 2.7. Tái cấu trúc lớn giao diện (2026-12-20)

- **QSS tập trung:**
  - Thêm `gui/theme.qss` chứa toàn bộ màu sắc, bo góc, khoảng cách, trạng thái hover/focus/pressed/disabled cho nút, ô nhập, ô chọn, nhãn, thanh cuộn, thẻ nền và công tắc.
  - Thêm `gui/theme.py` với `nap_theme()` (đọc `theme.qss`, thay `@ASSETS@` bằng đường dẫn tuyệt đối của `gui/assets/`, có `@lru_cache`) và `MainWindow` gọi `self.setStyleSheet(nap_theme())`.
  - Xóa toàn bộ `setStyleSheet` inline trong `main.py`, `control_panel.py`, `number_pad.py`, `stats_panel.py`; các widget dùng `objectName` để QSS chọn.
  - Thêm `gui/assets/switch_off.svg`, `switch_on.svg`, `switch_off_hover.svg`, `switch_on_hover.svg`.
- **Bố cục mới (`gui/main.py`):**
  - Cửa sổ mặc định 1200×800, nền `#EEF2F8`; thanh tiêu đề có tên “Sudoku - Graph Coloring”, phụ đề “Tô màu đồ thị · Quan sát từng bước và so sánh thuật toán” và nút ☰.
  - Ba cột: thẻ bàn cờ bên trái (`boardCard`), cột giữa 300 px gồm thẻ `processPanel` và `numberPad`, cột phải 300 px chỉ gồm thẻ `panelCard` chứa `ControlPanel` (bảng thống kê không nằm trong cột này).
  - Bảng thống kê nằm trong `stats_window = QDialog` nhỏ, không chặn, có tiêu đề “Thống kê thuật toán”; nút ☰ mở/đóng cửa sổ, lần đầu căn giữa cửa sổ chính; đóng bằng nút X của cửa sổ cũng được.
  - **Hộp thoại thông báo mới:** thêm `gui/dialogs.py` với `ThongBaoDialog(QDialog)`, có badge tròn 46×46 phân loại `info` (i, xanh dương `#2563EB`), `success` (✓, xanh lá `#059669`), `warning` (!, cam `#D97706`), `error` (×, đỏ `#DC2626`); tiêu đề đậm, nội dung, dòng chi tiết tùy chọn và nút “Đóng”. Toàn bộ `QMessageBox` trong `gui/main.py` đã được thay bằng `ThongBaoDialog.thong_bao/thanh_cong/canh_bao/loi`, kèm nội dung chi tiết (số ô trống, số ô trùng, số nút/số lần lùi, giá trị gợi ý…).
  - **Biểu tượng ứng dụng:** thêm `gui/assets/app_icon.svg` (nền xanh gradient, lưới 3×3 cách điệu với ô vàng/xanh lá); `gui/theme.py` có `nap_icon()` (cache) dùng cho QApplication, MainWindow, cửa sổ thống kê, hộp thoại và biểu tượng 44×44 cạnh tiêu đề trên thanh đầu.
  - Các thẻ nền trắng, viền `#E2E8F0`, bo góc 16 px; thanh trạng thái nền trắng có viền trên.
- **Sửa tràn ngang bảng điều khiển:** `QComboBox` dùng `AdjustToMinimumContentsLengthWithIcon` + `minimumContentsLength(8)`; nhãn trong hàng công tắc bật `wordWrap` và size policy phù hợp để nội dung co theo chiều rộng viewport (đo offscreen: viewport 298 px, nội dung 298 px, không còn widget tràn).
- **Màu bàn cờ:** giữ định nghĩa tại `gui/board_view.py` (canvas) và ghi bảng màu ở mục 2.6; `BoardView` không còn `bang_mau`.

## 3. Khác biệt so với bản thiết kế cũ (`walkthrough-gui.md`)

Bản thiết kế ngày 2026-12-06 được viết trước khi có mã. Bản thực tế đơn giản hơn ở phần trực quan hóa từng bước và bổ sung phần chơi Sudoku:

| Hạng mục | Bản thiết kế cũ | Bản thực tế trong `gui/` |
|---|---|---|
| Lớp điều phối | `SudokuApp` | `MainWindow` |
| Bảng phím số | Chưa có | Có `NumberPad` (1–9, Xóa số) |
| Chọn kiểu phá hòa cho DSATUR | Chưa có | Đã có: khung “KIỂU PHÁ HÒA” tự ẩn/hiện theo thuật toán; hai kiểu `LOWEST_INDEX`, `MOST_UNCOLORED_NEIGHBORS` |
| `StepExplainer`, dòng lý do | Có | **Chưa có** |
| Nhật ký sự kiện, bảng lần đoán | Có | **Chưa có** |
| Công tắc “Tô màu thật”, “Bản đồ độ bão hòa” | Có | **Chưa có** |
| Tốc độ tự chạy | Thanh trượt | Cố định 300 ms (`QTimer.setInterval(300)`) |
| So sánh nhiều bộ giải trong giao diện | Có (dùng `BenchmarkRunner`, `QThread`) | **Chưa có** |
| Nút “Giải ngay” | Có | **Chưa có** (chỉ có Step, Auto, Pause, Reset) |
| Kiểm tra lời giải | Dùng `SolutionVerifier` | Kiểm tra trực tiếp trên bàn cờ (`BoardView.tim_o_trung`) và điều kiện đủ 81 ô; chưa gọi `SolutionVerifier` |
| Gợi ý | Điền ô theo bộ chọn đỉnh | Giải bằng DSATUR rồi điền ô trống đầu tiên |
| Tạo đề theo độ khó | Có trong thiết kế | Đã có, dùng `PuzzleGenerator` + `Difficulty` |
| Chơi tay | Có trong thiết kế | Đã có: chọn ô, nhập/xóa số, tô đỏ ô trùng, kiểm tra kết quả |

Vì vậy khi viết Chương 4 cần mô tả đúng bản thực tế: giao diện hiện có bàn cờ, nhập đề/New Game, bốn thuật toán, chọn kiểu phá hòa cho DSATUR, Step/Auto/Pause/Reset, thống kê, gợi ý, kiểm tra và sinh đề theo độ khó; **không** được ghi là đã có dòng lý do từng bước, bản đồ độ bão hòa, so sánh nhiều bộ giải hay `QThread` nếu chưa cài đặt.

## 4. Đã sửa gì trong báo cáo

Trong tab **Báo cáo đồ án cuối kì** của Google Doc, mục 3.1 đã được cập nhật:

1. Câu cuối đoạn mô tả sáu gói:
   - Cũ: “Gói giao diện là phần dự kiến, chưa cài đặt.”
   - Mới: “Gói giao diện dựng cửa sổ chính gồm bàn cờ, bảng điều khiển, bảng nhập số và bảng thống kê; nó gọi gói hỗ trợ để nạp đề, tạo bộ giải và sinh đề, và đọc trạng thái, thống kê từ gói kết quả.”
2. Câu chiều phụ thuộc:
   - Cũ: “gói giao diện dùng gói bộ giải, gói mô hình và gói kết quả.”
   - Mới: “gói giao diện dùng gói hỗ trợ, gói chọn đỉnh, gói mô hình và gói kết quả.” (khớp với import thực tế của `gui/main.py` và `gui/control_panel.py`, sau khi thêm ô chọn kiểu phá hòa).

Các đoạn vẫn giữ định dạng: `NORMAL_TEXT`, căn đều, 14 pt, giãn dòng 1,3. Mục 3.1 vẫn còn chỗ chèn Hình 3.1–3.3 và Bảng 3.1; chưa có hình/bảng thật.

## 5. Đã sửa gì trong dữ liệu UML (`uml-engine`)

`uml-engine/` là kho Git riêng (đang được `.gitignore` của kho chính bỏ qua). Đợt này cập nhật để trang UML khớp với mã hiện có:

| Tệp | Thay đổi |
|---|---|
| `data/meta.json` | Thêm gói `gui` (màu `#ec4899`, tên “Giao diện đồ họa”); thêm chặng đọc 6 “Giao diện đồ họa”; cập nhật mô tả chặng 5; đổi tiêu đề thành “Thiết kế UML của dự án Sudoku (tô màu đồ thị)”; ngày cập nhật 2026-12-17 |
| `data/classes_gui.json` | Tạo mới 6 lớp: `MainWindow`, `BoardView`, `ControlPanel`, `NumberPad`, `StatsPanel`, `ThongBaoDialog`; bước đọc 30–35; bổ sung `ControlPanel.khung_pha_hoa`, `ControlPanel.combo_pha_hoa`, `MainWindow.cap_nhat_tuy_chon_pha_hoa`; ngày 2026-12-20 bổ sung `BoardView.khoa_nhap`, `BoardView.hien_ung_vien`, `BoardView._tinh_ung_vien`, `ControlPanel.chk_ung_vien`, `MainWindow.cap_nhat_hien_ung_vien`, `ThongBaoDialog` và các phương thức `_mo_ta_ket_qua`, `_cap_nhat_nut_dieu_khien`, `_xoa_trang_thai_giai`, `_chuoi_de_hien_tai`, cập nhật mô tả/ghi chú của `MainWindow`, `BoardView`, `ControlPanel` |
| `data/classes_support.json` | Bổ sung 3 lớp còn thiếu trong mã: `Difficulty` (enum), `PuzzleBank`, `PuzzleGenerator`; bước đọc 27–29 |
| `data/relations.json` | Thêm 17 quan hệ: 4 composition từ `MainWindow` tới 4 widget, các phụ thuộc của `MainWindow` vào `SolverFactory`/`Solver`/`PuzzleBank`/`PuzzleGenerator`/`Difficulty`/`Puzzle`/`SolveLimits`/`SolveStatus`, composition `PuzzleBank`–`Puzzle`, 3 phụ thuộc của `PuzzleGenerator`, và phụ thuộc `ControlPanel`–`TieBreak` |
| `common.js` | Thêm `classes_gui` vào danh sách `FILES` và gộp vào `D.classes` |
| `index.html`, `main.js` | Đổi tiêu đề trang thành “UML Dự án Sudoku”; tăng phiên bản tệp tĩnh lên `?v=20261217a` để trình duyệt không dùng bản đệm cũ |
| `README.md` | Cập nhật mô tả dự án và bảng tệp |

Kiểm tra dữ liệu sau khi sửa: 36 lớp (35 lớp có `read > 0` cùng thẻ `BasicTypes`), 57 quan hệ, 6 gói; mọi `from`/`to` của quan hệ đều trỏ tới lớp có thật; `read` của các lớp liên tiếp 1–35; `node --check` không báo lỗi cú pháp cho `common.js`, `diagram.js`, `main.js`.

Lưu ý: trang UML hiện vẫn là **sơ đồ lớp** (thêm lớp giao diện), chưa có **sơ đồ gói** cho Hình 3.1. Muốn xem: chạy `py -m http.server 8000` trong `uml-engine/` rồi mở `http://localhost:8000`.

## 6. Hướng dẫn chạy chương trình chính cho báo cáo

### 6.1. Điều kiện

- Hệ điều hành có màn hình đồ họa (Windows desktop; đây là ứng dụng PySide6, không phải web).
- Python 3.13 (trên máy này là Python 3.13.5), lệnh `py` hoạt động.
- Đã cài PySide6 6.9.2. Kiểm tra:

```powershell
py -c "import PySide6; print(PySide6.__version__)"
```

Nếu chưa cài:

```powershell
py -m pip install PySide6==6.9.2
```

- Tệp dữ liệu đề phải có tại `data/puzzle_bank.txt` (đang có, khoảng 884 KB, các layer 1–33). Tệp này chỉ được đọc khi bấm New Game hoặc nút Độ khó.

### 6.2. Lệnh chạy

Mở PowerShell, đứng tại thư mục gốc dự án rồi chạy:

```powershell
cd "D:\Sudoku final project graph theory"
py -m gui.main
```

Phải dùng `py -m gui.main` từ thư mục gốc. Không nên chạy `py gui\main.py` trực tiếp vì khi đó Python đặt `gui/` làm thư mục tìm module đầu tiên, có thể không import được `gui.*` và `sudoku_engine.*`.

Cửa sổ mở ra có tiêu đề **“Sudoku - Graph Coloring”**, kích thước ban đầu 1100×750, hiển thị sẵn đề mẫu 30 ô cho sẵn. Bảng thống kê ban đầu đang ẩn; bấm nút **☰** ở góc trên bên phải để hiện.

### 6.3. Trình tự demo gợi ý (và ảnh cho Chương 4)

1. **Ảnh giao diện chính:** mở chương trình, chụp cửa sổ mặc định (đề mẫu, bàn cờ bên trái, bảng điều khiển bên phải).
2. **New Game:** bấm “NEW GAME” để nạp ngẫu nhiên một đề từ ngân hàng. Muốn dùng đề mẫu cố định thì bấm Reset (đưa về đề ban đầu) hoặc gõ lại chuỗi 81 ký tự vào ô “ĐỀ SUDOKU” rồi bấm “Nhập đề Sudoku”.
3. **Chọn thuật toán:** mở ô “THUẬT TOÁN”, chọn một trong bốn mục:
   - Quay lui thường
   - Quay lui DSATUR
   - Tham lam thứ tự cố định
   - Tham lam DSATUR

   Khi chọn “Quay lui DSATUR” hoặc “Tham lam DSATUR”, ô “KIỂU PHÁ HÒA” tự hiện ngay dưới ô “THUẬT TOÁN”; với hai thuật toán còn lại ô này tự ẩn. Có thể chọn “Chỉ số nhỏ nhất” hoặc “Nhiều ô kề chưa tô nhất” trước khi bấm Step/Auto.
4. **Chạy từng bước:** bấm **Step** vài lần; các ô bộ giải điền chuyển nền xanh nhạt, số chữ xanh. Bấm **☰** để xem bảng thống kê thay đổi sau mỗi bước.
5. **Tự chạy / tạm dừng:** bấm **Auto** để chạy tự động (300 ms/bước); bấm **Pause** để dừng giữa chừng; bấm **Step** để đi tiếp sau khi dừng, hoặc **Reset** để làm lại từ đề ban đầu.
6. **Gợi ý:** bấm **Gợi ý** để chương trình giải bàn cờ hiện tại bằng quay lui DSATUR và điền ô trống đầu tiên (ô được tô vàng).
7. **Kiểm tra kết quả:** khi bàn cờ còn ô trống sẽ báo chưa hoàn thành; khi đủ 81 ô mà có số trùng sẽ báo vị trí trùng (ô đỏ); nếu hợp lệ sẽ hiện hộp thoại chúc mừng.
8. **Chơi tay:** chọn một ô trống, bấm số trên bảng phím hoặc gõ phím 1–9; bấm “Xóa số” hoặc Backspace để xóa. Thử nhập số sai để thấy ô trùng chuyển đỏ.
9. **Sinh đề theo độ khó:** chọn “Dễ / Trung bình / Khó / Chuyên gia” ở ô “ĐỘ KHÓ”, bấm nút **Độ khó**; chương trình sinh đề mới từ ngân hàng và đặt lại bộ giải.

### 6.4. Lỗi thường gặp

| Hiện tượng | Nguyên nhân / cách sửa |
|---|---|
| `ModuleNotFoundError: No module named 'PySide6'` | Chưa cài PySide6; chạy `py -m pip install PySide6==6.9.2` |
| `ModuleNotFoundError: No module named 'gui'` hoặc `'sudoku_engine'` | Đang đứng sai thư mục hoặc chạy `py gui\main.py`; hãy `cd` về thư mục gốc và chạy `py -m gui.main` |
| Bấm New Game / Độ khó báo “Lỗi nạp đề” hoặc lỗi tạo đề | Thiếu hoặc sai `data/puzzle_bank.txt`, hoặc tệp không đúng định dạng `layer đề` |
| Không thấy bảng thống kê | Bảng mặc định ẩn; bấm nút **☰** |
| Bàn cờ không nhận phím số | Phải bấm chọn một ô trên bàn cờ trước; ô cho sẵn, ô bộ giải và ô gợi ý không cho nhập; khi bộ giải/Auto đang chạy, bàn cờ bị khóa (bấm **Reset** nếu muốn sửa) |
| Nút **Step**/**Auto** bị mờ | Đang Auto (bấm **Pause** để dừng) hoặc bộ giải đã kết thúc (bấm **Reset** để làm lại) |
| Bấm **Auto** hoặc **Gợi ý** khi đang giải | **Gợi ý** sẽ dừng Auto và bỏ bộ giải cũ rồi điền một ô; muốn sửa bàn cờ thủ công thì bấm **Reset** trước |

### 6.5. Kiểm tra nhanh không cần hiện cửa sổ

Để kiểm tra ngày cài đặt và import trước khi demo:

```powershell
cd "D:\Sudoku final project graph theory"
py -c "import PySide6, gui.main; print(PySide6.__version__)"
```

Lệnh này chỉ in phiên bản, không mở cửa sổ.

## 7. Kết quả chạy thử (cập nhật 2026-12-20)

Trên máy hiện tại (Python 3.13.5, PySide6 6.9.2):

- `py -c "import PySide6; print(PySide6.__version__)"` → `6.9.2`.
- `py -c "import gui.main"` → không lỗi.
- Chạy thử khởi động offscreen: tiêu đề “Sudoku - Graph Coloring”; 4 thuật toán; 4 mức độ khó; trạng thái ban đầu Step/Auto bật, Pause tắt, ô chọn thuật toán và bàn cờ mở khóa.
- Kiểm tra thứ tự thao tác (đã sửa lỗi 1): bấm nút **Độ khó** trước (nạp ngân hàng đề), sau đó bấm **NEW GAME** thành công, `cac_de_mau` có 10.437 đề, không còn cảnh báo “Lỗi nạp đề”.
- Kiểm tra khóa khi giải: sau một bước Step, ô chọn thuật toán/kiểu phá hòa bị khóa, nhập số bị chặn với thông báo “Đang giải, không thể sửa bàn cờ. Hãy bấm Reset nếu muốn sửa.”
- Kiểm tra Auto với đề xung đột (`55` + 79 dấu chấm): timer tự dừng sau lần báo “Lỗi Sudoku”, `solver = None`, các nút và ô chọn mở khóa trở lại.
- Kiểm tra **Gợi ý** khi đang Auto: timer dừng, Auto bật lại, Pause tắt, bộ giải cũ bị xóa, một ô gợi ý được tô vàng.
- Kiểm tra **Gợi ý** trên bàn cờ đã đủ 81 ô: báo “Bàn cờ đã đủ 81 ô, không còn ô trống để gợi ý!”, không gọi bộ giải.
- Chạy hết bằng DSATUR: bảng thống kê ghi “Trạng thái: Đã giải xong”; hộp thoại “Thuật toán đã kết thúc. Đã tìm thấy lời giải.”; Step/Auto tắt, Pause tắt.
- Chạy hết bằng Tham lam thứ tự cố định: bảng thống kê ghi “Trạng thái: Bị kẹt”; hộp thoại “Thuật toán đã kết thúc. Bộ giải bị kẹt vì có ô không còn màu hợp lệ.”
- Kiểm tra ẩn/hiện và truyền kiểu phá hòa (offscreen): `PLAIN_BACKTRACKING` và `GREEDY_FIXED_ORDER` ẩn khung; `DSATUR_BACKTRACKING` và `GREEDY_DSATUR` hiện khung; chọn “Nhiều ô kề chưa tô nhất” rồi Step cho `selector.tieBreak is TieBreak.MOST_UNCOLORED_NEIGHBORS` ở cả hai bộ giải DSATUR; Quay lui thường vẫn dùng `FirstUncoloredSelector`.
- Kết quả cũ ngày 2026-12-17 (vẫn đúng): một lần New Game cho đề 38 ô cho sẵn; DSATUR giải xong 45 bước; Reset trả về đúng 38 ô; sinh đề mức Dễ ra 37 ô cho sẵn (các số này phụ thuộc đề ngẫu nhiên mỗi lần chạy).
- Công tắc ứng viên: mặc định tắt (`chk_ung_vien.isChecked() == False`, `BoardView.hien_ung_vien == False`); bật/tắt cập nhật đúng cờ trên `BoardView` và nhãn “Tắt”/“Bật”; `_tinh_ung_vien()` trên đề mẫu cho ô (0, 2) các ứng viên `(1, 2, 4)`, ô đã điền trả `()`, sau khi đặt số thì ô không còn ứng viên; trung bình khoảng 0,21 ms/lần tính.
- Công tắc dạng switch SVG: kích thước 48×28; ảnh render offscreen có rãnh xám `#CBD5E1` khi tắt và xanh `#2563EB` khi bật, nút gạt tròn di chuyển sang phải; nhãn trạng thái đổi “Tắt” → “Bật”.
- Màu bàn cờ kiểm tra bằng điểm ảnh render offscreen: chọn ô (0, 0) có số 5 → ô đang chọn nền `#2563EB`, ô cùng số (1, 5) nền vàng `#FFD43B`, ô cùng hàng khác số nền `#F1F6FF`, ô xa không liên quan nền `#FFFFFF`, ô trống có ứng viên 5 nền nhẹ `#FFF9E8`; khi bật ứng viên, chữ 5 trong ô ứng viên có nền `#FFE8A3`; đặt số trùng ở (0, 1) → ô nền đỏ `#DC2626`.
- Bấm lại đúng ô đang chọn (mô phỏng chuột trái 2 lần) → `selected_cell = None`; màu ô chọn, ô cùng số và ô ứng viên trở về `#FFFFFF`; nhấn `Esc` cũng bỏ chọn.
- Bố cục sau tái cấu trúc: cửa sổ 1200×800; viewport bảng điều khiển 298 px và nội dung 298 px (trước khi sửa là 380 px gây tràn ngang); không còn widget con nào vượt quá chiều rộng nội dung.
- Cửa sổ thống kê: mặc định ẩn; bấm ☰ mở `stats_window` dạng `QDialog` không chặn (378×319 khi chạy offscreen), `stats_panel` hiện bên trong; chiều cao `ControlPanel` trước và sau khi mở đều 705 px (không đổi bố cục); bấm ☰ lần nữa đóng cửa sổ.
- Luồng chức năng kiểm tra lại sau tái cấu trúc: trạng thái nút ban đầu, Độ khó → NEW GAME, khóa thuật toán/bàn cờ khi giải, Auto với đề xung đột tự dừng, Gợi ý khi Auto, Gợi ý khi đủ 81 ô, DSATUR kết thúc “Đã giải xong”, ẩn/hiện bảng thống kê — tất cả đạt.
- Hộp thoại thông báo: `ThongBaoDialog` hiển thị 420×149 px (offscreen) với badge màu đúng loại (`#2563EB`, `#059669`, `#D97706`, `#DC2626`); toàn bộ lời gọi `QMessageBox` đã được thay thế; kiểm tra các hộp thoại tạo đề, nhập đề lỗi, chưa hoàn thành, gợi ý, kết thúc giải và chúc mừng đều có tiêu đề + nội dung + chi tiết.
- Biểu tượng ứng dụng: `nap_icon().isNull() == False`; `QIcon.pixmap(64,64)` không rỗng; biểu tượng cửa sổ chính và QApplication đã gắn; ảnh 44×44 cạnh tiêu đề hiển thị.
- Trang UML: dữ liệu hợp lệ (36 lớp, 57 quan hệ, 6 gói); `node --check` không báo lỗi cú pháp cho `common.js`, `diagram.js`, `main.js`.

Các con số ô cho sẵn/bước ở trên chỉ là kết quả chạy thử với đề ngẫu nhiên, không dùng làm số liệu báo cáo. Số liệu báo cáo phải lấy từ `BenchmarkRunner` / kịch bản đo ở Chương 4.

## 8. Việc còn lại

- Chụp ảnh giao diện thật cho Chương 4: giao diện chính, đang giải từng bước, gợi ý, kiểm tra kết quả, bảng thống kê, tạo đề theo độ khó.
- Viết Chương 4 theo đúng chức năng đã có; ghi rõ phần chưa có vào hạn chế hoặc hướng phát triển (xem mục 9).
- Vẽ Hình 3.1 (sơ đồ gói) với 6 gói và cạnh phụ thuộc đúng: `gui → support, search (TieBreak), model, results`; `support → solvers, search, model, results`; `solvers → search, model, results`; `search → model`.
- Thay các chỗ chèn Hình 3.1–3.7 và Bảng 3.1–3.5 của Chương 3; Bảng 3.1 thêm dòng giao diện (đã cài đặt).
- Cập nhật `Walkthrough/walkthrough-gui.md` (đã ghi chú bản thực tế) và `Walkthrough/walkthrough-bao-cao.md` theo đợt này.
- Commit các thay đổi ở kho chính và kho `uml-engine` khi bạn muốn.

## 9. Các cải thiện giao diện chưa làm (backlog)

Cập nhật: 2026-12-20. Từ đợt này trở đi, mọi gợi ý cải thiện giao diện chưa thực hiện đều được ghi vào đây; khi làm xong thì đánh dấu ☑ kèm ngày/commit.

### 9.1. Hiển thị và trải nghiệm cơ bản

- ☑ **Tương phản ô lỗi:** đã làm 2026-12-20 — ô trùng số nền `#DC2626`, chữ trắng đậm.
- ☑ **Phân biệt ô người dùng và ô cho sẵn:** đã làm 2026-12-20 — số người dùng nhập màu xanh `#1D4ED8`, số cho sẵn màu tối `#0F172A`; bỏ nền pastel theo chữ số.
- ☑ **Tô sáng ô đang chọn** kể cả khi ô đó là ô bộ giải hoặc ô gợi ý — đã làm 2026-12-20; tái cấu trúc lại thành nền `#2563EB`, chữ trắng, viền `#1E3A8A`.
- ☑ **Làm rõ các ô cùng số với ô đang chọn** — đã làm 2026-12-20; tái cấu trúc thành nền vàng `#FFD43B`, chữ đậm tối, ưu tiên sau nền bộ giải/gợi ý.
- ☐ **Câu trạng thái kết thúc ngắn trên `statusBar()`** sau khi giải xong/kẹt/vô nghiệm, để người xem không bỏ lỡ hộp thoại.
- ☐ **Lịch sử/hoàn tác nước người dùng nhập** và xác nhận trước khi Reset/Đề mới nếu bàn cờ đã bị sửa.

### 9.2. Tăng giá trị minh họa thuật toán và khu vực chọn thuật toán

- ☐ **Hiển thị mô tả thuật toán đang chọn:** gọi `SolverFactory.description(loai)` (đã có sẵn trong engine) và hiển thị thêm dòng tóm tắt cấu hình hiệu lực (bộ giải + bộ chọn + kiểu phá hòa) ngay dưới ô chọn thuật toán — làm khu vực chọn thuật toán rõ nghĩa hơn mà không cần thêm thuật toán mới.
- ☐ **Khung “Tùy chọn nâng cao” cho `SolveLimits`:** cho phép đặt `maxNodes` (mặc định 0 = không giới hạn) và `solutionLimit` (mặc định 1); cần kiểm tra dữ liệu nhập và ghi rõ tác động tới trạng thái kết quả.
- ☐ **Hiển thị sự kiện gần nhất sau mỗi bước:** dùng `StepEvent` trả về từ `solver.step()` (`ASSIGN`, `UNASSIGN`, `SOLUTION_FOUND`, `FINISHED`).
- ☑ **Hiển thị số ứng viên dạng công tắc bật/tắt** trong ô trống — đã làm 2026-12-20; tái cấu trúc thành pill switch SVG + QSS trong hàng `switchRow`, nhãn trạng thái “Tắt”/“Bật”, mặc định tắt; khi bật mới gọi `BoardView._tinh_ung_vien()` và vẽ lưới 3×3.
- ☐ **Thanh tốc độ Auto:** `QSlider`/`QSpinBox` nối với `timer.setInterval(...)` (ví dụ 50–1000 ms). **Để đó, chưa làm theo yêu cầu 2026-12-20.**
- ☐ **Dòng lý do từng bước và `StepExplainer`:** suy ra lý do từ API công khai, không sửa engine (thiết kế ở `walkthrough-gui.md` mục 6.4–6.5).
- ☐ **Bảng các lần đoán đang mở** trong `StatsPanel` (ngăn xếp dựng từ `ASSIGN`/`UNASSIGN`; thiết kế ở `walkthrough-gui.md` mục 6.6).
- ☐ **Công tắc “Tô màu thật”** để tô 9 chữ số bằng 9 màu phân biệt rõ.
- ☐ ~~**Công tắc “Bản đồ độ bão hòa”**~~ — **không cần làm theo yêu cầu 2026-12-20** (ghi lại để khỏi quên, không ưu tiên).
- ☐ **Hiển thị thời gian chạy** (`elapsedNanos`/ms) sau khi giải xong bằng `solve()` nếu cần cho phần so sánh.

### 9.3. Chức năng lớn hơn

- ☐ **So sánh nhiều bộ giải trong giao diện** bằng `BenchmarkRunner` (có thể dùng `QThread`); có thể bổ sung nút “So sánh nhanh trên đề hiện tại” chạy 4 thuật toán trên cùng đề rồi hiện bảng trạng thái / số nút / số lần lùi / thời gian.
- ☐ **Chạy `solve()` cho Gợi ý trong luồng riêng** (`QThread`) nếu đề khó làm treo cửa sổ.
- ☐ **Dùng `SolutionVerifier` cho nút “Kiểm tra kết quả”** thay cho `BoardView.tim_o_trung`; hiển thị mã lỗi/vị trí ô sai nếu có.

### 9.4. Dọn mã, kiểm thử và tài liệu

- ☐ **Tách `gui/main.py`** thành các nhóm phương thức ngắn hơn (trạng thái giải, nạp đề, tương tác bàn cờ, kiểm tra) — đã tách phần dựng giao diện trong `__init__` thành các khối và file `theme.*`, nhưng các phương thức xử lý vẫn nằm trong `main.py`.
- ☑ **Gom CSS lặp** trong `control_panel.py`/`stats_panel.py` về một chỗ — đã làm 2026-12-20 (`gui/theme.qss`, `gui/theme.py`, `gui/assets/switch_*.svg`).
- ☐ **Gắn dữ liệu `Difficulty` trực tiếp vào `combo_do_kho`** thay cho danh sách ánh xạ theo chỉ số trong `main.py`.
- ☐ **Thêm script kiểm thử GUI headless** cố định trong repo cho các trạng thái nút/khóa thao tác.
- ☐ **Chụp ảnh giao diện thật cho Chương 4** (giao diện chính, đang giải, gợi ý, kiểm tra, bảng thống kê, tạo đề).
- ☐ **Cập nhật Walkthrough và `uml-engine/data/classes_gui.json`** mỗi khi thêm lớp/phương thức mới.

### 9.5. Quy ước giữ nguyên

- **Nhãn tiếng Anh:** theo yêu cầu, giữ nguyên `NEW GAME`, `Step`, `Auto`, `Pause`, `Reset` và tiêu đề “Sudoku - Graph Coloring”; chỉ sửa các chuỗi tiếng Việt thiếu dấu.
- **Không sửa engine** khi thêm phần minh họa giao diện nếu API công khai đã đủ dùng; nếu buộc phải sửa engine thì ghi rõ lý do và cập nhật tài liệu/UML.
- **Phong cách mã giao diện (từ 2026-12-20):** viết clean, chỉn chu; gom màu sắc/kích thước/trạng thái vào `gui/theme.qss` và dùng `objectName`/dynamic property thay vì `setStyleSheet` inline; mọi cải thiện chưa làm phải ghi vào backlog mục 9.
