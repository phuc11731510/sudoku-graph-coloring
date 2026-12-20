# Walkthrough: Đồng bộ giao diện PySide6 vào dự án

Cập nhật: 2026-12-21 (đổi biểu tượng ứng dụng sang bảng Sudoku 9×9 nền trắng với 4 ô màu; thêm `.ico` đa kích thước và AppUserModelID để taskbar Windows dùng biểu tượng riêng thay vì icon Python; gộp nút Độ khó vào NEW GAME theo độ khó đang chọn; thêm chế độ nhập đề bằng tay từ bàn cờ trống, bấm lại đúng số để xóa; bỏ nút Gợi ý; thêm nút Half-step + Step hai pha, thẻ diễn biến trực quan EventVisual + dải nhánh dưới bàn cờ, lịch sử xem lại, nút Finish, phím tắt, hoàn tác/làm lại, xác nhận trước thao tác xóa và viền focus/thứ tự Tab). Trạng thái: **đã kéo commit `776ed41` (“Add Sudoku GUI”), đã sửa mục 3.1 trong Google Doc, đã đồng bộ dữ liệu UML, đã sửa nhóm lỗi giao diện 1–7, đã tái cấu trúc giao diện, đã thay hộp thoại thông báo, đổi biểu tượng, gộp chọn độ khó, thêm nhập đề bằng tay, bỏ Gợi ý, thêm minh họa thuật toán + Finish + phím tắt + hoàn tác/xác nhận; chia Step thành Half-step xem trước + Step thực hiện, thay panel chữ bằng EventVisual và bỏ khung chấm focus mặc định (outline:none); đã chạy thử lại.**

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
| `MainWindow` | `QMainWindow` | Cửa sổ chính; ghép các widget, nối nút/phím tắt với engine, giữ bộ giải/trace/lịch sử/bước chờ xem trước (`BuocCho`)/timer/cửa sổ thống kê, điều phối nhập đề bằng tay, hoàn tác và xác nhận |
| `BoardView` | `QWidget` | Tự vẽ bàn cờ bằng `QPainter`, chọn ô, tô màu theo trạng thái, làm nổi ô cùng số/ứng viên, vẽ dấu ô vừa thay đổi + bóng số vừa gỡ + chấm đoán + xem trước nửa bước (`XemTruocO`); phát tín hiệu nhập/xóa/lệnh cho `MainWindow` |
| `TracePanel` | `QWidget` | Thẻ dòng sự kiện ngay dưới bàn cờ: nhãn bước (có “xem trước”/“đang xem lại”), nút ‹/›, khối trực quan `EventVisual`, tóm tắt nhánh dạng màu và `BranchStrip` |
| `EventVisual` | `QWidget` | Vẽ khối sự kiện trực quan: ô hành động màu + glyph, nhãn loại, tiêu đề ngắn, các viên màu ứng viên/lý do ngắn; câu đầy đủ nằm trong tooltip |
| `FocusBangPhimFilter` | `QObject` | Bộ lọc `FocusIn`/`FocusOut`: chỉ đặt property `focus_bang_phim="true"` khi focus đến từ Tab/Backtab/Shortcut để QSS vẽ viền focus bàn phím; click chuột không hiện viền |
| `BranchStrip` | `QWidget` | Tự vẽ thanh đường đi (đoạn vàng = đoán, xám = bắt buộc) và các chip đoán đang mở kèm màu đang thử/màu còn thử; tooltip liệt kê khung |
| `SolverTrace` | thuần Python | Theo dõi `StepEvent`, bàn cờ trước bước và hiệu số thống kê để dựng câu giải thích, ngăn xếp khung đoán; kèm các dataclass `TraceView`, `FrameView`, `HistoryEntry` |
| `ControlPanel` | `QScrollArea` | Ô nhập đề, nút Nhập đề, chọn độ khó + NEW GAME, chọn thuật toán, công tắc ứng viên, các nút Half-step/Step/Auto/Pause/Reset/Finish/Check result |
| `NumberPad` | `QWidget` | Lưới 3×3 các nút số 1–9 và nút “Xóa số” |
| `StatsPanel` | `QWidget` | Hiển thị trạng thái và các bộ đếm trong cửa sổ thống kê riêng |
| `ThongBaoDialog` | `QDialog` | Hộp thoại thông báo đồng bộ QSS cho các loại info/success/warning/error; hỗ trợ thêm chế độ hai nút Hủy/Đồng ý cho `xac_nhan()` |

### 2.2. Phụ thuộc thực tế của gói `gui`

Các tệp trong `gui/` chỉ import PySide6, các module nội bộ `gui.*` và các phần của engine như sau:

- `gui/main.py` import:
  - `sudoku_engine.support.puzzle_bank.PuzzleBank`
  - `sudoku_engine.support.solver_factory.SolverFactory`, `SolverKind`
  - `sudoku_engine.support.puzzle_generator.PuzzleGenerator`
  - `sudoku_engine.model.puzzle.Puzzle`
  - `sudoku_engine.results.solve_result.SearchStats`, `SolveLimits`, `SolveStatus`
  - `sudoku_engine.results.step_event.StepKind`
  - các module nội bộ `gui.trace_panel.TracePanel`, `gui.solver_trace.SolverTrace`, `HistoryEntry`, `gui.board_view.BoardView`, ...
- `gui/control_panel.py` import thêm `sudoku_engine.search.vertex_selector.TieBreak` (kiểu phá hòa) và `sudoku_engine.support.puzzle_generator.Difficulty` (gắn dữ liệu cho `combo_do_kho`).
- `gui/solver_trace.py` chỉ import `sudoku_engine.results.solve_result` (`SearchStats`, `SolveResult`, `SolveStatus`) và `sudoku_engine.results.step_event` (`StepEvent`, `StepKind`); thuần Python, không import PySide6.
- `gui/trace_panel.py` chỉ import PySide6 và `gui.solver_trace` (`FrameView`, `TraceView`, `tao_view_ban_dau`), không import engine.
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
| Half-step | Lần 1: tạo bộ giải/trace nếu chưa có rồi gọi trước một `step()` (và gom `FINISHED` nếu gặp `SOLUTION_FOUND` ở quay lui) nhưng **chưa đổi bàn cờ/lịch sử**; lưu `BuocCho`, vẽ xem trước trên bàn cờ (`BoardView.preview`) và trên `EventVisual`; nút Half-step vẫn bật (property `cho_chot=true`) để **bấm lần 2 chốt bước**, ‹/› lịch sử tạm tắt. Lần 2: chốt như Step |
| Step | Nếu đang có bước chờ (`BuocCho`) thì chốt: thêm mục vào lịch sử, áp dụng bàn cờ/thống kê/`TracePanel`, hiện hộp thoại nếu kết thúc. Nếu chưa có bước chờ thì **chuẩn bị xem trước** (chưa tô ngay); bấm Step lần nữa mới thực sự tô/gỡ. Khi đang xem lại lịch sử thì Step tiến một mốc lịch sử |
| Auto | `QTimer` 300 ms chạy bước đầy đủ (bỏ qua pha xem trước): nếu đang có bước chờ thì chốt bước đó trước, sau đó mỗi nhịp chuẩn bị + chốt ngay; nếu đang xem lại lịch sử thì phát lại các mốc đã ghi; dừng khi tới mốc mới nhất và bộ giải kết thúc |
| Pause | Dừng timer, giữ nguyên trạng thái giải hiện tại |
| Reset | Hỏi xác nhận nếu có thay đổi/bộ giải đã chạy; dừng timer, xóa bộ giải, lịch sử bước, lịch sử hoàn tác, thống kê và thẻ dòng sự kiện; đưa bàn cờ về `given_board` (giữ số đề/nhập tay) |
| Check result | Báo nếu còn ô trống, nếu có số trùng hàng/cột/khối, hoặc chúc mừng nếu bàn cờ đủ 81 ô hợp lệ |
| Chọn độ khó | Chọn Dễ / Trung bình / Khó / Chuyên gia trong `combo_do_kho`; dòng nhắc “Chọn độ khó rồi bấm NEW GAME để tạo đề mới.” và nút NEW GAME nằm ngay dưới |
| Bảng thống kê | Nút ☰ mở/đóng một cửa sổ nhỏ riêng (`QDialog` không chặn) chứa `StatsPanel`; lần đầu căn giữa cửa sổ chính; không chiếm chỗ hay làm co cột điều khiển bên phải; hiển thị trạng thái, số nút, số lần lùi, số ô đã tô, số lần chọn, số bước bắt buộc, số ngõ cụt, độ sâu tối đa |
| Finish | Tạo bộ giải mới theo thuật toán/kiểu phá hòa đang chọn rồi gọi `solve()` từ đề gốc ngay lập tức; dừng Auto nếu đang chạy; điền bàn cờ cuối, cập nhật bảng thống kê, thẻ sự kiện (có thời gian ms), tự mở cửa sổ thống kê nếu đang ẩn và báo ngắn trên `statusBar`; bị tắt khi bộ giải đã kết thúc ở mốc hiện tại |
| Dòng sự kiện trực quan | `TracePanel` + `EventVisual` ngay dưới bàn cờ: ô hành động màu 42×42 (glyph số màu/mũi tên gỡ/dấu ✓/…), badge loại sự kiện, tiêu đề ngắn (“Sắp tô ô (r,c) = d”, “Đã gỡ màu d ở ô (r,c)”…), hàng viên màu ứng viên (màu chọn tô đậm, màu đã thử gạch đỏ, còn lại xám) kèm lý do ngắn (“còn 3 khả năng”, “ngõ cụt → lùi”…); câu đầy đủ + chi tiết trong tooltip; dựng từ `StepEvent` + bàn cờ trước bước + hiệu số `stats()`, không sửa engine |
| Dấu ô vừa thay đổi & chấm đoán | `BoardView.last_change` vẽ viền xanh lá `#059669` quanh ô vừa tô, viền đỏ nét đứt `#DC2626` quanh ô vừa gỡ kèm bóng số vừa gỡ (khi tắt ứng viên); các ô là khung đoán đang mở có chấm vàng `#F59E0B` ở góc trên-phải. Khi nửa bước xem trước: ô sắp tô nền tím nhạt `#EEF2FF`, viền tím nét đứt `#4F46E5`, bên trong vẽ 3×3 khít ứng viên với màu sẽ chọn tô `#4F46E5`; ô sắp gỡ nền/hiền đỏ `#FEE2E2`/`#DC2626`; ô sắp kẹt vẽ nền đỏ nhạt + viền nét đứt + dấu × |
| Nhánh hiện tại | `BranchStrip` vẽ thanh đường đi (đoạn vàng = đoán, xám = bắt buộc) và các chip lần đoán đang mở (tọa độ, màu đang thử, màu còn thử); tóm tắt “Sâu … · … đoán · … bắt buộc”; tooltip liệt kê các khung gần nhất; tham lam hiện thông báo một nhánh không quay lui |
| Lịch sử bước & xem lại | Mỗi bước lưu ảnh chụp 81 số (`bytes`), bản sao `SearchStats` và `TraceView`, giữ tối đa 1000 mốc; nút ‹/› trong thẻ dòng sự kiện xem bước trước/sau; `Step`/`Auto` khi đang xem lại sẽ phát lại lịch sử rồi mới đi tiếp; bàn cờ và thống kê hiển thị đúng mốc đang xem |
| Phím tắt | Bàn cờ có focus: mũi tên di chuyển ô đang chọn (chưa chọn thì bắt đầu (0,0)), 1–9 nhập, Backspace/Delete xóa, Esc bỏ chọn hoặc dừng Auto, Space = Step (lần đầu chuẩn bị xem trước, lần sau chốt), A = Auto, P = Pause. Toàn cục: Ctrl+R = Reset, Ctrl+Z/Ctrl+Y = hoàn tác/làm lại (khi focus ở ô nhập đề thì hoàn tác/làm lại chữ của ô nhập) |
| Hoàn tác / làm lại | `Ctrl+Z`/`Ctrl+Y` hoàn tác/làm lại từng thao tác nhập/xóa của người dùng ở cả chế độ thường và nhập đề tay (lưu `board`, `given_board`, `user_cells`); đưa ô vừa sửa vào trạng thái chọn; xóa lịch sử khi nạp đề/Reset/bắt đầu giải |
| Xác nhận thao tác xóa | Trước Reset, NEW GAME hoặc Nhập đề khi bàn cờ đã bị sửa/bộ giải đã chạy, `ThongBaoDialog.xac_nhan()` hỏi hai nút Hủy/Đồng ý; hủy giữ nguyên trạng thái (nếu Auto đang chạy thì tạm dừng trong lúc hỏi và chạy lại khi hủy) |
| Focus & Tab | Viền focus xanh 2 px trong `theme.qss` cho nút/công tắc **chỉ khi focus đến từ bàn phím** (Tab/Backtab/Shortcut) qua dynamic property `focus_bang_phim` do `FocusBangPhimFilter` đặt; click chuột không hiện viền focus; `outline: none` trên `QPushButton`, `QLineEdit`, `QComboBox`, công tắc để bỏ khung chấm mặc định của Windows khi Tab; `_dat_thu_tu_tab()` đặt thứ tự Tab: nút ☰ → bàn cờ → nút lịch sử → Half-step → Step → Auto → Pause → Reset → Finish → Check result → bảng số → ô nhập/điều khiển; khởi động đặt focus ở bàn cờ |

Các nhãn trong ô chọn thuật toán (theo `SolverFactory.displayName`): “Quay lui thường”, “Quay lui DSATUR”, “Tham lam thứ tự cố định”, “Tham lam DSATUR”. Hai lựa chọn trong ô “KIỂU PHÁ HÒA”: “Chỉ số nhỏ nhất” và “Nhiều ô kề chưa tô nhất”; lựa chọn này chỉ có tác dụng khi thuật toán là DSATUR.

### 2.4. Luồng chạy chính trong mã

```text
MainWindow.__init__
  → tạo BoardView, TracePanel, ControlPanel, NumberPad, StatsPanel
  → nạp SolverFactory.allKinds() vào combo_thuat_toan
  → nối currentIndexChanged của combo_thuat_toan với cap_nhat_tuy_chon_pha_hoa để ẩn/hiện khung_pha_hoa
  → nối tín hiệu nút, tín hiệu bàn cờ (yeuCauNhapSo / yeuCauXoa / yeuCauLenh), nút lịch sử ‹/›
  → tạo QShortcut Ctrl+Z / Ctrl+Y / Ctrl+R; đặt thứ tự Tab; đặt focus ban đầu ở bàn cờ

Người dùng bấm Step lần đầu (hoặc Auto)
  → buoc_tiep_theo()
  → nếu đang xem lại lịch sử: _hien_thi_muc_lich_su(vi_tri + 1) rồi quay về
  → ghép đề gốc từ given_board + user_cells qua _chuoi_de_goc() (không lấy ô bộ giải)
  → Puzzle.fromString(chuoi_de)
  → SolverFactory.create(loai, combo_pha_hoa.currentData()); begin(puzzle, SolveLimits.defaults())
  → nếu board() is None: _xoa_trang_thai_giai(); báo “Đề Sudoku không hợp lệ”
  → _khoi_tao_trace_va_lich_su(loai, ten): tạo SolverTrace, thêm mốc ban đầu (81 ô gốc, SearchStats rỗng)
  → _thuc_hien_buoc_that():
     solver.step() → _ghi_nhan_su_kien() tính TraceView, thêm vào history
     nếu gặp SOLUTION_FOUND ở quay lui: gọi thêm solver.step() để lấy FINISHED
     _hien_thi_muc_lich_su(len(lịch sử)-1): cập nhật BoardView, solver_cells, last_change,
       guess_cells, TracePanel, StatsPanel, trạng thái nút
  → nếu solver.isFinished(): dừng timer, hiện hộp thoại kết quả

Người dùng bấm Finish
  → giai_toi_cuoi(): dừng timer; dựng đề gốc; SolverFactory.create().solve(puzzle, limits)
  → nếu INVALID_PUZZLE: xóa trạng thái, báo lỗi
  → thay solver bằng bộ giải vừa chạy xong; xóa lịch sử bước/hoàn tác; bàn cờ điền kết quả cuối;
     TracePanel hiện thẻ “Chạy nhanh” (số nút, lần lùi, thời gian ms); StatsPanel cập nhật;
     tự mở stats_window nếu đang ẩn; statusBar báo kết quả
  → trạng thái kết thúc: Step/Auto/Finish tắt, Reset bật; khóa thuật toán và bàn cờ tới khi Reset

Người dùng bấm ‹ / › hoặc Auto khi đang xem lại lịch sử
  → buoc_truoc_lich_su()/buoc_sau_lich_su() hoặc buoc_tiep_theo()/chay_tu_dong()
  → _hien_thi_muc_lich_su(vi_tri): đặt lại board.board từ bytes, solver_cells, last_change,
     guess_cells, TracePanel (đánh dấu “đang xem lại”), StatsPanel (trạng thái “Đang xem lại”) và nút
  → tới mốc mới nhất: solver thật tiếp tục từ trạng thái sẵn có của nó

Người dùng chọn độ khó rồi bấm NEW GAME
  → nap_de_mau(): nếu có thay đổi/bộ giải đã chạy thì _xac_nhan_mat_trang_thai() (Hủy dừng lại; Đồng ý đi tiếp)
  → PuzzleBank.fromFile("data/puzzle_bank.txt") (đọc một lần rồi giữ lại)
  → PuzzleGenerator(bank).generate(combo_do_kho.currentData())
  → đưa chuỗi đề mới lên BoardView, tắt nhập đề tay, _xoa_trang_thai_giai() (xóa solver, lịch sử, hoàn tác, thống kê)
  → thông báo ngắn “Đã tạo đề mới mức độ …” trên statusBar

Người dùng nhập/xóa số (NumberPad, phím bàn cờ)
  → BoardView phát yeuCauNhapSo/yeuCauXoa/yeuCauLenh → MainWindow.nhap_so_tu_ban_phim()/xoa_so_dang_chon()/xu_ly_lenh_ban_co()
  → kiểm tra khóa bàn cờ, ô đang chọn, ô đề/bộ giải/nhập đề tay
  → _dat_gia_tri_o() cập nhật board/given_board/user_cells và ghi BuocSuaO vào lich_su_sua
  → Ctrl+Z/Ctrl+Y: hoan_tac()/lam_lai() áp dụng lại BuocSuaO (hoặc gọi undo/redo của ô nhập đề khi ô đó có focus)

Người dùng bấm Nhập đề Sudoku khi ô nhập trống
  → nhap_de_sudoku(): nếu có thay đổi/bộ giải đã chạy thì hỏi xác nhận
  → board.set_puzzle("." * 81), _xoa_trang_thai_giai(), _dat_nhap_de_tay(True)
  → người dùng chọn ô và nhập số: _dat_gia_tri_o ghi vào board + given_board (hoàn tác được)
  → bấm Step/Auto: _dat_nhap_de_tay(False) rồi bắt đầu bộ giải

Người dùng bấm Reset
  → reset_tat_ca(): nếu có thay đổi/bộ giải đã chạy thì hỏi xác nhận; hủy thì giữ nguyên
  → _xoa_trang_thai_giai(): dừng timer, solver = None, xóa lịch sử bước/hoàn tác, thống kê, TracePanel
  → board.reset_board()
```

Ghi chú 2026-12-21: luồng Step/Auto ở trên được cập nhật thêm pha **Half-step** (`BuocCho`) — xem mục 2.11; Step lần đầu chỉ chuẩn bị xem trước, Step lần sau mới chốt vào bàn cờ/lịch sử, còn Auto vẫn chạy bước đầy đủ.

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
| Đang xem lại lịch sử (solver đã dừng hoặc đã xong) | Bật (phát lại) | Bật (phát lại) | Tắt | Khóa | Khóa |
| Đang Auto | Tắt | Tắt | Bật | Khóa | Khóa |
| Đã kết thúc | Tắt | Tắt | Tắt | Khóa | Khóa (bấm Reset để mở khóa/sửa) |

Từ 2026-12-21, luật khóa là `khoa = (solver is not None) or timer.isActive()`: hễ đã có bộ giải (đang chạy, đã xong hoặc đang xem lại) thì `combo_thuat_toan`, `combo_pha_hoa` và việc nhập/xóa bàn cờ đều bị khóa cho đến khi Reset; trước đây sau khi giải xong các điều khiển được mở lại. Nút `Finish` bật khi chưa kết thúc ở mốc hiện tại (kể cả lúc Auto đang chạy — bấm sẽ dừng Auto và chạy nhanh) và tắt khi bộ giải đã xong ở mốc mới nhất.

Bổ sung 2026-12-21 (Half-step/Step hai pha): khi đang có `buoc_cho` thì nút Half-step **vẫn bật** (`cho_chot=true`) để bấm lần 2 chốt bước chờ, ‹/› bị tắt, Step cũng bật để chốt, Auto bật (nhịp đầu chốt bước chờ rồi chạy tiếp bước đầy đủ), Reset/New Game/Nhập đề hỏi xác nhận và sẽ hủy bước chờ nếu đồng ý; `khoa` vẫn đúng vì đã có solver. Khi đang xem lại lịch sử mà bộ giải chưa kết thúc thì Half-step vẫn bật (bấm sẽ về mốc mới nhất và xem trước bước kế tiếp); chỉ tắt khi đang Auto hoặc bộ giải đã kết thúc thật sự. Bảng trên giữ nguyên cho trạng thái không có bước chờ.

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

- `gui/control_panel.py`: bỏ `btn_goi_y` khỏi thẻ QUÁ TRÌNH GIẢI; các nút còn lại là Step, Auto, Pause, Reset, Check result.
- `gui/main.py`: bỏ kết nối `btn_goi_y.clicked`, bỏ phương thức `goi_y_sudoku()` và các nhánh kiểm tra `hint_cells` trong `xoa_so_dang_chon()`, `nhap_so_tu_ban_phim()`.
- `gui/board_view.py`: bỏ `hint_cells`, hai hằng màu `MAU_NEN_GOI_Y`/`MAU_CHU_GOI_Y`, nhánh vẽ ô gợi ý và kiểm tra khóa ô gợi ý.
- `gui/theme.qss`: bỏ khối `QPushButton#hint`.
- Hệ quả: không còn nút Gợi ý, màu cam nhạt hay trạng thái ô gợi ý; muốn nhập đề thì dùng nhập tay/New Game, muốn quan sát thuật toán thì dùng Step/Auto/Pause/Reset.


### 2.10. Minh họa thuật toán, Finish, lịch sử, phím tắt, hoàn tác/xác nhận (2026-12-21)

**Bố cục thẻ bàn cờ (trái):**

- `BoardView` và `TracePanel` nằm chung trong `boardCard`: `BoardView` giãn theo chiều cao, `TracePanel` cao cố định 166 px nằm dưới (cách 8 px). Trên cửa sổ 1200×800 đo được: `BoardView` 514×499, bàn cờ vẽ vuông ~459 px (tỉ lệ `TY_LE_BAN_CO = 0.92` dùng chung cho cả vẽ và bắt chuột), `TracePanel` 514×166 ở y=520; nhờ vậy bàn cờ dịch lên phía trên và phần dưới dùng để thể hiện dòng sự kiện + nhánh.
- (Đã thay giao diện thẻ ở mục 2.11) `TracePanel` hiện gồm: hàng tiêu đề “DÒNG SỰ KIỆN” + nhãn bước + hai nút ‹/› (`traceNav`); khối `EventVisual` cao 58 px vẽ ô hành động + badge + tiêu đề ngắn + viên màu/lý do ngắn; hàng “NHÁNH HIỆN TẠI” + tóm tắt màu; `BranchStrip` cao 42 px.
- `BranchStrip` vẽ thanh đường đi chia đều theo số khung (vàng `#F59E0B` = đoán, xám `#CBD5E1` = bắt buộc, khung cuối đậm hơn) và các chip đoán đang mở từ phải sang trái (tọa độ, màu đang thử / chờ thử, các màu còn thử; chip mới nhất nền `#FEF3C7` viền `#D97706`, chip cũ hơn nền `#FFFBEB` viền `#FCD34D`), bỏ bớt chip cũ thành `+N` khi không đủ chỗ. Tooltip liệt kê tối đa 12 khung cuối kèm nhãn đoán/bắt buộc. Khi thuật toán là tham lam, dải hiện “Tham lam đi một nhánh duy nhất, không có lần đoán đang mở.”; khi chạy nhanh bằng `solve()`, hiện thông báo không ghi lịch sử từng bước.

**Mô hình `gui/solver_trace.py` (thuần Python):**

- `FrameView(hang, cot, mau, con_lai, la_doan, so_ung_vien)` và `TraceView(so_buoc, loai_su_kien, nhan, nhan_loai, cau, chi_tiet, khung, do_sau, so_doan_dang_mo, la_quay_lui, thay_doi, che_do_nhanh, ung_vien, mau_truoc, ly_do)` là dữ liệu bất biến để `TracePanel`/`EventVisual`/`BoardView`/lịch sử hiển thị; `ly_do` là lý do ngắn cho khối trực quan, `cau`/`chi_tiet` giữ câu đầy đủ cho tooltip.
- `HistoryEntry(board: bytes, stats: SearchStats, view: TraceView)` là một mốc lịch sử; `SolverTrace` giữ `_frames`, `so_buoc`, `la_quay_lui`, `ten_thuat_toan` và tạo `TraceView` qua `ghi_nhan(event, board_truoc, stats_truoc, stats_sau, trang_thai_ket_thuc=None)`; `view_ket_qua_nhanh(ket_qua)` tạo thẻ cho lần chạy `solve()`.
- Với `ASSIGN`: tính lại tập ứng viên của ô từ bàn cờ **trước** bước (`ung_vien_tai_o` theo đúng hàng/cột/khối như engine). 1 ứng viên → badge `BẮT BUỘC`; ≥2 và là lần thử đầu của khung → `ĐOÁN`; nếu đang thử tiếp một ô vừa gỡ màu (khung treo `mau=0` cùng tọa độ) → `ĐỔI MÀU` kèm câu “Màu cũ … không thành công → thử màu …” và chi tiết ứng viên ban đầu/đã thử/còn thử. Tham lam dùng badge `TÔ MÀU`, câu “tô màu nhỏ nhất …”, không gọi là đoán.
- Với `UNASSIGN`: so sánh `stats_sau.deadEnds > stats_truoc.deadEnds` để biết có ngõ cụt ở nhánh sâu hơn ngay trước bước lùi (`NGÕ CỤT`) hay chỉ nhánh thử màu thất bại (`LÙI`). Nếu khung còn ứng viên chưa thử → “không thành công → gỡ màu để thử màu khác”; nếu không còn → “Đã thử hết các khả năng của ô … → lùi”. Sau khi gỡ, khung treo lại nếu còn màu, hoặc bị bỏ nếu kiệt.
- `SOLUTION_FOUND` → badge `LỜI GIẢI`; `FINISHED` → badge theo trạng thái (`HOÀN TẤT`, `BỊ KẸT`, `VÔ NGHIỆM`, `GIỚI HẠN`, `KHÔNG HỢP LỆ`); thẻ chạy nhanh ghi thêm thời gian ms từ `elapsedNanos`.
- Ngăn xếp khung chỉ dựng cho quay lui (tham lam để rỗng); khi `ASSIGN` vào ô mới thì push khung, khi `ASSIGN` vào đúng ô vừa `UNASSIGN` còn màu thì tiếp tục khung cũ, khi `UNASSIGN` hết màu thì pop. Kiểm thử trên toàn bộ đề mẫu với quay lui thường khớp tuyệt đối: số nhãn `BẮT BUỘC` = `stats.forcedMoves` (1878), `ĐOÁN` = `stats.choicePoints` (1084), `NGÕ CỤT` = `stats.deadEnds` (1246), tổng `LÙI` + `NGÕ CỤT` = `stats.backtracks` (4157), khung cuối sâu 51 = `maxDepth`.
- `tao_view_ban_dau()` trả thẻ “SẴN SÀNG / Chưa bắt đầu — bấm Step hoặc Auto để theo dõi thuật toán.”

**Trên bàn cờ (`gui/board_view.py`):**

- `last_change = ("assign"/"unassign", hang, cot, mau)` được vẽ sau lưới: viền xanh lá `#059669` (2,5 px) cho ô vừa tô; viền đỏ nét đứt `#DC2626` (2,2 px) cho ô vừa gỡ, kèm bóng số vừa gỡ màu đỏ alpha 90 khi ô trống và công tắc ứng viên tắt. Nếu ô vừa thay đổi cũng đang được chọn, viền chọn xanh lùi vào trong 4 px để hai viền không đè nhau.
- `guess_cells`: tập ô là khung đoán đang có màu; mỗi ô được vẽ chấm vàng `#F59E0B` bán kính `max(2, o*0.055)` ở góc trên-phải để nối trực quan với chip đoán của dải nhánh.
- `BoardView` phát tín hiệu `yeuCauNhapSo(int)`, `yeuCauXoa()`, `yeuCauLenh(str)`; `keyPressEvent` xử lý mũi tên (di chuyển `selected_cell`, chưa chọn thì chọn (0,0)), `Esc` → `"esc"`, `Space` → `"step"`, `A` → `"auto"`, `P` → `"pause"`, phím 1–9 → nhập số, Backspace/Delete → xóa; mọi thay đổi dữ liệu ô đi qua `MainWindow` để hoàn tác/xác nhận/lịch sử tập trung. `kiem_tra_chuoi_de()` được tách thành staticmethod dùng chung bởi `set_puzzle()` và `nhap_de_sudoku()`.

**Luồng trong `MainWindow`:**

- Trạng thái thêm: `solver`, `trace`, `lich_su` (tối đa 1000 `HistoryEntry`), `vi_tri_lich_su` (bắt đầu -1), `lich_su_sua`, `lich_su_lam_lai` (các `BuocSuaO`).
- `_thuc_hien_buoc_that()` gọi `solver.step()`, ghi sự kiện; nếu nhận `SOLUTION_FOUND` mà bộ giải chưa `isFinished()` (quay lui) thì gọi thêm một `step()` để lấy `FINISHED` (không đổi bàn cờ) rồi mới hiển thị kết quả/hộp thoại. Nhờ vậy bấm `Step` lần cuối đã báo “Đã giải xong” ngay.
- `_hien_thi_muc_lich_su(vi_tri)` dựng lại `board.board`, `solver_cells`, `last_change`, `guess_cells`, `TracePanel`, `StatsPanel` và trạng thái nút từ mốc; đang xem lại thì StatsPanel ghi “Đang xem lại”, `TracePanel` thêm “· đang xem lại”. `buoc_truoc_lich_su()`/`buoc_sau_lich_su()` bị chặn khi Auto đang chạy; `buoc_tiep_theo()` và `Auto` phát lại lịch sử trước khi gọi `step()` mới.
- `giai_toi_cuoi()`: dừng timer, dựng `Puzzle` từ `_chuoi_de_goc()`, tạo bộ giải mới và gọi `solve()`; trạng thái `INVALID_PUZZLE` báo lỗi và xóa trạng thái; ngược lại thay `solver`, xóa lịch sử bước/hoàn tác, điền bàn cờ cuối, dựng `TraceView` từ `view_ket_qua_nhanh`, cập nhật thống kê, tự mở `stats_window` nếu đang ẩn và báo `statusBar` kèm số ms. Trên đề mẫu: quay lui thường 4208 nút / 4157 lùi (~104 ms đo thử offscreen), quay lui DSATUR 51/0, tham lam thứ tự cố định kẹt sau 5 nút, tham lam DSATUR 51/0.
- `_co_thay_doi_can_xac_nhan()`: có bộ giải (`solver is not None`), hoặc `user_cells` khác rỗng, hoặc đang nhập đề tay mà `given_board` có số. `_xac_nhan_mat_trang_thai()` gọi `ThongBaoDialog.xac_nhan()` (hai nút Hủy/Đồng ý); nếu Auto đang chạy thì dừng timer trong lúc hỏi và bật lại nếu người dùng Hủy. Dùng cho `reset_tat_ca()`, `nap_de_mau()`, `nhap_de_sudoku()`.
- Hoàn tác: `_dat_gia_tri_o()` ghi `BuocSuaO` (giá trị TRƯỚC/SAU của `board`, `given_board` và tư cách `user_cells`); `hoan_tac()`/`lam_lai()` bỏ qua ô nhập đề (để `QLineEdit` tự undo/redo chữ), tôn trọng khóa bàn cờ, áp dụng lại và chọn ô vừa sửa. Lịch sử hoàn tác bị xóa khi nạp đề/Reset/bắt đầu giải.
- Phím tắt: `QShortcut` cửa sổ cho `Ctrl+Z`, `Ctrl+Y`, `Ctrl+R`; `BoardView` phát lệnh cho `Space/A/P/Esc`. `Esc` đang Auto thì dừng Auto trước, không thì bỏ chọn ô. `F1` chưa gắn vì hộp thoại Trợ giúp nằm trong phần để sau.
- Focus/Tab: `_dat_thu_tu_tab()` nối chuỗi `btn_an_thong_ke → board → btn_truoc → btn_sau → Step → Auto → Pause → Reset → Finish → Kiểm tra → 1..9 → Xóa số → ô nhập → Nhập đề → combo độ khó → NEW GAME → combo thuật toán → combo phá hòa → công tắc ứng viên`; Qt tự bỏ qua widget đang ẩn/khóa.
- `ThongBaoDialog`: thêm tham số `co_huy`, `chu_nut_dong`, `chu_nut_huy`; nút phụ `dialogButtonSecondary`; `ThongBaoDialog.xac_nhan(...) -> bool` trả `True` khi `exec() == Accepted`. Các hộp thoại một nút cũ giữ nguyên nút “Đóng”.
- Theme: còn `tracePanel`, `traceHeading`, `traceStep` (thêm `[xem_truoc="true"]`), `traceNav`, `branchHeading`, `branchSummary`, nút `halfstep`/`finish`, `dialogButtonSecondary` và các luật `:focus` cho nút/ô chọn/công tắc (viền 2 px xanh `#2563EB`, riêng nút chính hộp thoại dùng `#1E3A8A`); đã bỏ `traceBadge`/`traceText`/`traceDetail` khi chuyển sang `EventVisual`.

### 2.11. Half-step xem trước, Step hai pha, thẻ diễn biến trực quan và sửa khung focus (2026-12-21)

**Vì sao đổi:** (1) bấm Step trước đây tô màu ngay nên khó thấy thuật toán đang chọn ô nào, vì sao chọn màu đó; (2) thẻ dòng sự kiện cũ nhiều chữ, khó đọc nhanh; (3) khi Tab/điều hướng bàn phím trên Windows, nút nhận thêm khung chấm đen bên trong viền focus xanh (do style Windows vẽ focus rect mặc định khi có `State_KeyboardFocusChange`).

**Half-step (`Half-step` + `Step` hai pha):**

- `ControlPanel` thêm `btn_nua_buoc` (objectName `halfstep`, nhãn **Half-step**) đặt trước `Step`; các nút quá trình giải đều tiếng Anh: Half-step / Step / Auto / Pause / Reset / Finish / Check result. Tooltip tiếng Việt giải thích: Half-step lần 1 xem trước ô/màu/lý do chưa tô, lần 2 thực hiện; Step cũng chốt bước đang xem trước, nếu chưa xem trước thì lần bấm đầu là chuẩn bị.
- Khi bấm `Half-step` (hoặc bấm `Step` lần đầu chưa có bước chờ):
  1. `_dam_bao_solver()` tạo bộ giải + `SolverTrace` + mốc lịch sử ban đầu nếu chưa có (báo lỗi nếu đề xung đột).
  2. `_tao_buoc_cho()` gọi `solver.step()` để biết sự kiện kế tiếp (nếu là `SOLUTION_FOUND` ở quay lui thì gọi thêm `step()` lấy `FINISHED` như trước), dựng các `HistoryEntry` bằng `_tao_muc_lich_su()` nhưng **chưa thêm vào `lich_su`**, lưu vào `BuocCho(mucs, view, ket_thuc)`.
  3. `_hien_thi_buoc_cho()` tạo `XemTruocO` cho `BoardView.preview`, xóa tạm `last_change` của bước trước, cập nhật `TracePanel` ở chế độ xem trước (`Bước N · xem trước`, nhãn tím) và `StatsPanel` ghi “Đang xem trước” (số liệu vẫn là mốc đã chốt); nút **Half-step vẫn bật** (property `cho_chot=true`, tooltip đổi thành “Bấm lần nữa để thực hiện bước đang xem trước.”), Step/Auto bật, ‹/› tắt; `statusBar` báo “Đang xem trước — bấm Half-step lần nữa hoặc Step để thực hiện.”
  4. `board.board` và `board.solver_cells` vẫn là trạng thái trước bước → chưa có ô nào bị tô thật.
- Khi bấm `Half-step` lần 2, hoặc bấm `Step`/`Space` lúc đang có `BuocCho`: `_hoan_tat_buoc_cho()` chốt — thêm `mucs` vào lịch sử (giữ tối đa 1000 mốc), xóa `board.preview`, gọi `_hien_thi_muc_lich_su(mốc cuối)` để áp dụng bàn cờ/thống kê/`TracePanel`/chấm đoán; nếu `ket_thuc` thì dừng timer và hiện hộp thoại kết quả. Bấm Step khi chưa có bước chờ luôn chỉ chuẩn bị xem trước, nên muốn tô thật cần thao tác kế tiếp (Half-step → Half-step, Half-step → Step, hoặc Step → Step).
- **Half-step khi đang xem lại lịch sử:** nếu bộ giải chưa kết thúc, nút Half-step vẫn bật (tooltip “Về mốc mới nhất và xem trước bước kế tiếp.”); bấm vào sẽ gọi `_hien_thi_muc_lich_su(len(self.lich_su) - 1)` để về mốc mới nhất rồi `_tao_buoc_cho()` + `_hien_thi_buoc_cho()` (chưa thêm lịch sử); bấm lần 2 mới chốt. Nếu bộ giải đã kết thúc thật sự (kể cả đang xem lại mốc cũ) thì Half-step tắt, tooltip “Bộ giải đã kết thúc — bấm Reset để làm lại.”; ‹/› vẫn cho xem lại bình thường.
- `Auto` giữ nhịp bước đầy đủ: mỗi tick `chay_tu_dong()` gọi `_buoc_day_du()` — nếu đang có bước chờ thì chốt trước, ngược lại `_dam_bao_solver()` + `_tao_buoc_cho()` + `_hoan_tat_buoc_cho()` ngay trong nhịp; khi xem lại lịch sử thì phát lại một mốc; dừng khi `_da_ket_thuc_hien_tai()`. Nút Half-step chỉ bị tắt khi Auto đang chạy hoặc bộ giải đã kết thúc thật sự (không còn bước chờ); khi đang có bước chờ nút vẫn bật để bấm lần 2 chốt; khi đang xem lại lịch sử mà bộ giải chưa kết thúc nút cũng bật — bấm sẽ về mốc mới nhất rồi xem trước bước kế tiếp.
- `BuocCho` bị hủy (không chốt) khi Reset/NEW GAME/Nhập đề đồng ý (qua `_xoa_trang_thai_giai()`), khi bấm Finish, hoặc khi có lỗi; nếu hộp thoại xác nhận bị Hủy thì bước chờ và preview vẫn còn nguyên. Trong lúc có bước chờ, ‹/› lịch sử bị tắt.

**Xem trước trực tiếp trên bàn cờ (`BoardView.preview` kiểu `XemTruocO`):**

- `XemTruocO(loai, hang, cot, mau, ung_vien, o_ket)` là dataclass bất biến trong `gui/board_view.py`; `_tao_xem_truoc(view)` suy ra từ `TraceView`: `assign`/`unassign` theo `thay_doi`; `blocked` khi sắp kết thúc vì bị kẹt (gồm mọi ô trống không còn ứng viên trên bàn cờ trước bước); `finish` cho `LỜI GIẢI`/kết thúc khác.
- Ô sắp tô: nền `#EEF2FF`, viền tím nét đứt `#4F46E5` (2,6 px, `[4, 2.5]`), bên trong vẽ lưới 3×3 các khít ứng viên trước bước: màu sẽ chọn là khít tím đặc `#4F46E5` chữ trắng, các màu khác chữ xám `#64748B`. Nếu công tắc ứng viên cũng bật, ô xem trước không vẽ trùng lưới ứng viên thường.
- Ô sắp gỡ: nền `#FEE2E2`, chữ số đỏ `#B91C1C`, viền đỏ nét đứt `#DC2626` (2,6 px).
- Ô sắp kẹt: nền `#FEE2E2`, viền đỏ nét đứt + dấu × đỏ 2 nét trong ô.
- Nếu ô xem trước cũng đang được chọn, viền chọn xanh lùi vào trong 4 px để không che viền nét đứt. Khi chốt, `_hien_thi_muc_lich_su()` xóa `preview` và hiển thị `last_change` xanh/đỏ như mục 2.10.

**Thẻ diễn biến trực quan (`EventVisual` thay cho các nhãn câu dài):**

- `TracePanel` giữ kích thước 166 px: hàng tiêu đề 24 px → `EventVisual` 58 px → hàng “NHÁNH HIỆN TẠI” → `BranchStrip` 42 px. Không còn `QLabel` câu dài/dòng chi tiết/badge QSS cũ; `EventVisual` tự vẽ bằng `QPainter`:
  - Ô hành động 42×42 bên trái: màu theo loại (đoán `#D97706`, bắt buộc `#059669`, tham lam `#2563EB`, lùi `#EA580C`, ngõ cụt `#DC2626`, lời giải `#16A34A`, kết thúc `#475569`); glyph là chữ số màu sẽ tô, `↶` khi gỡ, `✓` khi lời giải, `!` khi bị kẹt/…; chế độ xem trước thêm vòng tím nét đứt quanh ô hành động.
  - Badge loại sự kiện ở góc phải hàng tiêu đề (`ĐOÁN`, `BẮT BUỘC`, `ĐỔI MÀU`, `LÙI`, `NGÕ CỤT`, `LỜI GIẢI`, `HOÀN TẤT`, `BỊ KẸT`…), cùng bảng màu badge cũ.
  - Tiêu đề ngắn một dòng: “Sắp tô ô (r,c) = d” / “Đã tô ô (r,c) = d” / “Sắp gỡ màu d ở ô (r,c)” / “Đã gỡ màu d ở ô (r,c)” / “Sắp chốt lời giải” / “Đã tìm thấy lời giải” / “Sắp dừng: bị kẹt”… (tự elide nếu hẹp).
  - Hàng hai: với ô sắp/đã tô là các viên màu 21×21 cho từng khít ứng viên — màu được chọn tô đặc màu hành động chữ trắng; màu đã thử thất bại (`mau_truoc`) nền hồng nhạt chữ đỏ gạch chéo; các khít khác nền xám nhạt; sau đó là lý do ngắn (`ly_do`: “còn 3 khả năng”, “màu 4 thất bại → thử tiếp”, “ngõ cụt → lùi”…). Với gỡ màu: viên màu đỏ gạch chéo + lý do. Với lời giải/kết thúc/chạy nhanh: dòng số liệu ngắn (“51 nút · 0 lùi”, “43 nút · 0 lùi · 4.63 ms”). Trạng thái ban đầu gợi ý “Bấm Half-step để xem ô sắp chọn”.
  - Tooltip + accessible name của `EventVisual` vẫn giữ câu đầy đủ (`cau`) và chi tiết kỹ thuật (`chi_tiet`) để tra cứu khi cần.
- Tóm tắt nhánh trong `TracePanel` dùng rich text có màu: “Sâu N · ● x đoán (hổ phách) · ● y bắt buộc (xám)”; `BranchStrip` giữ thanh đường đi + chip đoán + tooltip như mục 2.10. Khi xem trước, nhãn bước đổi thành “Bước N · xem trước” màu chàm `#4338CA` qua dynamic property `xem_truoc="true"`.
- `SolverTrace` bổ sung vào `TraceView`: `ung_vien` (khít ứng viên trước bước), `mau_truoc` (màu vừa thất bại khi `ĐỔI MÀU`), `ly_do` (cụm ngắn cho `EventVisual`); các trường `cau`/`chi_tiet` cũ vẫn giữ cho tooltip/tài liệu.

- Phím tắt `Ctrl+Z`/`Ctrl+Y`/`Ctrl+R` dùng `QShortcut` ngữ cảnh `ApplicationShortcut`: hoạt động cả khi cửa sổ thống kê nhỏ đang active (vẫn không kích hoạt khi hộp thoại modal mở); `Space/A/P/Esc` vẫn thuộc bàn cờ khi có focus.

**Sửa khung chấm focus khi Tab/điều hướng bàn phím:**

- Nguyên nhân: (1) style Windows (`windows11`/`windowsvista`/`Windows`) vẽ thêm `PE_FrameFocusRect` nét chấm đen bên trong nút khi focus có `State_KeyboardFocusChange` (ví dụ vừa nhấn Tab), chồng lên viền focus xanh 2 px của QSS; kiểm thử offscreen bằng `QTest.keyClick(Tab)` cho thấy 288 điểm ảnh tối màu trong nút Step. (2) trước đây khi bấm Half-step, nút này bị disable lúc có `buoc_cho`, Qt tự chuyển focus sang nút kế tiếp trong chuỗi Tab là **Step**, làm Step có viền focus xanh “tự dưng” dù người dùng không chọn nó; (3) luật `:focus` của QSS hiện viền cả khi click chuột.
- Cách sửa: (a) `outline: none;` cho `QPushButton`, `QLineEdit`, `QComboBox` và công tắc để bỏ khung chấm Windows; (b) Half-step không còn bị disable khi có bước chờ nên focus không bị đẩy sang Step, bấm hai lần Half-step là xem trước rồi chốt; (c) thêm `FocusBangPhimFilter` (trong `gui/theme.py`) gắn cho mọi widget nhận focus của `MainWindow` và `ThongBaoDialog`: khi `FocusIn` có lý do `TabFocusReason`/`BacktabFocusReason`/`ShortcutFocusReason` mới đặt dynamic property `focus_bang_phim="true"`, còn click chuột hoặc `FocusOut` đặt `"false"`; QSS đổi từ `:focus` sang `[focus_bang_phim="true"]` cho viền xanh `#2563EB` (nút chính hộp thoại `#1E3A8A`) và nền nhạt cho công tắc. `QLineEdit`/`QComboBox` vẫn giữ viền `:focus` khi gõ liệu.
- Kiểm thử sau sửa: Tab trên `windowsvista` vào Step → property `focus_bang_phim=true`, viền trên `#2563eb`, 0 điểm ảnh tối; click chuột vào Step → focus có nhưng property `false`, mép trên vẫn `#eff6ff` (không có viền focus); click Half-step lần 1 → focus ở lại Half-step, `cho_chot=true`, Step không có focus/viền; click lần 2 → chốt bước, lịch sử tăng; hộp thoại hai nút cũng dùng bộ lọc riêng nên nút không viền khi click chuột.
- Nhãn nút thẻ QUÁ TRÌNH GIẢI đều bằng tiếng Anh: **Half-step**, `Step`, `Auto`, `Pause`, `Reset`, **Finish**, **Check result** (cùng `NEW GAME`); tooltip/thông báo vẫn tiếng Việt như phần còn lại của giao diện.

## 3. Khác biệt so với bản thiết kế cũ (`walkthrough-gui.md`)

Bản thiết kế ngày 2026-12-06 được viết trước khi có mã. Bản thực tế đơn giản hơn ở phần trực quan hóa từng bước và bổ sung phần chơi Sudoku:

| Hạng mục | Bản thiết kế cũ | Bản thực tế trong `gui/` |
|---|---|---|
| Lớp điều phối | `SudokuApp` | `MainWindow` |
| Bảng phím số | Chưa có | Có `NumberPad` (1–9, Xóa số) |
| Chọn kiểu phá hòa cho DSATUR | Chưa có | Đã có: khung “KIỂU PHÁ HÒA” tự ẩn/hiện theo thuật toán; hai kiểu `LOWEST_INDEX`, `MOST_UNCOLORED_NEIGHBORS` |
| `StepExplainer`, dòng lý do | Có | **Đã có bản rút gọn:** `SolverTrace` + `TracePanel` dựng câu giải thích từ `StepEvent`, bàn cờ trước bước và hiệu số thống kê (không sửa engine) |
| Nhật ký sự kiện, bảng lần đoán | Có | **Đã có dạng gọn:** dải nhánh hiện tại (thanh đường đi + chip đoán đang mở + tooltip) và lịch sử xem lại tối đa 1000 mốc; không phải bảng cuộn đầy đủ |
| Công tắc “Tô màu thật”, “Bản đồ độ bão hòa” | Có | **Chưa có** |
| Tốc độ tự chạy | Thanh trượt | Cố định 300 ms (`QTimer.setInterval(300)`) |
| So sánh nhiều bộ giải trong giao diện | Có (dùng `BenchmarkRunner`, `QThread`) | **Chưa có** |
| Nút “Giải ngay” | Có | **Đã có** nút “Finish” dùng `solve()` (kèm thời gian ms, tự mở cửa sổ thống kê) |
| Kiểm tra lời giải | Dùng `SolutionVerifier` | Kiểm tra trực tiếp trên bàn cờ (`BoardView.tim_o_trung`) và điều kiện đủ 81 ô; chưa gọi `SolutionVerifier` |
| Gợi ý | Điền ô theo bộ chọn đỉnh | **Đã bỏ** nút Gợi ý cùng `goi_y_sudoku`, `hint_cells` (2026-12-21) để tinh gọn theo hướng minh họa thuật toán |
| Tạo đề theo độ khó | Có trong thiết kế | Đã gộp vào NEW GAME: chọn độ khó rồi NEW GAME dùng `PuzzleGenerator` + `Difficulty` |
| Nhập đề bằng tay | Chưa có | Có: ô nhập trống rồi bấm Nhập đề sẽ ra bàn cờ trống; nhập số trực tiếp, bấm lại đúng số để xóa; bắt đầu giải thì chốt làm đề |
| Chơi tay | Có trong thiết kế | Đã có: chọn ô, nhập/xóa số, tô đỏ ô trùng, kiểm tra kết quả; thêm phím tắt, hoàn tác/làm lại, xác nhận trước Reset/NEW GAME/Nhập đề |
| Half-step xem trước | Chưa có | Đã có nút “Half-step” + `BuocCho` + preview trực tiếp trên bàn cờ (`XemTruocO`) và `EventVisual`; Step chốt bước chờ, bấm Step khi chưa xem trước sẽ chuẩn bị trước chứ không tô ngay |

Vì vậy khi viết Chương 4 cần mô tả đúng bản thực tế: giao diện hiện có bàn cờ, nhập đề/New Game, bốn thuật toán, chọn kiểu phá hòa cho DSATUR, Step/Auto/Pause/Reset/Finish, thống kê, kiểm tra, sinh đề theo độ khó, dòng sự kiện + dải nhánh dưới bàn cờ, lịch sử xem lại, phím tắt, hoàn tác/làm lại và xác nhận trước thao tác xóa (không còn Gợi ý); **không** được ghi là đã có bản đồ độ bão hòa, so sánh nhiều bộ giải, `QThread`, “Tô màu thật”, hộp thoại Trợ giúp, `QSettings` hay bố cục thích ứng nếu chưa cài đặt.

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

Kiểm tra dữ liệu sau các đợt sửa (cập nhật 2026-12-21): 47 lớp (46 lớp có `read > 0` cùng thẻ `BasicTypes`, thêm `TracePanel`, `BranchStrip`, `SolverTrace`, `TraceView`, `FrameView`, `HistoryEntry`, `BuocSuaO`, `EventVisual`, `XemTruocO`, `BuocCho`, `FocusBangPhimFilter`), 79 quan hệ, 6 gói; mọi `from`/`to` của quan hệ đều trỏ tới lớp có thật; `read` của các lớp liên tiếp 1–46; `node --check` không báo lỗi cú pháp cho `common.js`, `diagram.js`, `main.js`.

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
6. **Check result:** khi bàn cờ còn ô trống sẽ báo chưa hoàn thành; khi đủ 81 ô mà có số trùng sẽ báo vị trí trùng (ô đỏ); nếu hợp lệ sẽ hiện hộp thoại chúc mừng.
7. **Chơi tay:** chọn một ô trống, bấm số trên bảng phím hoặc gõ phím 1–9; bấm “Xóa số” hoặc Backspace để xóa. Thử nhập số sai để thấy ô trùng chuyển đỏ.
8. **Sinh đề theo độ khó:** chọn “Dễ / Trung bình / Khó / Chuyên gia” ở ô “ĐỘ KHÓ” rồi bấm **NEW GAME**; chương trình sinh đề mới từ ngân hàng theo đúng mức độ, đặt lại bộ giải và báo trên thanh trạng thái.

**Mẹo trình diễn mới (2026-12-21):**

- **Half-step → Step:** bấm **Half-step** để xem trước ô sắp chọn trên bàn cờ (ô tím nét đứt + các khít ứng viên, màu sẽ chọn tô đậm) và trên `EventVisual` (ô hành động + viên màu + lý do ngắn); bấm **Step** để thực sự tô/gỡ. Bấm Step liền hai lần khi chưa xem trước cũng cho cùng kết quả: lần đầu chuẩn bị, lần sau chốt.
- **Thẻ diễn biến trực quan:** nhìn `EventVisual` + dải nhánh: ô hành động màu, badge `ĐOÁN`/`BẮT BUỘC`/`ĐỔI MÀU`/`LÙI`/`NGÕ CỤT`, viên màu ứng viên (màu cũ gạch đỏ, màu chọn tô đậm) và lý do ngắn; rê chuột lên khối sự kiện/dải nhánh để xem câu đầy đủ + chi tiết kỹ thuật; ô vừa tô viền xanh lá, ô bị gỡ viền đỏ nét đứt + bóng số, ô đoán có chấm vàng.
- **Finish:** chọn thuật toán rồi bấm **Finish** để xem ngay bàn cờ cuối, bảng thống kê (tự mở) và dòng thời gian ms; rất nhanh so với Auto 300 ms/bước (quay lui thường trên đề mẫu ~42 phút nếu chờ Auto).
- **Xem lại lịch sử:** sau khi chạy, bấm **‹**/ **›** trong thẻ dòng sự kiện để xem lại từng bước (tối đa 1000 mốc gần nhất); khi đang xem lại có thể bấm `Step`/`Auto` để phát lại tới mốc mới nhất.
- **Phím tắt:** bấm vào bàn cờ rồi dùng mũi tên để chọn ô, `Space` = Step (lần đầu xem trước, lần sau chốt), `A` = Auto (bước đầy đủ), `P` = Pause, `Esc` = bỏ chọn/dừng Auto, `Ctrl+R` = Reset, `Ctrl+Z`/`Ctrl+Y` = hoàn tác/làm lại thao tác nhập; khi đang gõ trong ô “ĐỀ SUDOKU” thì `Ctrl+Z`/`Ctrl+Y` hoàn tác/làm lại chữ của ô nhập.
- **Xác nhận:** sửa vài ô rồi bấm Reset/NEW GAME/Nhập đề sẽ hiện hộp thoại Hủy/Đồng ý để tránh mất trạng thái.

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
| Nút **Finish** bị mờ | Bộ giải đã kết thúc ở mốc hiện tại; bấm **Reset** để làm lại, hoặc bấm ‹ để xem lại lịch sử |
| Không bấm được phím tắt `Space/A/P` | Cần focus ở bàn cờ: bấm vào một ô trên bàn cờ trước; `Ctrl+R`, `Ctrl+Z`, `Ctrl+Y` hoạt động toàn cục |

### 6.5. Kiểm tra nhanh không cần hiện cửa sổ

Để kiểm tra ngày cài đặt và import trước khi demo:

```powershell
cd "D:\Sudoku final project graph theory"
py -c "import PySide6, gui.main; print(PySide6.__version__)"
```

Lệnh này chỉ in phiên bản, không mở cửa sổ.

## 7. Kết quả chạy thử (cập nhật 2026-12-21)

Trên máy hiện tại (Python 3.13.5, PySide6 6.9.2):

- `py -c "import PySide6; print(PySide6.__version__)"` → `6.9.2`.
- `py -c "import gui.main"` → không lỗi.
- Chạy thử khởi động offscreen: tiêu đề “Sudoku - Graph Coloring”; 4 thuật toán; 4 mức độ khó; ban đầu có 7 nút quá trình giải Half-step/Step/Auto/Pause/Reset/Finish/Check result; Half-step/Step/Auto/Finish bật, Pause tắt, ô chọn thuật toán và bàn cờ mở khóa; focus ban đầu ở `BoardView`.
- Kiểm tra độ khó + NEW GAME: `combo_do_kho` có 4 mục với item data `Difficulty.EASY/MEDIUM/HARD/EXPERT`; nút “Độ khó” đã bỏ; bấm NEW GAME cho từng mức độ tạo đề đúng mức, statusBar báo “Đã tạo đề mới mức độ …”, không còn cảnh báo “Lỗi nạp đề”.
- Kiểm tra nhập đề bằng tay: ô nhập trống → bấm Nhập đề → bàn cờ 81 số 0, `nhap_de_tay = True`, `BoardView.che_do_nhap_de = True`; nhập 5 bằng bảng số vào ô (0,0) ghi cả `board` và `given_board`; bấm lại 5 xóa về 0; gõ phím 3 rồi gõ lại 3 cũng xóa về 0; nhập vài số rồi bấm Step: chế độ nhập tay tắt, bộ giải tạo bình thường, các số đã nhập giữ làm đề; Reset khôi phục đúng đề vừa nhập; nhập lại chuỗi 81 ký tự tắt chế độ nhập tay.
- Kiểm tra khóa khi giải: sau một bước Step, ô chọn thuật toán/kiểu phá hòa bị khóa, nhập số bị chặn với thông báo “Bàn cờ đang khóa khi giải hoặc xem lại kết quả. Hãy bấm Reset nếu muốn sửa.”; sau khi giải xong bàn cờ vẫn khóa cho tới khi Reset (có xác nhận).
- Kiểm tra Auto với đề xung đột (`55` + 79 dấu chấm): timer tự dừng sau lần báo “Lỗi Sudoku”, `solver = None`, các nút và ô chọn mở khóa trở lại.
- Kiểm tra **bỏ Gợi ý**: `ControlPanel` không còn `btn_goi_y`; `BoardView` không còn `hint_cells`; `MainWindow` không còn `goi_y_sudoku`; `theme.qss` không còn `#hint`; thẻ QUÁ TRÌNH GIẢI có 7 nút Half-step/Step/Auto/Pause/Reset/Finish/Check result.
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
- **Bố cục mới 2026-12-21:** cửa sổ 1200×800; `BoardView` trong thẻ trái 514×499, bàn cờ vẽ vuông ~459 px (`TY_LE_BAN_CO=0.92`), `TracePanel` 514×166 ngay dưới; `EventVisual` cao 58 px + tiêu đề/hàng nhánh + `BranchStrip` 42 px vừa khung, không cắt chữ; cột giữa có 7 nút (process panel 395 px) + bảng số 209 px vẫn nằm gọn trong chiều cao 673 px; bàn cờ dịch lên so với trước.
- **Trace/Step (trước khi tách Half-step):** chạy quay lui thường hết đề mẫu bằng 8366 lần thực hiện sự kiện (lần cuối tự gọi thêm `FINISHED` sau `SOLUTION_FOUND` trong cùng thao tác): nhãn `BẮT BUỘC`=1878=`forcedMoves`, `ĐOÁN`=1084=`choicePoints`, `NGÕ CỤT`=1246=`deadEnds`, tổng `LÙI`+`NGÕ CỤT`=4157=`backtracks`, `ĐỔI MÀU`=1246, khung cuối sâu 51=`maxDepth`; mọi bước có khung dưới nông đều đang tô màu (chỉ khung trên cùng có thể treo `mau=0`).
- **Lịch sử:** `lich_su` lưu mốc ban đầu + từng sự kiện, tối đa 1000 mốc (chạy hết quay lui thường giữ đúng 1000 mốc cuối); bấm ‹/› khôi phục đúng bytes bàn cờ, `last_change`, `guess_cells`, câu sự kiện, `StatsPanel` (“Đang xem lại”); `Step`/`Auto` phát lại lịch sử tới mốc mới nhất rồi dừng, không hiện lại hộp thoại kết quả.
- **Finish:** đề mẫu — quay lui thường `SOLVED`, 4208 nút, 4157 lùi, ~104 ms offscreen; quay lui DSATUR 51/0; tham lam thứ tự cố định `STUCK` 5 nút; tham lam DSATUR 51/0; tự mở `stats_window`, thẻ “Chạy nhanh” hiện ms, nút Step/Auto/Finish tắt, Reset bật; trên bàn cờ xung đột (`55` + 79 dấu chấm) báo “Đề Sudoku không hợp lệ” và xóa trạng thái.
- **Đánh dấu trên bàn cờ:** bước `ASSIGN` có `last_change=('assign', …)` → viền xanh lá; bước `UNASSIGN` có `last_change=('unassign', …)` → viền đỏ nét đứt + bóng số khi tắt ứng viên; `guess_cells` chỉ chứa ô của khung đoán đang có màu.
- **Hoàn tác/làm lại:** nhập 4 vào ô trống → `Ctrl+Z` về 0, `Ctrl+Y` lại 4; nhập đè rồi hoàn tác nhiều lần đúng chuỗi; xóa ô người dùng rồi hoàn tác khôi phục số + `user_cells`; nhập đề tay nhập/xóa/hoàn tác/làm lại đúng cả `board` lẫn `given_board`; khi focus ở ô “ĐỀ SUDOKU”, `Ctrl+Z`/`Ctrl+Y` hoàn tác/làm lại chữ của ô nhập (gõ `abc` → rỗng → `abc`); bàn cờ khóa thì báo không thể hoàn tác.
- **Xác nhận:** `ThongBaoDialog.xac_nhan` có đủ nút Hủy (`dialogButtonSecondary`) và Đồng ý (`dialogButton`), trả `True/False` đúng khi bấm; hủy Reset/NEW GAME/Nhập đề giữ nguyên bàn cờ, hủy khi Auto đang chạy thì timer chạy lại; đồng ý thì thực hiện và xóa trạng thái.
- **Phím tắt/focus:** mũi tên chọn ô (lần đầu từ (0,0)), 1–9 nhập, Backspace xóa, Esc bỏ chọn hoặc dừng Auto (giữ ô chọn), Space Step, A Auto, P Pause, Ctrl+R Reset (có xác nhận), Ctrl+Z/Y hoàn tác/làm lại; có `setTabOrder` theo thứ tự demo; ảnh pixel nút Step/số 5/Kiểm tra khi focus có viền `#2563eb`; khởi động focus ở bàn cờ.
- **Hộp thoại hai nút:** đo offscreen 420×149, nút đúng thứ tự Hủy → Đồng ý; hộp thoại một nút cũ vẫn chỉ có nút “Đóng”.
- **Half-step hai lần + Step hai pha (bản sửa 2026-12-21):** click chuột `Half-step` lần 1 tạo solver + `buoc_cho` (1 mục `HistoryEntry` chưa append, lịch sử vẫn 1 mốc ban đầu), `board.board` chưa đổi, `preview` là `assign` ô (0,2) màu 1, `ung_vien=(1,2,4)`, nhãn “Bước 1 · xem trước”, `StatsPanel` “Đang xem trước”, `statusBar` báo cách chốt; nút **Half-step vẫn bật** (`cho_chot=true`, vẫn giữ focus), Step không bị focus, ‹/› tắt. Click `Half-step` lần 2 → chốt: `buoc_cho=None`, `preview=None`, lịch sử 2 mốc, ô (0,2) tô 1, `last_change` đúng, nhãn “Bước 1”. Bấm Step khi chưa xem trước chỉ chuẩn bị (lịch sử không tăng), bấm lần nữa mới chốt. Quay lui thường gặp nhánh gỡ màu: preview `unassign` ô (0,7) màu 9, bàn cờ còn số trước khi chốt; chốt xong ô trống + `last_change=('unassign',…)`. DSATUR quay lui 52 vòng bấm `Half-step` ×2: 54 mốc (ban đầu + 51 ASSIGN + LỜI GIẢI + HOÀN TẤT), 1 hộp thoại kết thúc; tham lam thứ tự cố định: trước khi kẹt preview `blocked` gồm 2 ô trống hết ứng viên `(0,8),(2,5)` vẽ nền đỏ + dấu ×; chốt → `STUCK`, hộp thoại cảnh báo.
- **Auto với bước chờ:** bấm Auto khi đang có `buoc_cho` thì nhịp đầu chốt bước chờ, các nhịp sau chạy bước đầy đủ (DSATUR 52 nhịp → 54 mốc, timer tự dừng); xem lại lịch sử từ mốc 0 rồi Auto phát lại tới mốc cuối rồi dừng, không lặp hộp thoại; Reset/New Game khi đang có bước chờ: Hủy giữ nguyên preview + `buoc_cho`, Đồng ý xóa sạch; Finish khi đang có bước chờ hủy bước chờ và chạy `solve()` bình thường.
- **Sửa focus (chấm đen + viền vô cớ):** tái hiện bằng style `windowsvista` + Tab vào nút Step: trước khi sửa có 288 pixel tối `#100900`; sau khi sửa focus-visible (property `focus_bang_phim`) + `outline:none`: Tab vào Step → property `true`, mép trên `#2563eb`, 0 pixel tối; click chuột Step → focus có nhưng property `false`, mép trên `#eff6ff` (không viền); click Half-step lần 1 → `btn_step.hasFocus()==False`, focus/`cho_chot` ở lại Half-step; nút hộp thoại click chuột cũng property `false`; Ctrl+Z/Ctrl+Y/Ctrl+R (`ApplicationShortcut`) vẫn chạy khi cửa sổ thống kê active nhưng không bắn khi hộp thoại modal đang mở.
- **Thẻ trực quan:** đo `EventVisual` 58 px, tiêu đề 1 dòng elide theo bề rộng, hàng viên màu/lý do không tràn; tooltip vẫn chứa câu đầy đủ + chi tiết; `TracePanel.nhan_tom_tat` dùng rich text màu cho số đoán/bắt buộc.
- **Nhãn tiếng Anh + Half-step khi xem lại lịch sử (bản sửa 2026-12-21):** danh sách nút quá trình giải là `['Half-step', 'Step', 'Auto', 'Pause', 'Reset', 'Finish', 'Check result']`; chạy DSATUR 4 bước Half-step ×2 (lịch sử 5 mốc, con trỏ 4) rồi bấm ‹ về mốc 2 → nút Half-step vẫn bật, tooltip “Về mốc mới nhất và xem trước bước kế tiếp.”; bấm Half-step → con trỏ nhảy về mốc 4 (mới nhất), `buoc_cho` được tạo, `board.preview` là `assign` ô (4,6) màu 7, lịch sử vẫn 5 mốc, nhãn “Bước 5 · xem trước”; bấm lần 2 → chốt, lịch sử 6 mốc, bước 5 đã tô. Chạy hết DSATUR rồi bấm ‹ xem lại: nút Half-step tắt vì bộ giải đã kết thúc, tooltip “Bộ giải đã kết thúc — bấm Reset để làm lại.”; trạng thái ban đầu/chưa có bước vẫn hiện gợi ý “bấm Half-step”.
- Trang UML: dữ liệu hợp lệ (47 lớp, 79 quan hệ, 6 gói); `node --check` không báo lỗi cú pháp cho `common.js`, `diagram.js`, `main.js`.

Các con số ô cho sẵn/bước ở trên chỉ là kết quả chạy thử với đề ngẫu nhiên, không dùng làm số liệu báo cáo. Số liệu báo cáo phải lấy từ `BenchmarkRunner` / kịch bản đo ở Chương 4.

## 8. Việc còn lại

- Chụp ảnh giao diện thật cho Chương 4: giao diện chính, đang giải từng bước kèm dòng sự kiện/nhánh, trạng thái NGÕ CỤT, Finish + bảng thống kê, kiểm tra kết quả, tạo đề theo độ khó.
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
- ☑ **Tự chốt kết quả khi gặp `SOLUTION_FOUND` ở chế độ quay lui** — đã làm 2026-12-21: `_thuc_hien_buoc_that()` tự gọi thêm một `step()` để lấy `FINISHED` rồi mới hiện kết quả, không phải bấm Step thêm lần nữa.
- ☑ **Lịch sử/hoàn tác (Undo/Redo) nước người dùng nhập** — đã làm 2026-12-21: `BuocSuaO` lưu `board`/`given_board`/`user_cells`, `Ctrl+Z`/`Ctrl+Y`; khi focus ở ô nhập đề thì để `QLineEdit` tự hoàn tác/làm lại chữ; xóa lịch sử khi nạp đề/Reset/bắt đầu giải.
- ☑ **Xác nhận trước Reset/NEW GAME/nạp đề** — đã làm 2026-12-21: `ThongBaoDialog.xac_nhan()` hai nút Hủy/Đồng ý; hủy khi Auto đang chạy thì bật lại timer; kiểm tra có bộ giải/ô người dùng/nhập đề tay.
- ☑ **Phím tắt và điều hướng bàn phím** — đã làm 2026-12-21: mũi tên chọn ô, `1–9`, `Backspace/Delete`, `Esc` (bỏ chọn hoặc dừng Auto), `Space` Step, `A` Auto, `P` Pause (khi bàn cờ có focus), `Ctrl+R` Reset, `Ctrl+Z`/`Ctrl+Y` toàn cục trừ khi gõ ở ô nhập đề; đã ghi tooltip ở nút lịch sử/trace và tài liệu. **Riêng `F1` mở Trợ giúp chưa gắn** vì hộp thoại Trợ giúp nằm trong mục để sau.
- ☑ **Viền focus rõ ràng + thứ tự Tab** — đã làm 2026-12-21: luật `:focus` trong `theme.qss` cho nút/ô chọn/công tắc; `_dat_thu_tu_tab()`; focus ban đầu ở bàn cờ.
- ☐ **Trả focus về bàn cờ sau khi bấm `NumberPad`/Xóa số** — **để sau theo yêu cầu 2026-12-21** (hiện bấm bảng số xong focus nằm ở nút vừa bấm).
- ☐ **Dấu hiệu thường trực cho chế độ nhập đề tay:** hiện chỉ có dòng `statusBar`; nên có nhãn/banner “Đang nhập đề tay” và nút “Chốt đề”.
- ☐ **Lưu/khôi phục thiết lập UI bằng `QSettings`:** độ khó, thuật toán, kiểu phá hòa, công tắc ứng viên, kích thước cửa sổ và vị trí cửa sổ thống kê.
- ☐ **Hộp thoại Trợ giúp/Phím tắt + chú giải màu (và `F1`):** giải thích màu ô, ý nghĩa các chỉ số thống kê, danh sách phím tắt.
- ☐ **Bố cục thích ứng khi thu nhỏ:** thu gọn/ẩn bớt cột hoặc co bàn cờ cho màn hình 1366×768 / scaling Windows.
- ☐ **Chế độ sáng/tối (tùy chọn, ưu tiên thấp).**

### 9.2. Tăng giá trị minh họa thuật toán (ưu tiên cao theo định hướng 2026-12-21)

**Khu vực chọn thuật toán — để sau:**

- ☐ **Hiển thị mô tả thuật toán đang chọn** bằng `SolverFactory.description(loai)` + dòng tóm tắt cấu hình hiệu lực.
- ☐ **Thiết kế lại khu vực chọn thuật toán thành hai nhóm** “Cách giải” và “Cách chọn ô”.
- ☐ **Khung “Tùy chọn nâng cao” cho `SolveLimits`** (`maxNodes`, `solutionLimit`).

**Minh họa từng bước và vòng lặp thuật toán:**

- ☑ **Thẻ sự kiện + giải thích tự nhiên (`StepExplainer`)** — đã làm 2026-12-21: `TracePanel` + `SolverTrace` dựng dữ liệu từ `StepEvent` + bàn cờ trước bước + hiệu số thống kê; phân biệt `ĐOÁN`, `BẮT BUỘC`, `ĐỔI MÀU`, `LÙI`, `NGÕ CỤT`, `LỜI GIẢI`, `HOÀN TẤT`, `BỊ KẸT`, `VÔ NGHIỆM`, `GIỚI HẠN`; không sửa engine. **Cập nhật 2026-12-21:** thay các nhãn câu dài bằng `EventVisual` trực quan (ô hành động + viên màu + lý do ngắn, câu đầy đủ vào tooltip) để giảm chữ.
- ☑ **Half-step xem trước + Step hai pha** — đã làm 2026-12-21: thêm nút `Half-step`/`BuocCho`, preview trực tiếp trên bàn cờ (`XemTruocO`: ô tím nét đứt + khít ứng viên cho sắp tô, đỏ cho sắp gỡ, dấu × cho ô sắp kẹt); **bấm Half-step lần 1 xem trước, lần 2 chốt** (nút vẫn bật khi có bước chờ, property `cho_chot`), Step cũng chốt bước chờ hoặc chuẩn bị nếu chưa có; **khi đang xem lại lịch sử và bộ giải chưa kết thúc, Half-step vẫn bật — bấm sẽ về mốc mới nhất rồi xem trước bước kế tiếp**; Auto chạy bước đầy đủ; nhãn nút quá trình giải đổi hết sang tiếng Anh (`Half-step`, `Finish`, `Check result`); xem mục 2.11.
- ☑ **Bỏ khung chấm focus mặc định của Windows khi Tab + chỉ hiện viền focus khi dùng bàn phím** — đã làm 2026-12-21 bằng `outline: none` cho `QPushButton`/`QLineEdit`/`QComboBox`/công tắc và `FocusBangPhimFilter` + property `focus_bang_phim` (Tab/Backtab/Shortcut mới hiện viền; click chuột không viền, không còn cảnh Step bị nhận focus do disable Half-step).
- ☑ **Đánh dấu ô vừa thay đổi** — đã làm 2026-12-21: viền xanh lá cho `ASSIGN`, viền đỏ nét đứt + bóng số vừa gỡ cho `UNASSIGN`; thêm chấm vàng `#F59E0B` trên ô là khung đoán đang mở.
- ☑ **Bảng/dải “nhánh hiện tại / các lần đoán đang mở”** — đã làm 2026-12-21 bằng `BranchStrip` dưới bàn cờ: thanh đường đi vàng/xám, chip từng khung đoán đang mở (tọa độ, màu đang thử/chờ thử, màu còn thử), tóm tắt số đoán/bắt buộc, tooltip liệt kê khung; tham lam báo một nhánh không quay lui.
- ☑ **Nút “Finish”** — đã làm 2026-12-21: gọi `solve()` từ đề gốc, điền kết quả cuối, cập nhật thống kê, tự mở cửa sổ thống kê, hiện thời gian ms trong thẻ “Chạy nhanh” và `statusBar`.
- ☑ **Xem lại bước trước / tua lịch sử** — đã làm 2026-12-21: lưu tối đa 1000 `HistoryEntry` (bytes bàn cờ + bản sao `SearchStats` + `TraceView`), nút ‹/›, `Step`/`Auto` phát lại; giới hạn 1000 mốc gần nhất.
- ☐ **Đề minh họa có chủ đích (preset)** kèm mô tả hiện tượng (DSATUR vẫn lùi, vô nghiệm, xung đột).
- ☐ **Thanh thông tin ô đang chọn (inspector) + hover** (tọa độ, chỉ số đỉnh 0–80, vai trò ô, số ứng viên còn lại).
- ☐ **Phân biệt hàng/cột/khối khi chọn ô** bằng ba sắc thái rất nhạt + chú giải màu gọn.
- ☐ **Lịch sử lượt chạy gần đây trong cửa sổ thống kê** (thuật toán, kiểu phá hòa, trạng thái, nút, lùi, thời gian).
- ☐ **Bảng mã giả / lưu đồ thuật toán kèm dòng đang chạy (tùy chọn).**
- ☐ **Hủy bước xem trước / xem được bước kế tiếp mà không cần chốt** — hiện `BuocCho` chỉ có thể chốt (hoặc Reset/Finish hủy cả phiên); nếu cần nút “Hủy xem trước” phải thiết kế lại vì `Solver.step()` đã tiến trạng thái nội bộ (có thể tạo lại bộ giải và phát lại lịch sử).
- ☐ **Làm rõ nhãn thống kê:** `label_moves` hiện là số ô bộ giải đang giữ (`len(solver_cells)`), không phải tổng số lần tô; thêm tooltip giải thích các bộ đếm.
- ☐ **Hiển thị thời gian cho Step/Auto:** hiện chỉ “Finish” có `elapsedNanos`; nếu cần cho Step/Auto phải tự bấm giờ trong GUI (không tính lúc Pause).
- ☑ **Hiển thị số ứng viên dạng công tắc bật/tắt** trong ô trống — đã làm 2026-12-20 (pill switch SVG + QSS, mặc định tắt).
- ☐ **Thanh tốc độ Auto:** `QSlider`/`QSpinBox` nối với `timer.setInterval(...)`. **Để đó, chưa làm theo yêu cầu 2026-12-20.**
- ☐ **Công tắc “Tô màu thật”** để tô 9 chữ số bằng 9 màu phân biệt rõ.
- ☐ ~~**Công tắc “Bản đồ độ bão hòa”**~~ — **không cần làm theo yêu cầu 2026-12-20** (ghi lại để khỏi quên, không ưu tiên).

### 9.3. Chức năng lớn hơn

- ☐ **So sánh nhiều bộ giải trong giao diện** bằng `BenchmarkRunner` (có thể dùng `QThread`); có thể bổ sung nút “So sánh nhanh trên đề hiện tại” chạy 4 thuật toán trên cùng đề rồi hiện bảng trạng thái / số nút / số lần lùi / thời gian.
- ☐ ~~**Chạy `solve()` cho Gợi ý trong luồng riêng** (`QThread`)~~ — **bỏ vì nút Gợi ý đã bị lược bỏ ngày 2026-12-21.**
- ☐ **Dùng `SolutionVerifier` cho nút “Check result”** thay cho `BoardView.tim_o_trung`; hiển thị mã lỗi/vị trí ô sai nếu có.

### 9.4. Dọn mã, kiểm thử và tài liệu

- ☑ **Bỏ nút Gợi ý và mã liên quan** — đã làm 2026-12-21: xóa `btn_goi_y`, kết nối tín hiệu, `goi_y_sudoku()`, `hint_cells`, hai hằng màu gợi ý, khối QSS `#hint`; cập nhật Walkthrough và UML.
- ☑ **Thêm `gui/solver_trace.py` và `gui/trace_panel.py`** — đã làm 2026-12-21; tách logic dựng câu giải thích/ngăn xếp khung khỏi widget vẽ; cập nhật UML (`TracePanel`, `BranchStrip`, `SolverTrace`, các dataclass và quan hệ).
- ☑ **Phím tắt + hoàn tác + xác nhận + focus/Tab** — đã làm 2026-12-21; chi tiết ở mục 2.10–2.11 (gồm sửa khung chấm focus).
- ☐ **Tách `gui/main.py`** thành các nhóm phương thức ngắn hơn — đã tách logic trace sang module riêng nhưng các phương thức điều phối vẫn nằm trong `main.py`.
- ☑ **Gom CSS lặp** trong `control_panel.py`/`stats_panel.py` về một chỗ — đã làm 2026-12-20 (`gui/theme.qss`, `gui/theme.py`, `gui/assets/switch_*.svg`).
- ☑ **Gắn dữ liệu `Difficulty` trực tiếp vào `combo_do_kho`** — đã làm 2026-12-21.
- ☐ **Thêm script kiểm thử GUI headless** cố định trong repo cho các trạng thái nút/khóa/phím tắt/lịch sử/trace (hiện mới chạy bằng lệnh `py -c ...` tạm).
- ☐ **Chụp ảnh giao diện thật cho Chương 4** (giao diện chính, đang xem trước Half-step trên bàn cờ + EventVisual, đang giải, NGÕ CỤT, ô bị chặn khi kẹt, Finish + thống kê, kiểm tra, tạo đề).
- ☐ **Cập nhật Walkthrough và `uml-engine/data/classes_gui.json`** mỗi khi thêm lớp/phương thức mới.

### 9.5. Quy ước giữ nguyên

- **Nhãn tiếng Anh:** theo yêu cầu, giữ nguyên `NEW GAME`, `Step`, `Auto`, `Pause`, `Reset` và tiêu đề “Sudoku - Graph Coloring”; chỉ sửa các chuỗi tiếng Việt thiếu dấu. Nút mới là tiếng Việt (“Finish”, “Check result”).
- **Không sửa engine** khi thêm phần minh họa giao diện nếu API công khai đã đủ dùng; nếu buộc phải sửa engine thì ghi rõ lý do và cập nhật tài liệu/UML.
- **Phong cách mã giao diện (từ 2026-12-20):** viết clean, chỉn chu; gom màu sắc/kích thước/trạng thái vào `gui/theme.qss` và dùng `objectName`/dynamic property thay vì `setStyleSheet` inline; mọi cải thiện chưa làm phải ghi vào backlog mục 9.
