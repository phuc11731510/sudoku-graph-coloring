# Walkthrough: Gói `support` — tạo bộ giải, kiểm tra, đọc đề, thực nghiệm

Cập nhật: 2026-12-04. Trạng thái: **chưa cài đặt**. Đây là thiết kế để viết chặng 5, dựa trên các thẻ `SolverFactory`, `SolverKind`, `SolutionVerifier`, `VerificationResult`, `VerificationError`, `PuzzleSetReader`, `BenchmarkRunner`, `BenchmarkSummary` trong `uml-engine/data/classes_support.json`.

## 1. Vị trí và phụ thuộc

Gói `sudoku_engine/support/` nằm trên bốn gói đã có:

```text
model, results, search, solvers
        ↑
      support
```

`support` được phép import `model`, `results`, `search`, `solvers`. Không gói nào ở dưới được import ngược lên `support`. `gui/` được import `support`, nhưng `support` không được import `gui/`.

Thứ tự viết nên là:

1. `solver_factory.py` — ít phụ thuộc nhất, dùng ngay được.
2. `solution_verifier.py` — kiểm tra lời giải, cần `Puzzle` và `SudokuGraph`.
3. `puzzle_set_reader.py` — đọc đề, cần `Puzzle`.
4. `benchmark_runner.py` — dùng cả ba phần trên.

## 2. `SolverKind`

Kiểu liệt kê bốn tổ hợp của đồ án:

| Giá trị | Bộ giải | Bộ chọn đỉnh |
|---|---|---|
| `PLAIN_BACKTRACKING` | `BacktrackingSolver` | `FirstUncoloredSelector` |
| `DSATUR_BACKTRACKING` | `BacktrackingSolver` | `MaxSaturationSelector` |
| `GREEDY_FIXED_ORDER` | `GreedyColoringSolver` | `FirstUncoloredSelector` |
| `GREEDY_DSATUR` | `GreedyColoringSolver` | `MaxSaturationSelector` |

Trong Python: `class SolverKind(Enum)`. Thứ tự khai báo là thứ tự cố định của `allKinds()`.

## 3. `SolverFactory`

Lớp tiện ích, chỉ có hàm tĩnh:

```text
create(kind, tieBreak = TieBreak.LOWEST_INDEX) -> Solver
allKinds() -> list[SolverKind]
displayName(kind) -> str
describe(kind) -> str
```

Điểm cần làm đúng:

- Mỗi lần `create` trả về **một bộ giải mới**, không dùng chung trạng thái. Nhờ vậy có thể chạy nhiều bộ giải song song.
- `tieBreak` chỉ có tác dụng với hai loại DSATUR; với first-uncolored thì bỏ qua.
- `allKinds()` trả đúng bốn giá trị, theo thứ tự cố định.
- `displayName` là tên ngắn cho combobox, ví dụ:
  - `Backtracking (first-uncolored)`
  - `Backtracking (DSATUR)`
  - `Greedy (first-uncolored)`
  - `Greedy (DSATUR)`
- `describe` là một hai câu giải thích, dùng cho nhãn phụ trên giao diện.

Phép thử nên có:

- `allKinds()` trả đúng bốn giá trị, không trùng.
- `create` trả đúng lớp và đúng bộ chọn cho từng loại.
- Hai lần `create` cho hai đối tượng khác nhau.
- `displayName` và `describe` không rỗng.

## 4. `SolutionVerifier`

Kiểm tra lời giải từ đầu, **không tin** vào `Board` hay các mặt nạ. Chỉ nhận `Puzzle` và mảng 81 màu.

```text
verify(puzzle, colors) -> VerificationResult
```

Thứ tự kiểm tra:

1. Duyệt `v = 0..80`:
   - màu ngoài `0..9` → `COLOR_OUT_OF_RANGE`;
   - màu `0` → `UNCOLORED_VERTEX`;
   - ô cho sẵn bị đổi màu → `GIVEN_CHANGED`.
2. Duyệt 810 cạnh:
   - hai đầu cùng màu → `ADJACENT_SAME_COLOR`, trả về hai đỉnh.

`VerificationResult` gồm:

- `ok: bool`
- `error: VerificationError`
- `vertexA`, `vertexB: Vertex` (hoặc `NO_VERTEX`)
- `message() -> str`

Bất biến: `ok` đúng khi và chỉ khi `error = NONE`.

Phép thử nên có:

- Đề mẫu + lời giải chuẩn → `ok`.
- Đổi một ô thành màu của ô cùng hàng → `ADJACENT_SAME_COLOR` kèm đúng hai đỉnh.
- Đặt một ô về 0 → `UNCOLORED_VERTEX`.
- Đổi một ô cho sẵn → `GIVEN_CHANGED`.
- Đặt màu 10 → `COLOR_OUT_OF_RANGE`.

## 5. `PuzzleSetReader`

Đọc tập đề theo luồng, không nạp cả file vào bộ nhớ.

```text
PuzzleSetReader.open(path) -> PuzzleSetReader
reader.next() -> Optional[Puzzle]
reader.close() -> None
```

Quy tắc đọc:

- Bỏ qua dòng trống.
- Bỏ qua dòng bắt đầu bằng `#`.
- Cắt `\n` và `\r\n` ở cuối.
- Phần còn lại đưa cho `Puzzle.fromString`.
- Dòng sai định dạng ném `PuzzleFormatError` kèm số dòng.

Thuộc tính:

- `path: str`
- `lineNumber: int` — số dòng vừa đọc, tính từ 1.

Phép thử nên có:

- File có chú thích, dòng trống, đề hợp lệ.
- Đọc lần lượt đến hết, `next()` trả `None`.
- Dòng sai 81 ký tự → `PuzzleFormatError` đúng số dòng.
- File có 2 đề → đọc đúng 2 đề, không đọc thừa.

## 6. `BenchmarkRunner` và `BenchmarkSummary`

Chạy một bộ giải trên nhiều đề:

```text
BenchmarkRunner.run(solver, puzzles, limits, maxPuzzles = 0) -> BenchmarkSummary
```

Với mỗi đề:

1. Gọi `solver.solve(puzzle, limits)`.
2. Nếu `SOLVED`, gọi `SolutionVerifier.verify` **ngoài phần đo thời gian**.
3. Cộng `stats` và `elapsedNanos` vào tổng hợp.
4. Cập nhật đề khó nhất theo số nút.

`BenchmarkSummary` gồm:

- `puzzleCount`, `solvedCount`, `stuckCount`, `unsolvableCount`, `limitCount`, `invalidCount`
- `totalStats: SearchStats`
- `totalNanos: int`
- `hardestIndex: int`, `hardestNodes: int`
- `puzzlesPerSecond()`, `meanNodes()`, `successRate()`

Bất biến:

```text
solvedCount + stuckCount + unsolvableCount + limitCount + invalidCount = puzzleCount
```

Lưu ý:

- `totalNanos` chỉ là tổng `elapsedNanos` của các lần `solve`, không gồm đọc file và kiểm tra.
- Nếu `SolutionVerifier` báo lỗi, dừng thực nghiệm và báo ngay; không ghi đề đó vào tổng hợp.
- `maxPuzzles = 0` nghĩa là chạy đến hết nguồn.

Phép thử nên có:

- 3 đề, 1 đề giải được, 1 đề `STUCK`, 1 đề `UNSOLVABLE` → đếm đúng.
- `totalStats` bằng tổng thống kê từng đề.
- `hardestIndex` trỏ đúng đề nhiều nút nhất.
- Lời giải sai bị `SolutionVerifier` chặn.

## 7. Việc cần làm khi cài đặt

- Tạo `sudoku_engine/support/__init__.py` và bốn mô-đun.
- Viết phép thử trong `if __name__ == '__main__'` của từng mô-đun, theo cách các mô-đun hiện tại đang làm.
- Cập nhật `uml-engine/data/classes_support.json` nếu chữ ký thay đổi.
- Chưa cần GUI; GUI sẽ gọi `SolverFactory` và `Solver.step`.
- Chưa cần `analysis`; `BenchmarkRunner` không phụ thuộc `GraphAnalyzer`.
