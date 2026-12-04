# Walkthrough: Bắt đầu lên kế hoạch dự án

<!-- markdownlint-disable MD033 MD040 MD034 MD010 MD036 -->

Ngày ghi: 2026-10-16; mục 5 (kiến trúc tệp và thư mục) thêm ngày 2026-10-18. Tình trạng: **các đề xuất dưới đây chưa được chốt.** Phúc yêu cầu ghi lại để xem xét. Hai hướng làm đã chốt từ trước (2026-10-07) vẫn giữ nguyên: hướng A (quay lui chính xác với DSATUR) và hướng B (tô màu tham lam làm mốc so sánh), xem [walkthrough-thuat-toan.md mục 5.8.4](walkthrough-thuat-toan.md#584-quyết-định-và-nhận-định-cho-đồ-án). Các việc dưới đây là phần thêm vào, không thay thế hai hướng đó.

Tài liệu này nằm cạnh [walkthrough.md](walkthrough.md) (kế hoạch chung), [walkthrough-thuat-toan.md](walkthrough-thuat-toan.md) (các thuật toán giải Sudoku) và [thuc-hanh-git.md](thuc-hanh-git.md) (thực hành Git).

---

## 1. Câu hỏi xuất phát

Phúc nhận xét rằng đồ thị Sudoku không có gì đặc biệt, và có thể hiểu bài toán theo kiểu quan hệ giữa các ô và ứng viên như bình thường thay vì theo đồ thị. Câu hỏi là làm sao để đồ án nghiêng về lý thuyết đồ thị thay vì chỉ là một thuật toán quay lui như bình thường.

Nhận xét đó đúng ở một điểm: mô hình đồ thị chỉ là cách nhìn khác của cùng các ràng buộc (hai ô liên quan không được cùng chữ số). Như [walkthrough-thuat-toan.md mục 5.2](walkthrough-thuat-toan.md#52-quay-lui-chọn-ô-ít-ứng-viên-nhất-mrv-và-liên-hệ-với-dsatur) đã nêu, tiêu chí "chọn đỉnh có nhiều màu bị cấm nhất" của DSATUR và tiêu chí "chọn ô ít ứng viên nhất" của quay lui MRV là một. Vì vậy chỉ nói "Sudoku là đồ thị" thì chưa tạo ra phần lý thuyết đồ thị nào. Phần lý thuyết đồ thị nằm ở những gì được **suy ra và đo được từ** đồ thị đó.

## 2. Những tính chất của đồ thị Sudoku (đã đo)

**Cách đo.** Một script Python dùng `numpy` dựng ma trận kề 81 × 81 (hai ô kề nhau khi cùng hàng, cùng cột hoặc cùng khối), rồi tính các số trong bảng bên dưới. Script chưa được lưu vào thư mục dự án. Cột "Kết quả đo" là kết quả máy tính ra; cột "Ý nghĩa cho đồ án" là lập luận của mình, chưa phải kết quả đo.

| Tính chất | Kết quả đo | Ý nghĩa cho đồ án |
| --- | --- | --- |
| Số đỉnh, số cạnh, bậc | 81 đỉnh, 810 cạnh, **mọi đỉnh bậc 20** (đồ thị chính quy: đồ thị mà mọi đỉnh có cùng bậc) | Thuật toán tô màu cổ điển sắp đỉnh theo bậc giảm dần (ví dụ Welsh–Powell, theo hiểu biết chung của mình, chưa đối chiếu bài báo gốc) không phân biệt được đỉnh nào với đỉnh nào, vì mọi bậc bằng nhau. Do đó cần thứ tự **động**, và DSATUR dùng độ bão hòa chính vì lý do này. |
| Các clique cực đại (clique cực đại là tập đỉnh đôi một kề nhau mà không thể thêm đỉnh nào nữa) | Có đúng **27**, tất cả cỡ 9, và chính là 9 hàng, 9 cột, 9 khối | Mọi ràng buộc "chín chữ số khác nhau" chính là một clique. Số sắc (số màu ít nhất để tô hợp lệ) ≥ 9 theo cận dưới từ clique, và có phép tô 9 màu hợp lệ (đã kiểm tra), nên số sắc bằng 9. |
| Cận trên của tham lam | Δ + 1 = 21, với Δ = 20 là bậc lớn nhất | Khoảng cách giữa 9 và 21 giải thích vì sao tham lam đơn thuần không đủ. |
| Tham lam theo thứ tự hàng trước, trên đồ thị **chưa có ô nào cho sẵn** | Dùng **14** màu | Ngay cả khi chưa có đề bài, tham lam đơn giản không tô nổi bằng 9 màu. |
| DSATUR tham lam (hòa độ bão hòa thì chọn đỉnh có nhiều đỉnh kề chưa tô hơn, rồi chọn chỉ số nhỏ hơn), cũng trên đồ thị chưa có ô cho sẵn | Dùng **10** màu | DSATUR tốt hơn nhiều nhưng vẫn không tự đạt 9, nên cần quay lui. |
| Tập độc lập 9 đỉnh (tập độc lập là tập đỉnh đôi một **không** kề nhau; ở đây là một chữ số đặt đủ ở cả 9 hàng, 9 cột và 9 khối) | Có đúng **46.656** tập | Mỗi chữ số trong một lời giải là một tập như vậy. Một lời giải là cách chia 81 ô thành 9 tập loại này không giao nhau, khớp với hướng C trong [mục 5.8.3](walkthrough-thuat-toan.md#583-các-hướng-làm-khác-nhau). |
| Phổ của ma trận kề (các giá trị riêng của ma trận kề, kèm số lần lặp) | 20 (×1), 11 (×4), 5 (×12), 2 (×4), −1 (×36), −4 (×24), toàn số nguyên | Một tính chất đại số thú vị để đưa vào báo cáo. Mình chưa thấy nó giúp giải nhanh hơn. |

## 3. Đề xuất: bốn việc để đồ án thể hiện lý thuyết đồ thị rõ hơn

Mỗi việc dưới đây ghi rõ tác động tới hiệu năng engine theo nguyên tắc đã chốt ở [walkthrough.md mục 4](walkthrough.md#nguyên-tắc-cho-engine-đã-chốt).

1. **Một phần báo cáo về đồ thị Sudoku.** Nêu các tính chất ở bảng mục 2 và lập luận cho từng cái: vì sao 27 clique chính là 27 nhóm, vì sao số sắc bằng 9, vì sao bậc bằng nhau làm các thứ tự dựa trên bậc vô dụng. *Tác động hiệu năng engine: không có, vì đây là phần báo cáo.*
2. **So sánh các thuật toán tô màu, không chỉ so sánh quay lui.** Hướng B nên có ít nhất hai mốc: tham lam thứ tự cố định (14 màu trên đồ thị chưa có ô cho sẵn) và tham lam DSATUR. Thêm số liệu "tỉ lệ thành công" và "số lần đoán" trên một tập đề, rồi nêu rõ thành phần nào của DSATUR (độ bão hòa, phá hòa theo bậc) làm nên khác biệt. *Tác động hiệu năng engine: thêm vài đoạn mã engine nhỏ cho các mốc; các mốc chỉ chạy khi làm thực nghiệm nên không ảnh hưởng solver chính; mình chưa đo.*
3. **Giao diện nói bằng ngôn ngữ đồ thị.** Tô nền ô theo độ bão hòa, đánh dấu 20 đỉnh kề khi chọn một ô, hiện cạnh xung đột, và chạy từng bước để thấy DSATUR chọn đỉnh nào trước. *Tác động hiệu năng engine: không có, vì việc này nằm ở phía giao diện; nếu giao diện cần engine trả thêm thông tin từng bước (ví dụ độ bão hòa của mọi ô) thì cần một chế độ riêng để không làm chậm lần giải thông thường; chưa đo.*
4. **(Tùy chọn, nếu giảng viên chấm nặng lý thuyết) thêm hướng E:** tìm kiếm cục bộ với hàm mục tiêu là số cạnh xung đột ([mục 5.8.3](walkthrough-thuat-toan.md#583-các-hướng-làm-khác-nhau)). Hướng này dùng khái niệm đồ thị trực tiếp nhất, nhưng không đảm bảo tìm ra lời giải và tốn thêm công. *Tác động hiệu năng engine: không đổi solver chính; mã thêm là một bộ giải riêng, chưa đo.*

Chưa đề xuất viết engine nhận đồ thị bất kỳ thay vì chỉ Sudoku: nó làm đồ án tổng quát hơn nhưng chưa đo được chi phí, và lõi riêng cho Sudoku có thể nhanh hơn (chưa đo).

## 4. Hạn chế cần nói thật

Dù làm thêm các việc trên, Sudoku vẫn là một đồ thị cố định, nhỏ, nên không thể biến nó thành một đề tài lý thuyết đồ thị sâu hơn bản chất của nó. Độ "đồ thị" của đồ án nằm ở việc **đo, chứng minh và so sánh** trên đồ thị đó. Mức đầu tư nên phụ thuộc vào điều ở [walkthrough.md mục 2](walkthrough.md#2-những-điều-chưa-biết-cần-làm-rõ-chủ-yếu-hỏi-giảng-viên) mà chưa biết: giảng viên chấm nặng thuật toán hay sản phẩm.

## 5. Gợi ý kiến trúc tệp và thư mục (engine và giao diện đều bằng Python)

Sơ đồ UML ([walkthrough-thiet-ke-engine.md](walkthrough-thiet-ke-engine.md)) chỉ cho biết các lớp và quan hệ giữa chúng, chưa cho biết lớp nào nằm ở tệp nào và tệp nào nằm ở thư mục nào. Mục này đề xuất cách đặt. **Cập nhật 2026-10-18:** Phúc đã đổi sang viết toàn bộ engine bằng Python, nên mục này được viết lại cho Python (bản đầu tiên giả định engine C++ cộng pybind11 và đã bị thay). **Cây thư mục dưới đây vẫn là đề xuất chưa chốt.** Nó chi tiết hóa [walkthrough.md mục 7.12](walkthrough.md#712-cấu-trúc-kho-đề-xuất-cho-dự-án) và trả lời việc còn mở O10 của thiết kế engine. Sơ đồ UML không bị sửa, vì nó trung lập ngôn ngữ.

**Trạng thái 2026-12-04:** cây dưới đây là quy hoạch, không phải cây hiện tại. Hiện có `sudoku_engine/{basic_types.py, model/, search/, results/, solvers/}`; `support/`, `analysis/`, `gui/`, `tests/`, `data/`, `tools/`, `docs/` chưa có. `solver.py` chỉ còn `Solver`; `SearchFrame` và `SearchPhase` không được cài vì D19 (quay lui bằng generator đệ quy).

### 5.1. Bốn nguyên tắc

1. **Mỗi gói của sơ đồ UML là một thư mục.** Sơ đồ có sáu gói: Mô hình bài toán (`model`), Chiến lược chọn đỉnh (`search`), Bộ giải (`solvers`), Kết quả và sự kiện (`results`), Kiểm tra, dữ liệu, thực nghiệm (`support`) và Phân tích đồ thị (`analysis`, tùy chọn). Nhờ vậy, từ một lớp trên sơ đồ có thể tìm ra tệp của nó, và ngược lại.
2. **Phụ thuộc đi một chiều giữa các thư mục, không có vòng.** Gộp 44 quan hệ trong `uml-engine/data/relations.json` theo gói thì ra: `model` và `results` không dùng gói nào; `search` dùng `model`; `solvers` dùng `model`, `results` và `search`; `analysis` dùng `model` và `search`; `support` dùng cả bốn gói `model`, `results`, `search`, `solvers`. Vì không có vòng, một tệp chỉ được `import` tệp của gói ở tầng thấp hơn. Với Python quy tắc này đặc biệt quan trọng: hai tệp `import` lẫn nhau thì Python báo lỗi khi nạp (lỗi import vòng tròn).
3. **Engine không biết giao diện.** Giao diện gọi vào engine chứ engine không gọi ngược ([thiết kế, mục 13](walkthrough-thiet-ke-engine.md#13-điểm-nối-với-giao-diện-đồ-họa)). Vì vậy không tệp nào trong `sudoku_engine/` được `import` từ `gui/`, và engine chỉ dùng thư viện chuẩn của Python.
4. **Chia theo mảng việc làm**, để hai người sửa hai tệp khác nhau thì Git tự gộp ([walkthrough.md mục 7.6](walkthrough.md#76-hai-người-sửa-cùng-lúc-gộp-tự-động-và-xung-đột)).

Riêng các kiểu cơ bản `Vertex`, `Color`, `ColorSet`, `CliqueId`, `Edge`, `Nanos` (thẻ `BasicTypes`, quyết định D16) được mọi gói dùng nên nằm ở một tệp riêng ở thư mục gốc của gói engine, không thuộc gói con nào. Trong Python, chúng là các tên gọi khác của kiểu có sẵn (ví dụ `Vertex = int`), chứ không phải lớp.

### 5.2. Cây thư mục đề xuất

Mỗi dòng ghi tên tệp, rồi đến các lớp và kiểu của sơ đồ UML nằm trong tệp đó. Cả 31 thẻ của sơ đồ (30 lớp và kiểu, cộng thẻ `BasicTypes`) được đặt vào đúng một tệp (đã kiểm bằng cách đối chiếu tên thẻ trong `uml-engine/data/` với cây này).

```text
.
├── README.md                 cách chạy, phiên bản Python cần dùng, link trang sơ đồ UML
├── .gitignore                thêm một dòng: data/large/ (đã có sẵn __pycache__/)
├── .gitattributes
├── requirements.txt          thư viện ngoài: chỉ cho gui/ và tools/ (engine không cần)
│
├── sudoku_engine/            gói Python của engine; không import gui
│   ├── __init__.py           gom các lớp công khai để mã gọi viết: from sudoku_engine import Board
│   ├── basic_types.py        BasicTypes: Vertex, Color, ColorSet, CliqueId, Edge, Nanos
│   ├── model/                gói «Mô hình bài toán»
│   │   ├── puzzle.py                   Puzzle, PuzzleFormatError
│   │   ├── sudoku_graph.py             SudokuGraph
│   │   ├── color_set_ops.py            ColorSetOps
│   │   └── board.py                    Board
│   ├── search/               gói «Chiến lược chọn đỉnh»
│   │   ├── vertex_selector.py          VertexSelector, TieBreak
│   │   ├── first_uncolored_selector.py FirstUncoloredSelector
│   │   └── max_saturation_selector.py  MaxSaturationSelector
│   ├── results/              gói «Kết quả và sự kiện»
│   │   ├── solve_result.py             SolveLimits, SolveStatus, SearchStats, SolveResult
│   │   └── step_event.py               StepKind, StepEvent
│   ├── solvers/              gói «Bộ giải»
│   │   ├── solver.py                   Solver
│   │   ├── backtracking_solver.py      BacktrackingSolver
│   │   └── greedy_coloring_solver.py   GreedyColoringSolver
│   ├── support/              gói «Kiểm tra, dữ liệu, thực nghiệm»
│   │   ├── solver_factory.py           SolverFactory, SolverKind
│   │   ├── solution_verifier.py        SolutionVerifier, VerificationResult, VerificationError
│   │   ├── puzzle_set_reader.py        PuzzleSetReader
│   │   └── benchmark_runner.py         BenchmarkRunner, BenchmarkSummary
│   └── analysis/             gói «Phân tích đồ thị» (tùy chọn, O6)
│       └── graph_analyzer.py           GraphAnalyzer, GraphProperties
│                             (mỗi thư mục con của sudoku_engine/ cũng có một tệp __init__.py trống)
│
├── gui/                      giao diện; chỉ gọi vào sudoku_engine
│   ├── __init__.py
│   ├── main.py               điểm vào của chương trình
│   ├── views/                vẽ lưới 9×9, vẽ đồ thị, bảng điều khiển, bảng số liệu
│   ├── controllers/          gọi Solver.step theo lô, chạy tự động, tạm dừng, hoàn tác
│   └── resources/            biểu tượng, phông chữ
│
├── tests/
│   ├── __init__.py
│   ├── test_sudoku_graph.py  kiểm thử theo nhóm lớp (xem 5.3)
│   ├── test_board.py
│   ├── test_puzzle.py
│   ├── test_solver.py
│   ├── test_with_independent_verifier.py   chạy engine rồi kiểm lời giải bằng bộ kiểm tra bên dưới
│   └── independent/
│       └── verify_solution.py   bộ kiểm tra lời giải độc lập, KHÔNG import sudoku_engine (D15)
│
├── data/
│   ├── puzzles/              tập đề nhỏ, giấy phép rõ ràng (O8)
│   ├── large/                tập đề lớn: KHÔNG đưa vào Git (nằm trong .gitignore)
│   └── README.md             nguồn, giấy phép, cách tải từng tập
│
├── tools/
│   ├── run_benchmark.py      đọc tập đề, chạy BenchmarkRunner, in số liệu
│   └── measure_graph_properties.py   script đo tính chất đồ thị ở mục 2 (hiện chưa được lưu)
│
└── docs/                     báo cáo nộp và hình (định dạng báo cáo chưa biết)
```

#### 5.2.1. Những điểm cần giải thích

- **Cách chạy từ thư mục gốc của kho.** Python chỉ tìm `sudoku_engine` nếu thư mục gốc nằm trong đường dẫn tìm module. Mình đã thử trên máy của Phúc với một bộ khung rỗng cùng cấu trúc: chạy `py gui/main.py` **báo lỗi** `ModuleNotFoundError: No module named 'sudoku_engine'` (vì khi đó Python chỉ thêm thư mục `gui/` vào đường dẫn), còn `py -m gui.main` chạy được và `py -m unittest discover -s tests -t .` chạy được kiểm thử. Vì vậy đề xuất luôn đứng ở thư mục gốc rồi chạy bằng `py -m ...`. Mình cũng thử bỏ `__init__.py`: `py -m gui.main` vẫn chạy khi `gui/` không có tệp đó, còn `unittest discover` **báo lỗi** `Start directory is not importable` khi `tests/` không có. Cây ở trên vẫn đặt `__init__.py` ở cả hai thư mục cho đồng nhất. (Bộ khung thử chỉ có một hàm trả chuỗi; chưa thử với mã thật.)
- **`__init__.py`.** Tệp này đánh dấu thư mục là một gói Python và là nơi chạy mã khi gói được nạp (chạy thử cho thấy Python 3.13 vẫn nạp được `sudoku_engine` khi thiếu tệp này, dưới dạng «gói không gian tên» không có mã khởi tạo và không gom được tên công khai). Tệp ở gốc `sudoku_engine/` nạp các gói con theo đúng thứ tự phụ thuộc ở 5.1 (`model`, `results`, `search`, `solvers`, `support`, rồi `analysis`) và nêu tên các lớp công khai, để giao diện viết `from sudoku_engine import Board` mà không phải biết lớp nằm ở tệp nào.
- **Tên.** Tên tệp dùng `snake_case`; tên lớp giữ nguyên `PascalCase` như trên sơ đồ; tên hàm và thuộc tính đổi từ `camelCase` của sơ đồ sang `snake_case` theo PEP 8 (ví dụ `neighborsOf` thành `neighbors_of`, như [thiết kế, mục 12.3](walkthrough-thiet-ke-engine.md#123-đối-chiếu-c-và-python) đã ghi). Với Python, việc còn mở O7 (quy ước đặt tên C++) không còn cần quyết định.
- **Vòng lặp nóng và cách chia tệp.** Quy tắc H6 (chép tham chiếu vào biến cục bộ, viết biểu thức bit trực tiếp thay vì gọi hàm nhỏ) áp dụng cho thân của `_search` trong `backtracking_solver.py`, `_advance` trong `greedy_coloring_solver.py` và `select` trong `max_saturation_selector.py`. Hệ quả: vòng lặp đó đọc thẳng các mảng của `Board` thay vì gọi từng phương thức của nó. Điều này không đổi cách chia tệp, nhưng các phương thức nhỏ của `Board` vẫn cần có cho giao diện và kiểm thử.
- **Kiểu giá trị.** Các lớp `value` của sơ đồ (như `SolveResult`, `SearchStats`, `StepEvent`) viết bằng `@dataclass(slots=True)`; trong vòng lặp nóng thì dùng `tuple` ([thiết kế, mục 12.3](walkthrough-thiet-ke-engine.md#123-đối-chiếu-c-và-python)).
- **Thư viện ngoài.** Engine chỉ dùng thư viện chuẩn. `requirements.txt` chỉ liệt kê thứ mà `gui/` và `tools/` cần (ví dụ bộ công cụ giao diện, và `numpy` cho `measure_graph_properties.py`). Máy của Phúc đã cài `PySide6`, `pygame`, `numpy`; bộ công cụ giao diện chưa chọn.
- **Chương trình đo.** `tools/run_benchmark.py` chỉ gọi `BenchmarkRunner` và in kết quả, đúng quy tắc H7 (chỉ đo qua `solve` và `BenchmarkRunner`); theo D11, thời gian chỉ được đo quanh cả lần giải.
- **Tập đề lớn.** Tập `puzzles4_forum_hardest_1905` nặng khoảng 175 MB (D14) và GitHub chặn tệp trên 100 MB (hiểu biết chung, mình chưa thử đẩy), nên thư mục `data/large/` bị loại bởi `.gitignore` và `data/README.md` ghi cách tải về.

### 5.3. Tệp kiểm thử khớp danh sách O9

**Trạng thái 2026-12-04:** các phép thử hiện nằm ngay trong `if __name__ == '__main__'` của từng mô-đun (`board.py`, `puzzle.py`, `sudoku_graph.py`, `solver.py`, `backtracking_solver.py`, `greedy_coloring_solver.py`), không nằm trong `tests/`. Cách này chạy bằng `py -m sudoku_engine.<gói>.<mô-đun>` và không cần cài `pytest`/`unittest`. Khi có bộ kiểm tra độc lập, mới tách `tests/` như bảng dưới.

Danh sách kiểm thử cần có (O9 trong thiết kế engine) chia vào các tệp của `tests/` như sau. Khung kiểm thử chưa chọn: `unittest` có sẵn trong thư viện chuẩn (mình đã chạy thử ở 5.2.1); `pytest` ngắn gọn hơn nhưng cần cài, và mình chưa kiểm tra máy của Phúc đã có chưa.

| Tệp | Kiểm tra gì |
| --- | --- |
| `test_sudoku_graph.py` | 81 đỉnh, 810 cạnh, mọi đỉnh bậc 20, 27 nhóm cỡ 9 |
| `test_board.py` | Bất biến của `Board` sau một chuỗi thao tác ngẫu nhiên; `saturation = 9 − size(availableColors)` |
| `test_puzzle.py` | Đọc và ghi chuỗi 81 ký tự; `PuzzleFormatError` báo đúng vị trí lỗi |
| `test_solver.py` | Đẳng thức T1 (`choicePoints + forcedMoves + deadEnds = nodes + 1 − solutionCount`); phát lại các `StepEvent` cho đúng bảng cuối; đề vô nghiệm, đề có xung đột, đề nhiều lời giải |
| `test_with_independent_verifier.py` | Lời giải do engine trả về phải qua `independent/verify_solution.py` |

`independent/verify_solution.py` là bộ kiểm tra thứ hai (D15). Nó không `import sudoku_engine`, nên một lỗi trong `SolutionVerifier` của engine không lặp lại ở đây.

### 5.4. Những gì còn mở sau khi chọn Python

- **Nếu sau này đo thấy chậm.** Bản mẫu Python chậm hơn C++ khoảng 36 đến 230 lần ([thiết kế, mục 12.2](walkthrough-thiet-ke-engine.md#122-số-đo-cùng-thuật-toán-hai-ngôn-ngữ), bản mẫu tối giản). Cây ở 5.2 không phải đổi nếu thêm sau này một thư mục `native/` chứa C++ cho vòng lặp nóng (thư mục `native/` này mới là ý tưởng, **chưa thử**). Khi đó mỗi lớp có hai bản và cùng bộ kiểm thử phải chạy được trên cả hai; chi phí giữ hai bản khớp nhau mình chưa đo. Phương án này (D13, "Python cho khung và C++ chỉ cho vòng lặp nóng") vẫn được giữ lại để so sánh, không bị loại.
- **Có cài gói để khỏi gõ `py -m`.** Có thể thêm tệp `pyproject.toml` rồi cài kho ở chế độ chỉnh sửa được (`pip install -e .`), khi đó `import sudoku_engine` chạy ở mọi thư mục. Cách này thêm một thao tác cài và mình **chưa thử**; `py -m` ở thư mục gốc đã đủ cho giai đoạn đầu.

### 5.5. Các thư mục đã có trong thư mục dự án hiện nay

| Thư mục | Nằm trong kho chính? | Đề xuất |
| --- | --- | --- |
| `uml-engine/` | Không: là kho riêng `sudoku-uml-engine` và bị `.gitignore` loại | Giữ riêng như hiện nay. `README.md` của kho chính chỉ ghi link trang https://phuc11731510.github.io/sudoku-uml-engine/. Không dùng submodule vì thêm thao tác ([walkthrough.md mục 7.17](walkthrough.md#717-fork-submodule-và-git-lfs)) mà lợi ích nhỏ. |
| `Walkthrough/` | Không (`.gitignore`) | Giữ làm ghi chú riêng. Báo cáo nộp nằm ở `docs/`. |
| `reference/` | Không (`.gitignore`) | Giữ nguyên: ba solver tải về để đọc. |
| `thuc-hanh-git/` | Không (`.gitignore`) | Giữ nguyên. |
| `picture/` | Ảnh chụp màn hình bị `.gitignore` loại | Hình dùng cho báo cáo thì đặt ở `docs/figures/`. |

### 5.6. Thứ tự tạo tệp

Thứ tự đọc (số trên mỗi thẻ UML) cũng là một thứ tự tạo tệp hợp lệ: trong 44 quan hệ, chỉ có một quan hệ trỏ từ lớp có số nhỏ tới lớp có số lớn hơn (`Puzzle` dùng `PuzzleFormatError`, hai lớp này cùng nằm trong `puzzle.py`). Đề xuất các bước, mỗi bước kết thúc bằng kiểm thử chạy được:

| Bước | Tạo | Số thẻ | Kiểm thử đi kèm |
| --- | --- | --- | --- |
| 1 | Khung thư mục và các `__init__.py`; một kiểm thử rỗng chạy được bằng `py -m unittest` | | Kiểm thử rỗng chạy |
| 2 | `basic_types.py`, `color_set_ops.py` | 0, 4 | Các phép tính trên tập màu |
| 3 | `puzzle.py`, `sudoku_graph.py` | 1, 2, 3 | `test_puzzle`, `test_sudoku_graph` (81, 810, bậc 20) |
| 4 | `board.py` | 5 | `test_board` |
| 5 | `solve_result.py`, `step_event.py`, ba tệp trong `search/`, `solver.py`, `backtracking_solver.py` | 6 đến 19 | `test_solver` trên đề mẫu |
| 6 | `solution_verifier.py` và `tests/independent/verify_solution.py` | 23, 24, 25 | Lời giải của bước 5 qua cả hai bộ kiểm tra |
| 7 | `greedy_coloring_solver.py`, `solver_factory.py`, `puzzle_set_reader.py`, `benchmark_runner.py`, `tools/run_benchmark.py` | 20, 21, 22, 26, 27, 28 | Lần đo đầu tiên trên tập đề nhỏ |
| 8 | `gui/` | | Chạy bằng `py -m gui.main` |
| 9 | (Tùy chọn) `analysis/` và `tools/measure_graph_properties.py` | 29, 30 | Khớp bảng đo ở mục 2 |

**Trạng thái 2026-12-04:** bước 1–5 đã xong. Bước 6–9 chưa làm:
- Bước 6: chưa có `SolutionVerifier` và bộ kiểm tra độc lập.
- Bước 7: `GreedyColoringSolver` đã có; `SolverFactory`, `PuzzleSetReader`, `BenchmarkRunner` và `tools/run_benchmark.py` chưa có.
- Bước 8: chưa có `gui/`.
- Bước 9: `analysis/` mới có khung, chưa có `tools/measure_graph_properties.py`.

### 5.7. Tác động tới hiệu năng engine

Cách chia thư mục và tên tệp **không đổi mã** mà Python chạy ở vòng lặp nóng, nên không làm engine nhanh hơn hay chậm hơn. Hai chỗ có liên quan nhỏ, đều **chưa đo**: (1) chia thành nhiều tệp làm việc nạp module tốn thêm một khoản thời gian một lần khi khởi động, không nằm trong lần giải; (2) một hàm nằm ở tệp khác vẫn được gọi như hàm cùng tệp, nhưng nếu vòng lặp nóng truy cập `module.hàm` nhiều lần thì nên chép tham chiếu vào biến cục bộ trước vòng lặp (H6). Cách đo: chạy `tools/run_benchmark.py` trên cùng tập đề trước và sau khi đổi, theo quy tắc H7. Cái ảnh hưởng tốc độ nhiều nhất vẫn là chọn Python thay C++ (36 đến 230 lần, bản mẫu tối giản, mục 5.4), không phải cách chia tệp.

## 6. Hiểu tới đâu là đủ

**Cần nắm:**

1. Đồ thị Sudoku là cách nhìn khác của cùng ràng buộc; DSATUR trên nó cho cùng tiêu chí chọn ô với MRV.
2. Phần lý thuyết đồ thị nằm ở các tính chất (chính quy, 27 clique, số sắc 9, 46.656 tập độc lập 9 đỉnh) và ở việc so sánh các thuật toán tô màu.
3. Bốn việc ở mục 3 không buộc thay đổi hướng A và B đã chốt.
4. Về tệp và thư mục (mục 5), với engine và giao diện đều bằng Python: mỗi gói UML là một thư mục, phụ thuộc giữa các thư mục đi một chiều (nên không có import vòng), engine không biết giao diện; chạy từ thư mục gốc bằng `py -m`, không chạy `py gui/main.py`.

**Chưa cần:** phổ ma trận kề, và quyết định có làm hướng E hay không (cần thêm thông tin về cách chấm). Về tệp và thư mục: `pyproject.toml` và thư mục `native/` vẫn chưa cần; còn khung kiểm thử hiện dùng phép thử trong `__main__`, giao diện đã chọn PySide6 (xem mục 7).

## 7. Việc còn mở

| Việc | Tình trạng |
| --- | --- |
| Có làm việc 1, 2, 3 ở mục 3 hay không | Chưa chốt |
| Có làm việc 4 (hướng E) hay không | Chưa chốt; phụ thuộc cách chấm |
| Giảng viên chấm nặng thuật toán hay sản phẩm | Chưa biết, cần hỏi giảng viên |
| Lưu script đo tính chất đồ thị vào dự án | Chưa làm; nếu cần thì phải lưu để người khác chạy lại. Nếu theo mục 5, đặt ở `tools/measure_graph_properties.py` |
| Chốt cây thư mục ở mục 5.2 | Đã chốt phần engine (`sudoku_engine/`); `support/`, `analysis/`, `gui/` sẽ thêm sau |
| Khung kiểm thử (`unittest` hoặc `pytest`) | Đã chọn cách viết phép thử trong `if __name__ == '__main__'`; chưa tách `tests/` |
| Bộ công cụ giao diện (đã cài sẵn `PySide6`, `pygame`, `tkinter`) | Đã chọn PySide6 6.9.2; chưa cài đặt GUI |
| Giấy phép các tập đề để đưa vào `data/puzzles/` | Chưa kiểm tra (O8) |
