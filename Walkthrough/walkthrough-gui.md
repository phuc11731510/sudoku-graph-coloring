# Walkthrough: Giao diện đồ họa bằng PySide6

Cập nhật: 2026-12-04. Trạng thái: **chưa cài đặt**. Đây là thiết kế để làm chặng GUI sau khi `support` xong.

## 1. Mục tiêu

Giao diện minh họa engine đang chạy, không thay engine:

- Hiển thị bảng Sudoku 9×9.
- Phân biệt ô cho sẵn, ô bộ giải tô, ô người dùng chọn.
- Chạy từng bước, tự chạy, tạm dừng, đặt lại.
- Hiển thị thống kê và trạng thái.
- Chọn bốn tổ hợp bộ giải qua `SolverFactory`.
- Tùy chọn: xem đồ thị Sudoku và 20 ô kề.

## 2. Công nghệ

- **PySide6 6.9.2** (đã cài trên máy).
- `QApplication`, `QMainWindow`, `QWidget`, layout.
- `QTimer` cho chế độ tự chạy.
- `QPainter` cho bàn cờ và đồ thị.
- Không dùng `tkinter`/`pygame` cho bản chính.

## 3. Cấu trúc tệp

```text
gui/
├── __init__.py
├── main.py            # QApplication, mở cửa sổ
├── app.py             # SudokuApp: giữ solver, timer, ô đang chọn
├── board_view.py      # BoardView: vẽ 9×9, xử lý click
├── control_panel.py   # ControlPanel: nhập đề, chọn thuật toán, các nút
├── stats_panel.py     # StatsPanel: hiện SearchStats và trạng thái
└── graph_view.py      # tùy chọn: vẽ 81 đỉnh, 810 cạnh
```

`gui/` chỉ import `sudoku_engine`; không tệp nào trong `sudoku_engine/` import `gui/`.

## 4. Bố cục

```text
┌──────────────────────────────┬─────────────────────┐
│                              │  Nhập đề            │
│        Bàn cờ 9×9            │  Chọn bộ giải       │
│                              │  Tốc độ             │
│                              │  Từng bước / Tự chạy│
│                              │  Tạm dừng / Đặt lại │
│                              │  Giải ngay          │
│                              ├─────────────────────┤
│                              │  Thống kê           │
│                              │  Trạng thái         │
└──────────────────────────────┴─────────────────────┘
```

- Trái: `BoardView`.
- Phải: `ControlPanel` ở trên, `StatsPanel` ở dưới.
- Dưới cùng: dòng trạng thái hoặc sự kiện gần nhất.

## 5. Các lớp

### 5.1. `SudokuApp`

Giữ trạng thái chung:

- `solver: Solver | None`
- `timer: QTimer`
- `selectedVertex: int`
- `boardView`, `controlPanel`, `statsPanel`

Phương thức:

- `start(puzzleText, kind)`: `Puzzle.fromString`, `SolverFactory.create`, `begin`, vẽ lại.
- `stepOnce()`: gọi `solver.step()`, cập nhật view/stats.
- `toggleAuto()`: bật/tắt `QTimer`.
- `reset()`: dừng timer, xóa solver, vẽ bảng trống.
- `solveNow()`: gọi `solver.solve` một lần, vẽ kết quả cuối.

`QTimer.timeout.connect(self.stepOnce)`; khoảng thời gian lấy từ thanh tốc độ.

### 5.2. `BoardView`

Kế thừa `QWidget`, vẽ trong `paintEvent`:

- Tính `cell = min(width, height) / 9`.
- Vẽ nền từng ô.
- Vẽ số: ô cho sẵn màu đen đậm; ô bộ giải tô màu xanh; ô người dùng nhập màu xám.
- Vẽ lưới mảnh; đường dày mỗi 3 ô.
- Ô đang chọn: viền đậm.
- 20 ô kề: nền nhạt.
- Cạnh xung đột: viền đỏ (nếu có).

Xử lý chuột:

- `mousePressEvent`: `event.position().toPoint()`, đổi tọa độ sang `(row, col)`, cập nhật `selectedVertex`, gọi `update()`.
- Không sửa bàn cờ khi solver đang chạy; chỉ chọn để xem.

### 5.3. `ControlPanel`

Các widget:

- `QLineEdit` hoặc `QPlainTextEdit` cho chuỗi 81 ký tự.
- Nút `Nạp đề mẫu`.
- `QComboBox` cho `SolverFactory.allKinds()`.
- `QLabel` mô tả thuật toán (`SolverFactory.describe`).
- `QSlider` tốc độ (ms mỗi bước).
- Nút `Từng bước`, `Tự chạy`, `Tạm dừng`, `Đặt lại`, `Giải ngay`.

Signal/slot:

- `startRequested(str, SolverKind)`
- `stepRequested()`
- `autoRequested(bool)`
- `resetRequested()`
- `solveRequested()`

### 5.4. `StatsPanel`

Hiển thị:

- Trạng thái: `SOLVED`, `STUCK`, `UNSOLVABLE`, `LIMIT_REACHED`, `INVALID_PUZZLE`.
- `nodes`, `backtracks`, `choicePoints`, `forcedMoves`, `deadEnds`, `maxDepth`.
- `elapsedNanos` đổi sang ms.
- Sự kiện gần nhất: `ASSIGN`, `UNASSIGN`, `SOLUTION_FOUND`, `FINISHED`.

Cập nhật sau mỗi `step()` và sau `solve()`.

### 5.5. `GraphView` (tùy chọn)

- Vẽ 81 đỉnh trên lưới 9×9.
- Vẽ 810 cạnh; có thể giảm độ đậm để không rối.
- Khi chọn một ô, tô sáng 20 đỉnh kề.
- Dùng `QPainter` hoặc `QGraphicsScene` nếu cần zoom/kéo.

## 6. Luồng chạy

```text
Người dùng bấm "Bắt đầu"
  → ControlPanel phát startRequested
  → SudokuApp.start
  → Puzzle.fromString
  → SolverFactory.create(kind)
  → solver.begin(puzzle, limits)
  → BoardView.update(), StatsPanel.update()

Người dùng bấm "Từng bước"
  → SudokuApp.stepOnce
  → solver.step() → StepEvent
  → BoardView.update(), StatsPanel.update()

Người dùng bấm "Tự chạy"
  → QTimer.start(ms)
  → mỗi timeout gọi stepOnce
  → solver.isFinished() thì dừng timer

Người dùng bấm "Giải ngay"
  → solver.solve(puzzle, limits)
  → vẽ kết quả cuối, cập nhật thống kê
```

Lưu ý: không gọi `solve()` trong luồng giao diện với đề rất khó nếu muốn giữ cửa sổ phản hồi. Với đồ án hiện tại, `solve()` trên đề mẫu đủ nhanh; nếu cần, dùng `QThread` sau.

## 7. Xử lý sự kiện

| Sự kiện | Giao diện làm gì |
|---|---|
| `ASSIGN(v, c)` | Tô ô `v` màu `c`, cập nhật số |
| `UNASSIGN(v, old)` | Trả ô `v` về trống |
| `SOLUTION_FOUND` | Hiện trạng thái "Đã tìm thấy lời giải" |
| `FINISHED` | Dừng timer, hiện trạng thái cuối |

Với greedy, sự kiện cuối có thể là `SOLUTION_FOUND`; `isFinished()` đã đúng. Với backtracking, cần thêm một bước để nhận `FINISHED`. Giao diện nên dựa vào `isFinished()` để dừng timer, không dựa vào loại sự kiện cuối.

## 8. Kiểm thử giao diện

Chưa cần unit test tự động. Checklist thủ công:

1. Nạp đề mẫu, bảng hiện đúng ô cho sẵn.
2. Chọn DSATUR, bấm Từng bước: mỗi lần đúng một ô đổi.
3. Tự chạy: timer dừng khi `isFinished()`.
4. Tạm dừng rồi tiếp tục: không mất trạng thái.
5. Đặt lại: bảng về đề ban đầu.
6. Giải ngay: kết quả khớp `solve()`.
7. Đề xung đột: báo lỗi, không tô.
8. Chọn ô: 20 ô kề được tô nền.
9. Đổi thuật toán giữa chừng: phải bắt đầu lại, không dùng lẫn solver cũ.

## 9. Hình cho báo cáo

- Hình 4.1 Giao diện chính.
- Hình 4.2 Bàn cờ với ô đang chọn và 20 ô kề.
- Hình 4.3 Chạy từng bước với DSATUR.
- Hình 4.4 Bảng thống kê sau khi giải.
- Hình 4.5 Chế độ xem đồ thị (nếu làm).

## 10. Việc cần làm

- Chọn có làm `GraphView` hay không; nếu không, bỏ khỏi báo cáo.
- Viết `BoardView` trước, vì đây là phần khó nhất.
- Sau đó `ControlPanel`, `StatsPanel`, `SudokuApp`.
- Cuối cùng `main.py` và kiểm thử thủ công.
- Cập nhật UML gói `gui` nếu vẽ sơ đồ lớp cho giao diện.
