# Walkthrough: Thiết kế engine bằng UML

<!-- markdownlint-disable MD033 MD040 MD034 MD010 MD036 MD013 -->

Cập nhật lần cuối: 2026-12-04. Tình trạng: **thiết kế engine đã có bản cài đặt Python cho `model`, `search`, `solvers`, `results`; `support`, `analysis`, GUI và báo cáo chưa xong.** Phần lớn quyết định là đề xuất; những chỗ đã chốt hoặc đã thay đổi được ghi riêng (xem D19).

File này gom các thông tin về thiết kế engine mà trang sơ đồ UML tương tác (kho riêng `sudoku-uml-engine`, thư mục `uml-engine/` trên máy; xem trực tuyến tại https://phuc11731510.github.io/sudoku-uml-engine/) không hiển thị. Trang đó chỉ còn **sơ đồ lớp**: bấm vào một lớp, một thành viên hoặc một đường nối để xem mô tả đầy đủ. Các mục 6 và 7 là bản chụp gần nhất ngày 2026-12-04 của dữ liệu sơ đồ (`uml-engine/data/classes_*.json` và `relations.json`); nếu hai nơi khác nhau thì dữ liệu của sơ đồ là bản mới nhất. Các mục còn lại chỉ có ở file này.

---

## 1. Phạm vi, trạng thái và những gì đã kiểm chứng

- **Trạng thái:** Bản thiết kế đã có mã cho `model`, `search`, `solvers`, `results`; `support`, `analysis`, GUI và báo cáo chưa xong. Phúc đã chọn: bố trí bitboard cách 3 (27 mặt nạ chữ số đã dùng), tên tiếng Anh, thiết kế kiểu OOP, trang HTML tương tác.
- **Phạm vi:** Chỉ phần engine. Giao diện đồ họa sẽ có sơ đồ riêng sau; các điểm nối với giao diện đã được dành sẵn (xem mục 13), nên khi thêm giao diện không phải sửa lớp nào của engine.
- **Ngôn ngữ:** Thiết kế trung lập ngôn ngữ: dùng được cho C++ lẫn Python. Mỗi lớp và mỗi thành viên quan trọng có ghi chú cách viết trong C++ và trong Python.
- **Đã kiểm chứng:** Hợp đồng của Board, các bộ chọn đỉnh, hai bộ giải, SearchStats và API từng bước đã được thử bằng một bản mẫu Python và một bản mẫu C++ nằm trong thư mục tạm của Claude (không thuộc dự án), ngày 2026-10-16. Kết quả: bất biến của Board giữ đúng sau 20.000 thao tác assign/unassign ngẫu nhiên; độ bão hòa luôn bằng 9 trừ số ứng viên; phát lại các sự kiện từng bước cho đúng bảng cuối; các bộ đếm thống kê thỏa đẳng thức T1 trên 10 lần chạy; bản C++ và bản Python cho cùng số nút trên cùng đề.

Điều **chưa** được kiểm chứng: tốc độ thật của engine trên tập đề lớn (engine đã có nhưng chưa đo toàn diện), thời gian của cách 1 so với cách 3, luật hòa mặc định của DSATUR trên nhiều đề, giấy phép từng tập đề, và việc trang sơ đồ chạy tốt trên trình duyệt khác ngoài Chrome không giao diện đã thử.

## 2. Cách mở sơ đồ UML

Xem trực tuyến, không cần cài gì: https://phuc11731510.github.io/sudoku-uml-engine/ (mã nguồn: https://github.com/phuc11731510/sudoku-uml-engine).

Để mở trên máy: trình duyệt không cho trang mở bằng cách bấm đúp (địa chỉ `file://`) đọc các file JSON đi kèm, nên cần một máy chủ cục bộ. Trong PowerShell:

```powershell
cd "D:\Sudoku final project graph theory\uml-engine"
py -m http.server 8000
```

Rồi mở `http://localhost:8000` trong trình duyệt. Dừng máy chủ bằng Ctrl + C. Thêm `#Board` vào địa chỉ để mở thẳng lớp `Board`.

Cách xem: cuộn chuột để phóng to hoặc thu nhỏ, kéo để di chuyển. Có bốn mức chi tiết, tự đổi theo độ phóng (hoặc chọn tay ở thanh bên trái): mức 0 chỉ có tên lớp và mục đích; mức 1 thêm thuộc tính và phương thức dạng ngắn; mức 2 hiện chữ ký đầy đủ với kiểu, chưa có mô tả; mức 3 thêm một dòng mô tả dưới mỗi thành viên. Số trên mỗi thẻ là thứ tự đọc (xem mục 6.1); thanh bên trái có danh sách theo thứ tự đọc để bấm vào từng lớp, và khi một lớp đang được chọn, phím mũi tên trái và phải đi sang lớp trước hoặc sau theo thứ tự đó. Rê chuột lên một lớp, một thành viên, một đường nối hoặc một tên kiểu để xem chú thích ngắn (chú thích của lớp có thêm dòng «Loại» giải thích lớp là giao diện, kiểu giá trị, ngoại lệ...). Bấm vào đó để mở khung chi tiết ở bên phải. **Mọi tên lớp và tên kiểu trong chữ ký (ví dụ `Color` trong `givens: Array<Color, 81>`) đều bấm được để nhảy tới nơi định nghĩa**, kể cả trong khung chi tiết; nút «Quay lại» ở đầu khung đưa về lựa chọn trước để khỏi mất ngữ cảnh. Các thẻ được đặt tự do (không xếp theo cột) sao cho các đường nối ít chồng nhau; vị trí ban đầu của thẻ là kết quả của một lần tối ưu hóa trên dữ liệu quan hệ, lưu trong trường `pos` của từng lớp. Nhấp đúp vào một lớp để phóng tới nó. Mục «Chú giải» ở cuối thanh bên được thu gọn sẵn, bấm vào tam giác để sổ ra hoặc thu vào.

## 3. Quy ước chung

Các quy ước dưới đây áp dụng cho mọi lớp. Đọc phần này một lần trước khi đọc chi tiết từng lớp.

- **Chỉ số đỉnh (Vertex).** Mỗi ô của bảng là một đỉnh, đánh số theo từng hàng từ 0 đến 80: `v = row * 9 + col`. Ngược lại `row = v / 9` (chia lấy phần nguyên) và `col = v % 9`. Ví dụ: Ô giữa bảng: row 4, col 4 nên v = 4 * 9 + 4 = 40. Ô ở hàng 0, cột 2 là v = 2.
- **Màu (Color).** Chín chữ số 1 đến 9 là chín màu. Giá trị 0 (`NO_COLOR`) nghĩa là đỉnh chưa được tô. Hằng `NO_VERTEX = -1` nghĩa là «không có đỉnh nào». Ví dụ: Ô đã điền chữ số 5 có color = 5; ô trống có color = 0.
- **Tập màu và bit (ColorSet).** Một tập màu là một số nguyên 9 bit. Màu c ứng với bit (c − 1): màu 1 là bit 0 (giá trị 1), màu 2 là bit 1 (giá trị 2), ..., màu 9 là bit 8 (giá trị 256). Tập rỗng là 0 và tập đầy đủ là 511 (`0b111111111`). Bảy bit cao hơn luôn bằng 0. Ví dụ: Tập {1, 2, 4} có bit 0, 1, 3 bật: 1 + 2 + 8 = 11. `ColorSet` chỉ là tên của kiểu này; các hàm tính trên nó (thêm màu, bỏ màu, đếm màu, lấy màu nhỏ nhất...) được gom ở lớp tiện ích `ColorSetOps`.
- **Mã nhóm (CliqueId).** Có 27 nhóm 9 ô, mỗi nhóm là một clique cực đại của đồ thị (hai ô bất kỳ trong nhóm đều kề nhau). Mã 0 đến 8 là chín hàng, 9 đến 17 là chín cột, 18 đến 26 là chín khối 3×3. Ví dụ: Ô v = 40 thuộc ba nhóm: hàng 4, cột 4 (mã 9 + 4 = 13) và khối 4 (mã 18 + 4 = 22).
- **Công thức khối.** Khối của một ô: `box = (row / 3) * 3 + col / 3` (phép chia lấy phần nguyên), cho số từ 0 đến 8 đi từ trái sang phải, từ trên xuống dưới. Ví dụ: Ô v = 40: (4 / 3) * 3 + 4 / 3 = 3 + 1 = 4. Ô v = 10 (row 1, col 1): 0 + 0 = 0.
- **Quy ước đặt tên.** Sơ đồ dùng tên tiếng Anh: lớp viết PascalCase, phương thức và thuộc tính viết camelCase, hằng viết UPPER_SNAKE. Khi cài đặt bằng Python, tên phương thức và thuộc tính đổi sang snake_case theo PEP 8 (`availableColors` thành `available_colors`). Quy ước đặt tên cho C++ là quyết định #8 chưa chốt ở mục 7.19 của walkthrough.md. Ví dụ: UML: `saturation(v)`, `usedColors`. Python: `saturation(v)`, `used_colors`.
- **Lỗi và tiền điều kiện.** Ngoài vòng lặp nóng, lỗi định dạng đầu vào được báo bằng ngoại lệ (`PuzzleFormatError`). Trong vòng lặp nóng (`assign`, `unassign`, `select`, `availableColors`) không kiểm tra tiền điều kiện khi chạy thật để không tốn thời gian; vi phạm tiền điều kiện là lỗi lập trình, được bắt bằng kiểm tra `assert` ở bản gỡ lỗi và bằng bộ kiểm tra đơn vị. Ví dụ: `assign(v, c)` với ô đã tô không bị chặn ở bản chạy thật nên làm hỏng bất biến; `canAssign(v, c)` là hàm để người gọi kiểm tra trước nếu cần.
- **Kiểu giá trị và tính bất biến.** Lớp đánh dấu «value» chỉ chứa dữ liệu, được sao chép khi cần, không có hành vi phức tạp. `SudokuGraph` và `Puzzle` bất biến sau khi tạo. Chỉ `Board` và các `Solver` có trạng thái thay đổi. Ví dụ: `Puzzle.withGiven(v, c)` không sửa đề cũ mà trả về một đề mới.
- **Đa luồng.** Engine chạy đơn luồng. `SudokuGraph` chỉ đọc nên nhiều luồng dùng chung được. `Board` và `Solver` không an toàn khi dùng chung; muốn chạy song song thì mỗi luồng (hoặc tiến trình) có `Solver` riêng. Ví dụ: Chạy thực nghiệm trên nhiều đề cùng lúc: mỗi luồng gọi `SolverFactory.create` một lần.
- **Đơn vị thời gian.** Thời gian tính bằng nano giây (số nguyên 64 bit), đo bằng đồng hồ đơn điệu, chỉ đo một lần quanh cả lần giải, không đo trong từng nút. Ví dụ: `SolveResult.elapsedNanos = 4 380 000` nghĩa là khoảng 4,38 mili giây.

## 4. Các kiểu và hằng số dùng trong sơ đồ

Trong sơ đồ, các tên kiểu dưới đây có một thẻ tra cứu «Kiểu cơ bản (`BasicTypes`)»; chúng không phải lớp vì mỗi giá trị chỉ là một số nguyên nhỏ hoặc một kiểu chứa của ngôn ngữ.

| Kiểu | Ý nghĩa | Khoảng giá trị | C++ | Python |
| --- | --- | --- | --- | --- |
| `int` | Số nguyên có dấu. |  | `int` (hoặc `std::int32_t`) | `int` |
| `bool` | Đúng hoặc sai. |  | `bool` | `bool` |
| `float` | Số thực. |  | `double` | `float` |
| `String` | Chuỗi ký tự. |  | `std::string` | `str` |
| `Nanos` | Số nano giây, số nguyên 64 bit. |  | `std::int64_t` | `int` |
| `Vertex` | Chỉ số đỉnh 0 đến 80, hoặc NO_VERTEX = −1. | −1, 0..80 | `int` trong tham số và giá trị trả về; `std::uint8_t` khi nằm trong mảng | `int` |
| `Color` | Màu: 0 là chưa tô, 1 đến 9 là chữ số. | 0..9 | `int` trong tham số; `std::int8_t` hoặc `std::uint8_t` trong mảng | `int` |
| `CliqueId` | Mã nhóm 0 đến 26. | 0..26 | `std::uint8_t` | `int` |
| `ColorSet` | Tập màu dạng số nguyên 9 bit (bit c − 1 bật nghĩa là màu c thuộc tập). | 0..511 | `std::uint16_t` | `int` |
| `Edge` | Cặp hai đỉnh (u, v) với u < v. |  | `std::pair<std::uint8_t, std::uint8_t>` | `tuple[int, int]` |
| `Array<T, N>` | Mảng độ dài cố định N, cấp phát một lần. |  | `std::array<T, N>` | `list` cấp phát trước (hoặc `tuple` nếu bất biến, `bytearray` cho byte) |
| `List<T>` | Danh sách độ dài thay đổi. |  | `std::vector<T>` | `list` |
| `Optional<T>` | Giá trị có thể vắng mặt. |  | `std::optional<T>` | giá trị hoặc `None` |

| Hằng số | Giá trị | Ý nghĩa |
| --- | --- | --- |
| `VERTEX_COUNT` | `81` | Số đỉnh (ô). |
| `COLOR_COUNT` | `9` | Số màu (chữ số). |
| `CLIQUE_COUNT` | `27` | Số nhóm: 9 hàng, 9 cột, 9 khối. |
| `NEIGHBOR_COUNT` | `20` | Số đỉnh kề của mỗi đỉnh (8 cùng hàng, 8 cùng cột, 4 cùng khối khác hàng khác cột). |
| `EDGE_COUNT` | `810` | Số cạnh: 81 × 20 / 2. |
| `NO_COLOR` | `0` | Đỉnh chưa được tô. |
| `NO_VERTEX` | `-1` | Không có đỉnh nào. |
| `EMPTY_SET` | `0` | Tập màu rỗng. |
| `FULL_SET` | `511` | Tập đủ chín màu (0b111111111). |

## 5. Từ vựng đồ thị và các phần của engine

Bảng này nối ngôn ngữ của lý thuyết đồ thị (dùng trong báo cáo) với ngôn ngữ của Sudoku và với tên trong engine.

| Lý thuyết đồ thị | Sudoku | Trong engine |
| --- | --- | --- |
| Đồ thị G = (V, E) | 81 ô và các cặp ô cùng hàng, cột hoặc khối | `SudokuGraph` (81 đỉnh, 810 cạnh) |
| Đỉnh | Một ô | `Vertex` 0..80, v = hàng × 9 + cột |
| Cạnh | Hai ô cùng hàng, cùng cột hoặc cùng khối | `SudokuGraph.edges`, `areAdjacent` |
| Đỉnh kề, bậc | 20 ô liên quan của một ô | `neighborsOf(v)`, `degreeOf(v) = 20` |
| Màu | Chữ số 1 đến 9 | `Color` 1..9; `NO_COLOR = 0` |
| Phép tô màu một phần | Bảng đang điền dở | `Board` |
| Phép tô màu hợp lệ | Không có hai ô kề nhau cùng chữ số | Bất biến I4 của `Board`; `SolutionVerifier.verify` |
| Mở rộng một phép tô màu | Giải đề: điền nốt các ô trống | `Solver.solve(puzzle)` |
| Clique cực đại | Một hàng, một cột hoặc một khối (27 nhóm) | `cliqueVertices`, `CliqueId` |
| Tập màu đã dùng trong một clique | Chữ số đã có trong hàng, cột hoặc khối | `Board.usedColors[k]` |
| Tập màu cấm ở một đỉnh | Chữ số đã xuất hiện ở các ô liên quan | `Board.forbiddenColors(v)` |
| Độ bão hòa của đỉnh (DSATUR) | 9 trừ số ứng viên của ô | `Board.saturation(v)` |
| DSATUR (Brélaz) | Chọn ô có ít ứng viên nhất (MRV) | `MaxSaturationSelector` |
| Tô màu tham lam | Điền chữ số nhỏ nhất hợp lệ, không quay lui | `GreedyColoringSolver` |
| Tìm kiếm có quay lui | Thử, gặp ngõ cụt thì lùi | `BacktrackingSolver` |
| Số sắc độ χ(G) | Số chữ số tối thiểu để điền hợp lệ: 9 | `GraphProperties.chromaticNumber` |
| Cận Δ + 1 | Tham lam theo thứ tự bất kỳ không cần quá 21 màu | `GraphProperties.maxDegreePlusOne` |

## 6. Các lớp: thứ tự đọc và danh sách theo gói

Sơ đồ có 28 lớp và kiểu, cộng một thẻ tra cứu «Kiểu cơ bản» (`BasicTypes`) định nghĩa các tên kiểu xuất hiện trong chữ ký (`Vertex`, `Color`, `ColorSet`, `CliqueId`, `Edge`, `Nanos` và các kiểu chứa), tổng cộng 29 thẻ. Thẻ này không phải lớp: `Color` chẳng hạn chỉ là một số nguyên từ 0 đến 9, và `ColorSet` là một số nguyên 9 bit (các hàm tính trên nó nằm ở lớp tiện ích `ColorSetOps`). Mô tả đầy đủ của từng lớp (thuộc tính, phương thức, hàm dựng, tiền điều kiện, hậu điều kiện, ví dụ) nằm trong sơ đồ.

### 6.1. Thứ tự đọc

Số trên mỗi thẻ của sơ đồ là bước đọc. Nguyên tắc: lớp nào dùng lớp khác thì lớp được dùng được đọc trước (định nghĩa trước khi dùng); lớp cha đứng trước lớp con. Thứ tự này được kiểm tra bằng một script ngoài dự án trên dữ liệu quan hệ: không quan hệ «dùng» nào trỏ tới một lớp đứng sau, trừ hai ngoại lệ có chủ ý (`Puzzle` và `PuzzleFormatError` được đọc liền nhau; `SolutionVerifier` và `VerificationResult` đọc kết quả trước người tạo).

**Chặng 0: Kiểu cơ bản.** Các tên kiểu dùng trong mọi chữ ký (Vertex, Color, ...). Chúng không phải lớp nên chỉ có một thẻ tra cứu; đọc trước nhất.

| Bước | Lớp | Vì sao đọc ở bước này |
| --- | --- | --- |
| 0 | Kiểu cơ bản (`BasicTypes`) | Đọc trước nhất: mọi chữ ký trong sơ đồ dùng các tên kiểu này, nhưng chúng không phải lớp nên không có thẻ riêng. |

**Chặng 1: Bài toán và trạng thái.** Đề bài là gì, đồ thị Sudoku trông thế nào, và trạng thái đang tô màu được lưu ra sao. Đây là nền của mọi lớp còn lại.

| Bước | Lớp | Vì sao đọc ở bước này |
| --- | --- | --- |
| 1 | `Puzzle` | Bắt đầu từ đầu vào: đề bài là gì và được đọc từ chuỗi 81 ký tự như thế nào. |
| 2 | `PuzzleFormatError` | Đọc ngay sau Puzzle vì đây là lỗi mà Puzzle.fromString có thể ném ra. |
| 3 | `SudokuGraph` | Cấu trúc đồ thị (81 đỉnh, 810 cạnh, 27 clique) là nền của mọi lớp sau. |
| 4 | `ColorSetOps` | Các phép toán trên tập màu (kiểu ColorSet, định nghĩa ở thẻ Kiểu cơ bản); Board và các bộ giải đều dùng. |
| 5 | `Board` | Đọc sau Puzzle, SudokuGraph và ColorSetOps vì Board dùng cả ba. Đây là lớp nóng nhất của engine. |

**Chặng 2: Chọn đỉnh tiếp theo.** Quy tắc chọn ô để tô tiếp. Đây là chỗ duy nhất khác nhau giữa quay lui thường và quay lui DSATUR.

| Bước | Lớp | Vì sao đọc ở bước này |
| --- | --- | --- |
| 6 | `VertexSelector` | Giao diện chung: bộ giải hỏi nó đỉnh nào tô tiếp. Nó đọc Board nên đứng sau Board. |
| 7 | `FirstUncoloredSelector` | Cách chọn đơn giản nhất (thứ tự cố định), dùng làm mốc so sánh. |
| 8 | `TieBreak` | Luật hòa của DSATUR; cần biết trước khi đọc MaxSaturationSelector. |
| 9 | `MaxSaturationSelector` | DSATUR: lõi của hướng A. Dùng độ bão hòa tính từ Board và luật hòa TieBreak. |

**Chặng 3: Giới hạn, kết quả và sự kiện.** Các giá trị mà bộ giải nhận vào và trả ra: giới hạn chạy, trạng thái kết thúc, bộ đếm thống kê, sự kiện từng bước.

| Bước | Lớp | Vì sao đọc ở bước này |
| --- | --- | --- |
| 10 | `SolveLimits` | Tham số điều khiển một lần giải (số nút tối đa, số lời giải cần tìm). |
| 11 | `SolveStatus` | Các cách một lần giải có thể kết thúc. |
| 12 | `SearchStats` | Các bộ đếm dùng để so sánh thuật toán. |
| 13 | `SolveResult` | Gói trạng thái, lời giải và thống kê; dùng SolveStatus và SearchStats nên đọc sau hai lớp đó. |
| 14 | `StepKind` | Các loại sự kiện của chế độ từng bước. |
| 15 | `StepEvent` | Sự kiện mà mỗi lần step() trả về; dùng StepKind. |

**Chặng 4: Bộ giải.** Bộ giải chạy từng bước: khung chung, rồi quay lui bằng generator đệ quy (hướng A) và tô màu tham lam (hướng B).

| Bước | Lớp | Vì sao đọc ở bước này |
| --- | --- | --- |
| 16 | `Solver` | Đọc sau các lớp dữ liệu ở trên vì Solver dùng Puzzle, Board, VertexSelector, SolveLimits, SearchStats, SolveResult và StepEvent. |
| 17 | `BacktrackingSolver` | Hướng A: quay lui bằng generator đệ quy `_search`; đọc cùng mã giả ở mục 8.1. |
| 18 | `GreedyColoringSolver` | Hướng B: bản đơn giản hơn của BacktrackingSolver, không quay lui. |

**Chặng 5: Tạo bộ giải, kiểm tra và thực nghiệm.** Chọn bộ giải theo tên, kiểm tra lời giải từ đầu, đọc tập đề và chạy so sánh trên nhiều đề.

| Bước | Lớp | Vì sao đọc ở bước này |
| --- | --- | --- |
| 19 | `SolverKind` | Bốn bộ giải của đồ án, dùng làm khóa chọn cho SolverFactory. |
| 20 | `SolverFactory` | Ghép loại bộ giải với bộ chọn đỉnh theo SolverKind. |
| 21 | `VerificationError` | Các lý do một lời giải bị coi là sai. |
| 22 | `VerificationResult` | Kết quả kiểm tra; dùng VerificationError. |
| 23 | `SolutionVerifier` | Kiểm tra lời giải từ đầu bằng 810 cạnh của SudokuGraph. |
| 24 | `PuzzleSetReader` | Đọc tập đề từ file để chạy thực nghiệm. |
| 25 | `BenchmarkSummary` | Số liệu tổng hợp của một lần thực nghiệm; dùng SearchStats. |
| 26 | `BenchmarkRunner` | Chạy một bộ giải trên nhiều đề; dùng hầu hết các lớp ở trên nên đọc gần cuối. |

**Chặng 6: Phân tích đồ thị (tùy chọn).** Đo tính chất của đồ thị Sudoku. Đề xuất chưa chốt; bỏ phần này không ảnh hưởng phần còn lại.

| Bước | Lớp | Vì sao đọc ở bước này |
| --- | --- | --- |
| 27 | `GraphProperties` | Các tính chất đồ thị Sudoku do GraphAnalyzer tính (tùy chọn). |
| 28 | `GraphAnalyzer` | Phân tích đồ thị và đếm số màu của tham lam (tùy chọn). |

### 6.2. Danh sách theo gói

#### Mô hình bài toán

Đồ thị Sudoku, đề bài và trạng thái đang tô màu.

| Lớp | Loại | Trạng thái | Mục đích |
| --- | --- | --- | --- |
| Kiểu cơ bản (`BasicTypes`) | bảng kiểu cơ bản (không phải lớp) | Cốt lõi | Bảng định nghĩa các tên kiểu dùng trong chữ ký: Vertex, Color, ColorSet, CliqueId, Edge, Nanos và các kiểu chứa. |
| `Puzzle` | kiểu giá trị | Cốt lõi | Đề bài: 81 ô, ô nào đã có chữ số cho sẵn (đỉnh đã được tô từ trước). Bất biến. |
| `PuzzleFormatError` | ngoại lệ | Cốt lõi | Lỗi khi chuỗi đề không đúng định dạng 81 ký tự. |
| `SudokuGraph` | lớp bất biến | Cốt lõi | Đồ thị Sudoku: 81 đỉnh, 810 cạnh, 27 clique. Tính một lần, chỉ đọc, dùng chung. |
| `ColorSetOps` | lớp tiện ích | Cốt lõi | Lớp chứa các phép toán trên tập màu. Một tập màu có kiểu `ColorSet`: một số nguyên 9 bit, không phải đối tượng. |
| `Board` | lớp | Cốt lõi | Phép tô màu một phần đang xây dựng: màu của từng đỉnh và 27 mặt nạ «màu đã dùng ở mỗi nhóm». |

#### Chiến lược chọn đỉnh

Quy tắc chọn đỉnh tiếp theo để tô. Đây là chỗ duy nhất khác nhau giữa quay lui thường và quay lui DSATUR.

| Lớp | Loại | Trạng thái | Mục đích |
| --- | --- | --- | --- |
| `VertexSelector` | giao diện | Cốt lõi | Giao diện «chọn đỉnh chưa tô tiếp theo». Là điểm khác nhau duy nhất giữa các thuật toán. |
| `FirstUncoloredSelector` | lớp | Cốt lõi | Thứ tự cố định: luôn lấy ô chưa tô có chỉ số nhỏ nhất (hàng trước, cột sau). |
| `TieBreak` | kiểu liệt kê | Cốt lõi | Luật hòa của DSATUR. |
| `MaxSaturationSelector` | lớp | Cốt lõi | DSATUR: chọn đỉnh chưa tô có độ bão hòa lớn nhất, tức là ô có ít ứng viên nhất (MRV). |

#### Bộ giải

Bộ giải chạy từng bước: quay lui bằng generator đệ quy và tô màu tham lam.

| Lớp | Loại | Trạng thái | Mục đích |
| --- | --- | --- | --- |
| `Solver` | lớp trừu tượng | Cốt lõi | Bộ giải chạy từng bước, giao diện chung của mọi thuật toán giải. |
| `BacktrackingSolver` | lớp | Cốt lõi | Quay lui chính xác bằng generator đệ quy `_search`: thử từng màu còn dùng được, gặp ngõ cụt thì lùi. |
| `GreedyColoringSolver` | lớp | Cốt lõi | Tô màu tham lam không quay lui: chọn đỉnh, tô màu nhỏ nhất còn dùng được; hết màu thì dừng thất bại. |

#### Kết quả và sự kiện

Giới hạn chạy, kết quả, bộ đếm thống kê và sự kiện từng bước.

| Lớp | Loại | Trạng thái | Mục đích |
| --- | --- | --- | --- |
| `SolveLimits` | kiểu giá trị | Cốt lõi | Giới hạn của một lần giải: số nút tối đa và số lời giải cần tìm. |
| `SolveStatus` | kiểu liệt kê | Cốt lõi | Cách một lần giải kết thúc. |
| `SearchStats` | kiểu giá trị | Cốt lõi | Các bộ đếm của một lần giải, dùng để so sánh thuật toán. |
| `SolveResult` | kiểu giá trị | Cốt lõi | Kết quả của một lần giải: trạng thái, lời giải, số lời giải, thống kê, thời gian. |
| `StepKind` | kiểu liệt kê | Cốt lõi | Loại của một sự kiện từng bước. |
| `StepEvent` | kiểu giá trị | Cốt lõi | Một sự kiện của chế độ từng bước: tô, bỏ, tìm thấy lời giải, kết thúc. |

#### Kiểm tra, dữ liệu, thực nghiệm

Tạo bộ giải theo tên, kiểm tra lời giải, đọc tập đề, chạy thực nghiệm.

| Lớp | Loại | Trạng thái | Mục đích |
| --- | --- | --- | --- |
| `SolverKind` | kiểu liệt kê | Hỗ trợ | Bốn bộ giải mà đồ án so sánh. |
| `SolverFactory` | lớp tiện ích | Hỗ trợ | Tạo bộ giải theo tên: ghép một loại bộ giải với một bộ chọn đỉnh. |
| `VerificationError` | kiểu liệt kê | Hỗ trợ | Các lý do một lời giải không hợp lệ. |
| `VerificationResult` | kiểu giá trị | Hỗ trợ | Kết quả kiểm tra: đúng hoặc sai kèm lý do và đỉnh liên quan. |
| `SolutionVerifier` | lớp tiện ích | Hỗ trợ | Kiểm tra một lời giải từ đầu theo đúng định nghĩa: mọi đỉnh có màu, giữ ô cho sẵn, không cạnh nào hai đầu cùng màu. |
| `PuzzleSetReader` | lớp | Hỗ trợ | Đọc tập đề từ file văn bản, từng đề một (không nạp hết vào bộ nhớ). |
| `BenchmarkSummary` | kiểu giá trị | Hỗ trợ | Số liệu tổng hợp của một lần chạy thực nghiệm. |
| `BenchmarkRunner` | lớp tiện ích | Hỗ trợ | Chạy một bộ giải trên nhiều đề và tổng hợp số liệu. |

#### Phân tích đồ thị (tùy chọn)

Đo tính chất của đồ thị Sudoku và so sánh số màu của thuật toán tham lam.

| Lớp | Loại | Trạng thái | Mục đích |
| --- | --- | --- | --- |
| `GraphProperties` | kiểu giá trị | Tùy chọn | Các tính chất đồ thị Sudoku do `GraphAnalyzer` tính. |
| `GraphAnalyzer` | lớp tiện ích | Tùy chọn | Đo tính chất của đồ thị Sudoku và số màu của tô màu tham lam khi KHÔNG giới hạn 9 màu. |

## 7. Quan hệ giữa các lớp

Có 42 quan hệ. Mũi tên chỉ từ lớp phụ thuộc hoặc lớp con tới lớp được dùng hoặc lớp cha. Mặc định sơ đồ chỉ vẽ các quan hệ cấu trúc (kế thừa, cài đặt giao diện, sở hữu, kết hợp lỏng, liên kết) cho gọn; các quan hệ phụ thuộc hiện khi bạn chọn một lớp hoặc bật «Hiện mọi quan hệ phụ thuộc».

| Từ | Loại | Đến | Nhãn | Giải thích |
| --- | --- | --- | --- | --- |
| `Board` | liên kết | `SudokuGraph` | đọc cấu trúc nhóm | Mọi Board cùng tham chiếu một SudokuGraph chỉ đọc. Board không sở hữu đồ thị và không sửa nó; nó chỉ tra bảng `cliqueOf` để biết ba nhóm của một đỉnh. |
| `Board` | phụ thuộc | `ColorSetOps` | dùng phép toán bit | Board gọi các hàm của ColorSetOps (`add`, `remove`, `size`, `complement`...) trên 27 mặt nạ `usedColors`; mỗi mặt nạ là một giá trị kiểu `ColorSet`. |
| `Board` | phụ thuộc | `Puzzle` | fromPuzzle() | Board.fromPuzzle đọc các ô cho sẵn của Puzzle và tô chúng lên bảng. |
| `Puzzle` | phụ thuộc | `PuzzleFormatError` | ném khi sai định dạng | Puzzle.fromString ném PuzzleFormatError nếu chuỗi không đúng 81 ký tự hợp lệ. |
| `VertexSelector` | phụ thuộc | `Board` | đọc, không sửa | Bộ chọn đỉnh chỉ đọc trạng thái Board (độ bão hòa, đỉnh đã tô) để quyết định; nó không bao giờ gọi assign hay unassign. |
| `FirstUncoloredSelector` | cài đặt giao diện | `VertexSelector` |  | Cài đặt giao diện VertexSelector theo thứ tự cố định. |
| `MaxSaturationSelector` | cài đặt giao diện | `VertexSelector` |  | Cài đặt giao diện VertexSelector theo độ bão hòa lớn nhất (DSATUR / MRV). |
| `MaxSaturationSelector` | liên kết | `TieBreak` | tieBreak | Mỗi bộ chọn DSATUR được cấu hình một luật hòa khi tạo. |
| `Solver` | kết hợp lỏng (aggregation) | `VertexSelector` | selector | Mỗi bộ giải dùng một bộ chọn đỉnh được tiêm vào lúc tạo. Bộ chọn không có trạng thái nên có thể dùng chung, vì vậy đây là kết hợp lỏng (aggregation) chứ không phải sở hữu. |
| `Solver` | sở hữu (composition) | `Board` | board | Bộ giải sở hữu bảng làm việc của lần giải hiện tại; bảng được tạo ở begin() và mất cùng bộ giải. |
| `BacktrackingSolver` | kế thừa | `Solver` |  | Bộ giải quay lui là một Solver. |
| `GreedyColoringSolver` | kế thừa | `Solver` |  | Bộ giải tham lam là một Solver. |
| `Solver` | phụ thuộc | `Puzzle` | begin(puzzle) | Đề bài được truyền vào begin() hoặc solve(); bộ giải không giữ lại đề. |
| `Solver` | liên kết | `SolveLimits` | limits | Bộ giải giữ giới hạn của lần giải hiện tại (nhận ở `begin()`). |
| `Solver` | phụ thuộc | `SolveResult` | tạo | result() và solve() tạo SolveResult. |
| `Solver` | liên kết | `StepEvent` | lastEvent | Bộ giải giữ sự kiện của lần thay đổi bảng gần nhất và `step()` trả nó về (một giá trị nhỏ, 3 byte). |
| `SolveResult` | sở hữu (composition) | `SearchStats` | stats | SolveResult chứa một bản sao SearchStats của lần giải. |
| `SolveResult` | liên kết | `SolveStatus` | status | Trạng thái kết thúc của lần giải. |
| `StepEvent` | liên kết | `StepKind` | kind | Loại sự kiện. |
| `SolverFactory` | phụ thuộc | `Solver` | tạo | SolverFactory.create trả về một Solver mới. |
| `SolverFactory` | phụ thuộc | `SolverKind` | nhận kind | SolverKind là khóa chọn loại bộ giải. |
| `SolverFactory` | phụ thuộc | `VertexSelector` | chọn chiến lược | SolverFactory tạo bộ chọn phù hợp (`FirstUncoloredSelector` hoặc `MaxSaturationSelector`) rồi tiêm vào bộ giải. |
| `SolutionVerifier` | phụ thuộc | `SudokuGraph` | dùng edges | Kiểm tra «không cạnh nào hai đầu cùng màu» bằng danh sách 810 cạnh của đồ thị. |
| `SolutionVerifier` | phụ thuộc | `Puzzle` | đối chiếu ô cho sẵn | Kiểm tra lời giải giữ nguyên các ô cho sẵn của đề. |
| `SolutionVerifier` | phụ thuộc | `VerificationResult` | tạo | verify() trả về VerificationResult. |
| `VerificationResult` | liên kết | `VerificationError` | error | Lý do thất bại. |
| `PuzzleSetReader` | phụ thuộc | `Puzzle` | tạo từng đề | next() gọi Puzzle.fromString cho mỗi dòng đề. |
| `BenchmarkRunner` | phụ thuộc | `Solver` | gọi solve() | Chạy bộ giải trên từng đề. |
| `BenchmarkRunner` | phụ thuộc | `PuzzleSetReader` | đọc đề | Nguồn đề thông thường là PuzzleSetReader; bất kỳ bộ lặp nào trả về Puzzle cũng dùng được. |
| `BenchmarkRunner` | phụ thuộc | `SolutionVerifier` | kiểm tra lời giải | Mỗi lời giải được kiểm tra bên ngoài phần đo thời gian. |
| `BenchmarkRunner` | phụ thuộc | `BenchmarkSummary` | tạo | run() trả về BenchmarkSummary. |
| `BenchmarkSummary` | sở hữu (composition) | `SearchStats` | totalStats | Tổng các SearchStats của mọi đề. |
| `GraphAnalyzer` | phụ thuộc | `SudokuGraph` | phân tích | Tính các tính chất từ bảng đỉnh kề và bảng nhóm. |
| `GraphAnalyzer` | phụ thuộc | `GraphProperties` | tạo | properties() trả về GraphProperties. |
| `BacktrackingSolver` | phụ thuộc | `ColorSetOps` | lowest, remove | Trong `_search`, biến `remaining` có kiểu `ColorSet`; lấy màu nhỏ nhất bằng `lowest` rồi bỏ màu đó khỏi tập bằng `remove`. |
| `Solver` | sở hữu (composition) | `SearchStats` | stats | Bộ giải sở hữu bộ đếm của lần giải hiện tại; `stats()` trả về tham chiếu tới nó. |
| `SolverFactory` | phụ thuộc | `TieBreak` | tham số của create() | `SolverFactory.create` nhận luật hòa và chuyển cho `MaxSaturationSelector`. |
| `GraphAnalyzer` | phụ thuộc | `TieBreak` | tham số của dsaturColorCount() | Cho phép đo số màu của DSATUR với cả hai luật hòa. |
| `BenchmarkRunner` | phụ thuộc | `Puzzle` | Iterator<Puzzle> | Nguồn đề là một bộ lặp trả về từng `Puzzle`. |
| `BenchmarkRunner` | phụ thuộc | `SolveLimits` | tham số của run() | Cùng một giới hạn được áp dụng cho mọi đề trong lần chạy. |
| `GreedyColoringSolver` | phụ thuộc | `ColorSetOps` | lowest | Với mỗi đỉnh được chọn, bộ giải tham lam lấy màu nhỏ nhất trong tập ứng viên bằng `ColorSetOps.lowest`. |
| `MaxSaturationSelector` | phụ thuộc | `ColorSetOps` | size | Độ bão hòa của đỉnh v là số màu của tập màu bị cấm: `ColorSetOps.size(forbiddenColors(v))`. |

## 8. Luồng chạy của các bộ giải

Mỗi lần gọi `step()` trả về đúng một sự kiện: `ASSIGN`, `UNASSIGN`, `SOLUTION_FOUND` hoặc `FINISHED`. Việc chọn đỉnh và phát hiện ngõ cụt không tạo sự kiện riêng; chúng được xử lý bên trong `_search` / `_advance` trước khi phát sự kiện kế tiếp. Trong mã giả, các hàm `lowest`, `remove`, `size` là hàm của lớp tiện ích `ColorSetOps` (viết gọn không kèm tên lớp).

### 8.1. BacktrackingSolver._search và step

`begin` tạo generator `_events = self._search(0, NO_VERTEX)`. `step` gọi `next(self._events)`; khi generator kết thúc, `step` bắt `StopIteration`, đặt `_finished = True` và trả `FINISHED`. `solve` chạy hết generator và bỏ qua các sự kiện.

```text
_search(depth, previous):
  v = selector.select(board, previous)
  nếu v = NO_VERTEX:
    solutionCount++
    nếu firstSolution = None: firstSolution = board.colorArray()
    yield SOLUTION_FOUND
  ngược lại:
    remaining = availableColors(v); n = size(remaining)
    nếu n = 0:
      deadEnds++
    ngược lại:
      nếu n = 1: forcedMoves++ ngược lại choicePoints++
      trong khi remaining ≠ 0:
        nếu maxNodes > 0 và nodes ≥ maxNodes: return
        c = lowest(remaining); remaining = remove(remaining, c)
        assign(v, c); nodes++
        nếu depth + 1 > maxDepth: maxDepth = depth + 1
        yield ASSIGN(v, c)
        yield from _search(depth + 1, v)
        nếu solutionCount ≥ solutionLimit hoặc (maxNodes > 0 và nodes ≥ maxNodes): return
        old = unassign(v); backtracks++
        yield UNASSIGN(v, old)
  nếu depth = 0 và chưa chạm solutionLimit / maxNodes: exhausted = True
```

Điểm quan trọng: `maxNodes` được kiểm tra **trước** `assign`, ngay sau khi lời gọi hiện tại đã đếm lần chọn đỉnh. Nhờ vậy T1 vẫn đúng khi dừng vì giới hạn nút. `assign` chỉ được gọi trong vòng lặp màu; `unassign` chỉ được gọi sau khi cây con trả về và cây chưa bị dừng.

### 8.2. GreedyColoringSolver._advance và step

`_advance` làm đúng một việc: chọn đỉnh, rồi tô hoặc kết thúc. `step` gọi `_advance` nếu chưa kết thúc; `solve` lặp `_advance` cho đến khi `_finished`.

```text
_advance():
  v = selector.select(board, previous)
  nếu v = NO_VERTEX:
    finished = True; lastEvent = SOLUTION_FOUND; return
  available = availableColors(v); n = size(available)
  nếu n = 0:
    deadEnds++; finished = True; lastEvent = FINISHED; return       # kẹt, không quay lui
  nếu n = 1: forcedMoves++ ngược lại choicePoints++
  c = lowest(available)
  assign(v, c); nodes++; previous = v
  lastEvent = ASSIGN(v, c)
```

`result` suy ra trạng thái từ bảng: `_board is None` → `INVALID_PUZZLE`; bảng đầy → `SOLVED`; còn lại → `STUCK`. `solutionCount` chỉ là 0 hoặc 1, `exhausted` luôn `False`. Greedy không dùng `maxNodes` và `solutionLimit`; nó không bao giờ trả `LIMIT_REACHED` và không chứng minh được tính duy nhất.

### 8.3. MaxSaturationSelector.select

```text
select(board, previous):
  best = NO_VERTEX; bestSat = -1
  với v = 0 đến 80:
    nếu board.isColored(v): bỏ qua
    sat = size(board.forbiddenColors(v))       # độ bão hòa của v
    nếu sat > bestSat:
      best = v; bestSat = sat
      nếu sat == 9: return v                   # đỉnh hết màu: ngõ cụt sớm nhất có thể
    ngược lại nếu sat == bestSat và tieBreak = MOST_UNCOLORED_NEIGHBORS:
      nếu board.uncoloredNeighborCount(v) > board.uncoloredNeighborCount(best): best = v
  return best
```

## 9. Ví dụ số: cách 3 trên một đề thật

Đề dưới đây do Claude chọn (không phải dữ liệu của Phúc). Các số trong mục này đã được tính bằng bản mẫu Python trong thư mục tạm và tính lại độc lập bằng JavaScript trong một trang thử (cho cùng kết quả).

```text
530070000600195000098000060800060003400803001700020006060000280000419005000080079
```

```text
5 3 . | . 7 . | . . .
6 . . | 1 9 5 | . . .
. 9 8 | . . . | . 6 .
------+-------+------
8 . . | . 6 . | . . 3
4 . . | 8 . 3 | . . 1
7 . . | . 2 . | . . 6
------+-------+------
. 6 . | . . . | 2 8 .
. . . | 4 1 9 | . . 5
. . . | . 8 . | . 7 9
```

Đề có 30 ô cho sẵn nên 51 ô cần tô. Xét ô `v = 2` (hàng 0, cột 2, khối 0). Ba nhóm chứa nó là hàng 0 (mã 0), cột 2 (mã 9 + 2 = 11) và khối 0 (mã 18 + 0 = 18). Chữ số `d` ứng với bit `d − 1`.

| Phép tính | Giá trị | Các màu |
| --- | --- | --- |
| `usedColors[0]` (hàng 0) | 84 = 4 + 16 + 64 | {3, 5, 7} |
| `usedColors[11]` (cột 2) | 128 | {8} |
| `usedColors[18]` (khối 0) | 436 = 4 + 16 + 32 + 128 + 256 | {3, 5, 6, 8, 9} |
| `forbiddenColors(2)` = OR ba số trên | 500 = 4 + 16 + 32 + 64 + 128 + 256 | {3, 5, 6, 7, 8, 9} |
| `availableColors(2)` = 511 − 500 | 11 = 1 + 2 + 8 | {1, 2, 4} |
| `saturation(2)` = size(500) | 6 | 6 màu khác nhau ở các ô kề |

Kiểm tra: `9 − size(availableColors(2)) = 9 − 3 = 6`, đúng bằng độ bão hòa.

Đặt thử `assign(2, 1)`: `usedColors[0]` từ 84 thành 85, `usedColors[11]` từ 128 thành 129, `usedColors[18]` từ 436 thành 437, `uncoloredCount` từ 51 thành 50. `unassign(2)` trả về 1 và đưa ba mặt nạ về 84, 128, 436.

Phân phối độ bão hòa của 51 ô trống lúc đầu: độ 3 có 1 ô, độ 4 có 2 ô, độ 5 có 14 ô, độ 6 có 17 ô, độ 7 có 13 ô, độ 8 có 4 ô.

Các bộ chọn đỉnh chọn ô nào lúc đầu:

| Bộ chọn | Ô được chọn | Ghi chú |
| --- | --- | --- |
| `FirstUncoloredSelector` | 2 | ô trống đầu tiên theo chỉ số |
| `MaxSaturationSelector`, `LOWEST_INDEX` | 40 | ô giữa bảng, độ bão hòa 8, chỉ còn ứng viên {5} (nước đi bắt buộc) |
| `MaxSaturationSelector`, `MOST_UNCOLORED_NEIGHBORS` | 59 | độ bão hòa 8, có 11 ô kề chưa tô |

Kết quả bản mẫu trên đề này (số nút và bộ đếm không phụ thuộc ngôn ngữ):

| Bộ giải | Trạng thái | nodes | backtracks | choicePoints | forcedMoves | deadEnds |
| --- | --- | --- | --- | --- | --- | --- |
| Quay lui thường | SOLVED | 4208 | 4157 | 1084 | 1878 | 1246 |
| Quay lui DSATUR (`LOWEST_INDEX`) | SOLVED | 51 | 0 | 0 | 51 | 0 |
| Quay lui DSATUR, `solutionLimit = 2` | SOLVED, duy nhất | 51 | 51 | 0 | 51 | 0 |
| Tham lam thứ tự cố định | STUCK | 5 | 0 | 4 | 1 | 1 |
| Tham lam DSATUR | SOLVED | 51 | 0 | 0 | 51 | 0 |

Tham lam thứ tự cố định tô ô 2 màu 1, ô 3 màu 2, ô 5 màu 4, ô 6 màu 8, ô 7 màu 9, rồi ở ô 8 cả chín màu đã bị cấm (`forbiddenColors(8) = 511`) nên dừng với STUCK. Với `solutionLimit = 2`, `backtracks` bằng 51 vì bộ giải lùi hết cây để chứng minh không có lời giải thứ hai.

## 10. Các quyết định thiết kế

«Đề xuất» nghĩa là Claude đề xuất và chưa được Phúc xác nhận riêng. «Cần đo» nghĩa là chưa đủ số đo để chốt.

### D01. Bố trí bitboard cách 3: 27 mặt nạ «màu đã dùng» theo nhóm (Phúc đã chọn)

- **Quyết định:** Board lưu `usedColors` gồm 27 số 9 bit (9 hàng, 9 cột, 9 khối) và mảng màu của 81 đỉnh. Ứng viên của một ô tính khi cần bằng OR ba mặt nạ.
- **Lý do:** Đặt hoặc bỏ một màu chỉ ghi 3 số, hoàn tác đúng bằng cách xóa bit; độ bão hòa của đỉnh là đếm bit của hợp ba tập màu của ba clique chứa đỉnh, đúng với ngôn ngữ đồ thị.
- **Phương án khác:**
  - Cách 1: 81 mặt nạ ứng viên theo ô. Đọc nhanh hơn nhưng đặt và hoàn tác phải cập nhật tới 20 ô kề. Giữ làm phương án thử sau.
  - Cách 2: 9 bitboard 81 bit theo chữ số. Hợp với luật suy luận trên nhóm, khó hiểu hơn, cần hai số 64 bit mỗi tập.
- **Bằng chứng:** Phép tính tay trên đề mẫu cho kết quả như nhau ở cả hai cách (ô 2: ứng viên {1, 2, 4}, độ bão hòa 6). Bản mẫu Python giữ bất biến qua 20.000 thao tác ngẫu nhiên. Thời gian hai cách chưa đo.
- **Ảnh hưởng tới:** `Board`, `ColorSetOps`, `MaxSaturationSelector`

### D02. Bộ chọn đỉnh được tiêm vào bộ giải (Strategy), không có lớp riêng cho từng thuật toán (Đề xuất)

- **Quyết định:** Chỉ có hai lớp bộ giải (BacktrackingSolver, GreedyColoringSolver) và hai bộ chọn (FirstUncolored, MaxSaturation). Bốn thuật toán của đồ án là bốn cách ghép.
- **Lý do:** So sánh công bằng: quay lui thường và quay lui DSATUR dùng cùng mã, chỉ khác bộ chọn. Thêm thuật toán mới là thêm một lớp nhỏ. Phương án «mỗi thuật toán một lớp bộ giải» đã được cân nhắc và loại.
- **Phương án khác:**
  - Một lớp riêng cho mỗi thuật toán (lặp lại mã duyệt).
- **Bằng chứng:** Bản mẫu Python và C++ cài theo cách này và cho đúng số nút mong đợi (quay lui thường 4 208 nút, DSATUR 51 nút trên đề mẫu).
- **Ảnh hưởng tới:** `Solver`, `VertexSelector`, `BacktrackingSolver`, `GreedyColoringSolver`, `SolverFactory`

### D03. Quay lui bằng ngăn xếp tường minh, không đệ quy (Đề xuất — đã thay bằng D19)

- **Trạng thái:** đã thay đổi ngày 2026-12-04. Quyết định hiện hành là D19.
- **Quyết định cũ:** Dùng mảng 81 khung và máy trạng thái SELECT, TRY, BACKTRACK.
- **Lý do cũ:** Cho phép chạy từng bước cho giao diện, dừng và tiếp tục giữa chừng, không tràn ngăn xếp, không cấp phát.
- **Phương án cũ:**
  - Đệ quy: viết ngắn hơn nhưng không thể dừng giữa chừng để hiện từng bước.
- **Bằng chứng cũ:** Bản mẫu C++ dùng đúng thiết kế này: đề Inkala 10 101 nút trong khoảng 4,4 đến 5,2 ms. Chưa so với bản đệ quy.
- **Ảnh hưởng tới:** `BacktrackingSolver`, `SearchFrame` (không còn trong mã hiện tại)

### D04. Một bước (step) = đúng một thay đổi của bảng (Đã chốt)

- **Quyết định:** `step()` trả về một StepEvent: ASSIGN, UNASSIGN, SOLUTION_FOUND hoặc FINISHED. Việc chọn đỉnh và phát hiện ngõ cụt không có bước riêng.
- **Lý do:** Giao diện làm hoạt cảnh đơn giản: mỗi sự kiện đúng một ô đổi. Phát lại các sự kiện trên một bảng riêng cho đúng bảng cuối.
- **Phương án khác:**
  - Thêm sự kiện SELECT và DEAD_END để giao diện tô sáng đỉnh vừa được chọn. Có thể thêm mà không đổi gì khác, nếu giao diện cần.
- **Bằng chứng:** Đề mẫu với DSATUR: 51 sự kiện ASSIGN và 1 sự kiện SOLUTION_FOUND. Greedy kết thúc ngay ở SOLUTION_FOUND; backtracking cần thêm một lần gọi `step()` để generator kết thúc và trả FINISHED. Vì vậy không nên giả định sự kiện cuối luôn là FINISHED; hãy kiểm tra `isFinished()` và kiểm tra theo từng bộ giải.
- **Ảnh hưởng tới:** `Solver`, `StepEvent`, `StepKind`

### D05. ColorSet là số nguyên, không bọc thành lớp (Đề xuất)

- **Quyết định:** Một giá trị ColorSet là chính số nguyên 9 bit; các phép toán là hàm nội tuyến hoặc biểu thức.
- **Lý do:** Không tốn thêm trong C++; trong Python tránh tạo đối tượng cho mỗi tập.
- **Phương án khác:**
  - Lớp bọc có phép toán toán tử: gọn hơn khi đọc nhưng chi phí trong Python lớn.
- **Bằng chứng:** Chưa đo trong Python; lập luận về chi phí tạo đối tượng là hiểu biết chung.
- **Ảnh hưởng tới:** `ColorSet` (kiểu), `ColorSetOps`, `Board`, `BacktrackingSolver`, `GreedyColoringSolver`

### D06. Không kiểm tra tiền điều kiện trong vòng lặp nóng (Đề xuất)

- **Quyết định:** `assign`, `unassign`, `availableColors`, `saturation`, `select` giả định tiền điều kiện đúng. Bản gỡ lỗi dùng `assert`; bộ kiểm tra đơn vị gọi `checkInvariants`.
- **Lý do:** Tránh rẽ nhánh phụ ở nơi chạy hàng triệu lần.
- **Phương án khác:**
  - Kiểm tra mọi lúc: an toàn hơn, chậm hơn (chưa đo).
- **Bằng chứng:** Bản mẫu cho thấy bất biến giữ khi chỉ dùng đúng cách.
- **Ảnh hưởng tới:** `Board`, `VertexSelector`

### D07. Tham số gợi ý `previous` của bộ chọn (Đề xuất)

- **Quyết định:** `select(board, previous)`: bộ chọn thứ tự cố định quét từ `previous`; DSATUR bỏ qua.
- **Lý do:** Không có gợi ý này, bộ chọn thứ tự cố định phải quét từ ô 0 ở mỗi nút và mốc so sánh bị chậm một cách giả tạo.
- **Phương án khác:**
  - Bộ chọn có trạng thái riêng (con trỏ nhớ); phức tạp hơn, khó dùng chung giữa các bộ giải.
- **Bằng chứng:** Bản mẫu đúng kết quả với gợi ý này (4 208 nút trên đề mẫu); tốc độ so với không gợi ý chưa đo.
- **Ảnh hưởng tới:** `VertexSelector`, `FirstUncoloredSelector`

### D08. Luật hòa mặc định của DSATUR (Cần đo)

- **Quyết định:** Mặc định `LOWEST_INDEX`; `MOST_UNCOLORED_NEIGHBORS` là tùy chọn để so sánh.
- **Lý do:** Luật thứ hai giảm số nút nhưng mỗi nút tốn thêm chi phí đếm 20 đỉnh kề.
- **Phương án khác:**
  - Mặc định luật gốc của DSATUR.
- **Bằng chứng:** Bản mẫu Python trên đề Inkala: số nút 10 101 xuống 9 171 (giảm 9%), thời gian 194 ms lên 474 ms. Kết luận cho C++ cần đo lại.
- **Ảnh hưởng tới:** `MaxSaturationSelector`, `TieBreak`

### D09. Định nghĩa chính xác các bộ đếm thống kê (Đề xuất)

- **Quyết định:** nodes là số `assign` của bộ giải; backtracks là số `unassign`; choicePoints, forcedMoves, deadEnds là số lần chọn đỉnh có ≥ 2, đúng 1, và 0 màu; maxDepth là độ sâu đệ quy lớn nhất (với `BacktrackingSolver`) hoặc số đỉnh đã tô lớn nhất (với bộ giải tham lam).
- **Lý do:** Để các số trong báo cáo có nghĩa rõ ràng và kiểm tra chéo được: choicePoints + forcedMoves + deadEnds = nodes + 1 − solutionCount (T1).
- **Phương án khác:**
  - Chỉ đếm số nút.
- **Bằng chứng:** T1 giữ đúng trên 10 lần chạy của bản mẫu (kiểm tra bằng mã).
- **Ảnh hưởng tới:** `SearchStats`

### D10. Tham lam trong engine giới hạn 9 màu; đếm màu không giới hạn thuộc gói tùy chọn (Đề xuất)

- **Quyết định:** GreedyColoringSolver dừng với STUCK khi hết màu. Số màu 14 (thứ tự cố định) và 10 (DSATUR) trên đồ thị rỗng do GraphAnalyzer đo với tập màu rộng 32 bit.
- **Lý do:** Giữ ColorSet 9 bit nhỏ gọn cho đường chạy nóng; hai việc đo khác mục đích.
- **Phương án khác:**
  - Cho Board dùng 32 bit để đếm màu tùy ý: tốn bộ nhớ và làm chậm đường nóng (chưa đo).
- **Bằng chứng:** Hai số 14 và 10 đã đo ở walkthrough-bat-dau-ke-hoach.md mục 2.
- **Ảnh hưởng tới:** `GreedyColoringSolver`, `GraphAnalyzer`

### D11. Chỉ đo thời gian quanh cả lần giải (Đề xuất)

- **Quyết định:** Đồng hồ đơn điệu gọi hai lần mỗi đề, trong `solve`; không đo trong từng nút; không giới hạn theo thời gian.
- **Lý do:** Đọc đồng hồ mỗi nút tốn cỡ vài chục nano giây, bằng hoặc hơn chi phí của chính một nút. Con số này là hiểu biết chung, chưa đo.
- **Phương án khác:**
  - Giới hạn thời gian bằng kiểm tra đồng hồ mỗi 1 024 nút.
- **Bằng chứng:** Chưa đo.
- **Ảnh hưởng tới:** `Solver`, `SolveLimits`, `SolveResult`

### D12. Đơn luồng; song song bằng nhiều bộ giải (Đề xuất)

- **Quyết định:** Không khóa trong engine. SudokuGraph chỉ đọc nên dùng chung; mỗi luồng tạo Solver riêng.
- **Lý do:** Khóa làm chậm; thực nghiệm trên nhiều đề tự nhiên chia theo đề.
- **Phương án khác:**
  - Song song hóa trong một lần giải: phức tạp, ngoài phạm vi.
- **Bằng chứng:** Không có.
- **Ảnh hưởng tới:** `SolverFactory`, `BenchmarkRunner`

### D13. Engine viết bằng C++ hay bằng Python (Phúc chọn Python ngày 2026-10-18)

- **Quyết định:** Phúc chọn **viết toàn bộ engine bằng Python** (2026-10-18). Sơ đồ trung lập ngôn ngữ nên không đổi. Phương án «Python cho khung, C++ chỉ cho vòng lặp nóng» không bị loại: giữ để thử và so sánh nếu đo thấy Python chậm.
- **Lý do:** Bản mẫu cùng thuật toán chạy trên đề Inkala mất khoảng 4,4 đến 5,2 ms bằng C++ và khoảng 186 ms bằng Python 3.13, chậm hơn khoảng 36 đến 42 lần; trên đề mẫu với DSATUR chậm hơn khoảng 50 đến 104 lần; với quay lui thường chậm hơn khoảng 200 lần (xem mục 12.2).
- **Phương án khác:**
  - C++ cho engine, Python cho giao diện (là quyết định trước 2026-10-18).
  - Toàn bộ bằng Python, chấp nhận tốc độ thấp hơn nhiều.
  - Python cho khung và C++ chỉ cho vòng lặp nóng (pybind11).
- **Bằng chứng:** Các số đo ở mục 12.2: bản mẫu tối giản, một máy, ngày 2026-10-16.
- **Ảnh hưởng tới:** Toàn bộ engine

### D14. Đọc tập đề theo luồng (Đề xuất)

- **Quyết định:** PuzzleSetReader trả từng đề, không nạp cả file.
- **Lý do:** Tập `puzzles4_forum_hardest_1905` dài 175 MB (khoảng 2 triệu đề); nạp hết thành đối tượng rất tốn bộ nhớ, nhất là trong Python.
- **Phương án khác:**
  - Nạp hết vào danh sách.
- **Bằng chứng:** Kích thước file đọc từ `data.zip`.
- **Ảnh hưởng tới:** `PuzzleSetReader`, `BenchmarkRunner`

### D15. Kiểm tra lời giải hai lớp (Đề xuất)

- **Quyết định:** `SolutionVerifier` trong engine tính từ danh sách cạnh; thêm một bộ kiểm tra độc lập bằng Python trong `tests/`, không import engine.
- **Lý do:** Lỗi trong engine không lặp lại ở bộ kiểm tra; yêu cầu bắt buộc ở mục 4 của walkthrough.md.
- **Phương án khác:**
  - Chỉ một lớp kiểm tra.
- **Bằng chứng:** Bản mẫu có hàm kiểm tra tương tự và xác nhận 8 lời giải đúng.
- **Ảnh hưởng tới:** `SolutionVerifier`, `BenchmarkRunner`

### D16. Các tên kiểu `Vertex`, `Color`, `CliqueId`, `Edge`, `Nanos` là kiểu cơ bản, không phải lớp (Đề xuất, làm rõ theo câu hỏi của Phúc)

- **Quyết định:** Chúng là bí danh của số nguyên (hoặc cặp số nguyên cho `Edge`). Để chữ ký trong sơ đồ không trỏ tới tên chưa được định nghĩa, sơ đồ có một thẻ tra cứu `BasicTypes` liệt kê 15 kiểu (6 bí danh, 4 kiểu chứa `Array`, `List`, `Optional`, `Iterator`, và `int`, `bool`, `float`, `String`, `void`); mọi tên kiểu trong chữ ký đều bấm được để nhảy tới dòng tương ứng.
- **Lý do:** Cùng lý do với D05: mỗi ô chỉ cần một số nguyên nhỏ, bọc thành đối tượng tốn bộ nhớ và thời gian mà không thêm lợi ích. Phát hiện này đến từ câu hỏi của Phúc «lớp Puzzle có thuộc tính `givens` là mảng `Color` nhưng không thấy lớp `Color` ở đâu»: bản trước chỉ định nghĩa `Color` trong mục 4 của file này, không có trong sơ đồ.
- **Phương án khác:** Tạo lớp `Color` và `Vertex` thật (chưa đo, nhưng trong Python tạo đối tượng cho mỗi ô là khoản chi phí lớn); hoặc không vẽ gì và chỉ ghi chú ở tài liệu (đúng cái đã gây hiểu nhầm).
- **Bằng chứng:** Một script kiểm tra ngoài dự án đọc mọi chữ ký và xác nhận mọi tên kiểu đều là lớp trong sơ đồ hoặc dòng của `BasicTypes`; trước khi sửa script báo 80 chỗ dùng tên chưa định nghĩa (`Color`, `Vertex`, `CliqueId`, `Edge`, `Nanos`, `SearchPhase`).
- **Ảnh hưởng tới:** `BasicTypes`, mọi lớp có chữ ký dùng các tên trên.

### D17. Trạng thái chung của bộ giải nằm ở lớp cơ sở `Solver` (Đề xuất)

- **Quyết định:** `limits`, `stats`, `lastEvent`, `finished` là thuộc tính của `Solver`; `BacktrackingSolver` chỉ giữ phần riêng của nó (`solutionCount`, `firstSolution`, `exhausted`, `events` là generator `_search`), `GreedyColoringSolver` chỉ giữ `previous`. `Solver.result()` là hàm trừu tượng, `isFinished()` là hàm thường của lớp cơ sở. Các hàm dựng được liệt kê trong sơ đồ.
- **Lý do:** Bản trước để các thuộc tính này trùng lặp ở hai lớp con và thiếu hàm dựng; script kiểm tra tìm ra 4 chỗ thiếu quan hệ giữa hai lớp con và `SolveLimits`, `StepEvent`, `SolveResult`, `Puzzle`.
- **Phương án khác:** Giữ thuộc tính ở từng lớp con.
- **Bằng chứng:** Cùng script kiểm tra; không còn quan hệ thiếu và lớp con nào cũng cài đủ các hàm trừu tượng của lớp cha.
- **Ảnh hưởng tới:** `Solver`, `BacktrackingSolver`, `GreedyColoringSolver`.

### D18. Mỗi tên chỉ có một vai: `ColorSet` là kiểu, `ColorSetOps` là lớp chứa các hàm (Đề xuất, sửa theo câu hỏi của Phúc)

- **Quyết định:** `ColorSet` là tên của một **kiểu giá trị** (số nguyên 0..511, một dòng trong thẻ `BasicTypes`, cùng loại với `Color` và `Vertex`). Các hàm tính trên kiểu đó (`bitOf`, `contains`, `add`, `remove`, `size`, `complement`, `isSingle`, `lowest`, `toList`) và hai hằng `EMPTY_SET`, `FULL_SET` thuộc lớp tiện ích `ColorSetOps`, không có dữ liệu riêng. `Board`, `BacktrackingSolver`, `GreedyColoringSolver` và `MaxSaturationSelector` phụ thuộc vào `ColorSetOps`; không còn lớp `SearchFrame` trong mã hiện tại.
- **Lý do:** Bản trước vẽ một thẻ tên `ColorSet` vừa làm kiểu của `Board.usedColors: Array<ColorSet, 27>`, vừa là nhóm hàm tĩnh. Người đọc thấy `Array<ColorSet, 27>` thì hiểu `ColorSet` là lớp có thuộc tính, mở thẻ ra chỉ thấy hàm. Cách xử lý của `Color` (kiểu ở `BasicTypes`, không có thẻ) và của `ColorSet` (một thẻ lai) lại không giống nhau.
- **Phương án khác:** Giữ một thẻ `ColorSet` và ghi chú rằng nó vừa là kiểu vừa là nhóm hàm (đúng cái đã gây hiểu nhầm); hoặc bọc số nguyên thành lớp `ColorSet` thật (bị loại ở D05 vì chi phí trong Python).
- **Bằng chứng:** Script kiểm tra ngoài dự án (`audit_types.py`) tìm mọi lớp chỉ có hàm tĩnh rồi đối chiếu với chữ ký: trước khi sửa, `ColorSet` là lớp tiện ích duy nhất xuất hiện làm kiểu trong chữ ký (19 chỗ). Sau khi sửa không còn chỗ nào, và 7 chỗ gọi hàm trần như `size(...)` trong mô tả của `Board` và `MaxSaturationSelector` đã được ghi rõ `ColorSetOps.size(...)`.
- **Ảnh hưởng tới:** `ColorSet` (kiểu), `ColorSetOps`, `Board`, `BacktrackingSolver`, `GreedyColoringSolver`, `MaxSaturationSelector`.

### D19. BacktrackingSolver dùng generator đệ quy thay cho ngăn xếp tường minh (Đã chốt 2026-12-04)

- **Quyết định:** `begin` tạo `_events = self._search(0, NO_VERTEX)`; `step` gọi `next(self._events)`; `solve` chạy hết generator. Không dùng mảng `frames` hay ba pha SELECT / TRY / BACKTRACK.
- **Lý do:** Code Python ngắn và dễ đọc hơn; generator vẫn dừng được giữa chừng để giao diện chạy từng bước; không phải tự quản lý ngăn xếp.
- **Đánh đổi:** Đệ quy sâu tối đa 81 tầng nên không lo tràn ngăn xếp; mỗi tầng là một frame Python, chấp nhận được với kích thước Sudoku 9×9. `step` phải bắt `StopIteration` để phát `FINISHED`.
- **Bằng chứng:** Các phép thử trong `sudoku_engine/solvers/backtracking_solver.py` chạy qua. Đề mẫu: first-uncolored 4208 nút / 4157 lần lùi; DSATUR 51 nút / 0 lần lùi; T1 đúng ở cả hai.
- **Ảnh hưởng tới:** `BacktrackingSolver`, mục 8.1 của tài liệu này, mô tả `search` trong `uml-engine/data/classes_search.json`.

## 11. Việc còn mở

Những chỗ còn mở hoặc cần đo trước khi chốt. Không chỗ nào làm thay đổi cấu trúc các lớp chính.

- **O1. Engine bằng C++ hay Python.** Đã quyết định: Python (2026-10-18). Còn mở: có cần thêm C++ cho vòng lặp nóng hay không, tùy số đo của engine thật (mục 12.2 là số đo bản mẫu).
- **O2. Luật hòa mặc định của DSATUR.** Cần đo trên nhiều đề trước khi chốt (D08); engine hiện bằng Python, nên không còn phụ thuộc C++.
- **O3. Tối ưu bộ chọn DSATUR.** Dừng sớm ở độ bão hòa 8, giữ danh sách đỉnh chưa tô. Chỉ làm sau khi có số đo; không đổi sơ đồ.
- **O4. Hàm ảo cho bộ chọn đỉnh.** Đã dùng `VertexSelector` trừu tượng và gọi `select` qua hàm ảo; Python không có template, nên không còn phương án lớp mẫu. Nếu đo thấy chi phí gọi hàm ảo đáng kể, có thể chép thân hàm vào vòng lặp nóng sau.
- **O5. Cách 1 (81 mặt nạ ứng viên) làm Board thay thế.** Giữ để thử và so sánh sau, đặc biệt nếu thêm luật suy luận sâu hơn.
- **O6. Có giữ gói phân tích đồ thị (GraphAnalyzer) không.** Đề xuất chưa chốt (walkthrough-bat-dau-ke-hoach.md mục 3). Bỏ gói này không ảnh hưởng phần còn lại.
- **O7. Quy ước đặt tên.** Với engine Python, dùng `snake_case` theo PEP 8 cho tên tệp, hàm và thuộc tính, giữ `PascalCase` cho tên lớp; sơ đồ dùng camelCase nên đổi mechanically (mục 12.3). Quyết định #8 ở mục 7.19 của walkthrough.md (quy ước C++) chỉ còn áp dụng nếu có phần C++.
- **O8. Giấy phép các tập đề.** Chưa kiểm tra giấy phép từng tập trong data.zip; chưa quyết định đưa tập nào vào kho.
- **O9. Danh sách kiểm thử đơn vị.** Đã có trong `if __name__ == '__main__'` của `solver.py`, `backtracking_solver.py`, `greedy_coloring_solver.py` và các mô-đun `model` / `search`. Đã phủ: bất biến `Board`, `saturation = 9 − size(availableColors)`, T1, phát lại sự kiện, đề vô nghiệm, đề xung đột, đề nhiều lời giải, kích thước và bậc của `SudokuGraph`. Còn thiếu bộ kiểm tra độc lập trong `tests/` và kiểm thử trên tập đề lớn.
- **O10. Cấu trúc thư mục của kho.** Đã chốt `sudoku_engine/` với các gói `model`, `search`, `results`, `solvers`; `support`, `analysis`, `gui` sẽ thêm sau. `uml-engine/` vẫn là kho riêng. Cây chi tiết ở `walkthrough-bat-dau-ke-hoach.md` mục 5.

## 12. Hiệu năng và ngôn ngữ

### 12.1. Quy tắc hiệu năng cho engine

- **H1. Những hàm nằm trong vòng lặp nóng.** `_search`, `_advance`, `select`, `Board.assign`, `Board.unassign`, `Board.availableColors`, `Board.saturation`, `Board.forbiddenColors`, `Board.isComplete`, các hàm của `ColorSetOps`. Mọi thứ khác (đọc đề, kiểm tra, thống kê tổng hợp, giao diện) chạy một lần cho mỗi đề.
- **H2. Không cấp phát bộ nhớ trong vòng lặp nóng.** Toàn bộ trạng thái là mảng cố định nằm trong đối tượng: Board khoảng 81 + 54 + vài byte. `_search` đệ quy sâu tối đa 81 tầng, không cấp phát mảng khung. Board nằm gọn trong bộ nhớ đệm L1 của CPU (đây là tính toán kích thước, chưa đo mức trúng bộ nhớ đệm).
- **H3. Không ngoại lệ, không kiểm tra tiền điều kiện khi chạy thật.** Ngoại lệ chỉ ở đọc đề. Tiền điều kiện được kiểm tra bằng assert ở bản gỡ lỗi.
- **H4. Lời gọi hàm ảo.** `Solver.solve` là hàm ảo gọi một lần mỗi đề; bên trong là vòng lặp gọi `_search` / `_advance` không ảo. `VertexSelector.select` là hàm ảo gọi một lần mỗi nút (chưa đo; xem O4).
- **H5. Cờ biên dịch cho C++.** `-O3 -march=native -flto` theo walkthrough.md Điều 11. `-march=native` làm file chạy chỉ đáng tin trên CPU cùng loại; cần lưu ý khi chia sẻ file chạy cho các máy khác trong nhóm. Không có cờ này thì `std::popcount` không dùng lệnh POPCNT của CPU (chưa đo mức chênh). Phần này chỉ còn là tham khảo vì engine hiện bằng Python.
- **H6. Quy tắc cho cài đặt Python.** Chép tham chiếu `board.colors`, `board.used`, `graph.clique_of` vào biến cục bộ trước vòng lặp; viết biểu thức bit trực tiếp thay vì gọi phương thức nhỏ; dùng `int.bit_count()`; tránh tạo tuple/đối tượng mới trong `_search` nếu không cần.
- **H7. Cách đo.** Chỉ đo qua `solve` và `BenchmarkRunner`; lặp nhiều lần và lấy giá trị nhỏ nhất; so sánh trước và sau mỗi thay đổi; đo cùng một máy, cùng cờ biên dịch; kiểm tra lời giải ngoài phần đo.

### 12.2. Số đo: cùng thuật toán, hai ngôn ngữ

**Đọc kỹ trước khi dùng.** Bản mẫu tối giản của CÙNG thuật toán (cùng số nút), chạy trên máy của Phúc ngày 2026-10-16. Mỗi con số là giá trị nhỏ nhất trong 5 lượt lặp (C++ và Python). Mỗi lượt lặp lại nhiều lần để tính trung bình. Đây KHÔNG phải là kết quả của engine thật: engine Python đã có nhưng số đo này vẫn là bản mẫu; Python chưa tối ưu kỹ. Chênh lệch giữa -O2 và -O3 là nhỏ và có thể là nhiễu. Chỉ dùng để thấy bậc độ lớn.

Đơn vị: micro giây cho mỗi lần giải.

| Trường hợp | Số nút | C++ -O2 | C++ -O3 -march=native | Python 3.13 | Python chậm hơn (so với -O2) | Python chậm hơn (so với -O3) |
| --- | --- | --- | --- | --- | --- | --- |
| Quay lui thường, đề mẫu | 4 208 | 68,8 | 81,1 | 16 104 | khoảng 234 lần | khoảng 199 lần |
| Quay lui DSATUR, đề mẫu | 51 | 16,1 | 7,8 | 811 | khoảng 50 lần | khoảng 104 lần |
| Quay lui DSATUR, đề Inkala | 10 101 | 5 189 | 4 380 | 185 883 | khoảng 36 lần | khoảng 42 lần |

### 12.3. Đối chiếu C++ và Python

| Khái niệm | C++ | Python | Ghi chú |
| --- | --- | --- | --- |
| Số nguyên nhỏ (Vertex, Color, ColorSet) | `int` trong tham số; `std::uint8_t`/`std::uint16_t` trong mảng | `int` | Python không có kiểu số nguyên nhỏ; mảng dùng `bytearray` hoặc `list`. |
| Mảng độ dài cố định Array<T, N> | `std::array<T, N>` | `list` cấp phát trước, `tuple` nếu bất biến |  |
| Đếm bit `size` | `std::popcount` (C++20, `<bit>`) | `int.bit_count()` (Python từ 3.10) | Máy của Phúc có Python 3.13.5. |
| Bit thấp nhất `lowest` | `std::countr_zero(s) + 1` | `(s & -s).bit_length()` |  |
| Giao diện / lớp trừu tượng | Lớp có hàm ảo thuần túy `= 0` | `abc.ABC` và `@abstractmethod` |  |
| Kiểu liệt kê | `enum class` | `enum.Enum` hoặc `IntEnum` |  |
| Kiểu giá trị (value) | `struct` | `@dataclass(slots=True)`; trong vòng lặp nóng dùng `tuple` |  |
| Ngoại lệ đọc đề | Lớp dẫn xuất từ `std::invalid_argument` | Lớp dẫn xuất từ `ValueError` |  |
| Hàm tĩnh, lớp tiện ích | Hàm `static` hoặc không gian tên | `@staticmethod` hoặc hàm module |  |
| Đối tượng dùng chung (SudokuGraph.instance) | Biến tĩnh cục bộ trong hàm | Biến module hoặc `functools.cache` |  |
| Giá trị có thể vắng mặt Optional<T> | `std::optional<T>` | Giá trị hoặc `None` |  |
| Quy ước đặt tên | Theo quyết định #8 chưa chốt | snake_case theo PEP 8 | UML dùng camelCase; đổi mechanically. |
| Cầu nối giữa hai ngôn ngữ | pybind11 chỉ trong `bindings.cpp`; lộ ra các lớp mà giao diện cần (xem mục 13) | Không cần nếu toàn bộ engine bằng Python | Với C++ nên nhả khóa GIL khi gọi `solve` để giao diện không bị treo (kiến thức chung, chưa thử). |

## 13. Điểm nối với giao diện đồ họa

Sơ đồ này chỉ thiết kế engine. Bảng dưới liệt kê giao diện đồ họa sẽ gọi những phần nào của engine, để khi vẽ UML cho giao diện chỉ phải thêm lớp mới nằm phía trên, không phải sửa lớp nào của engine. Engine không có tham chiếu nào tới giao diện: giao diện gọi vào engine, không có chiều ngược lại, và chủ động hỏi sự kiện từng bước bằng `step()` nên engine không cần hàm gọi lại (callback).

| Giao diện cần | Gọi vào engine | Ghi chú |
| --- | --- | --- |
| Vẽ đồ thị, tô sáng 20 đỉnh kề khi trỏ vào một ô | `SudokuGraph.neighborsOf`, `cliquesOf`, `cliqueVertices`, `edges` | Chỉ đọc; không đổi engine. |
| Tô đậm theo độ bão hòa, hiện ứng viên của từng ô | `Board.saturation`, `availableColors`, `usedColorsOf`, `ColorSetOps.toList` | Gọi 81 lần mỗi lần vẽ; rẻ. |
| Hiện cạnh xung đột khi người dùng nhập sai | `Board.canAssign`, `SolutionVerifier.verify` (vertexA, vertexB) |  |
| Chế độ từng bước, chạy tự động, tạm dừng | `Solver.begin`, `step`, `isFinished`, `board()`, `stats()`, `StepEvent` | Giao diện gọi `step` theo lô để không bị treo. |
| Chọn thuật toán, hiện mô tả | `SolverFactory.allKinds`, `create`, `displayName`, `describe` | Thêm thuật toán mới không phải sửa giao diện. |
| Nhập và sửa đề | `Puzzle.fromString`, `withGiven`, `toString`, `PuzzleFormatError.position` |  |
| Hoàn tác trong giao diện, ảnh chụp | `Board.copy` |  |
| Hiện số liệu so sánh sau khi chạy | `SolveResult`, `SearchStats`, `BenchmarkSummary` |  |
| Không chặn giao diện khi giải đề khó | `SolveLimits.maxNodes`, hoặc gọi `step` theo lô | Không cần luồng riêng trong engine. |

