# Walkthrough: Dữ liệu và thực nghiệm

Cập nhật: 2026-12-04. Trạng thái: **chưa có bộ đề và chưa chạy thực nghiệm diện rộng**. Đây là quy ước để làm `PuzzleSetReader`, `BenchmarkRunner` và bảng kết quả cho báo cáo.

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

## 4. Cách đo

Mỗi lần chạy:

1. Đọc đề bằng `PuzzleSetReader`.
2. Gọi `solver.solve(puzzle, limits)`.
3. Nếu `SOLVED`, kiểm tra bằng `SolutionVerifier` **ngoài phần đo thời gian**.
4. Ghi `status`, `stats`, `elapsedNanos`.

Quy tắc:

- Thời gian chỉ đo quanh `solve`, không tính đọc file và kiểm tra.
- Chạy lặp `N` lần (ví dụ 5), lấy giá trị nhỏ nhất cho thời gian.
- Cùng một máy, cùng một phiên bản Python cho mọi bộ giải.
- Ghi rõ `maxNodes`, `solutionLimit` nếu dùng.
- Không so sánh thời gian giữa các máy khác nhau.

## 5. Bảng kết quả mẫu

| Bộ giải | Trạng thái | Nodes | Backtracks | Choice | Forced | Dead | Thời gian (ms) |
|---|---|---:|---:|---:|---:|---:|---:|
| Backtracking + first-uncolored | SOLVED | 4208 | 4157 | ? | ? | ? | ? |
| Backtracking + DSATUR | SOLVED | 51 | 0 | 0 | 51 | 0 | ? |
| Greedy + first-uncolored | STUCK | 5 | 0 | 4 | 1 | 1 | ? |
| Greedy + DSATUR | SOLVED | 51 | 0 | 0 | 51 | 0 | ? |

Các số 4208 / 4157 / 51 / 5 là số liệu đã đo trên đề mẫu, dùng làm mốc kiểm tra. Các ô `?` điền sau khi chạy `BenchmarkRunner`.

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

## 8. Việc cần làm

- Chọn tập đề và kiểm tra giấy phép.
- Viết `data/README.md`.
- Cài `PuzzleSetReader` và `BenchmarkRunner`.
- Viết `tools/run_benchmark.py`.
- Chạy trên đề mẫu trước, đối chiếu số 4208 / 4157 / 51 / 5.
- Sau đó chạy trên tập lớn, lưu kết quả dạng CSV hoặc Markdown.
- Đưa bảng vào Chương 4 của báo cáo.
