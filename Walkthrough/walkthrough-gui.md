# Walkthrough: Giao diện đồ họa bằng PySide6

Cập nhật thiết kế: 2026-12-06. Ghi chú đồng bộ: 2026-12-17. Trạng thái: **đã có bản cài đặt đầu tiên trong `gui/` (commit `776ed41`); tài liệu này giữ vai trò bản thiết kế ban đầu**. Bản thực tế khác một số điểm (tên lớp, chưa có `StepExplainer`, bản đồ bão hòa, so sánh nhiều bộ giải); xem `Walkthrough/walkthrough-dong-bo-gui.md` để biết bản đang chạy và cách chạy chương trình.

## 1. Mục tiêu

Giao diện minh họa engine đang chạy, không thay engine và **không sửa engine**:

- Hiển thị bảng Sudoku 9×9 theo kiểu quen thuộc của các ứng dụng Sudoku (chữ số trên lưới).
- Phân biệt ô cho sẵn, ô bộ giải tô, ô người dùng nhập.
- Chọn một bộ giải, rồi chạy từng bước, tự chạy, tạm dừng, đặt lại; chỉ trực quan hóa bộ giải đã chọn.
- Trực quan hóa việc tô màu đồ thị ngay trên bàn cờ (mục 6), **không vẽ riêng đồ thị 81 đỉnh**.
- Hiển thị thống kê, trạng thái và lý do của từng bước.
- So sánh các bộ giải bằng cách chạy ngầm trên nhiều đề rồi hiện bảng thống kê (mục 7).
- Các tính năng chơi do Phúc nêu (mục 8).

## 2. Công nghệ

- **PySide6 6.9.2** (đã cài trên máy).
- `QApplication`, `QMainWindow`, `QWidget`, layout.
- `QTimer` cho chế độ tự chạy.
- `QPainter` cho bàn cờ.
- `QThread` cho việc chạy lâu (so sánh nhiều đề, sinh đề) để cửa sổ không bị đứng.
- Không dùng `tkinter`/`pygame` cho bản chính.

## 3. Cấu trúc tệp

```text
gui/
├── __init__.py
├── main.py            # QApplication, mở cửa sổ
├── app.py             # SudokuApp: giữ solver, timer, ô đang chọn
├── board_view.py      # BoardView: vẽ 9×9, các chế độ hiển thị, xử lý click
├── control_panel.py   # ControlPanel: nhập đề, chọn bộ giải, các nút, các công tắc hiển thị
├── stats_panel.py     # StatsPanel: thống kê, trạng thái, dòng lý do, nhật ký sự kiện
└── step_explainer.py  # StepExplainer: suy ra lý do mỗi bước từ API công khai của engine
```

Tên lớp và tên tệp ở đây là gợi ý, chưa chốt. `gui/` chỉ import `sudoku_engine`; không tệp nào trong `sudoku_engine/` import `gui/`.

## 4. Bố cục

```text
┌──────────────────────────────┬──────────────────────────┐
│                              │  Nhập đề / Nạp đề mẫu    │
│        Bàn cờ 9×9            │  Chọn bộ giải            │
│                              │  Tốc độ                  │
│                              │  Từng bước / Tự chạy     │
│                              │  Tạm dừng / Đặt lại      │
│                              │  Giải ngay               │
│                              │  ☐ Tô màu thật           │
│                              │  ☐ Bản đồ độ bão hòa     │
│                              ├──────────────────────────┤
│                              │  Thống kê, trạng thái    │
│                              │  Các lần đoán đang mở    │
│                              │  Nhật ký sự kiện         │
├──────────────────────────────┴──────────────────────────┤
│  Dòng lý do: "Chọn ô (5, 4) vì độ bão hòa 8 lớn nhất…"  │
└─────────────────────────────────────────────────────────┘
```

- Trái: `BoardView`.
- Phải: `ControlPanel` ở trên, `StatsPanel` ở dưới.
- Dưới cùng: dòng lý do của bước gần nhất.

## 5. Các lớp

### 5.1. `SudokuApp`

Giữ trạng thái chung:

- `solver: Solver | None`
- `explainer: StepExplainer`
- `timer: QTimer`
- `selectedVertex: int`
- `boardView`, `controlPanel`, `statsPanel`

Phương thức:

- `start(puzzleText, kind)`: `Puzzle.fromString`, `SolverFactory.create`, `begin`, `explainer.reset`, vẽ lại.
- `stepOnce()`: `explainer.before(board)`, `solver.step()`, `explainer.after(event)`, cập nhật view, stats và dòng lý do.
- `toggleAuto()`: bật/tắt `QTimer`.
- `reset()`: dừng timer, xóa solver, vẽ lại đề ban đầu.
- `solveNow()`: gọi `solver.solve` một lần, vẽ kết quả cuối.

`QTimer.timeout.connect(self.stepOnce)`; khoảng thời gian lấy từ thanh tốc độ. Khi tua nhanh nhiều bước trong một lần vẽ, chỉ gọi `explainer` cho bước cuối cùng được vẽ (xem mục 6.5).

### 5.2. `BoardView`

Kế thừa `QWidget`, vẽ trong `paintEvent`:

- Tính `cell = min(width, height) / 9`.
- Vẽ nền từng ô, rồi lưới mảnh, đường dày mỗi 3 ô.
- Vẽ số: ô cho sẵn màu đen đậm; ô bộ giải tô màu xanh; ô người dùng nhập màu xám.
- Ô đang xét: viền đậm; 20 ô kề: nền nhạt.
- Rê chuột: tô sáng hàng, cột và khối của ô dưới chuột.
- Ô ngõ cụt: nền đỏ (mục 6.3).
- Hai công tắc hiển thị (mục 6.1) đổi cách vẽ nền và số; mặc định cả hai tắt.

Xử lý chuột:

- `mousePressEvent`: `event.position().toPoint()`, đổi tọa độ sang `(row, col)`, cập nhật `selectedVertex`, gọi `update()`.
- Không sửa bàn cờ khi solver đang chạy; chỉ chọn để xem.

### 5.3. `ControlPanel`

Các widget:

- `QLineEdit` hoặc `QPlainTextEdit` cho chuỗi 81 ký tự.
- Nút `Nạp đề mẫu`.
- `QComboBox` cho `SolverFactory.allKinds()`; chỉ chọn **một** bộ giải.
- `QLabel` mô tả thuật toán (`SolverFactory.describe`).
- `QSlider` tốc độ (ms mỗi bước).
- Nút `Từng bước`, `Tự chạy`, `Tạm dừng`, `Đặt lại`, `Giải ngay`.
- `QCheckBox` `Tô màu thật` và `Bản đồ độ bão hòa`.

Signal/slot:

- `startRequested(str, SolverKind)`
- `stepRequested()`
- `autoRequested(bool)`
- `resetRequested()`
- `solveRequested()`
- `displayChanged(colorMode: bool, heatMap: bool)`

### 5.4. `StatsPanel`

Hiển thị:

- Trạng thái: `SOLVED`, `STUCK`, `UNSOLVABLE`, `LIMIT_REACHED`, `INVALID_PUZZLE`.
- `nodes`, `backtracks`, `choicePoints`, `forcedMoves`, `deadEnds`, `maxDepth`, cùng độ sâu hiện tại.
- `elapsedNanos` đổi sang ms (chỉ có nghĩa sau `Giải ngay`).
- Bảng các lần đoán đang mở (mục 6.6).
- Nhật ký sự kiện: mỗi dòng là một sự kiện kèm lý do do `StepExplainer` trả về.

Cập nhật sau mỗi `step()` và sau `solve()`.

### 5.5. `StepExplainer`

Lớp thuần Python (không phụ thuộc Qt) suy ra lý do của từng bước theo mục 6.5. Nó giữ sự kiện trước, ô dự đoán, các ứng viên của ô đó và ngăn xếp các ô đã tô dùng cho bảng lần đoán (mục 6.6). Vì không phụ thuộc Qt, có thể thử nó bằng `assert` trong `if __name__ == '__main__'` như các mô-đun engine.

## 6. Trực quan hóa

Mức đã chốt: trực quan hóa trên bàn cờ và giải thích từng bước; không vẽ đồ thị riêng.

### 6.1. Cách hiển thị mặc định và hai công tắc

Mặc định bàn cờ trông như ứng dụng Sudoku thông thường: chữ số trên nền trắng. Hai công tắc bật/tắt độc lập:

| Công tắc | Khi bật |
|---|---|
| **Tô màu thật** | Mỗi chữ số 1..9 được vẽ bằng một màu riêng (bảng 9 màu cố định), để thấy lời giải là một phép tô màu hợp lệ: không có hai ô kề nào cùng màu. |
| **Bản đồ độ bão hòa** | Nền của mỗi ô trống đậm dần theo độ bão hòa `board.saturation(v)`; ô trống hiện các ứng viên còn lại (`board.availableColors(v)`) bằng số nhỏ hoặc chấm màu nhỏ. |

Độ bão hòa của ô trống $v$ là số màu khác nhau đã có trong 20 ô kề; số ứng viên bằng $9 - \operatorname{sat}(v)$. Vì vậy bản đồ này cho thấy trực tiếp vì sao DSATUR chọn ô đậm nhất.

### 6.2. Ô đang xét, ô kề và clique

- Ô bộ giải vừa xét có viền đậm, 20 ô kề (đỉnh kề trong đồ thị) có nền nhạt.
- Rê chuột lên một ô thì hàng, cột và khối chứa ô đó được tô sáng; đó là ba clique 9 đỉnh chứa đỉnh này.

Hai điểm này thể hiện cạnh của đồ thị ngay trên bàn cờ mà không phải vẽ cạnh.

### 6.3. Ngõ cụt

Khi bộ giải lùi vì ô kế tiếp không còn màu nào, ô đó được tô nền đỏ trong một bước. Lúc đó 20 ô kề của nó đã dùng đủ 9 màu, đúng nghĩa "đỉnh không còn màu hợp lệ".

### 6.4. Dòng lý do

Mỗi bước có một câu, ví dụ:

- "Chọn ô (5, 4) vì độ bão hòa 8 là lớn nhất, hòa với 3 ô khác, chọn ô có chỉ số nhỏ nhất."
- "Chọn ô (1, 3), nước bắt buộc vì chỉ còn 1 màu."
- "Thử màu tiếp theo cho ô (2, 7)."
- "Lùi vì ô (6, 1) không còn màu nào."
- "Lùi vì ô con đã thử hết màu."

Phần "hòa với k ô khác" đếm số ô trống có cùng độ bão hòa lớn nhất; câu nói về luật hòa lấy theo `TieBreak` của bộ chọn (chỉ số nhỏ nhất, hoặc nhiều ô kề chưa tô nhất). Với `FirstUncoloredSelector` thì câu là "ô trống đầu tiên theo thứ tự".

### 6.5. Suy ra lý do mà không sửa engine

`StepEvent` chỉ có loại sự kiện, đỉnh và màu, không có lý do. Giao diện tự suy ra lý do bằng API công khai:

1. **Trước** `step()`: gọi `w = selector.select(board, NO_VERTEX)` để biết ô bộ giải sắp xét, và ghi lại `board.availableColors(w)`.
2. **Sau** `step()`: so sự kiện nhận được với `w` và sự kiện trước đó theo bảng sau.

| Sự kiện nhận được | Sự kiện trước đó | Lý do |
|---|---|---|
| `ASSIGN(v, c)` | không phải `UNASSIGN(v)` | Chọn ô mới; luôn có `v == w`. Nếu `w` chỉ còn 1 màu thì là nước bắt buộc. |
| `ASSIGN(v, c)` | `UNASSIGN(v)` | Thử màu tiếp theo cho cùng ô `v`. |
| `UNASSIGN(v)` | `ASSIGN` | Lùi vì ô kế tiếp `w` không còn màu nào (ngõ cụt); luôn có `availableColors(w) == 0`. |
| `UNASSIGN(v)` | `UNASSIGN` | Lùi vì ô con đã thử hết màu. |
| `FINISHED` của tham lam | `ASSIGN` | Kẹt vì ô kế tiếp `w` hết màu. |

Khi gặp ngõ cụt, engine không phát sự kiện nào cho ô hết màu; giao diện vẫn biết đó là ô nào nhờ bước 1.

**Kiểm chứng (2026-12-05):** chạy thử 12 tổ hợp (quay lui và tham lam; first-uncolored, DSATUR với hai luật hòa; đề mẫu và một đề khó hơn), tổng khoảng 140 nghìn bước; mọi khẳng định trong bảng trên đều đúng.

**Hiệu năng:** engine không chậm đi, vì `solve()` và `step()` không đổi. Phần giao diện tốn thêm khoảng 10 đến 100 µs mỗi bước (đo trên máy của Phúc), nhỏ so với tốc độ hoạt ảnh vài mili giây mỗi bước. Khi tua nhanh hàng nghìn bước một lần, chỉ tính lý do cho bước cuối được vẽ.

**Giới hạn:** cách này đúng vì hai bộ chọn hiện có chỉ đọc bảng và không giữ trạng thái. `FirstUncoloredSelector` dùng `previous` chỉ để bắt đầu quét cho nhanh; mọi ô có chỉ số nhỏ hơn đều đã tô, nên truyền `NO_VERTEX` cho cùng kết quả. Nếu sau này thêm bộ chọn có trạng thái riêng thì phải kiểm tra lại.

### 6.6. Danh sách các lần đoán đang mở (đã chốt 2026-12-06)

Phúc thấy biểu đồ độ sâu theo toàn bộ thời gian chạy không cần thiết; nếu thuật toán phải đoán thì theo dõi **lần đoán hiện tại** có ý nghĩa hơn. Phúc chọn phương án C trong ba phương án (A: chỉ ghi số trong thống kê; B: thanh độ sâu tính từ lần đoán gần nhất; C: danh sách các lần đoán đang mở).

**Cách dựng, không sửa engine:** giao diện giữ một ngăn xếp dựng từ sự kiện:

- `ASSIGN` của ô mới: đẩy `(ô, màu, các ứng viên lúc chọn)`; các ứng viên lấy từ `availableColors(w)` ghi ở bước 1 của mục 6.5.
- `ASSIGN` "thử màu tiếp theo": đổi màu của phần tử trên cùng.
- `UNASSIGN`: lấy phần tử trên cùng ra.

Một **lần đoán** là phần tử có từ 2 ứng viên lúc chọn (tương ứng `choicePoints`); phần tử có 1 ứng viên là nước bắt buộc. Mỗi sự kiện tốn $O(1)$. Ngăn xếp nằm trong `StepExplainer`, nên thử được bằng `assert`: kích thước ngăn xếp luôn bằng số ô trống lúc đầu trừ `uncoloredCount`.

**Hiển thị:** một bảng nhỏ trong `StatsPanel`, mỗi dòng là một lần đoán đang mở, lần đoán mới nhất ở trên cùng:

| Cột | Ý nghĩa |
|---|---|
| Ô | hàng và cột của ô được đoán |
| Đang thử | màu (chữ số) đang tô ở ô đó |
| Còn lại | các màu chưa thử, theo thứ tự bộ giải sẽ thử (nhỏ đến lớn) |
| Ô đã tô sau | số ô đã tô kể từ lần đoán này, bằng số phần tử phía trên nó trong ngăn xếp |

Khi bộ giải lùi về một lần đoán và thử màu khác, dòng đó đổi "Đang thử" và bớt một màu ở "Còn lại"; khi hết màu, dòng biến mất. Với DSATUR trên đề mẫu không có lần đoán nào (51 nước đều bắt buộc), nên bảng trống và ghi "Không có lần đoán nào"; bảng chỉ có nội dung với đề khó hoặc với first-uncolored.

### 6.7. Không làm

- Không vẽ đồ thị 81 đỉnh và 810 cạnh (tốn công, và mục 6.2 đã thể hiện quan hệ kề).
- Không chạy hai bộ giải cạnh nhau có hoạt ảnh; so sánh làm bằng thống kê ở mục 7.

## 7. So sánh bộ giải

Chọn nhiều đề (tự tạo hoặc đọc từ tệp) và các bộ giải cần so; chạy ngầm bằng `solve()` trong `QThread`, không có hoạt ảnh; xong thì hiện bảng thống kê (số nút, số lần lùi, thời gian, tỉ lệ giải được của tham lam).

Cần thêm: `BenchmarkRunner` và `PuzzleSetReader` của gói `support` (chưa viết), và lớp sinh đề nếu dùng đề tự tạo (mục 8).

## 8. Tính năng chơi (Phúc nêu, chưa thiết kế chi tiết)

| Tính năng | Engine đã có | Còn thiếu |
|---|---|---|
| Chơi tay, xóa số, đặt lại | `Board.assign`, `Board.unassign` | lịch sử để hoàn tác |
| Gợi ý | bộ chọn đỉnh cho biết ô nên điền tiếp | gần như đủ |
| Báo sai khi nhập | `canAssign` | `SolutionVerifier` (chặng 5) để chỉ ra cặp ô kề cùng màu |
| Tạo đề tự động | `isUnique` (giới hạn 2 lời giải) | lớp sinh đề: xóa dần ô và kiểm tra đề vẫn có đúng một lời giải |
| Cấp độ khó | `SearchStats` | quy tắc chấm độ khó, ví dụ DSATUR giải không cần lùi là dễ, cần nhiều lần lùi là khó |
| Xóa đề | không cần engine | không |

Lớp sinh đề và quy tắc chấm độ khó chưa có trong UML. Sinh đề phải giải lại nhiều lần nên tốn hơn một lần giải; chưa đo trên Python, nếu chậm thì chạy trong `QThread`.

## 9. Luồng chạy

```text
Người dùng bấm "Bắt đầu"
  → ControlPanel phát startRequested
  → SudokuApp.start
  → Puzzle.fromString
  → SolverFactory.create(kind)
  → solver.begin(puzzle, limits), explainer.reset
  → BoardView.update(), StatsPanel.update()

Người dùng bấm "Từng bước"
  → SudokuApp.stepOnce
  → explainer.before(board)
  → solver.step() → StepEvent
  → explainer.after(event) → lý do
  → BoardView.update(), StatsPanel.update(), dòng lý do

Người dùng bấm "Tự chạy"
  → QTimer.start(ms)
  → mỗi timeout gọi stepOnce
  → solver.isFinished() thì dừng timer

Người dùng bấm "Giải ngay"
  → solver.solve(puzzle, limits)
  → vẽ kết quả cuối, cập nhật thống kê (không có lý do từng bước)
```

Không gọi `solve()` trong luồng giao diện với đề rất khó nếu muốn giữ cửa sổ phản hồi; khi cần thì dùng `QThread`.

## 10. Xử lý sự kiện

| Sự kiện | Giao diện làm gì |
|---|---|
| `ASSIGN(v, c)` | Tô ô `v` màu `c`, cập nhật số, viền đậm ô `v` và nền nhạt 20 ô kề |
| `UNASSIGN(v, old)` | Trả ô `v` về trống; nếu là ngõ cụt thì tô đỏ ô hết màu |
| `SOLUTION_FOUND` | Hiện trạng thái "Đã tìm thấy lời giải" |
| `FINISHED` | Dừng timer, hiện trạng thái cuối |

Với greedy, sự kiện cuối có thể là `SOLUTION_FOUND`; `isFinished()` đã đúng. Với backtracking, cần thêm một bước để nhận `FINISHED`. Giao diện dựa vào `isFinished()` để dừng timer, không dựa vào loại sự kiện cuối.

## 11. Kiểm thử giao diện

`StepExplainer` thử bằng `assert` như engine. Phần Qt kiểm tra thủ công:

1. Nạp đề mẫu, bảng hiện đúng ô cho sẵn, kiểu chữ số thông thường.
2. Bật/tắt "Tô màu thật" và "Bản đồ độ bão hòa": bảng đổi cách vẽ, trạng thái giải không đổi.
3. Chọn DSATUR, bấm Từng bước: mỗi lần đúng một ô đổi, dòng lý do khớp ô được tô.
4. Tự chạy: timer dừng khi `isFinished()`.
5. Tạm dừng rồi tiếp tục: không mất trạng thái.
6. Đặt lại: bảng về đề ban đầu.
7. Giải ngay: kết quả khớp `solve()`.
8. Đề xung đột: báo lỗi, không tô.
9. Rê chuột: hàng, cột, khối được tô sáng; chọn ô: 20 ô kề có nền nhạt.
10. First-uncolored quay lui: thấy ô ngõ cụt tô đỏ và lý do "Lùi vì …".
11. Bảng lần đoán: khi lùi về một lần đoán, dòng đó đổi màu đang thử và bớt một màu còn lại; DSATUR trên đề mẫu thì bảng trống.
12. Đổi bộ giải giữa chừng: phải bắt đầu lại, không dùng lẫn solver cũ.

## 12. Hình cho báo cáo

- Hình 4.1 Giao diện chính (hiển thị mặc định).
- Hình 4.2 Bàn cờ bật "Tô màu thật" sau khi giải xong.
- Hình 4.3 Bàn cờ bật "Bản đồ độ bão hòa" giữa lúc chạy DSATUR, kèm dòng lý do.
- Hình 4.4 Ô ngõ cụt khi quay lui, kèm bảng các lần đoán đang mở.
- Hình 4.5 Bảng thống kê so sánh bộ giải.

## 13. Việc cần làm

- Viết `StepExplainer` trước, gồm cả ngăn xếp lần đoán (không cần Qt, thử được bằng `assert`).
- Viết `BoardView` (phần khó nhất), rồi `ControlPanel`, `StatsPanel`, `SudokuApp`, `main.py`.
- Viết `SolverFactory` sớm để GUI không phải sửa khi thêm bộ giải.
- Sau đó: mục 7 (cần `support`) và mục 8 (cần lớp sinh đề).
- Vẽ UML cho gói `gui`.
- Cập nhật mục 4.3 của báo cáo theo thiết kế này.
