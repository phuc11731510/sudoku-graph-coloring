# Walkthrough: Đồng bộ giao diện PySide6 vào dự án

Cập nhật: 2026-12-21 (đổi biểu tượng ứng dụng sang bảng Sudoku 9×9 nền trắng với 4 ô màu; thêm `.ico` đa kích thước và AppUserModelID để taskbar Windows dùng biểu tượng riêng thay vì icon Python; gộp nút Độ khó vào NEW GAME theo độ khó đang chọn; thêm chế độ nhập đề bằng tay từ bàn cờ trống, bấm lại đúng số để xóa; bỏ nút Gợi ý cùng toàn bộ mã gợi ý để tinh gọn theo hướng minh họa thuật toán). Trạng thái: **đã kéo commit `776ed41` (“Add Sudoku GUI”), đã sửa mục 3.1 trong Google Doc, đã đồng bộ dữ liệu UML, đã sửa nhóm lỗi giao diện 1–7, đã tái cấu trúc giao diện, đã thay hộp thoại thông báo, đổi biểu tượng, gộp chọn độ khó, thêm nhập đề bằng tay và bỏ Gợi ý; đã chạy thử lại.**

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
| `MainWindow` | `QMainWindow` | Cửa sổ chính; ghép các widget, nối nút bấm với engine, giữ bộ giải/timer/cửa sổ thống kê, điều phối chế độ nhập đề bằng tay |
| `BoardView` | `QWidget` | Tự vẽ bàn cờ bằng `QPainter`, chọn ô, nhập/xóa số, tô đỏ ô trùng, làm nổi ô cùng số/ứng viên, có chế độ sửa trực tiếp đề nhập tay |
| `ControlPanel` | `QScrollArea` | Ô nhập đề, nút Nhập đề, chọn độ khó + NEW GAME, chọn thuật toán, công tắc ứng viên, các nút quá trình giải |
| `NumberPad` | `QWidget` | Lưới 3×3 các nút số 1–9 và nút “Xóa số” |
| `StatsPanel` | `QWidget` | Hiển thị trạng thái và các bộ đếm trong cửa sổ thống kê riêng |
| `ThongBaoDialog` | `QDialog` | Hộp thoại thông báo đồng bộ QSS cho các loại info/success/warning/error, thay toàn bộ `QMessageBox` mặc định |

### 2.2. Phụ thuộc thực tế của gói `gui`

Các tệp trong `gui/` chỉ import PySide6 và các phần của engine như sau:

- `gui/main.py` import:
  - `sudoku_engine.support.puzzle_bank.PuzzleBank`
  - `sudoku_engine.support.solver_factory.SolverFactory`, `SolverKind`
  - `sudoku_engine.support.puzzle_generator.PuzzleGenerator`
  - `sudoku_engine.model.puzzle.Puzzle`
  - `sudoku_engine.results.solve_result.SolveLimits`, `SolveStatus`
- `gui/control_panel.py` import thêm `sudoku_engine.search.vertex_selector.TieBreak` (kiểu phá hòa) và `sudoku_engine.support.puzzle_generator.Difficulty` (gắn dữ liệu cho `combo_do_kho`).
- `gui/dialogs.py` chỉ import PySide6 và `gui.theme` (`nap_theme`, `nap_icon`); `gui/theme.py` import PySide6.
- Các tệp widget còn lại (`board_view.py`, `number_pad.py`, `stats_panel.py`) chỉ import PySide6, không import engine.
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
| Ô trùng số | Nền đỏ `#DC2626`, chữ trắng đậm ở mọi ô có số trùng trong hàng, cột hoặc khối 3×3 |
| Ứng viên (công tắc) | Công tắc “Hiện số ứng viên” dạng pill switch (SVG + QSS) trong `ControlPanel`, **mặc định tắt**; khi bật, mỗi ô trống hiển thị các chữ số nhỏ 1–9 còn hợp lệ, xếp vào 9 vị trí lưới 3×3; tự tính lại mỗi lần vẽ nên cập nhật ngay sau mọi thao tác |
| Nhập đề | Ô nhập có chuỗi: kiểm tra 81 ký tự (`0`–`9`, dấu `.`) rồi nạp đề; sai định dạng báo lỗi. Ô nhập trống: tạo bàn cờ 81 ô trống để **nhập đề bằng tay**; bấm Step/Auto để chốt đề và giải |
| New Game | Đọc `data/puzzle_bank.txt` (nếu chưa có), tạo `PuzzleGenerator`, lấy độ khó đang chọn trong ô ĐỘ KHÓ (`Difficulty` gắn trực tiếp vào item data) rồi sinh đề mới đúng mức độ; reset trạng thái giải và báo ngắn trên statusBar |
| Nhập đề bằng tay | Ở chế độ này (cờ `nhap_de_tay` / `BoardView.che_do_nhap_de`), chọn ô rồi nhập số bằng `NumberPad` hoặc bàn phím; số được ghi vào cả `board` và `given_board`, hiển thị như ô cho sẵn. **Nhập lại đúng số đó lần nữa sẽ xóa số**; Backspace/Delete hoặc nút “Xóa số” cũng xóa. Bắt đầu Step/Auto hoặc nạp đề khác sẽ tắt chế độ nhập tay |
| Chọn thuật toán | Ô chọn được nạp từ `SolverFactory.allKinds()`: 4 thuật toán |
| Kiểu phá hòa (DSATUR) | Khung “KIỂU PHÁ HÒA” tự hiện khi chọn thuật toán có DSATUR (Quay lui DSATUR hoặc Tham lam DSATUR) và tự ẩn với hai thuật toán còn lại; hai lựa chọn: “Chỉ số nhỏ nhất” (`TieBreak.LOWEST_INDEX`) và “Nhiều ô kề chưa tô nhất” (`TieBreak.MOST_UNCOLORED_NEIGHBORS`) |
| Step | Mỗi lần bấm gọi `begin()` ở lần đầu rồi `step()` một lần; cập nhật bàn cờ và thống kê |
| Auto | `QTimer` 300 ms gọi lặp `buoc_tiep_theo()` cho đến khi bộ giải kết thúc |
| Pause | Dừng timer, giữ nguyên trạng thái giải hiện tại |
| Reset | Dừng timer, xóa bộ giải, đưa bàn cờ về đề ban đầu, xóa thống kê và mở khóa nút/ô chọn |
| Kiểm tra kết quả | Báo nếu còn ô trống, nếu có số trùng hàng/cột/khối, hoặc chúc mừng nếu bàn cờ đủ 81 ô hợp lệ |
| Chọn độ khó | Chọn Dễ / Trung bình / Khó / Chuyên gia trong `combo_do_kho`; dòng nhắc “Chọn độ khó rồi bấm NEW GAME để tạo đề mới.” và nút NEW GAME nằm ngay dưới |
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

Người dùng chọn độ khó rồi bấm NEW GAME
  → nap_de_mau()
  → PuzzleBank.fromFile("data/puzzle_bank.txt") (đọc một lần rồi giữ lại)
  → PuzzleGenerator(bank).generate(combo_do_kho.currentData())
  → đưa chuỗi đề mới lên BoardView, tắt nhập đề tay, xóa bộ giải cũ và thống kê
  → thông báo ngắn “Đã tạo đề mới mức độ …” trên statusBar

Người dùng bấm Nhập đề Sudoku khi ô nhập trống
  → nhap_de_sudoku()
  → board.set_puzzle("." * 81), _xoa_trang_thai_giai(), _dat_nhap_de_tay(True)
  → người dùng chọn ô và nhập số (NumberPad / bàn phím):
     ghi vào board + given_board, bấm lại đúng số đó thì xóa
  → bấm Step/Auto: _dat_nhap_de_tay(False) rồi bắt đầu bộ giải

Người dùng bấm Reset
  → reset_tat_ca()
  → _xoa_trang_thai_giai(): dừng timer, solver = None, xóa thống kê, cập nhật nút
  → board.reset_board()
```

Đường dẫn ngân hàng đề được tính từ vị trí tệp `gui/main.py`: `Path(__file__).resolve().parent.parent / "data" / "puzzle_bank.txt"`, nên không phụ thuộc thư mục đang đứng khi chạy.

### 2.5. Sửa lỗi trạng thái và khóa thao tác (2026-12-20)

| Vấn đề trước khi sửa | Cách đã sửa |
|---|---|
| Trước đây bấm nút Độ khó trước rồi bấm NEW GAME báo “Lỗi nạp đề: Cannot choose from an empty sequence” | Đã sửa bằng cách nạp danh sách đề khi rỗng; sau đó nút Độ khó được lược bỏ và NEW GAME sinh đề trực tiếp theo độ khó đang chọn (xem mục 2.8) |
| NEW GAME / Nhập đề không xóa bộ giải, timer, thống kê cũ | Thêm `_xoa_trang_thai_giai()`: dừng timer, `solver = None`, xóa bảng thống kê, cập nhật nút; gọi sau khi đổi đề và trong Reset, NEW GAME |
| Auto với đề không hợp lệ lặp hộp thoại mãi | `buoc_tiep_theo()` gọi `_xoa_trang_thai_giai()` khi đề không hợp lệ; `chay_tu_dong()` gọi `tam_dung()` khi `solver is None` hoặc đã kết thúc; mọi lỗi đều dừng timer |
| Gợi ý khi đang Auto làm nút Auto/Pause kẹt trạng thái | Từng xử lý trước đây; nút Gợi ý và toàn bộ mã gợi ý đã bị bỏ ngày 2026-12-21 (xem mục 2.9) |
| Kết thúc giải luôn ghi “Đã hoàn tất” | Thêm `_mo_ta_ket_qua(status)`: hiển thị đúng Đã giải xong / Vô nghiệm / Bị kẹt / Chạm giới hạn / Đề không hợp lệ trên bảng thống kê và hộp thoại; khóa Step/Auto khi xong |
| Đổi thuật toán giữa chừng không có tác dụng | `_cap_nhat_nut_dieu_khien()` khóa `combo_thuat_toan` và `combo_pha_hoa` khi bộ giải hoặc Auto đang chạy; mở khóa khi Reset/nạp đề/đổi đề hoặc khi giải xong |
| Sửa ô của người dùng giữa chừng bị bước `step()` ghi đè | Thêm `BoardView.khoa_nhap`; `MainWindow` bật khóa khi giải/Auto; `nhap_so_tu_ban_phim()`, `xoa_so_dang_chon()` báo trạng thái và chặn; `BoardView.keyPressEvent()` bỏ qua phím khi khóa |
| Bàn cờ đủ 81 ô vẫn gọi `solve()` khi bấm Gợi ý | Nút Gợi ý đã bị bỏ ngày 2026-12-21 (xem mục 2.9) |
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
| Hàng/cột/khối đang chọn | `#F1F6FF` | giữ màu chữ | Nền xanh rất nhạt |
| **Cùng số với ô đang chọn (ô đã điền)** | **`#FFD43B`** | **`#0F172A` đậm** | Ghi đè nền bộ giải để thấy rõ |
| Ô trống có số đang chọn là ứng viên | `#FFF9E8` | — | Tô nền rất nhẹ, kể cả khi công tắc ứng viên tắt |
| Chữ số ứng viên trùng số đang chọn (khi bật ứng viên) | nền viên thuốc `#FFE8A3` | `#92400E` đậm | Làm nổi nhẹ chữ ứng viên trùng số |
| **Ô đang chọn** | **`#2563EB`** | **`#FFFFFF` đậm** | Viền `#1E3A8A` vẽ sau lưới, luôn hiện kể cả ô bộ giải; bấm lại để bỏ chọn |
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
  - **Hộp thoại thông báo mới:** thêm `gui/dialogs.py` với `ThongBaoDialog(QDialog)`, có badge tròn 46×46 phân loại `info` (i, xanh dương `#2563EB`), `success` (✓, xanh lá `#059669`), `warning` (!, cam `#D97706`), `error` (×, đỏ `#DC2626`); tiêu đề đậm, nội dung, dòng chi tiết tùy chọn và nút “Đóng”. Toàn bộ `QMessageBox` trong `gui/main.py` đã được thay bằng `ThongBaoDialog.thong_bao/thanh_cong/canh_bao/loi`, kèm nội dung chi tiết (số ô trống, số ô trùng, số nút/số lần lùi…).
  - **Biểu tượng ứng dụng:** `gui/assets/app_icon.svg` vẽ bảng Sudoku 9×9 nền trắng đặt trên nền xanh gradient bo tròn; bên trong có lưới mảnh 9×9, lưới khối 3×3 đậm hơn và 4 ô tô màu vàng `#FFD43B`, ngọc `#34D399`, lam `#60A5FA`, hồng `#FB7185` (mỗi ô ở hàng/cột/khối khác nhau). Sinh thêm `gui/assets/app_icon.ico` đa kích thước (16, 24, 32, 48, 64, 128, 256 px) để Windows dùng làm biểu tượng cửa sổ/taskbar; `gui/theme.py` có `nap_icon()` (cache) ưu tiên file `.ico`, dùng cho QApplication, MainWindow, cửa sổ thống kê, hộp thoại và biểu tượng 44×44 cạnh tiêu đề trên thanh đầu.
  - **Sửa biểu tượng taskbar Windows:** thêm `dat_app_user_model_id()` trong `gui/main.py` gọi `SetCurrentProcessExplicitAppUserModelID("Sudoku.GraphColoring.Desktop.1")` trước khi tạo `QApplication`/cửa sổ (và gọi lại ở đầu `MainWindow.__init__`), đồng thời đặt `app.setApplicationName` + `app.setWindowIcon(nap_icon())` trước khi tạo cửa sổ. Nhờ vậy Windows tách nhóm ứng dụng khỏi `python.exe` và dùng biểu tượng `.ico` thay cho icon Python mặc định trên taskbar.
  - Các thẻ nền trắng, viền `#E2E8F0`, bo góc 16 px; thanh trạng thái nền trắng có viền trên.
- **Sửa tràn ngang bảng điều khiển:** `QComboBox` dùng `AdjustToMinimumContentsLengthWithIcon` + `minimumContentsLength(8)`; nhãn trong hàng công tắc bật `wordWrap` và size policy phù hợp để nội dung co theo chiều rộng viewport (đo offscreen: viewport 298 px, nội dung 298 px, không còn widget tràn).
- **Màu bàn cờ:** giữ định nghĩa tại `gui/board_view.py` (canvas) và ghi bảng màu ở mục 2.6; `BoardView` không còn `bang_mau`.

### 2.8. Gộp chọn độ khó vào NEW GAME và nhập đề bằng tay (2026-12-21)

**Gộp độ khó vào NEW GAME:**

- Bỏ nút “Độ khó” trùng chức năng (`btn_tao_de`), bỏ `tao_de_theo_do_kho()`, `cac_de_mau` và import `random`.
- `combo_do_kho` gắn trực tiếp dữ liệu `Difficulty.EASY/MEDIUM/HARD/EXPERT` vào item data (bỏ ánh xạ theo chỉ số trong `main.py`); dưới combo có dòng nhắc `fieldHint` “Chọn độ khó rồi bấm NEW GAME để tạo đề mới.” và nút **NEW GAME** đặt ngay dưới combo trong khu vực ĐỘ KHÓ.
- `nap_de_mau()` tạo `PuzzleGenerator` (lần đầu), lấy `Difficulty` từ `combo_do_kho.currentData()`, sinh đề mới đúng mức độ, đặt lên bàn cờ, tắt chế độ nhập đề tay, reset trạng thái giải và báo “Đã tạo đề mới mức độ …” trên `statusBar()` (không mở hộp thoại modal khi thành công).
- Hệ quả: chọn Dễ/Trung bình/Khó/Chuyên gia xong bấm NEW GAME là ra đề đúng mức độ đó; không còn hai nút cùng tạo bàn mới gây rối.

**Nhập đề bằng tay:**

- `nhap_de_sudoku()`: nếu ô nhập trống (`""` sau `strip()`), gọi `board.set_puzzle("." * 81)`, `_xoa_trang_thai_giai()`, `_dat_nhap_de_tay(True)`; cờ `MainWindow.nhap_de_tay` và `BoardView.che_do_nhap_de` cùng bật, `statusBar` hướng dẫn nhập và cho biết bấm lại đúng số để xóa.
- Khi chế độ nhập tay bật:
  - `NumberPad`/`nhap_so_tu_ban_phim(so)` và phím 1–9 trong `BoardView.keyPressEvent` ghi số vào **cả `board` và `given_board`**, bỏ khỏi `user_cells` → ô hiển thị như số cho sẵn (đậm, `#0F172A`).
  - **Nhập lại đúng số đang có ở ô đó sẽ xóa số** (toggle) ở cả bàn phím vật lý lẫn bảng số trên giao diện.
  - Nút “Xóa số”/`xoa_so_dang_chon()` và Backspace/Delete cũng xóa số trong `given_board` của chế độ nhập tay.
  - Chọn ô và nhập số hoạt động bình thường kể cả khi ô đã có số (sửa trực tiếp đề nhập tay).
- Khi bấm **Step / Auto** (hoặc nạp đề mới/Nhập đề chuỗi/NEW GAME): gọi `_dat_nhap_de_tay(False)` để thoát chế độ nhập tay rồi giải bình thường; các số vừa nhập nằm trong `given_board` nên vẫn giữ màu số cho sẵn, không bị sửa khi giải và được **Reset khôi phục đúng đề vừa nhập**.
- Sau khi giải bắt đầu/kết thúc, `nhap_de_tay` đã tắt nên cơ chế khóa nhập/xóa như trước vẫn áp dụng.
- Ô nhập đổi placeholder thành “Dán 81 ký tự hoặc để trống để nhập tay...”; nút “Nhập đề Sudoku” có tooltip giải thích hai cách.

### 2.9. Bỏ nút Gợi ý để tinh gọn theo hướng minh họa thuật toán (2026-12-21)

Định hướng: đây là công cụ trực quan hóa thuật toán chứ không phải ứng dụng chơi Sudoku thương mại, nên tính năng Gợi ý bị lược bỏ:

- `gui/control_panel.py`: bỏ `btn_goi_y` khỏi thẻ QUÁ TRÌNH GIẢI; các nút còn lại là Step, Auto, Pause, Reset, Kiểm tra kết quả.
- `gui/main.py`: bỏ kết nối `btn_goi_y.clicked`, bỏ phương thức `goi_y_sudoku()` và các nhánh kiểm tra `hint_cells` trong `xoa_so_dang_chon()`, `nhap_so_tu_ban_phim()`.
- `gui/board_view.py`: bỏ `hint_cells`, hai hằng màu `MAU_NEN_GOI_Y`/`MAU_CHU_GOI_Y`, nhánh vẽ ô gợi ý và kiểm tra khóa ô gợi ý.
- `gui/theme.qss`: bỏ khối `QPushButton#hint`.
- Hệ quả: không còn nút Gợi ý, màu cam nhạt hay trạng thái ô gợi ý; muốn nhập đề thì dùng nhập tay/New Game, muốn quan sát thuật toán thì dùng Step/Auto/Pause/Reset.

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
| Gợi ý | Điền ô theo bộ chọn đỉnh | **Đã bỏ** nút Gợi ý cùng `goi_y_sudoku`, `hint_cells` (2026-12-21) để tinh gọn theo hướng minh họa thuật toán |
| Tạo đề theo độ khó | Có trong thiết kế | Đã gộp vào NEW GAME: chọn độ khó rồi NEW GAME dùng `PuzzleGenerator` + `Difficulty` |
| Nhập đề bằng tay | Chưa có | Có: ô nhập trống rồi bấm Nhập đề sẽ ra bàn cờ trống; nhập số trực tiếp, bấm lại đúng số để xóa; bắt đầu giải thì chốt làm đề |
| Chơi tay | Có trong thiết kế | Đã có: chọn ô, nhập/xóa số, tô đỏ ô trùng, kiểm tra kết quả |

Vì vậy khi viết Chương 4 cần mô tả đúng bản thực tế: giao diện hiện có bàn cờ, nhập đề/New Game, bốn thuật toán, chọn kiểu phá hòa cho DSATUR, Step/Auto/Pause/Reset, thống kê, kiểm tra và sinh đề theo độ khó (không còn Gợi ý); **không** được ghi là đã có dòng lý do từng bước, bản đồ độ bão hòa, so sánh nhiều bộ giải hay `QThread` nếu chưa cài đặt.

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
| `data/classes_gui.json` | Tạo mới 6 lớp: `MainWindow`, `BoardView`, `ControlPanel`, `NumberPad`, `StatsPanel`, `ThongBaoDialog`; bước đọc 30–35; bổ sung `ControlPanel.khung_pha_hoa`, `ControlPanel.combo_pha_hoa`, `MainWindow.cap_nhat_tuy_chon_pha_hoa`; ngày 2026-12-20 bổ sung `BoardView.khoa_nhap`, `BoardView.hien_ung_vien`, `BoardView._tinh_ung_vien`, `ControlPanel.chk_ung_vien`, `MainWindow.cap_nhat_hien_ung_vien`, `ThongBaoDialog`, `stats_window`; ngày 2026-12-21 bổ sung `BoardView.che_do_nhap_de`, `MainWindow.nhap_de_tay`, `MainWindow._dat_nhap_de_tay`, bỏ `cac_de_mau`/`tao_de_theo_do_kho`/`btn_tao_de`, cập nhật mô tả các phương thức và ghi chú về nhập đề tay, độ khó, biểu tượng; bỏ `BoardView.hint_cells`, `ControlPanel.btn_goi_y`, `MainWindow.goi_y_sudoku` và cập nhật mô tả/màu sắc khi bỏ nút Gợi ý |
| `data/classes_support.json` | Bổ sung 3 lớp còn thiếu trong mã: `Difficulty` (enum), `PuzzleBank`, `PuzzleGenerator`; bước đọc 27–29 |
| `data/relations.json` | Thêm 18 quan hệ: 4 composition từ `MainWindow` tới 4 widget, các phụ thuộc của `MainWindow` vào `SolverFactory`/`Solver`/`PuzzleBank`/`PuzzleGenerator`/`Puzzle`/`SolveLimits`/`SolveStatus`, composition `PuzzleBank`–`Puzzle`, 3 phụ thuộc của `PuzzleGenerator`, phụ thuộc `ControlPanel`–`TieBreak`, `ControlPanel`–`Difficulty` và `MainWindow`–`ThongBaoDialog` |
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

- Tệp dữ liệu đề phải có tại `data/puzzle_bank.txt` (đang có, khoảng 884 KB, các layer 1–33). Tệp này chỉ được đọc khi bấm NEW GAME.

### 6.2. Lệnh chạy

Mở PowerShell, đứng tại thư mục gốc dự án rồi chạy:

```powershell
cd "D:\Sudoku final project graph theory"
py -m gui.main
```

Phải dùng `py -m gui.main` từ thư mục gốc. Không nên chạy `py gui\main.py` trực tiếp vì khi đó Python đặt `gui/` làm thư mục tìm module đầu tiên, có thể không import được `gui.*` và `sudoku_engine.*`.

Cửa sổ mở ra có tiêu đề **“Sudoku - Graph Coloring”**, kích thước ban đầu 1200×800, hiển thị sẵn đề mẫu 30 ô cho sẵn. Bảng thống kê mở trong cửa sổ nhỏ riêng khi bấm nút **☰** ở góc trên bên phải.

### 6.3. Trình tự demo gợi ý (và ảnh cho Chương 4)

1. **Ảnh giao diện chính:** mở chương trình, chụp cửa sổ mặc định (đề mẫu, bàn cờ bên trái, bảng điều khiển bên phải).
2. **New Game:** chọn Dễ / Trung bình / Khó / Chuyên gia ở ô “ĐỘ KHÓ” rồi bấm “NEW GAME” để tạo đề mới đúng mức độ đó. Muốn dùng đề mẫu cố định thì bấm Reset (đưa về đề ban đầu) hoặc dán chuỗi 81 ký tự vào ô “ĐỀ SUDOKU” rồi bấm “Nhập đề Sudoku”.
   - **Nhập đề bằng tay:** để trống ô “ĐỀ SUDOKU” rồi bấm “Nhập đề Sudoku” → bàn cờ 81 ô trống; chọn ô rồi nhập số bằng bảng số hoặc phím 1–9; bấm lại đúng số đang có để xóa. Bấm Step/Auto để bắt đầu giải từ đề vừa nhập.
3. **Chọn thuật toán:** mở ô “THUẬT TOÁN”, chọn một trong bốn mục:
   - Quay lui thường
   - Quay lui DSATUR
   - Tham lam thứ tự cố định
   - Tham lam DSATUR

   Khi chọn “Quay lui DSATUR” hoặc “Tham lam DSATUR”, ô “KIỂU PHÁ HÒA” tự hiện ngay dưới ô “THUẬT TOÁN”; với hai thuật toán còn lại ô này tự ẩn. Có thể chọn “Chỉ số nhỏ nhất” hoặc “Nhiều ô kề chưa tô nhất” trước khi bấm Step/Auto.
4. **Chạy từng bước:** bấm **Step** vài lần; các ô bộ giải điền chuyển nền xanh nhạt, số chữ xanh. Bấm **☰** để xem bảng thống kê thay đổi sau mỗi bước.
5. **Tự chạy / tạm dừng:** bấm **Auto** để chạy tự động (300 ms/bước); bấm **Pause** để dừng giữa chừng; bấm **Step** để đi tiếp sau khi dừng, hoặc **Reset** để làm lại từ đề ban đầu.
6. **Kiểm tra kết quả:** khi bàn cờ còn ô trống sẽ báo chưa hoàn thành; khi đủ 81 ô mà có số trùng sẽ báo vị trí trùng (ô đỏ); nếu hợp lệ sẽ hiện hộp thoại chúc mừng.
7. **Chơi tay:** chọn một ô trống, bấm số trên bảng phím hoặc gõ phím 1–9; bấm “Xóa số” hoặc Backspace để xóa. Thử nhập số sai để thấy ô trùng chuyển đỏ.
8. **Sinh đề theo độ khó:** chọn “Dễ / Trung bình / Khó / Chuyên gia” ở ô “ĐỘ KHÓ” rồi bấm **NEW GAME**; chương trình sinh đề mới từ ngân hàng theo đúng mức độ, đặt lại bộ giải và báo trên thanh trạng thái.

### 6.4. Lỗi thường gặp

| Hiện tượng | Nguyên nhân / cách sửa |
|---|---|
| `ModuleNotFoundError: No module named 'PySide6'` | Chưa cài PySide6; chạy `py -m pip install PySide6==6.9.2` |
| `ModuleNotFoundError: No module named 'gui'` hoặc `'sudoku_engine'` | Đang đứng sai thư mục hoặc chạy `py gui\main.py`; hãy `cd` về thư mục gốc và chạy `py -m gui.main` |
| Bấm NEW GAME báo “Lỗi tạo đề” | Thiếu hoặc sai `data/puzzle_bank.txt`, hoặc tệp không đúng định dạng `layer đề` |
| Không thấy bảng thống kê | Bảng thống kê nằm trong cửa sổ nhỏ riêng, mở bằng nút **☰**; bấm lại hoặc nút X để đóng |
| Muốn nhập đề nhưng không biết chuỗi 81 ký tự | Để trống ô nhập đề rồi bấm “Nhập đề Sudoku” để nhận bàn cờ trống và nhập số trực tiếp; bấm lại đúng số để xóa |
| Bàn cờ không nhận phím số | Phải bấm chọn một ô trên bàn cờ trước; ở chế độ nhập đề tay mọi ô đều sửa được; khi đang giải, ô cho sẵn/ô bộ giải bị khóa; bấm **Reset** nếu muốn sửa |
| Nút **Step**/**Auto** bị mờ | Đang Auto (bấm **Pause** để dừng) hoặc bộ giải đã kết thúc (bấm **Reset** để làm lại) |
| Đang Auto mà muốn sửa bàn cờ | Bấm **Pause** hoặc **Reset** trước; Auto đang chạy khóa nhập bàn cờ |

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
- Kiểm tra độ khó + NEW GAME: `combo_do_kho` có 4 mục với item data `Difficulty.EASY/MEDIUM/HARD/EXPERT`; nút “Độ khó” đã bỏ; bấm NEW GAME cho từng mức độ tạo đề đúng mức, statusBar báo “Đã tạo đề mới mức độ …”, không còn cảnh báo “Lỗi nạp đề”.
- Kiểm tra nhập đề bằng tay: ô nhập trống → bấm Nhập đề → bàn cờ 81 số 0, `nhap_de_tay = True`, `BoardView.che_do_nhap_de = True`; nhập 5 bằng bảng số vào ô (0,0) ghi cả `board` và `given_board`; bấm lại 5 xóa về 0; gõ phím 3 rồi gõ lại 3 cũng xóa về 0; nhập vài số rồi bấm Step: chế độ nhập tay tắt, bộ giải tạo bình thường, các số đã nhập giữ làm đề; Reset khôi phục đúng đề vừa nhập; nhập lại chuỗi 81 ký tự tắt chế độ nhập tay.
- Kiểm tra khóa khi giải: sau một bước Step, ô chọn thuật toán/kiểu phá hòa bị khóa, nhập số bị chặn với thông báo “Đang giải, không thể sửa bàn cờ. Hãy bấm Reset nếu muốn sửa.”
- Kiểm tra Auto với đề xung đột (`55` + 79 dấu chấm): timer tự dừng sau lần báo “Lỗi Sudoku”, `solver = None`, các nút và ô chọn mở khóa trở lại.
- Kiểm tra **bỏ Gợi ý**: `ControlPanel` không còn `btn_goi_y`; `BoardView` không còn `hint_cells`; `MainWindow` không còn `goi_y_sudoku`; `theme.qss` không còn `#hint`; thẻ QUÁ TRÌNH GIẢI còn 5 nút Step/Auto/Pause/Reset/Kiểm tra kết quả.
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
- Luồng chức năng kiểm tra lại sau tái cấu trúc: trạng thái nút ban đầu, NEW GAME theo độ khó, nhập đề bằng tay (bấm lại số để xóa), khóa thuật toán/bàn cờ khi giải, Auto với đề xung đột tự dừng, DSATUR kết thúc “Đã giải xong”, cửa sổ thống kê mở/đóng không đổi bố cục — tất cả đạt.
- Hộp thoại thông báo: `ThongBaoDialog` hiển thị 420×149 px (offscreen) với badge màu đúng loại (`#2563EB`, `#059669`, `#D97706`, `#DC2626`); toàn bộ lời gọi `QMessageBox` đã được thay thế; kiểm tra các hộp thoại lỗi tạo đề, nhập đề lỗi, chưa hoàn thành, kết thúc giải và chúc mừng đều có tiêu đề + nội dung + chi tiết.
- Biểu tượng ứng dụng: `app_icon.svg` (bảng Sudoku 9×9 nền trắng, 4 ô màu) render thành `app_icon.ico` 7 kích thước (16–256 px); `nap_icon().isNull() == False`; `availableSizes()` có đủ 16, 24, 32, 48, 64, 128, 256; biểu tượng cửa sổ chính, QApplication, cửa sổ thống kê, hộp thoại và ảnh 44×44 trên header đã gắn.
- Taskbar Windows: `SetCurrentProcessExplicitAppUserModelID` trả về 0 (S_OK) và `GetCurrentProcessExplicitAppUserModelID` đọc lại đúng `Sudoku.GraphColoring.Desktop.1`; `QIcon` nạp từ `.ico` có đủ các kích thước.
- Trang UML: dữ liệu hợp lệ (36 lớp, 57 quan hệ, 6 gói); `node --check` không báo lỗi cú pháp cho `common.js`, `diagram.js`, `main.js`.

Các con số ô cho sẵn/bước ở trên chỉ là kết quả chạy thử với đề ngẫu nhiên, không dùng làm số liệu báo cáo. Số liệu báo cáo phải lấy từ `BenchmarkRunner` / kịch bản đo ở Chương 4.

## 8. Việc còn lại

- Chụp ảnh giao diện thật cho Chương 4: giao diện chính, đang giải từng bước, kiểm tra kết quả, bảng thống kê, tạo đề theo độ khó.
- Viết Chương 4 theo đúng chức năng đã có; ghi rõ phần chưa có vào hạn chế hoặc hướng phát triển (xem mục 9).
- Vẽ Hình 3.1 (sơ đồ gói) với 6 gói và cạnh phụ thuộc đúng: `gui → support, search (TieBreak), model, results`; `support → solvers, search, model, results`; `solvers → search, model, results`; `search → model`.
- Thay các chỗ chèn Hình 3.1–3.7 và Bảng 3.1–3.5 của Chương 3; Bảng 3.1 thêm dòng giao diện (đã cài đặt).
- Cập nhật `Walkthrough/walkthrough-gui.md` (đã ghi chú bản thực tế) và `Walkthrough/walkthrough-bao-cao.md` theo đợt này.
- Commit các thay đổi ở kho chính và kho `uml-engine` khi bạn muốn.

## 9. Các cải thiện giao diện chưa làm (backlog)

Cập nhật: 2026-12-21. Từ đợt này trở đi, mọi gợi ý cải thiện giao diện chưa thực hiện đều được ghi vào đây; khi làm xong thì đánh dấu ☑ kèm ngày/commit.

**Định hướng 2026-12-21:** chương trình là **công cụ trực quan hóa thuật toán**, không phải ứng dụng chơi Sudoku thương mại. Ưu tiên các cải thiện giúp người xem hiểu thuật toán đang làm gì và giúp demo/thuyết trình thuận lợi; các tính năng kiểu người chơi (như Gợi ý) được lược bỏ. **Khu vực chọn thuật toán để sau; thanh tốc độ Auto để sau; bản đồ độ bão hòa không làm.**

### 9.1. Hiển thị và trải nghiệm cơ bản

- ☑ **Tương phản ô lỗi:** đã làm 2026-12-20 — ô trùng số nền `#DC2626`, chữ trắng đậm.
- ☑ **Phân biệt ô người dùng và ô cho sẵn:** đã làm 2026-12-20 — số người dùng nhập màu xanh `#1D4ED8`, số cho sẵn màu tối `#0F172A`; bỏ nền pastel theo chữ số.
- ☑ **Tô sáng ô đang chọn** kể cả khi ô đó là ô bộ giải — đã làm 2026-12-20; tái cấu trúc lại thành nền `#2563EB`, chữ trắng, viền `#1E3A8A`.
- ☑ **Làm rõ các ô cùng số với ô đang chọn** — đã làm 2026-12-20; tái cấu trúc thành nền vàng `#FFD43B`, chữ đậm tối, ưu tiên sau nền bộ giải.
- ☑ **Bỏ nút Gợi ý và toàn bộ mã gợi ý** — đã làm 2026-12-21: bỏ `btn_goi_y`, `goi_y_sudoku()`, `hint_cells`, hai màu gợi ý, khối QSS `#hint` (xem mục 2.9).
- ☐ **Câu trạng thái kết thúc ngắn trên `statusBar()`** sau khi giải xong/kẹt/vô nghiệm, để người xem không bỏ lỡ hộp thoại.
- ☐ **Tự chốt kết quả khi gặp `SOLUTION_FOUND` ở chế độ quay lui:** hiện `BacktrackingSolver` còn cần thêm một lần `step()` để trả `FINISHED`, nên bấm Step lần cuối bàn cờ đã đủ 81 số mà chưa báo “Đã giải xong” (phải bấm thêm lần nữa); có thể gọi thêm một `step()` không đổi bàn cờ ngay khi nhận `SOLUTION_FOUND`.
- ☐ **Lịch sử/hoàn tác (Undo/Redo) nước người dùng nhập** (`Ctrl+Z`/`Ctrl+Y` chỉ khi focus không nằm ở ô nhập đề để không giành phím với `QLineEdit`) và **xác nhận trước Reset/NEW GAME/nạp đề** nếu bàn cờ đã bị sửa hoặc bộ giải đã chạy; cần thêm chế độ nút Hủy/Đồng ý cho `ThongBaoDialog`.
- ☐ **Phím tắt và điều hướng bằng bàn phím:** mũi tên di chuyển ô đang chọn (tạo mới nếu chưa chọn), `1–9` nhập số, `Backspace/Delete` xóa, `Esc` bỏ chọn (hoặc dừng Auto nếu đang chạy), phím cho Step/Auto/Pause/Reset; bàn phím tắt phải tránh giành phím khi đang gõ trong ô “ĐỀ SUDOKU” (dùng `QShortcut` theo ngữ cảnh cửa sổ/cửa sổ con hoặc xử lý trong `BoardView.keyPressEvent`), kèm tooltip ghi phím tắt.
- ☐ **Trạng thái focus rõ ràng và thứ tự Tab hợp lý:** thêm viền focus nổi bật trong `theme.qss` cho nút/ô chọn/công tắc; đặt `setTabOrder` theo thứ tự thao tác; sau khi bấm `NumberPad`/Xóa số nên trả focus về bàn cờ để gõ phím tiếp được ngay.
- ☐ **Dấu hiệu thường trực cho chế độ nhập đề tay:** hiện chỉ có dòng `statusBar` tắt sau 6 giây; nên có nhãn/banner “Đang nhập đề tay” và nút “Chốt đề” (hoặc ghi rõ Step/Auto sẽ chốt đề) để người dùng biết đang sửa đề chứ không phải đang chơi.
- ☐ **Lưu/khôi phục thiết lập UI bằng `QSettings`:** độ khó, thuật toán, kiểu phá hòa, công tắc ứng viên, kích thước cửa sổ và vị trí cửa sổ thống kê.
- ☐ **Hộp thoại Trợ giúp/Phím tắt + chú giải màu:** giải thích ý nghĩa các màu ô (cho sẵn, người dùng, bộ giải, lỗi, cùng số), ý nghĩa các chỉ số thống kê (nút, lùi, lựa chọn, bắt buộc, ngõ cụt, độ sâu) và danh sách phím tắt.
- ☐ **Bố cục thích ứng khi thu nhỏ:** cho phép thu gọn/ẩn bớt cột hoặc co bàn cờ để không bị chật trên màn hình 1366×768 và khi tăng scaling Windows.
- ☐ **Chế độ sáng/tối (tùy chọn, ưu tiên thấp):** bổ sung bộ màu tối trong `theme.qss` nếu cần trình chiếu ban đêm.

### 9.2. Tăng giá trị minh họa thuật toán (ưu tiên cao theo định hướng 2026-12-21)

**Khu vực chọn thuật toán — để sau:**

- ☐ **Hiển thị mô tả thuật toán đang chọn:** gọi `SolverFactory.description(loai)` (đã có sẵn trong engine) và hiển thị thêm dòng tóm tắt cấu hình hiệu lực (bộ giải + bộ chọn + kiểu phá hòa) ngay dưới ô chọn thuật toán — làm khu vực chọn thuật toán rõ nghĩa hơn mà không cần thêm thuật toán mới.
- ☐ **Thiết kế lại khu vực chọn thuật toán thành hai nhóm trực quan:** “Cách giải” (Tham lam / Quay lui) và “Cách chọn ô” (Thứ tự cố định / DSATUR) thay cho một combo bốn mục; hiện lựa chọn kiểu phá hòa khi chọn DSATUR, kèm mô tả thuật toán.
- ☐ **Khung “Tùy chọn nâng cao” cho `SolveLimits`:** cho phép đặt `maxNodes` (mặc định 0 = không giới hạn) và `solutionLimit` (mặc định 1); cần kiểm tra dữ liệu nhập và ghi rõ tác động tới trạng thái kết quả.

**Minh họa từng bước và vòng lặp thuật toán:**

- ☐ **Thẻ “Sự kiện gần nhất” + câu giải thích tự nhiên (`StepExplainer`):** dựng từ `StepEvent` (`ASSIGN`, `UNASSIGN`, `SOLUTION_FOUND`, `FINISHED`), bàn cờ trước bước và hiệu số `stats()` giữa hai lần `step()`, không sửa engine:
  - `ASSIGN` + 1 ứng viên trước khi tô → “Ô (r,c) chỉ còn một khả năng là d → tô màu bắt buộc.”
  - `ASSIGN` + ≥2 ứng viên → “Ô (r,c) còn {…} → thử màu nhỏ nhất còn hợp lệ là d (đoán).”
  - `UNASSIGN` + `deadEnds` tăng 1 → “Ô kế tiếp không còn màu nào (ngõ cụt) → lùi, bỏ màu d ở ô (r,c).”
  - `UNASSIGN` + `deadEnds` không tăng → “Đã thử hết các khả năng của ô (r,c) → lùi, bỏ màu d.”
  - `SOLUTION_FOUND` → “Đã tô đủ 81 ô hợp lệ, tìm thấy lời giải.”; `FINISHED` → kết thúc (kẹt/hoàn tất).
  - Thông tin `forcedMoves`/`choicePoints` đếm khi đỉnh được chọn; có thể đối chiếu trực tiếp với số ứng viên của bàn cờ trước bước.
  - Hiển thị trong thẻ riêng (ví dụ đầu cột giữa hoặc trong cửa sổ thống kê), không dùng `statusBar` vì thông báo sẽ bị ghi đè.
- ☐ **Đánh dấu ô vừa thay đổi:** tách khỏi ô đang chọn bằng viền/nhấp nháy: `ASSIGN` vừa xong viền xanh lá; `UNASSIGN` vừa xong viền đỏ/nét đứt và có thể giữ bóng số vừa gỡ (mờ) đến bước kế tiếp — giúp thấy ngay bước quay lui đang xảy ra ở ô nào.
- ☐ **Bảng “nhánh hiện tại / các lần đoán đang mở”:** dựng ngăn xếp từ chuỗi `ASSIGN`/`UNASSIGN` (vào `ASSIGN` thì push, `UNASSIGN` pop đúng đỉnh); mỗi khung ghi ô, màu đang thử, số ứng viên còn lại lúc chọn, đánh dấu “đoán” hay “bắt buộc”; đếm số lần đoán đang mở. Với `StepExplainer`, có thể hiển thị màu đã thử/còn lại của từng khung đoán (thiết kế cũ ở `walkthrough-gui.md` mục 6.6).
- ☐ **Nút “Giải tới cuối” (nhảy tới kết quả):** chạy nốt bộ giải ngay để xem trạng thái và thống kê cuối mà không phải chờ Auto. Lý do: trên đề mẫu, quay lui thường có 4208 nút + 4157 lần lùi + 2 sự kiện kết thúc = 8367 bước; Auto 300 ms/bước sẽ mất khoảng 42 phút. Có thể dùng `solve()` (điền `elapsedNanos`) hoặc vòng lặp `step()` nội bộ rồi cập nhật bàn cờ/thống kê một lần. Khác với thanh tốc độ Auto (đang để sau).
- ☐ **Đề minh họa có chủ đích (preset):** thêm danh sách đề mẫu kèm mô tả hiện tượng để demo/Chương 4:
  - Đề mẫu hiện tại: quay lui thường 4208 nút / 4157 lùi; quay lui DSATUR 51 nút / 0 lùi; tham lam thứ tự cố định kẹt sau 5 nút.
  - Một đề DSATUR vẫn phải quay lui (lọc từ `data/puzzle_bank.txt` hoặc đề viết tay).
  - Một đề vô nghiệm không xung đột (duyệt hết cây) và một đề có ô cho sẵn xung đột (`INVALID_PUZZLE`).
- ☐ **Xem lại bước trước / tua lịch sử:** lưu lịch sử sự kiện (hoặc ảnh chụp 81 số mỗi bước có giới hạn) để sau khi Auto chạy có thể quay lại xem bước đã lùi; triển khai ở mức vừa–lớn vì `Solver` chỉ tiến một chiều.
- ☐ **Thanh thông tin ô đang chọn (inspector) + hover:** hiển thị tọa độ, đỉnh số (0–80), vai trò ô (cho sẵn/người dùng/bộ giải/trống), số ứng viên còn lại; khi di chuột qua ô có thể hiện thông tin ngắn ở thanh trạng thái/thẻ phụ.
- ☐ **Phân biệt hàng/cột/khối khi chọn ô:** thay một sắc xanh nhạt chung bằng ba sắc thái rất nhạt cho 8 ô cùng hàng, 8 ô cùng cột, 4 ô cùng khối còn lại (nhấn mạnh cấu trúc 3 clique của đồ thị Sudoku) kèm chú giải màu gọn ngay dưới bàn cờ.
- ☐ **Lịch sử lượt chạy gần đây trong cửa sổ thống kê:** ghi lại mỗi lần chạy (thuật toán, kiểu phá hòa, trạng thái, nút, lùi, thời gian) để so sánh nhanh các lần chạy trên cùng đề mà không cần chạy lại; khác với so sánh nhiều bộ giải hàng loạt ở mục 9.3.
- ☐ **Bảng mã giả / lưu đồ thuật toán kèm dòng đang chạy (tùy chọn):** hiển thị câu mã giả 5–10 dòng của thuật toán đang chọn và tô sáng dòng tương ứng khi có sự kiện `ASSIGN`/`UNASSIGN`/kết thúc.
- ☐ **Làm rõ nhãn thống kê:** `label_moves` hiện đặt `len(solver_cells)` nên là “số ô bộ giải đang giữ”, không phải tổng số lần tô; đổi tên cho đúng hoặc bổ sung tooltip giải thích `nodes`, `backtracks`, `choicePoints`, `forcedMoves`, `deadEnds`, `maxDepth`.
- ☐ **Hiển thị thời gian chạy:** `SolveResult.elapsedNanos` chỉ được điền khi gọi `solve()` (chế độ `step()` để 0); nếu hiển thị cho Step/Auto cần tự bấm giờ trong GUI (không tính lúc Pause) hoặc dùng cho nút “Giải tới cuối”.
- ☑ **Hiển thị số ứng viên dạng công tắc bật/tắt** trong ô trống — đã làm 2026-12-20; tái cấu trúc thành pill switch SVG + QSS trong hàng `switchRow`, nhãn trạng thái “Tắt”/“Bật”, mặc định tắt; khi bật mới gọi `BoardView._tinh_ung_vien()` và vẽ lưới 3×3.
- ☐ **Thanh tốc độ Auto:** `QSlider`/`QSpinBox` nối với `timer.setInterval(...)` (ví dụ 50–1000 ms). **Để đó, chưa làm theo yêu cầu 2026-12-20.**
- ☐ **Công tắc “Tô màu thật”** để tô 9 chữ số bằng 9 màu phân biệt rõ.
- ☐ ~~**Công tắc “Bản đồ độ bão hòa”**~~ — **không cần làm theo yêu cầu 2026-12-20** (ghi lại để khỏi quên, không ưu tiên).

### 9.3. Chức năng lớn hơn

- ☐ **So sánh nhiều bộ giải trong giao diện** bằng `BenchmarkRunner` (có thể dùng `QThread`); có thể bổ sung nút “So sánh nhanh trên đề hiện tại” chạy 4 thuật toán trên cùng đề rồi hiện bảng trạng thái / số nút / số lần lùi / thời gian.
- ☐ ~~**Chạy `solve()` cho Gợi ý trong luồng riêng** (`QThread`)~~ — **bỏ vì nút Gợi ý đã bị lược bỏ ngày 2026-12-21.**
- ☐ **Dùng `SolutionVerifier` cho nút “Kiểm tra kết quả”** thay cho `BoardView.tim_o_trung`; hiển thị mã lỗi/vị trí ô sai nếu có.

### 9.4. Dọn mã, kiểm thử và tài liệu

- ☑ **Bỏ nút Gợi ý và mã liên quan** — đã làm 2026-12-21: xóa `btn_goi_y`, kết nối tín hiệu, `goi_y_sudoku()`, `hint_cells`, hai hằng màu gợi ý, khối QSS `#hint`; cập nhật Walkthrough và UML.
- ☐ **Tách `gui/main.py`** thành các nhóm phương thức ngắn hơn (trạng thái giải, nạp đề, tương tác bàn cờ, kiểm tra) — đã tách phần dựng giao diện trong `__init__` thành các khối và file `theme.*`, nhưng các phương thức xử lý vẫn nằm trong `main.py`.
- ☑ **Gom CSS lặp** trong `control_panel.py`/`stats_panel.py` về một chỗ — đã làm 2026-12-20 (`gui/theme.qss`, `gui/theme.py`, `gui/assets/switch_*.svg`).
- ☑ **Gắn dữ liệu `Difficulty` trực tiếp vào `combo_do_kho`** — đã làm 2026-12-21 (`combo_do_kho.addItem(..., Difficulty.EASY/MEDIUM/HARD/EXPERT)`; NEW GAME đọc `currentData()`, bỏ nút “Độ khó” và ánh xạ theo chỉ số).
- ☐ **Thêm script kiểm thử GUI headless** cố định trong repo cho các trạng thái nút/khóa thao tác.
- ☐ **Chụp ảnh giao diện thật cho Chương 4** (giao diện chính, đang giải, kiểm tra, bảng thống kê, tạo đề).
- ☐ **Cập nhật Walkthrough và `uml-engine/data/classes_gui.json`** mỗi khi thêm lớp/phương thức mới.

### 9.5. Quy ước giữ nguyên

- **Nhãn tiếng Anh:** theo yêu cầu, giữ nguyên `NEW GAME`, `Step`, `Auto`, `Pause`, `Reset` và tiêu đề “Sudoku - Graph Coloring”; chỉ sửa các chuỗi tiếng Việt thiếu dấu.
- **Không sửa engine** khi thêm phần minh họa giao diện nếu API công khai đã đủ dùng; nếu buộc phải sửa engine thì ghi rõ lý do và cập nhật tài liệu/UML.
- **Phong cách mã giao diện (từ 2026-12-20):** viết clean, chỉn chu; gom màu sắc/kích thước/trạng thái vào `gui/theme.qss` và dùng `objectName`/dynamic property thay vì `setStyleSheet` inline; mọi cải thiện chưa làm phải ghi vào backlog mục 9.
