# Walkthrough: Dữ liệu và thực nghiệm

Cập nhật: 2026-12-23. Trạng thái: **đã chạy thực nghiệm bằng `BenchmarkRunner`** trên đề mẫu 30 ô (lưu làm mốc kiểm tra) và 800 đề sinh từ `data/puzzle_bank.txt` (seed 20261221, 200 đề mỗi mức); Chương 4 của báo cáo dùng bộ 800 đề và không nêu nguồn/seed. Quy ước dưới đây giữ cho lần chạy lại.

## 1. Mục tiêu

Trả lời ba câu:

1. Với cùng một bộ giải, chất lượng thay đổi thế nào khi đổi cách chọn đỉnh?
2. DSATUR tiết kiệm bao nhiêu nút và bao nhiêu thời gian so với first-uncolored?
3. Greedy nhanh hơn bao nhiêu, và mất bao nhiêu đề vì `STUCK`?

## 2. Định dạng tập đề

Mỗi dòng là một đề 81 ký tự:

- `1`–`9`: ô cho sẵn.
- `.` hoặc `0`: ô trống.
- Dòng bắt đầu bằng `#`: chú thích.
- Dòng trống: bỏ qua.

Ví dụ:

```text
# puzzles0_kaggle
53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79
```

`PuzzleSetReader` đọc theo luồng, không nạp cả file.

## 3. Tập đề

| Tập | Kích thước | Dùng để | Giấy phép |
|---|---:|---|---|
| Đề mẫu | 1 | Kiểm thử đúng/sai | Tự soạn |
| Đề Inkala | 1 | Đề khó, kiểm tra backtracking | Tự soạn / ghi nguồn |
| Kaggle / puzzles0 | vài nghìn | So sánh trung bình | Cần kiểm tra |
| puzzles4_forum_hardest | ~175 MB | Đề rất khó, nếu còn thời gian | Cần kiểm tra |

Quy tắc:

- Tập nhỏ để ở `data/puzzles/` và được commit nếu giấy phép cho phép.
- Tập lớn để ở `data/large/`, bị `.gitignore`, ghi cách tải trong `data/README.md`.
- Không đưa tập chưa rõ giấy phép vào repo.

Đã dùng (2026-12-23): `data/puzzle_bank.txt` gồm 10.437 đề thuộc 33 layer; `PuzzleGenerator` với seed 20261221 sinh 200 đề phân biệt cho mỗi mức `Difficulty` (Dễ: layer 1–5, Trung bình: 6–12, Khó: 13–25, Chuyên gia: 26–33), tổng 800 đề. Đề mẫu 30 ô cho sẵn giữ làm mốc kiểm tra nội bộ: `53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79`.

## 4. Cách đo

Mỗi lần chạy:

1. Đọc đề bằng `PuzzleSetReader`.
2. Gọi `solver.solve(puzzle, limits)`.
3. Nếu `SOLVED`, kiểm tra bằng `SolutionVerifier` **ngoài phần đo thời gian**.
4. Ghi `status`, `stats`, `elapsedNanos`.

Quy tắc:

- Thời gian chỉ đo quanh `solve`, không tính đọc file và kiểm tra.
- Chạy lặp `N` lần và lấy trung vị tổng `elapsedNanos` (đề mẫu: 5 lượt mỗi bộ giải; 800 đề: 3 lượt cho mỗi cặp bộ giải × mức độ).
- Giới hạn dùng trong thực nghiệm: `SolveLimits(maxNodes=20000, solutionLimit=1)` cho 800 đề; `SolveLimits.defaults()` cho đề mẫu.
- Cùng một máy, cùng một phiên bản Python cho mọi bộ giải.
- Ghi rõ `maxNodes`, `solutionLimit` nếu dùng.
- Không so sánh thời gian giữa các máy khác nhau.

## 5. Bảng kết quả mẫu

| Bộ giải | Trạng thái | Nodes | Backtracks | Choice | Forced | Dead | Thời gian (ms) |
|---|---|---:|---:|---:|---:|---:|---:|
| Backtracking + first-uncolored | SOLVED | 4208 | 4157 | 1084 | 1878 | 1246 | 98,39 |
| Backtracking + DSATUR | SOLVED | 51 | 0 | 0 | 51 | 0 | 4,71 |
| Greedy + first-uncolored | STUCK | 5 | 0 | 4 | 1 | 1 | 0,26 |
| Greedy + DSATUR | SOLVED | 51 | 0 | 0 | 51 | 0 | 3,92 |

Số liệu đo ngày 2026-12-21 trên đề mẫu, thời gian là trung vị 5 lượt bằng `BenchmarkRunner`, dùng làm mốc kiểm tra nội bộ (Chương 4 không dùng đề mẫu làm dữ liệu thực nghiệm). Các số 4208 / 4157 / 51 / 5 khớp mốc kiểm tra. Bảng kết quả 800 đề nằm ở mục 4.4–4.5 của báo cáo.

Kết quả 800 đề (2026-12-23, 200 đề mỗi mức, 3 lượt, trung vị): quay lui thứ tự cố định 569/800 (chạm giới hạn 231), quay lui DSATUR 772/800 (28), tham lam thứ tự cố định 6/800, tham lam DSATUR 417/800. Thời gian/đề toàn bộ: 149,12 / 125,08 / 0,34 / 2,82 ms. Bảng 4.1–4.4 đã chèn bảng thật; Hình 4.5 đã chèn biểu đồ (`Walkthrough/hinh_4_5_bieu_do_so_sanh.png`), Hình 4.1–4.4 còn placeholder.

## 6. Chỉ số tổng hợp

`BenchmarkSummary` cung cấp:

- `puzzleCount`
- `solvedCount`, `stuckCount`, `unsolvableCount`, `limitCount`, `invalidCount`
- `totalStats` (nodes, backtracks, choicePoints, forcedMoves, deadEnds, maxDepth)
- `totalNanos`
- `hardestIndex`, `hardestNodes`
- `puzzlesPerSecond()`, `meanNodes()`, `successRate()`

Bảng báo cáo nên có:

1. Bảng theo từng bộ giải trên cùng tập đề.
2. Bảng so sánh first-uncolored và DSATUR.
3. Bảng so sánh backtracking và greedy.
4. Biểu đồ cột cho nodes và thời gian.
5. Nhận xét: DSATUR giảm nút mạnh; greedy nhanh nhưng không bảo đảm.

## 7. Kiểm tra tính đúng

Trước khi tin số liệu:

- Mọi lời giải `SOLVED` phải qua `SolutionVerifier`.
- T1 phải đúng trên mọi lần chạy có tìm kiếm.
- `firstSolution` phải dài 81 và tạo `Board` hợp lệ.
- Đề `INVALID_PUZZLE` phải có `nodes = 0`.
- Đề `UNSOLVABLE` phải có `exhausted = true`.
- Greedy không bao giờ trả `LIMIT_REACHED`.

## 8. Trạng thái các việc đã nêu

- Đã chọn tập đề: ngân hàng `data/puzzle_bank.txt` và 800 đề phân biệt sinh bằng `PuzzleGenerator` seed 20261221 (200 đề mỗi mức).
- Đã có `PuzzleBank`, `PuzzleGenerator`, `PuzzleSetReader`, `BenchmarkRunner`; đã sửa hai lời gọi API cũ trong `SolutionVerifier` (`Puzzle.color` → `Puzzle.givenAt`, `SudokuGraph.edges()` → `GRAPH.edges`) trước khi đo, phép kiểm tra và UML không đổi.
- Đã chạy đề mẫu (5 lượt) và 800 đề (3 lượt), đối chiếu mốc 4208 / 4157 / 51 / 5.
- Đã đưa bảng số liệu và nhận xét vào Chương 4; đã chèn bảng thật 4.1–4.4, viết lại 4.5 ngắn theo bảng, cập nhật 4.6–4.7.
- Còn lại: chèn hình thật cho Hình 4.1–4.4 (giao diện, cận cảnh bàn cờ, xem trước Half-step, Finish); tùy chọn lưu script chạy chuẩn vào `tools/run_benchmark.py` (lần đo này chạy bằng script tạm ngoài repo, chỉ gọi `BenchmarkRunner`).
