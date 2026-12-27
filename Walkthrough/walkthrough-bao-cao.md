# Walkthrough: Báo cáo cuối kỳ

Cập nhật: 2026-12-27. Trạng thái: **đã có sườn trong Google Doc; đang viết nội dung. Các mục 1.1–1.2, 1.3, 1.4, 3.1–3.7, Chương 4 (4.1–4.7) và Chương 5 (5.1–5.3) đã có bản thảo; bảng 4.1–4.4 đã chèn bảng thật, Hình 4.5 đã chèn biểu đồ từ kết quả 800 đề; các hình còn lại của Chương 1, Chương 3 và Hình 4.1–4.4 còn placeholder chờ chèn hình thật.**

## 1. Tài liệu chung

Google Doc của nhóm:

```text
https://docs.google.com/document/d/1T3BQosbtSiT4EMLdlyWywQ62BkFdoS9x4kRTe2inKmU/edit
```

Tab chính: **Báo cáo đồ án cuối kì**. Tab còn lại là báo cáo mẫu của đề tài khác, dùng để tham khảo cách trình bày.

## 2. Cấu trúc

Sườn đã ghi vào tab chính:

1. Bìa.
2. Mục lục.
3. Nhiệm vụ thành viên nhóm.
4. Danh mục ký hiệu và chữ viết tắt.
5. Danh mục bảng biểu.
6. Danh mục hình vẽ.
7. Mở đầu: lý do, mục tiêu, đối tượng/phạm vi, phương pháp, kết cấu.
8. Chương 1 — Cơ sở lý thuyết.
9. Chương 2 — Bài toán Sudoku và mô hình đồ thị.
10. Chương 3 — Đề xuất mô hình giải.
11. Chương 4 — Áp dụng mô hình và thực nghiệm.
12. Chương 5 — Kết luận.
13. Tài liệu tham khảo.
14. Phụ lục (nếu có).

## 3. Định dạng

- Khổ A4.
- Times New Roman 14.
- Giãn dòng 1,3.
- Lề 2,54 cm.
- Heading 1 cho chương, Heading 2 cho mục, Heading 3 cho mục con.
- Không đưa code dài vào thân bài; code đầy đủ để ở phụ lục.

## 4. Ngân sách trang

| Phần | Trang dự kiến |
|---|---:|
| Bìa, mục lục, nhiệm vụ, danh mục | 6–8 |
| Mở đầu | 2–3 |
| Chương 1 | 5–6 |
| Chương 2 | 4–5 |
| Chương 3 | 8–10 |
| Chương 4 | 7–9 |
| Chương 5 | 2–3 |
| Tài liệu tham khảo + phụ lục | 3–5 |

Thân báo cáo khoảng 28–36 trang; 30 trang là mục tiêu hợp lý.

## 5. Hình và bảng

Hình:

- 1.1 Đồ thị vô hướng.
- 1.2 Ví dụ tô màu hợp lệ.
- 2.1 Bàn Sudoku 9×9.
- 2.2 Một phần đồ thị Sudoku.
- 2.3 20 đỉnh kề của một ô.
- 3.1 Kiến trúc gói.
- 3.2 Luồng xử lý một lần giải.
- 3.3 Sơ đồ lớp lõi.
- 3.4 Ba tập màu của một ô.
- 3.5 Minh họa cách chọn đỉnh của DSATUR.
- 3.6 Cây tìm kiếm quay lui và dãy sự kiện.
- 3.7 Lưu đồ bộ giải tham lam.
- 4.1 Giao diện chính.
- 4.2 Cận cảnh bàn cờ với ô đang chọn, lưới ứng viên và các dấu trạng thái.
- 4.3 Xem trước Half-step và thẻ diễn biến trực quan.
- 4.4 Kết quả Finish và cửa sổ thống kê.
- 4.5 Biểu đồ so sánh kết quả thực nghiệm.

Bảng:

- 2.1 Ánh xạ Sudoku sang đồ thị.
- 3.1 Trách nhiệm của các gói.
- 3.2 Sáu yêu cầu của mô hình.
- 3.3 So sánh thứ tự cố định và DSATUR.
- 3.4 So sánh bộ giải tham lam và bộ giải quay lui.
- 3.5 Các kiểm tra của SolutionVerifier.
- 4.1 Đặc điểm bốn mức độ của bộ đề thực nghiệm (200 đề mỗi mức).
- 4.2 Kết quả hai bộ giải quay lui trên 800 đề (maxNodes = 20.000).
- 4.3 Kết quả hai bộ giải tham lam trên 800 đề.
- 4.4 So sánh tổng hợp bốn thuật toán trên 800 đề.

## 6. Thứ tự viết

1. Mở đầu: chốt lý do, mục tiêu, phạm vi.
2. Chương 1: định nghĩa và thuật toán.
3. Chương 2: mô hình đồ thị Sudoku.
4. Chương 3: thiết kế engine.
5. Chương 4: cài đặt, GUI, thực nghiệm.
6. Chương 5: kết luận.
7. Tài liệu tham khảo, phụ lục.
8. Rà bố cục, mục lục, danh mục hình/bảng.

## 7. Việc còn thiếu trong Google Doc

- Tên đề tài, học phần, giảng viên, thành viên ở bìa.
- Nội dung Mở đầu.
- Bảng ký hiệu đang còn ví dụ `CNN` của mẫu.
- Mục lục chưa sinh từ heading.
- Tài liệu tham khảo còn ba mục mẫu.
- Hình 4.5 đã chèn biểu đồ thật; Hình 4.1–4.4 và các hình Chương 3 còn placeholder; bảng 4.1–4.4 của Chương 4 đã chèn bảng thật.

## 8. Lưu ý

- Không mô tả tính năng chưa làm như đã hoàn thành.
- Nếu GUI mới là prototype, ghi rõ phần đã làm và đưa phần chưa làm vào hạn chế/hướng phát triển.
- Mọi số liệu thực nghiệm phải lấy từ `BenchmarkRunner`, không tự bịa.
- Khi sửa Google Doc, đọc lại `revisionId` trước khi ghi để tránh đè thay đổi của người khác.
- Ngày 2026-12-17: gói `gui/` đã có mã thật từ commit `776ed41`; mục 3.1 đã bỏ câu “dự kiến, chưa cài đặt” và sửa chiều phụ thuộc của gói giao diện thành gói hỗ trợ, gói chọn đỉnh, gói mô hình và gói kết quả. Bản mô tả thực tế và hướng dẫn chạy nằm ở `Walkthrough/walkthrough-dong-bo-gui.md`; Chương 4 cần viết theo đúng chức năng giao diện đang có.
- Ngày 2026-12-20: đã sửa nhóm lỗi trạng thái giao diện (nạp ngân hàng đề, xóa bộ giải khi đổi đề, dừng Auto khi lỗi/hết giải, trạng thái kết thúc theo `SolveStatus`, khóa thuật toán và khóa nhập bàn cờ khi đang giải, kiểm tra bàn cờ đầy trước khi gợi ý, chuẩn hóa chuỗi tiếng Việt). Sau đó **tái cấu trúc lớn giao diện**: gom QSS vào `gui/theme.qss` + `gui/theme.py`, thêm `gui/assets/switch_*.svg`, bố cục thẻ ba cột có thanh tiêu đề, công tắc ứng viên dạng pill switch rõ ràng, bỏ nền pastel theo từng chữ số và chuyển sang bảng màu theo trạng thái (ô chọn xanh đậm chữ trắng, ô cùng số vàng `#FFD43B`, ô trống có ứng viên trùng số nền nhẹ `#FFF9E8`, ứng viên trùng số nền `#FFE8A3`; bấm lại ô đang chọn để tắt tô sáng). Bảng thống kê được chuyển sang **cửa sổ nhỏ riêng** (`QDialog` không chặn) nên không còn chiếm chỗ/làm tràn cột điều khiển bên phải. Đã thay toàn bộ `QMessageBox` bằng `ThongBaoDialog` (badge màu, tiêu đề, nội dung, chi tiết, nút Đóng) và thêm biểu tượng ứng dụng kiểu bảng Sudoku 9×9 nền trắng với 4 ô màu (`app_icon.svg`/`app_icon.ico`) cho cửa sổ, taskbar, header và hộp thoại; dùng AppUserModelID trên Windows để taskbar không hiện icon Python.
- Ngày 2026-12-21: gộp nút Độ khó vào NEW GAME (lấy `Difficulty` trực tiếp từ `combo_do_kho`, bỏ nút `btn_tao_de` và `cac_de_mau`); thêm chế độ nhập đề bằng tay khi ô nhập trống (bàn cờ trống, nhập số trực tiếp vào `given_board`, bấm lại đúng số để xóa; Step/Auto sẽ chốt đề). Các việc còn để sau: câu trạng thái kết thúc trên `statusBar`, tô màu thật, so sánh nhiều bộ giải, dùng `SolutionVerifier` cho nút kiểm tra; (dòng lý do/`StepExplainer`, bảng lần đoán, lịch sử/hoàn tác đã làm tiếp ngày 2026-12-21 — xem dòng dưới). Thanh tốc độ Auto **để sau**, bản đồ độ bão hòa **không cần làm** theo yêu cầu 2026-12-20 — đã ghi chi tiết ở mục 9 của `Walkthrough/walkthrough-dong-bo-gui.md`.
- Ngày 2026-12-21 (tiếp): **bỏ nút Gợi ý** cùng toàn bộ mã liên quan (`btn_goi_y`, `goi_y_sudoku`, `hint_cells`, màu cam gợi ý, khối QSS `#hint`) để tinh gọn giao diện theo hướng công cụ trực quan hóa thuật toán chứ không phải ứng dụng chơi Sudoku thương mại; đã cập nhật lại backlog mục 9 của `walkthrough-dong-bo-gui.md` với các hướng minh họa thuật toán và trải nghiệm người dùng/phím tắt.
- Ngày 2026-12-21 (tiếp 2): hoàn thiện phần minh họa thuật toán + trải nghiệm: thêm `gui/solver_trace.py` (`SolverTrace`, `TraceView`, `FrameView`, `HistoryEntry`) và `gui/trace_panel.py` (`TracePanel`, `BranchStrip`) đặt dưới bàn cờ; thẻ sự kiện + câu giải thích tự nhiên (tự chốt `SOLUTION_FOUND` → `FINISHED`), đánh dấu ô vừa tô/gỡ + bóng số vừa gỡ + chấm vàng ô đoán, dải nhánh (thanh đường đi + chip đoán đang mở), lịch sử xem lại tối đa 1000 mốc bằng nút ‹/›; nút **Finish** gọi `solve()` để ra kết quả/thống kê/thời gian ngay và tự mở cửa sổ thống kê; phím tắt mũi tên/1–9/Backspace/Delete/Esc/Space/A/P (khi bàn cờ có focus) + Ctrl+R/Ctrl+Z/Ctrl+Y; hoàn tác/làm lại thao tác nhập (`BuocSuaO`); xác nhận hai nút Hủy/Đồng ý trước Reset/NEW GAME/Nhập đề (`ThongBaoDialog.xac_nhan`); viền focus + thứ tự Tab. Không sửa engine. Đã cập nhật UML lên 47 lớp, 79 quan hệ; các việc để sau: hộp thoại Trợ giúp/F1, trả focus sau NumberPad, QSettings, bố cục thích ứng, chế độ tối, thanh tốc độ Auto, bố cục chọn thuật toán, so sánh nhiều bộ giải, SolutionVerifier, đề minh họa preset, bảng mã giả.
- Ngày 2026-12-21 (tiếp 3): **chia Step thành Half-step xem trước + Step thực hiện** (nút mới `Half-step`, `BuocCho`, `BoardView.preview` kiểu `XemTruocO`: ô sắp tô tím nét đứt kèm 3×3 khít ứng viên với màu chọn tô đậm, ô sắp gỡ đỏ nét đứt, ô sắp kẹt đỏ + dấu ×; Step lần đầu chưa xem trước thì chuẩn bị, lần sau mới tô/gỡ; Auto chạy bước đầy đủ); **thay thẻ dòng sự kiện nhiều chữ bằng `EventVisual` trực quan** (ô hành động màu + glyph, badge, tiêu đề ngắn, viên màu ứng viên/màu đã thử gạch đỏ, lý do ngắn; câu đầy đủ vào tooltip; tóm tắt nhánh dạng màu); **sửa lỗi khung chấm đen focus của Windows khi Tab** bằng `outline: none` trên `QPushButton`/`QLineEdit`/`QComboBox`/công tắc, giữ viền focus xanh QSS. Cập nhật UML lên 47 lớp, 79 quan hệ; đã bổ sung kiểm thử Half-step/Step/Auto/xem lại/blocked/focus trong Walkthrough. Các việc để sau giữ nguyên: hộp thoại Trợ giúp/F1, trả focus sau NumberPad, QSettings, bố cục thích ứng, chế độ tối, thanh tốc độ Auto, bố cục chọn thuật toán, so sánh nhiều bộ giải, SolutionVerifier, đề minh họa preset, bảng mã giả.
- Ngày 2026-12-21 (tiếp 4): sửa theo phản hồi — **bấm Half-step hai lần để xem trước rồi chốt** (nút Half-step không bị disable khi có BuocCho, property cho_chot=true, lần 2 gọi _hoan_tat_buoc_cho()); **chỉ hiện viền focus khi focus đến từ bàn phím** bằng FocusBangPhimFilter trong gui/theme.py + dynamic property ocus_bang_phim, QSS đổi từ :focus sang [focus_bang_phim="true"] (click chuột không viền; không còn Step tự nhận focus/viền do disable Half-step); giữ outline:none bỏ khung chấm Windows. Cập nhật UML lên 47 lớp, 79 quan hệ.
- Ngày 2026-12-21 (tiếp 5): đổi nhãn các nút quá trình giải sang tiếng Anh đồng bộ (`Half-step`, `Step`, `Auto`, `Pause`, `Reset`, `Finish`, `Check result`; tooltip/thông báo vẫn tiếng Việt); sửa lỗi không bấm được Half-step sau khi xem lại bước trước — khi đang xem lịch sử mà bộ giải chưa kết thúc, Half-step vẫn bật và bấm sẽ về mốc mới nhất rồi xem trước bước kế tiếp (bấm lần 2 chốt); nếu bộ giải đã kết thúc thì nút tắt kèm tooltip nhắc Reset. Cập nhật Walkthrough (mục 2.11, kiểm thử) và UML cho khớp.
- Ngày 2026-12-21 (tiếp 6): viết đầy đủ Chương 4 (4.1–4.7) vào tab báo cáo, bỏ câu nhắc lại nội dung Chương 3 ở mở đầu Chương 4, không nêu phiên bản Windows/CPU/cấu hình máy trong 4.1. Số liệu lấy từ `BenchmarkRunner` (đề mẫu 30 ô cho sẵn: 5 lượt, trung vị; 80 đề sinh từ `data/puzzle_bank.txt` bằng `PuzzleGenerator` seed 20261221, 20 đề mỗi mức: 3 lượt, trung vị, `SolveLimits(20000, 1)`; đề mẫu `SolveLimits.defaults()`). Trước khi đo có sửa hai lời gọi API cũ trong `SolutionVerifier` (`Puzzle.color` → `Puzzle.givenAt`, `SudokuGraph.edges()` → `GRAPH.edges`), không đổi phép kiểm tra hay UML. Chương 4 đã chừa 4 placeholder hình và 4 placeholder bảng đúng định dạng Chương 3 (14 pt, căn đều, giãn dòng 1,3); hình/bảng thật vẫn chưa chèn.
- Ngày 2026-12-21 (tiếp 7): ở 4.1 bỏ cụm “offscreen”, bỏ nhắc tệp SVG và thư mục `Walkthrough/`; viết lại 4.2 theo hướng dễ đọc, tránh lặp lại danh sách lớp/phương thức của Chương 3; thêm placeholder Hình 4.2 “Cận cảnh bàn cờ với ô đang chọn, lưới ứng viên và các dấu trạng thái” giữa Hình 4.1 và Hình 4.3, đánh số lại các hình sau thành 4.3–4.5 và cập nhật câu tham chiếu (Chương 4 hiện có 5 placeholder hình và 4 placeholder bảng); tách/viết lại đoạn diễn giải sự kiện, lịch sử, phím tắt và viền focus trong 4.3 thành 3 đoạn ngắn dễ hiểu, bỏ các tên lớp/tệp trong mã.
- Ngày 2026-12-21 (tiếp 8): bỏ đề mẫu 30 ô khỏi tập thực nghiệm của Chương 4 — 4.4 chỉ còn bộ 80 đề sinh từ ngân hàng đề (bỏ đoạn kết quả đề mẫu ở 4.5, bỏ câu đề mẫu ở 4.6, bỏ chi tiết chạy đề mẫu trong 4.4; 4.1 đổi “ví dụ trên đề mẫu” thành “các ví dụ”); giữ nguyên đoạn ví dụ độc lập ở Mở đầu. Ở Chương 2/3 bỏ các mắt xích gắn với đề mẫu không hiện diện: câu “đề mẫu minh họa” ở 2.6, câu “Các ví dụ dùng lại đề mẫu ở chương 2” ở đầu Chương 3, và viết lại đoạn 3.6 theo hướng tổng quát, không nêu 5 ô / 51 ô của đề mẫu. Số liệu thực nghiệm trong Chương 4 chỉ còn lấy từ 80 đề.
- Ngày 2026-12-23: chuyển Chương 4 sang thực nghiệm **800 đề (200 đề mỗi mức)**, chạy trực tiếp bằng `BenchmarkRunner` trên máy: `SolveLimits(20000, 1)`, 3 lượt lấy trung vị. Kết quả tổng: quay lui thứ tự cố định 569/800 (chạm giới hạn 231 lần), quay lui DSATUR 772/800 (28 lần, đều ở mức Chuyên gia), tham lam thứ tự cố định 6/800, tham lam DSATUR 417/800. Đã chèn bảng thật 4.1 (đặc điểm bốn mức), 4.2, 4.3, 4.4 (số liệu 800 đề), cập nhật caption và 4.4/4.7; viết lại 4.5 ngắn gọn theo bảng; cập nhật 4.6 khớp số liệu mới. Không tiết lộ nguồn/seed/cách sinh bộ đề trong Chương 4; Mở đầu và 4.1 cũng đã bỏ số 10.437, `data/puzzle_bank.txt`, chữ “ngân hàng đề”. Hình 4.5 khi đó còn là placeholder chờ chèn biểu đồ.
- Ngày 2026-12-27: vẽ và chèn **Hình 4.5** từ kết quả 800 đề (`Walkthrough/hinh_4_5_bieu_do_so_sanh.png`; hai biểu đồ con dùng thang log: (a) số nút trung bình mỗi đề, (b) thời gian trung bình mỗi đề theo bốn mức), thay placeholder bằng ảnh căn giữa và caption “Hình 4.5. Biểu đồ so sánh kết quả thực nghiệm”. Chỉ còn Hình 4.1–4.4 và các hình Chương 3 là placeholder.
- Ngày 2026-12-27 (tiếp): viết đầy đủ **Chương 5. Kết luận** thay 3 dòng sườn: 5.1 gồm 4 đoạn (mô hình, engine, kết quả 800 đề, giao diện), 5.2 gồm 3 đoạn (phạm vi/thuật toán, hạn chế thực nghiệm, hiệu năng/giao diện), 5.3 gồm 3 đoạn (mô hình/thuật toán, hiệu năng/thực nghiệm, sản phẩm). Tổng khoảng 5.100 ký tự, 14 pt, căn đều, giãn dòng 1,3.
- Ngày 2026-12-27 (tiếp 2): viết **1.1. Các khái niệm cơ bản** (4 đoạn: đồ thị vô hướng đơn, bậc và đồ thị chính quy, đường đi/chu trình/liên thông/đồ thị con, clique) kèm placeholder `[Hình 1.1. Đồ thị vô hướng — chỗ chèn hình]`; viết **1.2. Tô màu đồ thị** (3 đoạn: phép tô màu hợp lệ, sắc số và quan hệ với số clique, độ phức tạp NP-đầy-đủ khi k ≥ 3) kèm placeholder `[Hình 1.2. Ví dụ tô màu hợp lệ — chỗ chèn hình]`. Tất cả đoạn mới 14 pt, căn đều, giãn dòng 1,3.
