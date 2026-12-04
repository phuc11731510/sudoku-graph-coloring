# Walkthrough: Các thuật toán giải Sudoku

<!-- markdownlint-disable MD033 MD040 MD034 MD010 MD036 -->

File này chứa **mục 5** của [walkthrough.md](walkthrough.md). Mục 5 được chuyển sang đây vào 2026-10-12 vì walkthrough.md đã quá dài. Nội dung được giữ nguyên, kể cả cách đánh số từ 5.0 đến 5.8.4, để các chỗ nhắc "5.1", "5.2", "5.8.3" ở nơi khác vẫn đúng. Các mục 1 đến 4 và 6 đến 8 nằm trong [walkthrough.md](walkthrough.md). Khi một chỗ trong file này nhắc "mục 2", "mục 4", "mục 6" hoặc "mục 8", đó là mục của walkthrough.md.

---

## 5. Các kiểu thuật toán giải Sudoku

**Khác với cờ vua:** cờ vua có hai hướng tách biệt (tìm kiếm có hàm đánh giá viết tay như Stockfish, và mạng nơ-ron như Lc0). Sudoku không có sự chia đôi đó. Các solver nhanh nhất đều **chính xác và tất định**: tìm kiếm theo chiều sâu, kết hợp suy luận để loại bớt khả năng. Chúng khác nhau ở **cách biểu diễn dữ liệu** và **bộ suy luận** dùng ở mỗi bước.

Mục này đi từ đơn giản đến phức tạp. Mỗi kiểu xây trên kiểu trước, nên nên đọc theo thứ tự. Các số đo trong mục 5 lấy từ bài viết thiết kế của tác giả Tdoku (`reference/tdoku/docs/sudoku.md`, máy i5-8600K 3,6 GHz, trình biên dịch clang-8 `-O3 -march=native`), **không phải máy của nhóm**; chỉ dùng để so sánh tỉ lệ giữa các cách, không dùng làm con số tuyệt đối.

### 5.0. Các từ dùng chung

**Ô, ô cho sẵn và ô trống.** Bảng Sudoku gồm 81 ô, xếp thành 9 hàng và 9 cột. Mỗi ô là một vị trí trên bảng và chứa tối đa một chữ số từ 1 đến 9. Khi đề bài được đưa ra, một số ô đã có sẵn chữ số; đó là các **ô cho sẵn**, và chữ số trong chúng không bao giờ được thay đổi. Các ô còn lại chưa có chữ số; đó là các **ô trống**, và nhiệm vụ của thuật toán là tìm một chữ số phù hợp cho từng ô trống.

**Nhóm.** Một nhóm là một tập 9 ô nằm trong cùng một hàng, hoặc cùng một cột, hoặc cùng một khối 3×3. Bảng có 9 hàng, 9 cột và 9 khối, nên có tất cả 9 + 9 + 9 = **27 nhóm**. Luật của Sudoku nói rằng mỗi nhóm phải chứa mỗi chữ số từ 1 đến 9 đúng một lần.

**Ứng viên của một ô.** Một chữ số được gọi là ứng viên của một ô trống khi chữ số đó chưa xuất hiện ở bất kỳ ô nào trong 20 ô liên quan đến ô này (8 ô cùng hàng, 8 ô cùng cột và 4 ô còn lại cùng khối). Nói cách khác, ứng viên là chữ số mà nếu điền vào ô thì chưa vi phạm luật ở thời điểm hiện tại. Ví dụ, nếu hàng của một ô đã có các chữ số 1, 2, 3, cột của nó đã có 4, 5 và khối của nó đã có 6, thì ứng viên của ô đó chỉ còn {7, 8, 9}. Ứng viên thay đổi trong lúc giải: mỗi khi một ô khác được điền, chữ số đó bị loại khỏi ứng viên của 20 ô liên quan.

**Điền một ô.** Điền một ô nghĩa là ghi một chữ số vào một ô trống và cập nhật lại ứng viên của các ô liên quan, vì chữ số vừa điền không thể xuất hiện lại ở 20 ô đó.

**Suy luận.** Suy luận là việc điền một ô, hoặc loại bỏ một ứng viên khỏi một ô, bằng một lập luận chắc chắn đúng với mọi lời giải có thể có của đề bài. Vì lập luận chắc chắn đúng nên suy luận không bao giờ phải sửa lại sau này, và không cần thử.

**Đoán.** Đến lúc không còn suy luận nào làm được nữa mà bảng vẫn còn ô trống, thuật toán buộc phải chọn một ô trống và thử điền một trong các ứng viên của nó mà không biết chữ số đó có đúng hay không. Hành động đó gọi là **đoán**. Một lần đoán có thể sai, và phải có cách phát hiện cũng như sửa nếu nó sai.

**Ngõ cụt.** Ngõ cụt là trạng thái hiện tại của bảng mà không có cách nào điền các ô trống còn lại để được một lời giải hợp lệ. "Trạng thái hiện tại" gồm ba thứ cộng lại: các ô cho sẵn, các chữ số mà thuật toán đã đoán, và các chữ số đã được suy ra từ hai thứ đó. Ngõ cụt là tính chất của **trạng thái hiện tại này**, không phải tính chất của đề bài. Đề bài vẫn có thể có lời giải hợp lệ; ngõ cụt chỉ cho biết rằng với những lần đoán đã chọn thì không thể đi tiếp tới lời giải đó.

Thuật toán nhận ra ngõ cụt bằng một trong hai dấu hiệu sau:

| Dấu hiệu | Câu hỏi thuật toán kiểm tra | Ví dụ minh họa |
| --- | --- | --- |
| 1. Ô trống không còn ứng viên | Có ô trống nào mà cả chín chữ số 1 đến 9 đều đã xuất hiện ở 20 ô liên quan của nó không? Nếu có, không chữ số nào điền vào ô đó được. | Ví dụ 1 |
| 2. Nhóm thiếu chỗ cho một chữ số | Có nhóm nào (hàng, cột hoặc khối) mà một chữ số chưa xuất hiện trong nhóm lại không còn là ứng viên của ô trống nào trong nhóm không? Nếu có, chữ số đó không có chỗ để đặt trong nhóm. | Ví dụ 2 |

#### Ví dụ 1: ô trống không còn ứng viên (dấu hiệu 1)

Hai ô R1C1 và R1C9 (hàng 1, cột 1 và hàng 1, cột 9) đều là ô trống và cùng nằm trong hàng 1. Giả sử ứng viên của R1C1 là {9} và ứng viên của R1C9 là {6, 9}. Thuật toán 5.1 xét R1C9 trước R1C1 vì thứ tự ô cố định. Bảng dưới đây ghi lại trạng thái của hai ô qua từng bước:

| Bước | Thuật toán làm gì | R1C9 | Ứng viên của R1C1 | Kết quả |
| --- | --- | --- | --- | --- |
| 0 | Chưa đoán | trống, ứng viên {6, 9} | {9} | Chưa có ngõ cụt |
| 1 | Đoán chữ số 9 cho R1C9 (là một lần đoán, vì R1C9 có hai ứng viên) | 9 | {} (chữ số 9 bị loại vì R1C1 cùng hàng với R1C9) | **Ngõ cụt**, dấu hiệu 1 |
| 2 | Lùi: xóa chữ số 9 khỏi R1C9, trả ứng viên của R1C1 về như trước khi đoán | trống, còn lại chữ số 6 chưa thử | {9} | Trạng thái giống bước 0, chỉ khác là 9 đã bị thử |
| 3 | Đoán chữ số 6 cho R1C9 | 6 | {9} | Không có ngõ cụt, việc giải tiếp tục |

Đề bài không sai ở ví dụ này. Chữ số 9 ở R1C9 là lựa chọn sai, còn chữ số 6 thì đúng hướng. (Với thuật toán có suy luận ở 5.3, R1C1 sẽ được điền 9 ngay từ đầu vì chỉ có một ứng viên, nên R1C9 không phải đoán; ví dụ này chỉ dùng để thấy cơ chế tạo ra ngõ cụt.)

#### Ví dụ 2: nhóm thiếu chỗ cho một chữ số (dấu hiệu 2)

Hàng 1 còn ba ô trống R1C1, R1C2, R1C3, và ba chữ số còn thiếu trong hàng là 3, 5 và 8. Giả sử ứng viên của cả ba ô đều là {3, 8}. Nhìn theo từng ô, mỗi ô vẫn còn ứng viên nên dấu hiệu 1 chưa xuất hiện:

| Ô trống của hàng 1 | Ứng viên |
| --- | --- |
| R1C1 | {3, 8} |
| R1C2 | {3, 8} |
| R1C3 | {3, 8} |

Nhìn theo từng chữ số còn thiếu thì thấy vấn đề:

| Chữ số còn thiếu trong hàng 1 | Các ô của hàng 1 còn có thể chứa chữ số đó | Tình trạng |
| --- | --- | --- |
| 3 | R1C1, R1C2, R1C3 | Còn chỗ |
| 5 | không có ô nào | **Hết chỗ: ngõ cụt**, dấu hiệu 2 |
| 8 | R1C1, R1C2, R1C3 | Còn chỗ |

Hàng 1 phải chứa một chữ số 5 mà không ô nào còn chứa được, nên đây là ngõ cụt. Nguyên nhân của tình huống này là các cột 1, 2, 3 đều đã có một chữ số 5 ở hàng khác, và ít nhất một trong các chữ số 5 đó do một lần đoán đặt vào. (Nếu cả ba đều là ô cho sẵn thì chính đề bài đã không có lời giải, giống ví dụ 3 bên dưới.)

Hai dấu hiệu mô tả cùng một sự thật, chỉ khác thời điểm phát hiện. Thuật toán 5.1 chỉ kiểm tra dấu hiệu 1. Với ví dụ 2, nó vẫn phát hiện ra ngõ cụt, nhưng muộn hơn:

| Bước | Thuật toán 5.1 làm gì | R1C1 | R1C2 | R1C3 | Kết quả |
| --- | --- | --- | --- | --- | --- |
| 0 | Chưa điền | {3, 8} | {3, 8} | {3, 8} | Chưa phát hiện gì |
| 1 | Đoán 3 cho R1C1 | 3 | {8} | {8} | Chưa phát hiện |
| 2 | Điền 8 cho R1C2 (chỉ còn một ứng viên nên không phải đoán) | 3 | 8 | {} (8 bị loại vì cùng hàng) | **Ngõ cụt** phát hiện ở bước này |

Sau khi lùi, thuật toán thử 8 cho R1C1, rồi R1C2 còn {3}, điền 3, và R1C3 lại không còn ứng viên. Cả hai lựa chọn của R1C1 đều thất bại, nên thuật toán phải lùi tiếp về một lần đoán trước đó. Các solver ở mục 6 kiểm tra cả dấu hiệu 2, nên chúng phát hiện ngõ cụt ngay ở bước 0 khi chữ số 5 mất chỗ, trước khi thử bất kỳ chữ số nào, nhờ vậy cắt bớt được nhánh sai sớm hơn.

#### Vì sao gặp ngõ cụt không có nghĩa là đề bài sai

Nếu trạng thái hiện tại phù hợp với một lời giải nào đó của đề bài thì nó không thể là ngõ cụt, vì chính lời giải đó là một cách hoàn thành. Vậy gặp ngõ cụt tức là trạng thái hiện tại không phù hợp với bất kỳ lời giải nào. Trạng thái hiện tại có ba thành phần, và chỉ một trong ba có thể là nguồn gốc của sai sót:

| Thành phần của trạng thái hiện tại | Có thể là nguyên nhân gây ngõ cụt không? | Lý do |
| --- | --- | --- |
| Ô cho sẵn | Không (khi đề bài có lời giải) | Là dữ liệu của đề bài và có mặt trong mọi lời giải |
| Chữ số suy luận | Không tự gây ra sai sót | Suy luận chỉ rút ra hệ quả chắc chắn của ô cho sẵn và các lần đoán đã có; nó chỉ sai khi một lần đoán trước nó sai |
| Chữ số đoán | **Có** | Là lựa chọn chưa chắc chắn, có thể sai |

Do đó, khi gặp ngõ cụt, nguyên nhân duy nhất còn lại là **ít nhất một lần đoán đã chọn sai chữ số**, và việc cần làm là lùi để đổi lần đoán đó. Với một đề bài hợp lệ (có đúng một lời giải), ngõ cụt xảy ra rất nhiều lần trong quá trình giải, và lần nào cũng do một lần đoán sai.

#### Khi nào ngõ cụt cho thấy đề bài thật sự không có lời giải

Ngõ cụt chỉ cho thấy đề bài không có lời giải trong hai trường hợp. Bảng dưới đây tóm tắt tất cả các tình huống:

| Tình huống khi gặp ngõ cụt | Kết luận | Thuật toán làm gì |
| --- | --- | --- |
| Còn ít nhất một lần đoán có ô chưa thử hết ứng viên | Một lần đoán đã sai; chưa kết luận gì về đề bài | Lùi (xem định nghĩa **Lùi** bên dưới) |
| Chưa có lần đoán nào, mà đã gặp ngõ cụt (ví dụ 3) | Đề bài không có lời giải | Dừng và báo đề vô nghiệm |
| Đã thử hết mọi ứng viên của lần đoán đầu tiên (ví dụ 4) | Đề bài không có lời giải | Dừng và báo đề vô nghiệm |

#### Ví dụ 3: ngõ cụt ngay sau khi đọc đề, chưa đoán gì

Giả sử đề bài chứa các ô cho sẵn dưới đây (dấu "·" là ô không quan tâm hoặc không được liệt kê, và ô R1C1 đang trống):

| | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **R1** | **trống** | 1 | 2 | 3 | 4 | · | · | · | 9 |
| **R2** | · | 8 | · | · | · | · | · | · | · |
| **R3** | · | · | · | · | · | · | · | · | · |
| **R4** | 5 | · | · | · | · | · | · | · | · |
| **R5** | 6 | · | · | · | · | · | · | · | · |
| **R6** | 7 | · | · | · | · | · | · | · | · |

Bảng sau cho thấy các chữ số mà ba nhóm của R1C1 đã chứa:

| Nhóm của R1C1 | Chữ số đã có trong nhóm | Lấy từ các ô cho sẵn |
| --- | --- | --- |
| Hàng 1 | 1, 2, 3, 4, 9 | R1C2, R1C3, R1C4, R1C5, R1C9 |
| Cột 1 | 5, 6, 7 | R4C1, R5C1, R6C1 |
| Khối đầu tiên (R1 đến R3, C1 đến C3) | 1, 2, 8 | R1C2, R1C3, R2C2 |
| **Hợp của ba nhóm** | **1, 2, 3, 4, 5, 6, 7, 8, 9** | |

Hợp của ba nhóm đã đủ chín chữ số, nên ứng viên của R1C1 là rỗng ngay sau khi đọc các ô cho sẵn. Vì chưa có lần đoán nào, không có gì để lùi. Đề bài này không có lời giải. Đây là tình huống mà ngõ cụt thể hiện lỗi của đề bài.

#### Ví dụ 4: đã thử hết các lần đoán

Giả sử ô đầu tiên được đoán là R1C1 với ứng viên {2, 5}. Bảng dưới đây (là ví dụ minh họa, không lấy từ một đề cụ thể) ghi lại kết quả mỗi lần thử:

| Lần thử | Chữ số đoán cho R1C1 | Kết quả |
| --- | --- | --- |
| 1 | 2 | Thuật toán điền tiếp các ô khác và cuối cùng gặp ngõ cụt, nên lùi |
| 2 | 5 | Điền tiếp rồi cũng gặp ngõ cụt |
| Hết | (R1C1 không còn ứng viên nào chưa thử) | Không còn lần đoán nào để đổi, nghĩa là mọi trạng thái có thể đã được xét và đều không hoàn thành được: **đề bài không có lời giải** |

**Lùi.** Lùi là bước thuật toán thực hiện ngay khi gặp ngõ cụt, nhằm quay về lần đoán gần nhất còn chữ số chưa thử và thử chữ số tiếp theo. Cụ thể gồm các việc sau, theo thứ tự:

1. Xác định lần đoán gần nhất mà ô được đoán vẫn còn ít nhất một ứng viên chưa thử.
2. Xóa toàn bộ những gì đã điền kể từ lần đoán đó, bao gồm chính chữ số đã đoán và mọi chữ số được điền sau đó (kể cả các chữ số điền bằng suy luận, vì chúng chỉ đúng nếu lần đoán đó đúng). Cập nhật lại ứng viên của các ô cho về đúng trạng thái trước khi đoán.
3. Ở ô đó, thử ứng viên tiếp theo chưa thử.
4. Nếu ô đó đã hết ứng viên để thử thì lần đoán đó coi như thất bại hoàn toàn, và thuật toán lùi tiếp về lần đoán trước nó rồi lặp lại các việc trên.
5. Nếu lùi đến mức không còn lần đoán nào để lùi nữa, nghĩa là thuật toán đã thử hết mọi khả năng, thì đề bài không có lời giải.

Ví dụ: ô A có ứng viên {3, 7}. Thuật toán đoán chữ số 3 cho ô A, rồi điền thêm hai ô khác là B và C, sau đó gặp một ô D không còn ứng viên nào. Bảng sau ghi lại trạng thái ở từng thời điểm:

| Thời điểm | Ô A | Các ô điền sau lần đoán | Ứng viên của A chưa thử |
| --- | --- | --- | --- |
| Trước khi đoán | trống | không có | {3, 7} |
| Sau khi đoán 3 và điền tiếp | 3 | B = 1, C = 4 | {7} |
| Gặp ngõ cụt | 3 | B = 1, C = 4, và ô D không còn ứng viên | {7} |
| Sau khi lùi | trống | trống (B và C đã bị xóa, ứng viên của mọi ô trở về như trước khi đoán) | {7} |
| Thử chữ số 7 | 7 | điền tiếp từ đầu | {} |

Chữ số 3 không còn được thử lại ở ô A trong nhánh này, vì đã biết nó dẫn tới ngõ cụt.

#### Lùi là quay lui kiểu DFS, không phải kiểu MCTS

Lùi trong tài liệu này là quay lui của thuật toán **tìm kiếm theo chiều sâu (DFS)**. Cơ chế của DFS gồm ba điểm:

- Thuật toán đi theo **một nhánh duy nhất** (một chuỗi các lần đoán) cho đến khi gặp ngõ cụt hoặc tìm được lời giải.
- Khi gặp ngõ cụt, nó quay về **lần đoán gần nhất còn chữ số chưa thử** và đi theo nhánh mới từ đó. Khi quay về, bảng được trả về đúng trạng thái trước lần đoán đó.
- Thuật toán xét các nhánh theo thứ tự và không bỏ sót nhánh nào. Nhờ vậy nó đảm bảo tìm ra lời giải nếu có, và chứng minh được đề vô nghiệm khi đã thử hết các nhánh.

**Ví dụ 5: lùi về lần đoán gần nhất, dù lỗi nằm ở lần đoán xa hơn.** Ô A có ứng viên {3, 7} và ô B có ứng viên {1, 4}. Giả sử lời giải thật của đề cần A = 7, nhưng thuật toán chưa biết điều này.

| Bước | Thuật toán làm gì | Kết quả |
| --- | --- | --- |
| 1 | Đoán A = 3 (sai, nhưng chưa biết) | Chưa có ngõ cụt |
| 2 | Đoán B = 1 | Gặp ngõ cụt. Nguyên nhân thật là A = 3, không phải B = 1 |
| 3 | Lùi về lần đoán gần nhất còn chữ số chưa thử, là B. Thử B = 4 | Gặp ngõ cụt, vì A = 3 vẫn còn |
| 4 | B đã hết chữ số. Lùi tiếp về A, xóa A = 3 và mọi thứ sau nó. Thử A = 7 | Không còn ngõ cụt, giải tiếp |

Ở bước 2 và 3, thuật toán đổi lựa chọn ở B dù lỗi nằm ở A. Nó chưa biết điều đó và chỉ phát hiện sau khi đã thử hết chữ số của B. Đây là lý do thuật toán 5.1 chậm trên đề khó: nó thử rất nhiều lựa chọn vô ích ở các ô phía sau trước khi quay về sửa lỗi ở một ô phía trước.

**Thứ tự DFS duyệt các nhánh** của cùng ví dụ (A có {3, 7}, B có {1, 4}):

| Thứ tự | Nhánh được thử | Kết quả |
| --- | --- | --- |
| 1 | A = 3, B = 1 | Ngõ cụt |
| 2 | A = 3, B = 4 | Ngõ cụt |
| 3 | A = 7, B = 1 | Duyệt tiếp |
| 4 | A = 7, B = 4 | Chỉ duyệt nếu nhánh 3 cũng ngõ cụt |

Thuật toán không bao giờ nhảy sang nhánh 3 trước khi nhánh 1 và 2 đã hết.

**So sánh với MCTS (Monte Carlo Tree Search).** MCTS cũng là một thuật toán tìm kiếm trên cây, nhưng khác DFS ở cả cách đi lẫn ý nghĩa của việc "quay lại":

| Tiêu chí | Quay lui DFS (dùng trong tài liệu này) | MCTS |
| --- | --- | --- |
| Cách đi | Một nhánh tại một thời điểm, theo thứ tự cố định | Rất nhiều lần mô phỏng ngẫu nhiên từ trạng thái hiện tại, mỗi lần điền ngẫu nhiên các ô còn lại cho đến hết |
| Ý nghĩa của "quay lại" | Trả bảng về trạng thái trước lần đoán để thử chữ số khác | Bước "backpropagation" chỉ **cập nhật thống kê** (số lần thắng, số lần thử) của các nút dọc đường lên gốc cây; không thay đổi bảng |
| Đảm bảo tìm ra lời giải nếu có | Có | Không |
| Chứng minh được đề vô nghiệm | Có, khi đã thử hết các nhánh | Không |
| Có trong các solver Sudoku nhanh nhất không | Có, mọi solver ở mục 6 | Không có solver nào trong benchmark của Tdoku dùng MCTS |

MCTS không hợp với Sudoku vì một lần điền ngẫu nhiên các ô còn lại hầu như không bao giờ ra lời giải hợp lệ. Thống kê khi đó gần như toàn thất bại và không giúp chọn được chữ số tốt hơn.

**Lưu ý về các biến thể.** DFS thuần, như ở ví dụ 5, luôn quay về lần đoán *gần nhất*. Có những biến thể thông minh hơn (như CDCL ở mục 5.6) biết nhảy thẳng về lần đoán gây lỗi. Nhưng cơ chế nền vẫn là tìm kiếm theo chiều sâu, và các thuật toán 5.1, 5.2, 5.3 đều là DFS thuần.

**Khối ba ô (còn gọi là đoạn giao).** Khối ba ô là ba ô nằm liền nhau trong cùng một khối 3×3 và cùng một hàng (hoặc cùng một cột). Mỗi khối 3×3 có 3 khối ba ô nằm ngang và 3 khối ba ô nằm dọc, nên bảng có 9 × 6 = **54 khối ba ô**. Khái niệm này cần cho luật ứng viên bị khóa (5.4) và cho Tdoku (6.1).

**Dải.** Dải là ba khối 3×3 nằm cạnh nhau, theo chiều ngang (ba khối trong cùng một hàng khối) hoặc theo chiều dọc. Bảng có **6 dải**, gồm 3 dải ngang và 3 dải dọc. Mỗi dải chứa 27 ô. Khái niệm này cần cho FSSS2, Tdoku và JCZSolve (mục 6).

**Các phép toán trên số nhị phân.** Nhiều thuật toán trong tài liệu này lưu một tập hợp các chữ số bằng một số nguyên, trong đó bit thứ i (đếm từ 0) bằng 1 nghĩa là chữ số i + 1 có trong tập hợp, và bằng 0 nghĩa là không có. Ví dụ, tập {1, 3} được lưu bằng số có bit 0 và bit 2 bật. Với cách lưu này, các thao tác trên tập hợp trở thành các phép toán trên bit mà CPU làm rất nhanh:

- Lấy bit thấp nhất đang bật, tức là lấy ra một phần tử bất kỳ của tập hợp: `x & (-x)`.
- Bỏ bit thấp nhất đang bật, tức là bỏ phần tử vừa lấy ra khỏi tập hợp: `x & (x - 1)`.
- Đếm số bit đang bật, tức là đếm số phần tử của tập hợp: dùng lệnh `popcount`, có sẵn trong CPU hiện đại.
- Giao của hai tập hợp (phần tử có trong cả hai): `a & b`. Hợp của hai tập hợp (phần tử có trong ít nhất một tập): `a | b`. Bỏ khỏi `a` mọi phần tử có trong `b`: `a & ~b`.

### 5.1. Quay lui thuần với bitmask

Đây là cách giải đơn giản nhất và là điểm xuất phát của mọi cách sau. Mã thật nằm ở `reference/tdoku/src/solver_basic.cc` (149 dòng).

**Dữ liệu.** Thuật toán lưu trạng thái của bảng bằng ba mảng, mỗi mảng gồm 9 số nguyên, và một danh sách các ô trống:

- `hang[0..8]` gồm 9 số nguyên. Số `hang[h]` ứng với một hàng của bảng, với chỉ số h tính từ 0, nên `hang[0]` ứng với hàng 1 và `hang[8]` ứng với hàng 9.
- `cot[0..8]` và `khoi[0..8]` được tổ chức tương tự cho 9 cột và 9 khối. Khối được đánh số từ 0 đến 8 theo thứ tự từ trái sang phải, từ trên xuống dưới, nên một ô ở hàng h, cột c (chỉ số từ 0) thuộc khối (h chia nguyên cho 3) × 3 + (c chia nguyên cho 3).
- Mỗi số nguyên chỉ dùng 9 bit thấp nhất để lưu một tập hợp các chữ số. **Bit thứ i (đếm từ 0) bằng 1 nghĩa là chữ số i + 1 chưa xuất hiện trong nhóm đó, tức là còn dùng được. Bit bằng 0 nghĩa là chữ số đã xuất hiện.**
- Danh sách các ô trống: mỗi phần tử gồm ba chỉ số (hàng, cột, khối) của một ô trống, tính từ 0.

Đối chiếu bit với chữ số và với giá trị thập phân của bit đó:

| Bit thứ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ứng với chữ số | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| Giá trị của bit khi bật | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 |

#### Ví dụ trực quan: một đề cụ thể

Ví dụ dưới đây dùng đề được biết đến rộng rãi, có 30 ô cho sẵn và 51 ô trống. Ô trống được để trắng. Ô vàng có dấu `?` đánh dấu ô R1C3 (hàng 1, cột 3), là ô trống đầu tiên khi duyệt từ trái sang phải, từ trên xuống dưới.

<table style="border-collapse:collapse;border:3px solid;margin:8px 0;background:transparent">
<tr><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em"></td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C1</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C2</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C3</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C4</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C5</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C6</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C7</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C8</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C9</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold;background:rgba(255,212,59,0.45)">?</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">9</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">9</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid;font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">3</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">1</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">6</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">9</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R9</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">9</td></tr>
</table>

**Ba số nguyên liên quan đến ô R1C3.** Ô R1C3 nằm ở hàng 1 (chỉ số 0), cột 3 (chỉ số 2) và khối đầu tiên (chỉ số 0). Mỗi hàng của bảng dưới là một số nguyên, với 9 cột bit ứng với chữ số 1 đến 9. Số 1 nghĩa là chữ số còn dùng được, số 0 nghĩa là đã xuất hiện:

| Số nguyên | Các ô cho sẵn trong nhóm đó | Chữ số đã xuất hiện | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Giá trị thập phân |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `hang[0]` | R1C1 = 5, R1C2 = 3, R1C5 = 7 | 3, 5, 7 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 1 | 427 |
| `cot[2]` | R3C3 = 8 | 8 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 383 |
| `khoi[0]` | R1C1 = 5, R1C2 = 3, R2C1 = 6, R3C2 = 9, R3C3 = 8 | 3, 5, 6, 8, 9 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 75 |

**Danh sách các ô trống.** Danh sách chứa 51 phần tử theo thứ tự duyệt từ trái sang phải, từ trên xuống dưới. Sáu phần tử đầu và phần tử cuối là:

| Vị trí i trong danh sách | Ô | (hàng, cột, khối) |
| --- | --- | --- |
| 0 | R1C3 | (0, 2, 0) |
| 1 | R1C4 | (0, 3, 1) |
| 2 | R1C6 | (0, 5, 1) |
| 3 | R1C7 | (0, 6, 2) |
| 4 | R1C8 | (0, 7, 2) |
| 5 | R1C9 | (0, 8, 2) |
| ... | ... | ... |
| 50 | R9C7 | (8, 6, 8) |

**Tính ứng viên của một ô bằng phép AND.** Ứng viên của R1C3 là các chữ số còn dùng được trong cả ba nhóm của nó, tức là phép AND của ba số nguyên ở trên:

| Phép tính | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | Giá trị thập phân | Ý nghĩa |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `hang[0]` | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 1 | 427 | Hàng còn dùng được 1, 2, 4, 6, 8, 9 |
| `cot[2]` | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 383 | Cột còn dùng được 1 đến 7 và 9 |
| `khoi[0]` | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 75 | Khối còn dùng được 1, 2, 4, 7 |
| **AND của ba số** | **1** | **1** | **0** | **1** | **0** | **0** | **0** | **0** | **0** | **11** | **Ứng viên của R1C3 là {1, 2, 4}** |

Chữ số chỉ là ứng viên khi cả ba hàng bit đều bằng 1 ở cột của nó. Ví dụ chữ số 7: cột và khối còn dùng được chữ số 7 (bit bằng 1), nhưng hàng 1 đã có chữ số 7 ở R1C5 (bit bằng 0), nên 7 bị loại khỏi kết quả AND. Ví dụ chữ số 3: hàng và khối đã có chữ số 3 (bit bằng 0), chỉ cột còn dùng được, nên 3 cũng bị loại.

**Điền một chữ số.** Giả sử thuật toán chọn bit thấp nhất của ứng viên, tức chữ số 1, và điền vào R1C3. Thuật toán chỉ tắt bit thứ 0 trong ba số nguyên:

| Số nguyên | Trước khi điền | Sau khi điền | Chữ số còn dùng được sau khi điền |
| --- | --- | --- | --- |
| `hang[0]` | 427 (bit chữ số 1 = 1) | 426 (bit chữ số 1 = 0) | 2, 4, 6, 8, 9 |
| `cot[2]` | 383 (bit chữ số 1 = 1) | 382 (bit chữ số 1 = 0) | 2, 3, 4, 5, 6, 7, 9 |
| `khoi[0]` | 75 (bit chữ số 1 = 1) | 74 (bit chữ số 1 = 0) | 2, 4, 7 |

#### Cách tắt một bit và cách chọn bit, viết bằng số nhị phân

Phần này giải thích hai việc thuật toán 5.1 làm với các số nguyên ở trên: tắt một bit, và chọn ra từng ứng viên. Mọi ví dụ viết bằng số nhị phân có tiền tố `0b`, mỗi số có 9 chữ số 0 hoặc 1.

**Quy ước đọc số.** Trong số nhị phân, bit thứ 0 là chữ số **ngoài cùng bên phải**, bit thứ 1 ở bên trái nó, và cứ thế. Bit thứ i ứng với chữ số i + 1. Vì vậy, khi đọc một số như `0b000001011`, chữ số 1 ở bên phải cùng, ngược chiều với các bảng ở trên (bảng ghi chữ số 1 ở cột bên trái). Với `0b000001011`:

| Vị trí trong số (đọc từ phải sang trái) | bit 0 | bit 1 | bit 2 | bit 3 | bit 4 | bit 5 | bit 6 | bit 7 | bit 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Giá trị của bit | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| Chữ số ứng với bit | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| Chữ số đó có trong tập không | có | có | không | có | không | không | không | không | không |

Vậy `0b000001011` là tập {1, 2, 4}, chính là ứng viên của R1C3 đã tính ở trên (giá trị thập phân là 11).

##### Việc 1: tắt một bit

**Cách A: AND với một mặt nạ.** Phép AND giữ nguyên bit ở những vị trí mà mặt nạ có 1, và đặt thành 0 những bit ở vị trí mà mặt nạ có 0. Muốn tắt đúng chữ số d, ta dùng mặt nạ gồm toàn số 1, trừ bit thứ d − 1 là 0. Chín mặt nạ như vậy là:

| Muốn tắt chữ số | Bit cần tắt | Mặt nạ |
| --- | --- | --- |
| 1 | bit 0 | `0b111111110` |
| 2 | bit 1 | `0b111111101` |
| 3 | bit 2 | `0b111111011` |
| 4 | bit 3 | `0b111110111` |
| 5 | bit 4 | `0b111101111` |
| 6 | bit 5 | `0b111011111` |
| 7 | bit 6 | `0b110111111` |
| 8 | bit 7 | `0b101111111` |
| 9 | bit 8 | `0b011111111` |

Ví dụ tắt chữ số 1 trong `hang[0]`, đang là `0b110101011` (427):

| | Bit 8 | Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bit 2 | Bit 1 | Bit 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `hang[0]` | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 1 |
| Mặt nạ cho chữ số 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 |
| **Kết quả AND** | **1** | **1** | **0** | **1** | **0** | **1** | **0** | **1** | **0** |

Kết quả là `0b110101010` (426): chỉ bit 0 đổi từ 1 thành 0, các bit khác giữ nguyên. Mặt nạ `0b011111111` (xuất hiện ở hàng cuối của bảng mặt nạ) là mặt nạ để tắt chữ số **9**, không phải chữ số 1.

**Cách B: XOR với bit cần tắt.** Phép XOR đảo những bit ở vị trí mà số kia có 1, và giữ nguyên những bit còn lại. Nếu ta XOR với một số chỉ có đúng một bit bật, chẳng hạn `0b000000001`, thì chỉ bit đó bị đảo:

| | Bit 8 | Bit 7 | Bit 6 | Bit 5 | Bit 4 | Bit 3 | Bit 2 | Bit 1 | Bit 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `hang[0]` | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 1 |
| Bit cần tắt | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **Kết quả XOR** | **1** | **1** | **0** | **1** | **0** | **1** | **0** | **1** | **0** |

Kết quả cũng là `0b110101010` (426). Cách B không cần chuẩn bị chín mặt nạ, vì số `0b000000001` chính là số `bit` mà thuật toán vừa chọn ra ở Việc 2 dưới đây. Mã của Tdoku dùng cách B. Cách B chỉ đúng khi bit đó **đang bằng 1**: nếu bit đang bằng 0 thì XOR sẽ bật nó lên, và kết quả sai. Trong thuật toán 5.1 điều kiện này luôn thỏa. Lý do là `bit` được lấy từ ứng viên, mà ứng viên là phép AND của ba số, nên bit đó chắc chắn đang bằng 1 trong cả ba số. Khi lùi, thuật toán XOR lần thứ hai với đúng số `bit` đó để bật lại: `0b110101010` XOR `0b000000001` = `0b110101011`. Lúc này bit đang bằng 0 (vì ta vừa tắt), nên XOR lần hai bật nó lên đúng như cũ.

##### Việc 2: chọn lần lượt từng ứng viên

Ứng viên của một ô là một số như `0b000001011`. Thuật toán cần lấy ra từng chữ số trong tập này, mỗi lần một chữ số, và thử từng chữ số đó. Cách làm là lặp lại hai thao tác sau cho đến khi số trở thành `0b000000000`:

1. **Lấy bit thấp nhất đang bật:** là bit 1 ngoài cùng bên phải. Kết quả là một số chỉ có đúng bit đó bật, gọi là `bit`.
2. **Bỏ bit đó khỏi tập** để lượt sau lấy chữ số kế tiếp.

Chạy trên ứng viên của R1C3, `0b000001011`:

| Lượt | Số `x` đang xét | Bit thấp nhất đang bật (`bit`) | Chữ số | Số `x` sau khi bỏ bit đó |
| --- | --- | --- | --- | --- |
| 1 | `0b000001011` | `0b000000001` | 1 | `0b000001010` |
| 2 | `0b000001010` | `0b000000010` | 2 | `0b000001000` |
| 3 | `0b000001000` | `0b000001000` | 4 | `0b000000000` |
| (dừng) | `0b000000000` | | | Vòng lặp kết thúc vì không còn ứng viên |

Cả hai thao tác đều làm được bằng một biểu thức ngắn. Phần giải thích vì sao các biểu thức này cho ra kết quả đúng ở mức từng bit để **phần sau**; ở đây chỉ cần biết biểu thức nào cho kết quả gì, và kiểm tra bằng các ví dụ bên dưới.

**Biểu thức lấy bit thấp nhất:** `bit = x & (-x)`.

| `x` | `x & (-x)` | Ý nghĩa |
| --- | --- | --- |
| `0b000001011` | `0b000000001` | Bit 1 thấp nhất của `x` là bit 0 |
| `0b000001010` | `0b000000010` | Bit 1 thấp nhất của `x` là bit 1 |
| `0b110100000` | `0b000100000` | Bit 1 thấp nhất của `x` là bit 5 |
| `0b100000000` | `0b100000000` | `x` chỉ có một bit bật, kết quả là chính nó |
| `0b000000000` | `0b000000000` | Tập rỗng, không có bit nào để lấy |

**Biểu thức bỏ bit thấp nhất:** `x = x & (x - 1)`. Bảng dưới ghi cả kết quả của phép trừ `x - 1`, để bạn tự đối chiếu từng bước:

| `x` | `x - 1` | `x & (x - 1)` | Ý nghĩa |
| --- | --- | --- | --- |
| `0b000001011` | `0b000001010` | `0b000001010` | Bit 0 đã được bỏ |
| `0b000001010` | `0b000001001` | `0b000001000` | Bit 1 đã được bỏ |
| `0b000001000` | `0b000000111` | `0b000000000` | Bit 3 đã được bỏ, tập rỗng |
| `0b110100000` | `0b110011111` | `0b110000000` | Bit 5 đã được bỏ |

**Phần để giải thích sau (chưa viết):** ý nghĩa của `-x` và của `x - 1` ở mức từng bit, và vì sao hai biểu thức trên luôn cho kết quả đúng với mọi `x`. Có thể viết khi Phúc yêu cầu.

##### Việc 3: đổi bit thành chữ số khi cần

Thuật toán chỉ cần chữ số thật (1 đến 9) lúc ghi kết quả vào bảng lời giải. Việc đó gồm hai bước: tìm vị trí của bit 1 (đếm từ bên phải, bắt đầu từ 0), rồi cộng 1:

| `bit` | Vị trí của bit 1 | Chữ số |
| --- | --- | --- |
| `0b000000001` | 0 | 1 |
| `0b000000010` | 1 | 2 |
| `0b000001000` | 3 | 4 |
| `0b100000000` | 8 | 9 |

Trong mã của Tdoku, việc tìm vị trí này là hàm `LowOrderBitIndex`. Khi cập nhật ba số nguyên `hang`, `cot`, `khoi` thì không cần đổi bit thành chữ số: thuật toán dùng thẳng số `bit` ở Cách B.

##### Vì sao các thao tác này nhanh

- **Số lượt lặp bằng số ứng viên, không phải 9.** Với `0b000001011`, vòng lặp chạy 3 lượt. Cách thử lần lượt từng chữ số từ 1 đến 9 phải kiểm tra cả 9 chữ số, kể cả 6 chữ số không phải ứng viên (3, 5, 6, 7, 8, 9), và mỗi lần kiểm tra là một phép so sánh có thể rẽ nhánh.
- **Mỗi lượt chỉ gồm vài phép tính trên số nguyên 32 bit đang nằm trong thanh ghi của CPU.** Không có phép chia, không có tra bảng, không đọc thêm bộ nhớ.
- **Cùng một số `bit` dùng cho cả ba mảng** `hang`, `cot`, `khoi` (Cách B), nên không cần tính mặt nạ riêng cho từng mảng.
- Thứ tự chọn bit (chữ số nhỏ trước) chỉ là thứ tự rẻ nhất để lấy, không ảnh hưởng tính đúng. Cái ảnh hưởng đến tốc độ là **chọn ô nào** để xử lý trước, đó là nội dung của 5.2.

Các nhận định về số lệnh CPU ở trên dựa trên kiến thức về cách CPU thực hiện phép toán bit, **chưa được đo** trong dự án này; việc đo sẽ làm khi có code.

##### Lưu ý khi build bằng MSVC

Các hàm trong `bitutil.h` của Tdoku (`__builtin_popcount`, `__builtin_ffs`, `__builtin_clz`) là của GCC và Clang, **không có trong MSVC**. Mặc định build bằng MSVC, nên engine của nhóm sẽ phải dùng `std::popcount` và `std::countr_zero` trong `<bit>` (C++20), hoặc các hàm riêng của MSVC. Đã kiểm chứng: hai hàm này biên dịch và chạy đúng với `/std:c++20` (xem mục con "Build" ở mục 4, phần 8). Chưa kiểm chứng việc MSVC có sinh đúng một lệnh CPU cho các hàm này hay có kiểm tra phụ lúc chạy khi không bật cờ kiến trúc như `/arch:AVX2`; điểm này cần được đo khi viết code, không nên giả định.

**Ảnh hưởng lên các ô khác.** Chỉ ba số nguyên bị đổi, nhưng ứng viên của các ô trống khác nằm cùng hàng, cùng cột hoặc cùng khối với R1C3 cũng thay đổi theo, vì chữ số 1 không còn dùng được ở các nhóm đó. Với đề này, bảy ô sau mất chữ số 1 khỏi ứng viên:

| Ô | Nhóm chung với R1C3 | Ứng viên trước | Ứng viên sau |
| --- | --- | --- | --- |
| R1C7 | Hàng 1 | {1, 4, 8, 9} | {4, 8, 9} |
| R1C8 | Hàng 1 | {1, 2, 4, 9} | {2, 4, 9} |
| R3C1 | Khối 1 | {1, 2} | {2} |
| R4C3 | Cột 3 | {1, 2, 5, 9} | {2, 5, 9} |
| R6C3 | Cột 3 | {1, 3, 5, 9} | {3, 5, 9} |
| R7C3 | Cột 3 | {1, 3, 4, 5, 7, 9} | {3, 4, 5, 7, 9} |
| R9C3 | Cột 3 | {1, 2, 3, 4, 5} | {2, 3, 4, 5} |

Thuật toán **không sửa trực tiếp** bảy ô này. Thuật toán 5.1 không lưu ứng viên của từng ô; nó tính ứng viên bằng phép AND ba số nguyên mỗi khi tới ô đó. Vì vậy chỉ cần đổi đúng ba số nguyên là mọi ô sau đó tự nhìn thấy thay đổi.

**Lùi.** Khi lùi, thuật toán bật lại bit thứ 0 ở ba số nguyên: `hang[0]` từ 426 về 427, `cot[2]` từ 382 về 383, `khoi[0]` từ 74 về 75. Bảng trở về đúng trạng thái trước khi điền, và bảy ô ở bảng trên lấy lại chữ số 1 trong ứng viên.

**Khởi tạo.** Cả ba mảng bắt đầu với 9 bit đều bằng 1 (số `0x1FF`). Với mỗi ô cho sẵn có chữ số v, tắt bit v trong `hang`, `cot`, `khoi` tương ứng. Với mỗi ô trống, thêm vào danh sách. Khi tắt bit nên kiểm tra bit còn đang bật; nếu đã tắt thì đề bài tự mâu thuẫn và không có lời giải (mã của Tdoku trả về "không giải được" ngay ở chỗ này).

**Giải.** Hàm đệ quy `giai(i)` xử lý ô trống thứ i trong danh sách:

```
giai(i):
    nếu i == số ô trống: ghi nhận một lời giải, kết thúc
    (h, c, k) = danh_sach[i]
    ung_vien = hang[h] & cot[c] & khoi[k]          # tập các chữ số hợp lệ cho ô này
    trong khi ung_vien != 0:
        bit = bit thấp nhất của ung_vien
        tắt bit đó trong hang[h], cot[c], khoi[k]    # điền chữ số
        ghi chữ số vào ô
        giai(i + 1)
        nếu đã đủ số lời giải cần tìm: dừng
        bật lại bit đó trong hang[h], cot[c], khoi[k] # lùi: trả ba số nguyên về như trước khi điền
        ung_vien = ung_vien bỏ bit thấp nhất
```

Trong cách này, thuật toán chưa dùng suy luận, nên mỗi lần nó chọn một chữ số để thử ở một ô còn từ hai ứng viên trở lên đều là một lần đoán. (Khi ô chỉ còn một ứng viên thì việc điền chữ số đó không phải đoán, vì không có lựa chọn nào khác; mã của Tdoku cũng chỉ đếm lần đoán trong trường hợp từ hai ứng viên trở lên.) Mỗi lần điền chỉ thay đổi ba số nguyên (hàng, cột, khối của ô đó). Khi gặp ngõ cụt, bước lùi cũng chỉ là bật lại đúng bit đó ở ba số nguyên, rồi thử bit tiếp theo của ô hiện tại; nếu ô đã hết ứng viên thì hàm `giai` kết thúc và trả quyền điều khiển về ô trước đó, ô này sẽ thử chữ số tiếp theo của nó. Vì chỉ thay đổi ba số nguyên mỗi lần điền và mỗi lần lùi, nên một bước rất rẻ.

**Vì sao vẫn chậm.** Số bước thử có thể rất lớn vì thuật toán không biết một lần điền sai cho đến khi tới được ô gây mâu thuẫn, có thể rất xa phía sau. Số đo của Tdoku với cách này (gọi là `tdoku_basic`):

- Đề dễ (100.000 đề Kaggle, trung bình 35 ô cho sẵn): khoảng 362.000 đề/giây, trung bình khoảng 54 lần đoán mỗi đề.
- Đề 17 ô cho sẵn (49.158 đề, đề khó với cách này): **1,9 đề/giây**, trung bình khoảng **22 triệu** lần đoán mỗi đề.
- Tập Magic Tour (1.465 đề khó vừa): khoảng 29,6 đề/giây, khoảng 1,37 triệu lần đoán mỗi đề.

### 5.2. Quay lui chọn ô ít ứng viên nhất (MRV) và liên hệ với DSATUR

**Bối cảnh: thuật toán 5.1 xử lý các ô theo một thứ tự cố định.** Ở 5.1, danh sách các ô trống được lập một lần ở bước khởi tạo, theo thứ tự duyệt bảng từ trái sang phải, từ trên xuống dưới. Hàm `giai(i)` luôn xử lý phần tử thứ i của danh sách này. Nghĩa là thứ tự các ô được thử điền hoàn toàn không phụ thuộc vào tình hình hiện tại của bảng. Với đề ví dụ ở 5.1, thuật toán bắt đầu bằng R1C3, ô có 3 ứng viên {1, 2, 4}, nên phải đoán ngay từ ô đầu tiên, trong khi trên bảng có những ô như R5C5 chỉ còn đúng một ứng viên.

**Điều 5.2 thay đổi.** Thuật toán 5.2 giữ nguyên toàn bộ 5.1, chỉ thay đổi **cách chọn ô sẽ xử lý ở mỗi lần gọi hàm `giai`**. Ở đầu `giai(i)`, thay vì lấy ô thứ i của danh sách như đã lập, thuật toán xem tất cả các ô **còn trống trong nhánh hiện tại** và chọn ô có **ít ứng viên nhất**. Sau đó nó xử lý ô đó đúng như 5.1: lấy lần lượt từng ứng viên, tắt bit ở ba số nguyên, gọi `giai(i + 1)`, rồi bật lại bit.

Hai điểm cần hiểu để đọc đúng cách làm:

1. **Danh sách được dùng như hai phần.** Các vị trí từ 0 đến i − 1 của danh sách chứa các ô đã được điền bởi các lần gọi `giai` ở trên. Các vị trí từ i đến cuối chứa các ô còn trống trong nhánh hiện tại. Vì vậy "các ô còn trống" chính là các phần tử từ vị trí i đến cuối danh sách.
2. **Ô được chọn được đổi chỗ lên vị trí i.** Thuật toán tìm ô có ít ứng viên nhất trong các vị trí từ i đến cuối, rồi **đổi chỗ** ô đó với phần tử đang ở vị trí i. Sau khi đổi chỗ, đoạn mã còn lại của `giai(i)` vẫn đọc ô ở vị trí i như ở 5.1, nên không phải viết lại gì. Các lần gọi sâu hơn chỉ đổi chỗ trong các vị trí từ i + 1 trở đi, nên ô ở vị trí i không bị đổi trong khi vòng lặp ở mức i còn chạy. Khi lùi về mức i để thử ứng viên kế tiếp, vị trí i vẫn là ô đã chọn.

Số ứng viên của một ô được đếm bằng cách tính ứng viên như ở 5.1 (AND của ba số nguyên) rồi đếm số bit bật bằng lệnh `popcount`.

```
giai(i):
    # Bước mới của 5.2 (chỉ có bước này là khác 5.1)
    best = danh_sach[i]
    best_count = popcount(hang[h] & cot[c] & khoi[k]) của best
    với mỗi ô t ở các vị trí i + 1 đến cuối danh sách:
        nếu best_count <= 1: dừng tìm   # 0 là ngõ cụt, 1 là bắt buộc, không thể tốt hơn
        count = popcount(hang & cot & khoi của t)
        nếu count < best_count: best = t, best_count = count
    đổi chỗ best với danh_sach[i]

    # Từ đây giống hệt 5.1
    (h, c, k) = danh_sach[i]
    ung_vien = hang[h] & cot[c] & khoi[k]
    trong khi ung_vien != 0:
        bit = bit thấp nhất của ung_vien
        tắt bit đó trong hang[h], cot[c], khoi[k]
        ghi chữ số vào ô
        giai(i + 1)
        bật lại bit đó trong hang[h], cot[c], khoi[k]
        ung_vien = ung_vien bỏ bit thấp nhất
```

Mã thật nằm ở `solver_basic.cc`, hàm `MoveBestTodoToFront`. Hàm này dùng vòng lặp tìm tuyến tính và phép đổi chỗ đúng như mô tả ở trên.

**Ví dụ trên đề của 5.1, ở lần gọi `giai(0)`.** Lúc bắt đầu, có 51 ô trống. Bảng sau cho biết có bao nhiêu ô trống có từng số ứng viên:

| Số ứng viên của ô | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Số ô trống | 4 | 13 | 17 | 14 | 2 | 1 |

Bốn ô chỉ có một ứng viên là R5C5 {5}, R7C6 {7}, R7C9 {4}, R8C8 {3}. Thuật toán 5.2 duyệt danh sách từ vị trí 0 và dừng ngay khi gặp ô có một ứng viên đầu tiên:

| Vị trí trong danh sách | Ô | Số ứng viên | `best` sau bước này |
| --- | --- | --- | --- |
| 0 | R1C3 | 3 | R1C3 (3 ứng viên) |
| 1 | R1C4 | 2 | R1C4 (2 ứng viên) |
| 2 đến 10 | R1C6, R1C7, R1C8, R1C9, R2C2, R2C3, R2C7, R2C8, R2C9 | 3 hoặc 4 | R1C4 (2 ứng viên) |
| 11 | R3C1 | 2 | R1C4 (2 ứng viên, không nhỏ hơn thì không đổi) |
| 12 đến 24 | các ô còn lại của hàng 3, hàng 4 và hai ô đầu của hàng 5 | từ 2 đến 5 | R1C4 (2 ứng viên) |
| 25 | R5C5 | 1 | **R5C5 (1 ứng viên), dừng tìm** |

Kết quả: R5C5 được đổi chỗ lên vị trí 0, và R1C3 (ô trước đây ở vị trí 0) được chuyển xuống vị trí 25. Thuật toán đã xem 26 ô để tìm ra ô tốt nhất.

So sánh bước đầu tiên của hai thuật toán trên cùng đề:

| | 5.1 (thứ tự cố định) | 5.2 (chọn ô ít ứng viên nhất) |
| --- | --- | --- |
| Ô được xử lý đầu tiên | R1C3 | R5C5 |
| Ứng viên của ô đó | {1, 2, 4}, 3 ứng viên | {5}, 1 ứng viên |
| Có phải đoán không | Có, vì từ hai ứng viên trở lên | Không, chỉ có một chữ số để điền |
| Điều có thể xảy ra nếu chữ số này sai | Thuật toán chỉ phát hiện sau khi điền nhiều ô khác | Không có chữ số nào khác để thử, nên đây là điền chắc chắn |

Ở lần gọi tiếp theo, `giai(1)`, thuật toán lại xem các ô còn lại (vị trí 1 đến 50) và chọn ô ít ứng viên nhất, và việc điền R5C5 = 5 có thể đã làm giảm số ứng viên của các ô cùng hàng 5, cột 5 hoặc khối giữa.

**Vì sao có hiệu quả lớn.** Ô có ít ứng viên nhất có ba khả năng:

1. **0 ứng viên:** đây là ngõ cụt, vì ô đó không điền được chữ số nào. Thuật toán lùi ngay, không cần xét thêm bất kỳ ô nào khác. Với cách 5.1, nhánh sai này chỉ bị phát hiện sau khi thuật toán đã thử điền rất nhiều ô khác trước khi tới ô đó theo thứ tự cố định.
2. **1 ứng viên:** bắt buộc phải điền chữ số đó. Đây là suy luận, không phải đoán. Sau khi điền, ô khác có thể chuyển thành 1 ứng viên và cứ thế lan ra (điền lan truyền).
3. **2 ứng viên trở lên:** vẫn chọn ô có số nhánh ít nhất để cây tìm kiếm hẹp nhất.

Số đo (tập Magic Tour, cùng máy): từ khoảng 1,37 triệu lần đoán mỗi đề xuống còn khoảng **647**, thời gian từ khoảng 33.800 µs xuống khoảng 1.330 µs mỗi đề, tức nhanh khoảng **25 lần**.

**Liên hệ với DSATUR (đây là phần cốt lõi của đồ án).** Mỗi ô là một đỉnh, 9 chữ số là 9 màu. Một **màu bị cấm** ở một đỉnh là chữ số đã xuất hiện ở một ô liên quan. Vậy:

- số màu bị cấm của một ô = 9 − số ứng viên của ô đó;
- "chọn đỉnh có nhiều màu bị cấm nhất" của DSATUR = "chọn ô có ít ứng viên nhất" của MRV. **Hai tiêu chí này là một.**

DSATUR gốc thêm một quy tắc **phá hòa:** khi nhiều ô có cùng số màu bị cấm, chọn ô có **nhiều ô liên quan chưa điền nhất** (bậc trong đồ thị con chưa tô). Quay lui theo DSATUR vì vậy là:

```
giai():
    nếu không còn ô trống: ghi nhận lời giải
    chọn ô trống có số màu bị cấm lớn nhất
        (nếu hòa: chọn ô có nhiều ô liên quan còn trống nhất)
    với mỗi chữ số hợp lệ của ô đó: điền, gọi giai(), rồi lùi (xóa chữ số vừa điền để thử chữ số kế tiếp)
```

Điểm khác biệt duy nhất so với MRV thuần là quy tắc phá hòa. Tác động của quy tắc phá hòa lên số bước và thời gian **chưa được đo trên một tập đề**; một thử nghiệm nhỏ trên hai đề ở mục 5.8.2 cho thấy trên đề mẫu 17 ô của Tdoku, DSATUR dùng ít hơn khoảng 45% số lần điền thử so với cách chọn "ít ứng viên nhất" phá hòa theo vị trí trong danh sách, nhưng đó là một đề duy nhất và chỉ đếm bước, không đo thời gian. Về chi phí, phá hòa cần biết số ô liên quan còn trống của mỗi ô hòa; có thể tính bằng `popcount` của (mặt nạ 81 bit các ô liên quan) AND (mặt nạ các ô còn trống), nên chỉ tốn khi có hòa.

### 5.3. Lan truyền ràng buộc: hai luật suy luận (kiểu Norvig)

Cách này thêm **suy luận trước khi đoán**. Peter Norvig mô tả hai luật (`reference` chưa có mã của ông, chỉ có bài viết trên https://norvig.com/sudoku.html):

**Luật 1 – Ô chỉ còn một ứng viên (naked single).** Nếu một ô chỉ còn đúng một ứng viên, điền chữ số đó, rồi **loại chữ số đó khỏi ứng viên của 20 ô liên quan**.

**Luật 2 – Chữ số chỉ còn một chỗ trong nhóm (hidden single).** Với mỗi nhóm (hàng, cột hoặc khối) và mỗi chữ số, đếm số ô trong nhóm còn có chữ số đó làm ứng viên. Nếu chỉ còn **đúng một ô**, ô đó phải chứa chữ số đó, **dù ô đó còn các ứng viên khác**. Điền chữ số và loại nó khỏi 20 ô liên quan.

Ví dụ cho luật 2: trong hàng 1, chữ số 2 là ứng viên của đúng một ô (ví dụ ô cột 6, ô này còn ứng viên {2, 3, 8}). Chín ô của hàng phải chứa đủ chữ số 2, và chỉ ô đó có thể chứa. Vậy ô đó bằng 2, bất kể 3 và 8.

**Lan truyền.** Mỗi lần điền một ô sẽ loại ứng viên ở 20 ô khác, có thể làm xuất hiện thêm ô thỏa luật 1 hoặc luật 2, nên lặp cho đến khi không còn gì để điền. Nếu có một ô không còn ứng viên, hoặc một nhóm có chữ số không còn chỗ nào để đặt, thì là ngõ cụt.

**Tìm kiếm.** Khi không lan truyền thêm được và vẫn còn ô trống, **đoán ở ô có ít ứng viên nhất** (giống 5.2). Với mỗi chữ số đoán, thuật toán tạo một **bản sao** của toàn bộ trạng thái ứng viên, rồi điền chữ số đoán vào bản sao và chạy lại lan truyền trên bản sao đó. Nếu gặp ngõ cụt, thuật toán chỉ cần vứt bản sao đi và quay lại trạng thái gốc, vốn vẫn còn nguyên. Cách này làm cho bước lùi rất đơn giản, vì không cần ghi lại từng ô đã điền để xóa dần; mọi thứ điền sau lần đoán, kể cả các chữ số điền bằng suy luận, đều nằm trong bản sao đã bị vứt.

**Vì sao luật 2 quan trọng:** 5.2 (MRV) chỉ tự động xử lý luật 1 (ô có đúng một ứng viên). Nó **không** thấy luật 2. Theo tài liệu của Tdoku, chỉ với hai luật đơn giản này (naked và hidden single) giải được khoảng **45%** đề 17 ô cho sẵn mà không cần đoán, và chỉ khoảng 0,07% đề không có nước đi dễ nào ngay từ đầu. Đó là lý do đề 17 ô cực kỳ chậm với 5.1 (22 triệu lần đoán) nhưng lại thuộc loại dễ với solver có luật 2.

Số đo của Norvig (Python, trên máy của ông, không so sánh trực tiếp được): 0,01 giây mỗi đề dễ, 0,04 giây mỗi đề khó; với đề khó, trung bình chỉ cần thăm khoảng 64 khả năng.

### 5.4. Ứng viên bị khóa (locked candidates)

Đây là luật suy luận thứ ba, mạnh hơn hai luật của 5.3, vẫn rất rẻ khi dùng bitmask. Nó dùng **khối ba ô**.

**Loại 1 – "chỉ vào" (pointing).** Trong một khối, nếu mọi ô còn ứng viên là chữ số d đều nằm trong **cùng một hàng**, thì chữ số d của khối đó chắc chắn nằm trong hàng đó. Vậy **loại d khỏi các ô khác của hàng đó nằm ngoài khối** (và tương tự với cột).

**Loại 2 – "chiếm" (claiming).** Trong một hàng, nếu mọi ô còn ứng viên là chữ số d đều nằm trong **cùng một khối**, thì d của hàng đó chắc chắn nằm trong khối đó. Vậy **loại d khỏi các ô khác của khối đó nằm ngoài hàng** (và tương tự với cột).

Ví dụ loại 1: trong khối 1 (góc trên trái), chữ số 5 chỉ còn là ứng viên của ba ô hàng 1 (cột 1, 2, 3). Khối 1 phải có chữ số 5, và 5 chỉ có thể nằm ở hàng 1. Vậy 5 của hàng 1 nằm trong khối 1, nên **các ô hàng 1 ở cột 4 đến 9 không thể là 5**.

#### Ví dụ loại 2 (theo hàng): chữ số 3 của hàng 2 trên đề ở 5.1

Hàng 2 của đề ở 5.1 là `6 . . 1 9 5 . . .`, có năm ô trống là R2C2, R2C3, R2C7, R2C8 và R2C9. Chữ số 3 chưa có trong hàng 2, nên hàng 2 cần một chữ số 3. Bảng sau cho biết từng ô của hàng 2 có thể chứa chữ số 3 hay không:

| Ô của hàng 2 | Trạng thái | 3 có là ứng viên không | Lý do |
| --- | --- | --- | --- |
| R2C1 | cho sẵn 6 | không | Ô đã có chữ số |
| R2C2 | trống | không | Khối 1 đã có chữ số 3 ở R1C2 |
| R2C3 | trống | không | Khối 1 đã có chữ số 3 ở R1C2 |
| R2C4 | cho sẵn 1 | không | Ô đã có chữ số |
| R2C5 | cho sẵn 9 | không | Ô đã có chữ số |
| R2C6 | cho sẵn 5 | không | Ô đã có chữ số |
| R2C7 | trống | **có** | Hàng 2, cột 7 và khối 3 đều chưa có chữ số 3 |
| R2C8 | trống | **có** | Hàng 2, cột 8 và khối 3 đều chưa có chữ số 3 |
| R2C9 | trống | không | Cột 9 đã có chữ số 3 ở R4C9 |

Chữ số 3 của hàng 2 chỉ có thể nằm ở R2C7 hoặc R2C8. Cả hai ô này thuộc cùng khối 3 (hàng 1 đến 3, cột 7 đến 9). Suy luận như sau: hàng 2 phải có một chữ số 3, chữ số đó nằm ở R2C7 hoặc R2C8, nên nằm trong khối 3. Khối 3 chỉ chứa đúng một chữ số 3, vậy chữ số 3 của khối 3 chính là chữ số 3 của hàng 2, và nằm trong hàng 2. Do đó **mọi ô của khối 3 không thuộc hàng 2 không thể chứa chữ số 3**.

Bảng sau cho biết ô nào của khối 3 có chữ số 3 là ứng viên, trước và sau khi áp dụng luật:

| Ô của khối 3 | Trước khi áp dụng luật | Sau khi áp dụng luật |
| --- | --- | --- |
| R1C7, R1C8, R1C9 | không (hàng 1 đã có chữ số 3 ở R1C2) | không |
| R2C7 | có | có |
| R2C8 | có | có |
| R2C9 | không (cột 9 đã có chữ số 3 ở R4C9) | không |
| R3C7 | **có** | **không, bị loại** |
| R3C8 | không (ô cho sẵn 6) | không |
| R3C9 | không (cột 9 đã có chữ số 3 ở R4C9) | không |

Kết quả là ô R3C7 mất chữ số 3 khỏi ứng viên. R3C7 nằm trong khối 3 nhưng không nằm trong hàng 2, nên luật loại nó. Các luật ở 5.3 không tìm ra loại bỏ này, vì chúng chỉ nhìn từng ô hoặc từng nhóm riêng lẻ.

#### Ví dụ loại 2 (theo cột): chữ số 2 của cột 9 trên đề ở 5.1

Cột 9 của đề ở 5.1 (từ hàng 1 đến hàng 9) là `. . . 3 1 6 . 5 9`, có bốn ô trống là R1C9, R2C9, R3C9 và R7C9. Chữ số 2 chưa có trong cột 9. Ô R7C9 không chứa được chữ số 2 vì hàng 7 đã có chữ số 2 ở R7C7. Ba ô R1C9, R2C9 và R3C9 đều còn chữ số 2 làm ứng viên, và ba ô này nằm trong cùng khối 3. Vậy chữ số 2 của cột 9 nằm trong khối 3, và **mọi ô của khối 3 không thuộc cột 9 không thể chứa chữ số 2**. Trên đề này có hai ô bị loại chữ số 2:

| Ô | Nhóm chung với khối 3 nhưng ngoài cột 9 | Ứng viên trước | Ứng viên sau |
| --- | --- | --- | --- |
| R1C8 | Khối 3, cột 8 | {1, 2, 4, 9} | {1, 4, 9} |
| R2C8 | Khối 3, cột 8 | {2, 3, 4} | {3, 4} |

#### So sánh loại 1 và loại 2

| | Loại 1 ("chỉ vào") | Loại 2 ("chiếm") |
| --- | --- | --- |
| Nhóm nhìn vào trước | Một khối | Một hàng (hoặc một cột) |
| Điều kiện | Mọi ô còn chữ số d làm ứng viên trong khối cùng nằm trong một hàng | Mọi ô còn chữ số d làm ứng viên trong hàng cùng nằm trong một khối |
| Kết luận | Chữ số d của khối nằm trong hàng đó | Chữ số d của hàng nằm trong khối đó |
| Loại chữ số d khỏi | Các ô khác của hàng đó, nằm ngoài khối | Các ô khác của khối đó, nằm ngoài hàng |

Vì sao cần luật riêng: các luật 5.3 chỉ nhìn một ô hoặc một nhóm một lần. Luật này kết hợp hai nhóm cùng lúc (một khối và một hàng), nên tìm ra loại bỏ mà 5.3 không thấy. Cả ba solver trong mục 6 đều dùng luật này.

### 5.5. Phủ chính xác và Dancing Links (Knuth) *(tham khảo, không cần đọc cho dự án)*

Cách này mô hình hóa Sudoku theo hướng khác hẳn.

**Mô hình.** Có **729 lựa chọn**, mỗi lựa chọn là một bộ (ô, chữ số): 81 ô × 9 chữ số. Có **324 ràng buộc**, mỗi ràng buộc phải được thỏa **đúng một lần**:

- 81 ràng buộc "ô này có một chữ số" (mỗi ô một ràng buộc);
- 81 ràng buộc "hàng h có chữ số d" (9 hàng × 9 chữ số);
- 81 ràng buộc "cột c có chữ số d";
- 81 ràng buộc "khối k có chữ số d".

Mỗi lựa chọn (ô, chữ số) thỏa đúng **4 ràng buộc** cùng lúc: ô đó, hàng của ô với chữ số đó, cột của ô với chữ số đó, khối của ô với chữ số đó. Lời giải là một tập 81 lựa chọn thỏa mọi ràng buộc đúng một lần.

**Thuật toán X (Knuth).** Đệ quy:

```
X():
    nếu không còn ràng buộc chưa thỏa: tìm được lời giải
    chọn ràng buộc chưa thỏa có ÍT lựa chọn nhất còn khả dụng
    nếu ràng buộc đó có 0 lựa chọn: ngõ cụt, thoát hàm để lùi về lần chọn trước
    với mỗi lựa chọn thỏa ràng buộc đó:
        chọn nó
        với mỗi ràng buộc mà lựa chọn này thỏa:
            đánh dấu ràng buộc đã thỏa
            loại mọi lựa chọn khác cũng thỏa ràng buộc đó (vì chỉ được thỏa đúng một lần)
        X()
        hoàn tác các loại bỏ vừa làm (đây là bước lùi: trả lại trạng thái trước khi chọn,
            để thử lựa chọn tiếp theo của cùng ràng buộc)
```

Với đề bài cho sẵn, chọn trước các lựa chọn của ô cho sẵn rồi mới chạy X.

**Hai điểm cần hiểu:**

- **Quy tắc "chọn ràng buộc có ít lựa chọn nhất" bao gồm cả luật 1 và luật 2 của 5.3:** ràng buộc "ô có một chữ số" chỉ còn 1 lựa chọn tương ứng với ô chỉ còn một ứng viên; ràng buộc "hàng h có chữ số d" chỉ còn 1 lựa chọn tương ứng với chữ số chỉ còn một chỗ trong nhóm. Cả hai là cùng một quy tắc trong mô hình này.
- **Dancing Links** là cách cài đặt thuật toán X. Các lựa chọn và ràng buộc được lưu trong các danh sách liên kết đôi. Khi loại một phần tử khỏi danh sách, thuật toán chỉ đổi hai con trỏ của hai phần tử bên cạnh, còn phần tử bị loại vẫn giữ nguyên con trỏ cũ của nó. Nhờ vậy khi lùi, nghĩa là hoàn tác việc loại, thuật toán chỉ cần gắn lại phần tử đó bằng chính các con trỏ vẫn còn lưu trong nó, theo thứ tự ngược với lúc loại. Chi phí của cả hai thao tác không phụ thuộc vào số phần tử còn lại trong danh sách.

Cách này đặc biệt mạnh khi cần **liệt kê mọi lời giải**. Trong thư mục benchmark của Tdoku có hai solver theo hướng này: `fast_solv_9r2` (dùng Dancing Links) và `kudoku` (phủ chính xác nhưng không dùng Dancing Links). Mình **chưa có số đo cụ thể** của hai cái này trong tài liệu đã đọc.

### 5.6. SAT và DPLL *(tham khảo, không cần đọc cho dự án)*

Cách này mã hóa Sudoku thành bài toán logic rồi giải bằng thuật toán DPLL (hoặc bản mạnh hơn là CDCL). Tdoku xây trực tiếp trên DPLL.

**Mã hóa.** Mỗi bộ (hàng r, cột c, chữ số v) là một biến đúng/sai: "ô (r, c) chứa chữ số v". Có 729 biến. Các mệnh đề (điều kiện luôn phải đúng):

- **Mỗi ô có ít nhất một chữ số:** 81 mệnh đề, mỗi mệnh đề là "ít nhất một trong 9 biến của ô này đúng".
- **Không nhóm nào chứa một chữ số hai lần:** với mỗi nhóm, mỗi chữ số, mỗi cặp ô khác nhau, "không đồng thời cả hai ô này chứa chữ số đó". Có 3 × 81 × 36 = **8.748** mệnh đề hai biến.
- (Dư thừa nhưng hữu ích) **mỗi ô có nhiều nhất một chữ số:** 81 × 36 = 2.916 mệnh đề.
- **Ô cho sẵn:** mỗi ô cho sẵn thêm một mệnh đề một biến, ép biến đó đúng.

**DPLL** gồm bốn bước lặp lại:

```
DPLL(công thức):
    lan truyền đơn vị: nếu một mệnh đề chỉ còn một biến chưa bị loại, ép biến đó đúng,
        rồi cập nhật các mệnh đề khác; lặp đến khi hết
    nếu có mệnh đề rỗng (không còn biến nào có thể đúng): ngõ cụt, thoát hàm để lùi về lần chọn trước
    nếu mọi biến đã có giá trị: thành công
    chọn một biến, thử "đúng" rồi thử "sai"
```

Bản chất: **quay lui chọn ô ít ứng viên nhất (5.2) chính là DPLL ngầm**, với mệnh đề được lưu ngầm trong các bitmask thay vì danh sách mệnh đề. Tác giả Tdoku chỉ ra điều này trong tài liệu.

**Điểm quan trọng: lan truyền đơn vị chỉ thấy chữ số duy nhất nếu có mệnh đề tương ứng.** Mệnh đề "mỗi ô có ít nhất một chữ số" cho luật 1. Muốn có luật 2 phải **thêm mệnh đề "mỗi hàng, cột, khối có mỗi chữ số ở ít nhất một ô"** (81 × 3 mệnh đề, mỗi mệnh đề 9 biến). Những mệnh đề này không làm thay đổi tập lời giải nhưng làm DPLL thấy được luật 2.

CDCL (bản mạnh hơn dùng trong MiniSat, clasp) thêm việc học một mệnh đề mới từ mỗi ngõ cụt để tránh gặp lại. Tdoku đưa các biến thể MiniSat vào benchmark, và tác giả phát triển solver DPLL riêng vì nhanh hơn; mình **không đọc được số đo của các biến thể MiniSat**, nên không khẳng định tỉ lệ.

### 5.7. Các hướng khác *(tham khảo, không cần đọc cho dự án)*

- **Quy hoạch tuyến tính nguyên (ILP):** biến 0/1 cho mỗi (ô, chữ số), điều kiện "tổng bằng 1" cho mỗi ô và mỗi nhóm-chữ số. Giao cho bộ giải tổng quát. Dùng được nhưng không nhanh bằng solver chuyên dụng.
- **Ngẫu nhiên (ủ mô phỏng, thuật toán di truyền, tabu):** điền ngẫu nhiên các chữ số còn thiếu trong mỗi khối, đo "số vi phạm" (chữ số trùng ở hàng hoặc cột), rồi hoán đổi hai ô không cố định trong cùng khối nếu làm giảm vi phạm (hoặc đôi khi chấp nhận dù tăng, với xác suất giảm dần). Không đảm bảo ra kết quả, không chứng minh được đề có nghiệm duy nhất.
- **Kỹ thuật "người chơi"** (X-Wing, XY-Wing, chuỗi suy luận...): dùng trong Sudoku Explainer và HoDoKu để **giải thích từng bước và chấm điểm độ khó**, không để chạy nhanh. Đây là các suy luận mạnh hơn 5.3 và 5.4 nhưng đắt hơn nhiều.

### 5.8. Tô màu đồ thị (DSATUR) và các hướng làm khác nhau

**Trả lời cho câu hỏi "đề tài này có nhiều hướng làm không":** có. Tựa đề "giải Sudoku bằng thuật toán tô màu đồ thị" chỉ cố định **mô hình** (Sudoku là một bài toán tô màu đồ thị). Còn **thuật toán tô màu** thì có nhiều họ khác nhau: tô màu tham lam không quay lui, tô màu chính xác bằng quay lui, tô màu theo từng màu, tô màu kết hợp lan truyền ràng buộc, và tô màu bằng tìm kiếm cục bộ. Mục này mô tả từng hướng đủ chi tiết để so sánh. Nhóm làm hướng nào là quyết định chưa chốt (xem 5.8.4 và mục 8).

Các số liệu thực nghiệm trong mục này do mình tự chạy bằng một đoạn script Python ngắn trên hai đề cụ thể. Chúng chỉ minh họa cơ chế, không phải benchmark.

#### 5.8.1. Sudoku trong lý thuyết đồ thị

**Đồ thị Sudoku.** Đồ thị có 81 đỉnh (một đỉnh cho mỗi ô) và 810 cạnh. Hai đỉnh được nối bằng một cạnh khi hai ô tương ứng cùng hàng, cùng cột hoặc cùng khối. Mỗi đỉnh có đúng 20 đỉnh kề (đã kiểm tra bằng script: mọi đỉnh có 20 đỉnh kề và tổng số cạnh là 810). Hai ô vừa cùng hàng vừa cùng khối, như R1C1 và R1C3, chỉ được nối bằng **một** cạnh, không phải hai.

**Nhóm đỉnh đôi một kề nhau (clique).** Một clique là một tập đỉnh mà hai đỉnh bất kỳ trong tập đều có cạnh nối. Chín ô của một hàng đôi một cùng hàng, nên chúng tạo thành một clique 9 đỉnh. Tương tự với mỗi cột và mỗi khối. Vậy đồ thị Sudoku có 27 clique 9 đỉnh.

**Số màu cần là 9.** Các đỉnh trong một clique phải có màu đôi một khác nhau, nên một clique 9 đỉnh cần đúng 9 màu. Vì vậy mọi phép tô hợp lệ cần ít nhất 9 màu, và 9 màu là đủ vì mọi đề Sudoku có lời giải đều có phép tô 9 màu. Số màu ít nhất đủ để tô hợp lệ một đồ thị gọi là **số sắc** của đồ thị; ở đây số sắc là 9.

#### Bài toán tô màu đồ thị cổ điển, nói chi tiết

Để thấy Sudoku giống và khác bài toán cổ điển ở đâu, trước hết cần nắm bài toán cổ điển. Phần này nói về đồ thị bất kỳ, chưa nói gì đến Sudoku.

**Định nghĩa.** Một đồ thị gồm một tập các **đỉnh** và một tập các **cạnh**, mỗi cạnh nối đúng hai đỉnh. Hai đỉnh được nối bằng một cạnh gọi là **kề nhau**. Một **phép tô màu hợp lệ** gán cho mỗi đỉnh một màu sao cho hai đỉnh kề nhau luôn có màu khác nhau. Phép tô **dùng k màu** nếu mọi màu được dùng đều nằm trong tập {1, 2, ..., k}. **Số sắc** của đồ thị là số màu nhỏ nhất mà một phép tô hợp lệ cần. Bài toán tô màu cổ điển có hai dạng:

- **Dạng tối ưu:** cho một đồ thị, tìm một phép tô hợp lệ dùng ít màu nhất, tức là dùng đúng số sắc màu.
- **Dạng quyết định:** cho một đồ thị và một số k, hỏi đồ thị có tô hợp lệ được bằng k màu hay không.

**Ba ví dụ nhỏ.** Bảng sau cho ba đồ thị, mỗi đồ thị kèm một phép tô hợp lệ ít màu nhất và lý do không thể ít hơn:

| Đồ thị | Đỉnh | Cạnh | Một phép tô hợp lệ ít màu nhất | Số sắc | Vì sao không thể dùng ít màu hơn |
| --- | --- | --- | --- | --- | --- |
| Tam giác | A, B, C | AB, BC, CA | A = 1, B = 2, C = 3 | 3 | Ba đỉnh đôi một kề nhau cần ba màu khác nhau. Thử 2 màu: nếu A = 1 và B = 2 thì C kề cả A lẫn B nên không còn màu nào |
| Đường 4 đỉnh | A, B, C, D | AB, BC, CD | A = 1, B = 2, C = 1, D = 2 | 2 | Có ít nhất một cạnh, nên hai đầu của cạnh cần hai màu khác nhau |
| Chu trình 5 đỉnh | A, B, C, D, E | AB, BC, CD, DE, EA | A = 1, B = 2, C = 1, D = 2, E = 3 | 3 | Dùng 2 màu thì các màu buộc phải xen kẽ A = 1, B = 2, C = 1, D = 2, và E kề cả D (màu 2) lẫn A (màu 1) nên không còn màu. Script kiểm tra cả 32 cách gán 2 màu cho 5 đỉnh đều vi phạm |

**Cận dưới và cận trên của số màu.**

- **Cận dưới từ clique.** Nếu đồ thị có một clique k đỉnh (k đỉnh đôi một kề nhau) thì cần ít nhất k màu, vì k đỉnh đó phải có k màu đôi một khác nhau. Tam giác là clique 3 đỉnh, nên cần ít nhất 3 màu. Với Sudoku, mỗi hàng, cột và khối là clique 9 đỉnh, nên cần ít nhất 9 màu.
- **Cận trên từ bậc lớn nhất.** Gọi Δ là số đỉnh kề lớn nhất của một đỉnh trong đồ thị. Thuật toán tham lam (mô tả bên dưới) theo thứ tự đỉnh bất kỳ luôn dùng không quá Δ + 1 màu. Lý do: khi tô một đỉnh, nó có không quá Δ đỉnh kề, nên không quá Δ màu bị cấm, và trong Δ + 1 màu còn ít nhất một màu dùng được. Cận này không phải lúc nào cũng chặt: tam giác có Δ = 2 và số sắc 3 = Δ + 1, chu trình 5 đỉnh cũng vậy, nhưng đường 4 đỉnh có Δ = 2 mà số sắc chỉ là 2. Với Sudoku, Δ = 20, nên tham lam theo thứ tự bất kỳ đảm bảo không quá 21 màu, trong khi bài toán cần đúng 9. Khoảng cách từ 21 xuống 9 là lý do tham lam đơn thuần không đủ cho Sudoku.

**Thuật toán tham lam và sự phụ thuộc vào thứ tự.** Thuật toán tham lam tô màu theo các bước: sắp các đỉnh theo một thứ tự; lần lượt với mỗi đỉnh, tìm các màu đang bị cấm (màu của các đỉnh kề đã tô), rồi tô đỉnh đó bằng màu nhỏ nhất không bị cấm. Kết quả phụ thuộc vào thứ tự các đỉnh. Ví dụ dùng đồ thị gồm 6 đỉnh a1, a2, a3, b1, b2, b3, trong đó ai nối với bj khi và chỉ khi i khác j. Đồ thị có 6 cạnh: a1–b2, a1–b3, a2–b1, a2–b3, a3–b1, a3–b2. Giữa hai đỉnh a không có cạnh và giữa hai đỉnh b cũng không, nên có thể tô mọi đỉnh a màu 1 và mọi đỉnh b màu 2; số sắc là 2.

*Thứ tự 1: a1, a2, a3, b1, b2, b3.*

| Bước | Đỉnh | Màu bị cấm | Màu được tô |
| --- | --- | --- | --- |
| 1 | a1 | không có | 1 |
| 2 | a2 | không có | 1 |
| 3 | a3 | không có | 1 |
| 4 | b1 | {1} | 2 |
| 5 | b2 | {1} | 2 |
| 6 | b3 | {1} | 2 |

Kết quả dùng 2 màu, đúng bằng số sắc.

*Thứ tự 2: a1, b1, a2, b2, a3, b3.*

| Bước | Đỉnh | Màu bị cấm | Màu được tô |
| --- | --- | --- | --- |
| 1 | a1 | không có | 1 |
| 2 | b1 | không có (b1 không kề a1) | 1 |
| 3 | a2 | {1} (kề b1) | 2 |
| 4 | b2 | {1} (kề a1) | 2 |
| 5 | a3 | {1, 2} (kề b1 và b2) | 3 |
| 6 | b3 | {1, 2} (kề a1 và a2) | 3 |

Kết quả dùng 3 màu, nhiều hơn số sắc, chỉ vì thứ tự khác.

**DSATUR chọn thứ tự động.** Thay vì sắp thứ tự trước, DSATUR chọn đỉnh kế tiếp **sau mỗi lần tô** dựa trên độ bão hòa (định nghĩa ở 5.8.2). Trên cùng đồ thị này (khi hòa thì chọn theo thứ tự a1, a2, a3, b1, b2, b3):

| Bước | Đỉnh được chọn | Độ bão hòa | Số đỉnh kề chưa tô | Màu bị cấm | Màu được tô |
| --- | --- | --- | --- | --- | --- |
| 1 | a1 | 0 | 2 | không có | 1 |
| 2 | b2 | 1 | 1 | {1} | 2 |
| 3 | a3 | 1 | 1 | {2} | 1 |
| 4 | b1 | 1 | 1 | {1} | 2 |
| 5 | a2 | 1 | 1 | {2} | 1 |
| 6 | b3 | 1 | 0 | {1} | 2 |

Kết quả dùng 2 màu, đúng bằng số sắc. DSATUR luôn cho đúng số sắc trên đồ thị hai phía (đồ thị có thể chia đỉnh thành hai nhóm sao cho mọi cạnh nối hai nhóm), trong đó có đồ thị trong ví dụ, theo tài liệu về DSATUR; trên đồ thị tổng quát nó chỉ là heuristic và không đảm bảo.

**Các họ thuật toán tô màu cổ điển.**

- **Tham lam theo thứ tự cho trước** (như trên). Có thể sắp thứ tự theo bậc giảm dần của đỉnh.
- **DSATUR** (Brélaz, 1979): chọn đỉnh động theo độ bão hòa, mô tả ở 5.8.2.
- **RLF, Recursive Largest First** (Leighton, 1979): tô từng màu một, mỗi màu là một tập đỉnh đôi một không kề nhau, mô tả ở hướng C của 5.8.3.
- **Thuật toán chính xác:** nhánh cận dựa trên DSATUR, thử các màu có thể cho một đỉnh và lùi khi hết cách.
- **Tìm kiếm cục bộ:** tabu, ủ mô phỏng, thuật toán di truyền, mô tả ở hướng E của 5.8.3.

**Độ khó của bài toán cổ điển.** Dạng quyết định với k = 2 giải nhanh: chỉ cần tô lần lượt các đỉnh xen kẽ hai màu và kiểm tra có mâu thuẫn không. Với k từ 3 trở lên, bài toán là NP-đầy-đủ (kết quả cổ điển của Karp năm 1972 cho dạng tổng quát, và của Garey, Johnson và Stockmeyer năm 1976 cho trường hợp k = 3; đây là kiến thức chung của mình, chưa đối chiếu nguồn trong phiên này). NP-đầy-đủ được giải thích ngay bên dưới ở đoạn "Độ khó" của Sudoku.

**Sudoku khác bài toán tô màu cổ điển ở các điểm sau:**

| | Bài toán tô màu đồ thị cổ điển | Sudoku |
| --- | --- | --- |
| Đồ thị | Đồ thị bất kỳ | Đồ thị Sudoku cố định, 81 đỉnh, 810 cạnh |
| Số màu | Chưa biết, phải tìm số màu ít nhất | Cố định là 9 |
| Đỉnh đã có màu từ đầu | Không có | Có: các ô cho sẵn, và màu của chúng không được đổi |
| Câu hỏi cần trả lời | Dùng ít nhất bao nhiêu màu, và tô thế nào | Có tô hợp lệ được các đỉnh còn lại bằng 9 màu hay không, và tô thế nào |

Bài toán của Sudoku có tên là **mở rộng phép tô màu dở dang** (precoloring extension): cho trước màu của một số đỉnh, hỏi có mở rộng được thành một phép tô hợp lệ cho toàn bộ đồ thị hay không.

**Độ khó.** Với bảng tổng quát n² × n² ô, bài toán hoàn thành một đề Sudoku là **NP-đầy-đủ** (Yato và Seta, 2003, dựa trên kết quả của Colbourn năm 1984 về hoàn thành hình vuông Latin riêng phần). Nghĩa là chưa biết thuật toán nào chạy nhanh trong mọi trường hợp xấu nhất khi bảng lớn dần. (Nguồn của hai kết quả NP-đầy-đủ này là các bài báo ở cuối mục; mình đọc được tóm tắt qua tìm kiếm, chưa đọc toàn văn.)

**Giải thích nhẹ: NP-đầy-đủ nghĩa là gì.** Các khái niệm dưới đây dùng cho **bài toán quyết định**, tức là bài toán có câu trả lời "có" hoặc "không", chẳng hạn "đề Sudoku này có lời giải không".

- **Thời gian đa thức.** Một thuật toán chạy trong thời gian đa thức nếu số bước của nó tăng không nhanh hơn một lũy thừa cố định của kích thước đầu vào (ví dụ tăng không quá n² hoặc n³ khi đầu vào có cỡ n). Các bài toán giải được bằng thuật toán như vậy thuộc lớp **P**.
- **Lớp NP.** Một bài toán thuộc **NP** nếu khi ai đó đưa ra một đáp án đề xuất thì ta kiểm tra đáp án đó đúng hay sai được trong thời gian đa thức. Chữ N trong NP là "không tất định" (nondeterministic), không có nghĩa là "không đa thức". Mọi bài toán thuộc P đều thuộc NP.
- **NP-đầy-đủ.** Một bài toán là NP-đầy-đủ nếu nó thuộc NP và **khó ít nhất bằng mọi bài toán khác trong NP**: nếu có người tìm được thuật toán đa thức cho một bài toán NP-đầy-đủ thì mọi bài toán trong NP đều giải được trong thời gian đa thức. Cách chứng minh thường dùng là biến đổi một bài toán NP-đầy-đủ đã biết thành bài toán mới trong thời gian đa thức; Yato và Seta làm đúng như vậy khi biến bài toán hoàn thành hình vuông Latin riêng phần thành Sudoku.
- **Câu hỏi chưa có lời đáp.** Chưa ai tìm được thuật toán đa thức cho bất kỳ bài toán NP-đầy-đủ nào, và cũng chưa ai chứng minh được rằng thuật toán như vậy không tồn tại. Đó là bài toán "P so với NP".

Bảng sau gắn các khái niệm này với Sudoku và tô màu đồ thị:

| Khái niệm | Với Sudoku 9 × 9 | Với tô màu đồ thị |
| --- | --- | --- |
| Kiểm tra một đáp án đề xuất (điều kiện để thuộc NP) | Cho một bảng đã điền kín, duyệt 810 cạnh và so sánh màu hai đầu: 810 phép so sánh. Số phép so sánh tăng theo số cạnh, là đa thức. | Cho một phép tô, duyệt mọi cạnh và so sánh màu hai đầu |
| Tìm đáp án | Nếu thử mọi cách điền 51 ô trống mà không xét luật thì có 9^51 ≈ 4,6 × 10^48 cách, một con số chỉ để thấy cỡ lớn, vì thuật toán thực tế không thử hết như vậy | Tìm phép tô dùng đúng k màu cho k từ 3 trở lên là NP-đầy-đủ |
| Câu trả lời "có/không" | Đề này có lời giải không | Đồ thị này có tô được bằng k màu không |

**Điều NP-đầy-đủ không có nghĩa.** NP-đầy-đủ nói về **trường hợp xấu nhất khi kích thước bài toán tăng dần**, không nói rằng mọi đề Sudoku 9 × 9 đều chậm. Bảng 9 × 9 cố định chỉ có hữu hạn trường hợp, và các solver nhanh giải một đề rất khó trong khoảng 77,5 micro giây (Tdoku, tập 376 đề khó nhất, theo mục 6.1). Ngược lại, cách quay lui đơn giản vẫn có thể rất chậm ngay trên bảng 9 × 9: ở 5.1, một đề 17 ô cho sẵn cần trung bình khoảng 22 triệu lần đoán. Vì vậy cách chọn thứ tự xét ô, chủ đề của đồ án, tạo ra khác biệt lớn.

#### 5.8.2. DSATUR: định nghĩa, ví dụ và thực nghiệm nhỏ

**Độ bão hòa.** DSATUR do Brélaz đề xuất năm 1979. **Độ bão hòa** (saturation degree) của một đỉnh chưa tô là số màu khác nhau đang xuất hiện ở các đỉnh kề đã được tô của nó. Trong Sudoku, đó là số chữ số khác nhau đã xuất hiện ở 20 ô liên quan của một ô, tức là số màu bị cấm:

> độ bão hòa của một ô = số màu bị cấm = 9 − số ứng viên của ô đó.

Ví dụ trên đề ở 5.1: 20 ô liên quan của R5C5 đã chứa các chữ số 1, 2, 3, 4, 6, 7, 8, 9 (tám chữ số khác nhau). Vậy độ bão hòa của R5C5 là 8, và ứng viên còn lại chỉ có {5}.

**Thuật toán DSATUR gốc (tham lam, không quay lui).** Sau khi tô xong các đỉnh cho sẵn, thuật toán lặp lại các bước sau cho đến khi mọi đỉnh có màu:

1. Trong các đỉnh chưa tô, chọn đỉnh có **độ bão hòa lớn nhất**.
2. Nếu có nhiều đỉnh cùng độ bão hòa lớn nhất, chọn đỉnh có **nhiều đỉnh kề chưa tô nhất** (tức là bậc lớn nhất trong đồ thị con chỉ gồm các đỉnh chưa tô).
3. Nếu vẫn còn hòa, chọn theo một thứ tự cố định (ví dụ chỉ số nhỏ nhất).
4. Tô đỉnh đã chọn bằng **màu nhỏ nhất** không trùng với màu của đỉnh kề nào.

(Bản DSATUR gốc của Brélaz cho bài toán tô màu cổ điển bắt đầu bằng việc tô đỉnh có bậc lớn nhất màu 1; với Sudoku, các đỉnh cho sẵn đã có màu nên bước đó không cần.)

**Ví dụ phá hòa trên đề ở 5.1.** Lúc bắt đầu có bốn đỉnh cùng độ bão hòa lớn nhất là 8:

| Đỉnh | Độ bão hòa | Số đỉnh kề chưa tô | Ứng viên |
| --- | --- | --- | --- |
| R5C5 | 8 | 10 | {5} |
| R7C6 | 8 | 11 | {7} |
| R7C9 | 8 | 11 | {4} |
| R8C8 | 8 | 11 | {3} |

Bước 2 của DSATUR chọn đỉnh có nhiều đỉnh kề chưa tô nhất, là 11. Có ba đỉnh hòa ở mức 11 (R7C6, R7C9, R8C8), nên bước 3 chọn đỉnh có chỉ số nhỏ nhất là R7C6. Cách chọn của 5.2, duyệt theo danh sách ô trống và chỉ đổi khi gặp ô có ít ứng viên hơn hẳn, chọn R5C5 vì nó xuất hiện trước trong danh sách. Cả hai cách đều chọn một ô có độ bão hòa 8; chúng chỉ khác nhau ở quy tắc phá hòa.

**Tám lần chọn đầu tiên của DSATUR trên đề này:**

| Lần chọn | Đỉnh | Độ bão hòa lúc chọn | Số đỉnh kề chưa tô | Ứng viên | Màu được tô |
| --- | --- | --- | --- | --- | --- |
| 1 | R7C6 | 8 | 11 | {7} | 7 |
| 2 | R8C8 | 8 | 11 | {3} | 3 |
| 3 | R8C7 | 8 | 11 | {6} | 6 |
| 4 | R5C5 | 8 | 10 | {5} | 5 |
| 5 | R6C4 | 8 | 11 | {9} | 9 |
| 6 | R4C4 | 8 | 10 | {7} | 7 |
| 7 | R5C2 | 8 | 10 | {2} | 2 |
| 8 | R5C8 | 8 | 8 | {9} | 9 |

Mỗi lần tô một đỉnh làm tăng độ bão hòa của các đỉnh kề của nó, nên các đỉnh mới đạt 8 xuất hiện liên tục (như R8C7 ở lần 3). Mọi lần chọn ở đây đều chỉ còn một màu hợp lệ, nên không có lần đoán nào.

**Vì sao DSATUR tham lam chưa đủ: chạy từng bước trên một đề khó.**

**Đề dùng để chạy.** Đề mẫu 17 ô cho sẵn trong bài viết của Tdoku, viết thành chuỗi 81 ký tự đọc từ trái sang phải, từ trên xuống dưới, dấu chấm là ô trống:

`5.....37....6..............7..54.....4......2...1..6...6..83........2.4...1......`

Đề dưới dạng bảng 9 × 9 (số đậm là ô cho sẵn, ô trống để trắng):

<table style="border-collapse:collapse;border:3px solid;margin:8px 0;background:transparent">
<tr><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em"></td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C1</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C2</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C3</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C4</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C5</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C6</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C7</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C8</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C9</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">2</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R9</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
</table>

Mình tìm lời giải của đề này bằng DSATUR **có quay lui** (script của mình), để có lời giải đúng đối chiếu. Lời giải tìm được, cũng đọc theo từng hàng, là `586294371173658429429371568712546983645839712938127654264783195357912846891465237`.

Lời giải dưới dạng bảng 9 × 9 (số đậm là ô cho sẵn, số xanh là ô cần tìm):

<table style="border-collapse:collapse;border:3px solid;margin:8px 0;background:transparent">
<tr><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em"></td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C1</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C2</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C3</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C4</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C5</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C6</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C7</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C8</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C9</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">6</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">4</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">1</span></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">1</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">7</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">3</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">5</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">4</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">9</span></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">4</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">3</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">7</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">1</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">5</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">6</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">8</span></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">1</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">6</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">3</span></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">6</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">5</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">3</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">7</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">1</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">2</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">3</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">7</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">5</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">4</span></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">4</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">7</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">1</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">5</span></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">3</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">5</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">7</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">1</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">6</span></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R9</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">4</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">6</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">5</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">3</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">7</span></td></tr>
</table>

**Quy tắc của DSATUR tham lam.** Ở mỗi bước: chọn ô trống có độ bão hòa lớn nhất; nếu hòa thì chọn ô có nhiều ô kề chưa điền nhất; nếu vẫn hòa thì chọn ô có chỉ số nhỏ nhất; rồi tô ô đó bằng **màu nhỏ nhất** còn hợp lệ. Thuật toán không bao giờ quay lại sửa một lần tô.

**Mười bước đầu tiên.** Bảng sau ghi từng bước. Cột "Có phải đoán không" là "có" khi ô còn từ hai màu hợp lệ trở lên, vì khi đó màu nhỏ nhất chỉ là một lựa chọn trong số nhiều lựa chọn. Cột cuối cho biết màu của ô đó trong lời giải đúng:

| Bước | Ô | Độ bão hòa | Số ô kề chưa điền | Màu hợp lệ | Có phải đoán không | Màu được tô (nhỏ nhất) | Màu trong lời giải đúng |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | R8C4 | 7 | 13 | {7, 9} | **có** | 7 | **9** (sai) |
| 2 | R7C4 | 7 | 12 | {4, 9} | có | 4 | 7 |
| 3 | R9C4 | 8 | 11 | {9} | không | 9 | 4 |
| 4 | R7C1 | 7 | 13 | {2, 9} | có | 2 | 2 |
| 5 | R9C6 | 7 | 13 | {5, 6} | có | 5 | 5 |
| 6 | R9C5 | 8 | 11 | {6} | không | 6 | 6 |
| 7 | R8C5 | 8 | 10 | {1} | không | 1 | 1 |
| 8 | R1C5 | 7 | 12 | {2, 9} | có | 2 | 9 |
| 9 | R1C4 | 8 | 10 | {8} | không | 8 | 2 |
| 10 | R3C4 | 8 | 12 | {3} | không | 3 | 3 |
| 11 | R5C4 | 9 | 9 | không còn màu nào | | không tô được | |

**Lỗi nằm ở bước 1, nhưng chỉ lộ ra ở bước 11.**

- **Bước 1 là chỗ sai đầu tiên.** Ô R8C4 còn hai màu hợp lệ là 7 và 9. Thuật toán tham lam tô màu nhỏ nhất là 7. Lời giải đúng cần 9. Tại bước này thuật toán không có thông tin nào để biết 7 là sai, vì cả hai màu đều chưa vi phạm gì.
- **Từ bước 2 trở đi, bảng đã trái với lời giải đúng.** Chữ số 7 đặt nhầm ở R8C4 làm thay đổi các ứng viên của các ô khác trong cột 4, hàng 8 và khối 8. Vì vậy các bước sau được chọn trên một trạng thái sai. Ở các bước 2, 3, 8, 9 màu được tô cũng khác lời giải đúng; đó là hệ quả của bước 1 chứ không phải các sai sót độc lập. Các bước 4, 5, 6, 7 và 10 tình cờ trùng lời giải đúng.
- **Bước 11, ô R5C4 hết màu.** Lúc này R5C4 có độ bão hòa 9, nghĩa là cả chín chữ số đều đã xuất hiện ở 20 ô liên quan của nó, nên không còn màu nào. Đó là ngõ cụt theo dấu hiệu 1 ở 5.0.

**Trạng thái của bảng tại bước 11.** Bảng gồm 17 ô cho sẵn (số đen đậm) cộng 10 ô vừa được tô ở các bước 1 đến 10 (số xanh). Ô nền đỏ là R8C4, lần tô sai ở bước 1 (chữ số 7, lời giải đúng là 9). Ô nền vàng có dấu `?` là R5C4, ô không còn màu nào. Các ô trống để trắng:

<table style="border-collapse:collapse;border:3px solid;margin:8px 0;background:transparent">
<tr><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em"></td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C1</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C2</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C3</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C4</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C5</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C6</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C7</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C8</td><td style="border:none;padding:0;background:transparent;color:gray;font-size:.75em;text-align:center;height:1.6em">C9</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">8</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold"><span style="color:#4dabf7">3</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R5</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold;background:rgba(255,212,59,0.45)">?</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">2</td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid;font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-bottom:3px solid"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R7</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">2</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">6</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">4</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">3</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R8</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold;background:rgba(255,107,107,0.25)"><span style="color:#ff6b6b">7</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">1</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">2</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold">4</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
<tr><td style="border:none;padding:0 6px 0 0;background:transparent;color:gray;font-size:.75em;text-align:right">R9</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold">1</td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">9</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);font-weight:bold"><span style="color:#4dabf7">6</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55);border-right:3px solid;font-weight:bold"><span style="color:#4dabf7">5</span></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td><td style="padding:0;width:2.2em;height:2.2em;text-align:center;vertical-align:middle;background:transparent;font:1.05em Consolas,'Cascadia Mono',monospace;border:1px solid rgba(128,128,128,0.55)"></td></tr>
</table>

**Vì sao R5C4 không còn chữ số nào.** Bảng sau cho biết mỗi chữ số từ 1 đến 9 bị chặn bởi ô nào trong 20 ô liên quan của R5C4:

| Chữ số | Bị chặn bởi ô | Nhóm chung với R5C4 |
| --- | --- | --- |
| 1 | R6C4 | Cột 4 và khối 5 |
| 2 | R5C9 | Hàng 5 |
| 3 | R3C4 | Cột 4 |
| 4 | R4C5, R5C2, R7C4 | Khối 5 (R4C5), hàng 5 (R5C2), cột 4 (R7C4) |
| 5 | R4C4 | Cột 4 và khối 5 |
| 6 | R2C4 | Cột 4 |
| 7 | R8C4 | Cột 4 |
| 8 | R1C4 | Cột 4 |
| 9 | R9C4 | Cột 4 |

Cột 4 đã có tám chữ số (1, 3, 4, 5, 6, 7, 8, 9), và R5C4 là ô trống cuối cùng của cột, nên chữ số duy nhất cột còn thiếu là 2. Nhưng hàng 5 đã có chữ số 2 ở R5C9. Vậy chữ số 2 cũng bị chặn, và R5C4 không còn chữ số hợp lệ nào. Chữ số 7 chặn ở R8C4 là chính chữ số được tô nhầm ở bước 1.

**Vì sao tham lam không sửa được.** Khoảng cách giữa chỗ sai (bước 1) và chỗ phát hiện (bước 11) là 10 lần tô. Thuật toán tham lam không có cơ chế quay lại bước 1 để thử màu 9, nên chỉ có thể dừng và báo thất bại. DSATUR có quay lui xử lý đúng chỗ này: khi gặp ngõ cụt ở bước 11, nó lùi về lần tô gần nhất còn màu chưa thử, là bước 8 (R1C5, còn màu 9), thử màu đó, và nếu lại gặp ngõ cụt thì lùi dần về các lần tô cũ hơn còn màu chưa thử (các bước 5, 4, 2 và 1 đều còn một màu chưa thử), cho đến khi đổi đúng bước 1. Giữa chừng, các màu khác nhau ở những bước đó có thể làm xuất hiện thêm những lần đoán mới, nên thứ tự lùi thực tế dài hơn danh sách này. Trên đề này, DSATUR có quay lui cần 45.754 lần điền thử để tìm ra lời giải (bảng thực nghiệm bên dưới).

**Khi nào tham lam thành công.** Tham lam thành công khi mọi lần tô đều chỉ có một màu hợp lệ, vì khi đó không có lựa chọn nào để chọn sai. Trên đề ở 5.1 (30 ô cho sẵn), cả 51 bước đều chỉ có một màu hợp lệ, nên DSATUR tham lam tô xong mà không thất bại. Trên đề mẫu 17 ô này, năm trong mười bước đầu có từ hai màu hợp lệ trở lên (bước 1, 2, 4, 5, 8), và chỉ cần một lựa chọn trong số đó sai là thất bại.

**DSATUR chính xác (có quay lui).** Để luôn tìm ra lời giải nếu có, ta thay bước 4 bằng việc thử **lần lượt mọi màu hợp lệ** của đỉnh đã chọn: tô màu đó, tiếp tục đệ quy, và nếu gặp ngõ cụt thì lùi để thử màu kế tiếp (mã giả đã ghi ở 5.2). Trong lý thuyết tô màu đồ thị tổng quát, thuật toán chính xác kiểu này là thuật toán nhánh cận dựa trên DSATUR; với Sudoku, số màu cố định là 9 nên mỗi nhánh chỉ là một ứng viên của đỉnh.

**Thực nghiệm nhỏ.** Bảng sau so sánh ba cách chọn đỉnh trên hai đề. "Số lần điền thử" là số lần thuật toán đặt một chữ số vào một ô. "Số lần đoán" đếm các lần đặt ở ô có từ hai ứng viên trở lên. "Số ngõ cụt" là số lần gặp ô không còn ứng viên. Mọi cách giải đều dừng khi tìm ra lời giải đầu tiên, và có giới hạn 3.000.000 lần điền thử.

| Đề | Cách chọn ô | Số lần điền thử | Số lần đoán | Số ngõ cụt | Kết quả |
| --- | --- | --- | --- | --- | --- |
| Đề ở 5.1 (30 ô cho sẵn) | Thứ tự cố định (5.1) | 4.208 | 2.330 | 1.246 | Giải được |
| Đề ở 5.1 | Ít ứng viên nhất (5.2) | 51 | 0 | 0 | Giải được |
| Đề ở 5.1 | DSATUR (phá hòa theo đỉnh kề chưa tô) | 51 | 0 | 0 | Giải được |
| Đề mẫu 17 ô của Tdoku | Thứ tự cố định (5.1) | 3.000.001 (dừng ở giới hạn) | 1.775.271 | 1.029.849 | Chưa giải được khi dừng |
| Đề mẫu 17 ô | Ít ứng viên nhất (5.2) | 83.425 | 23.667 | 11.831 | Giải được |
| Đề mẫu 17 ô | DSATUR | 45.754 | 13.270 | 6.632 | Giải được |

Có ba điều rút ra từ bảng, kèm giới hạn của chúng:

- Việc chọn ô có ảnh hưởng rất lớn: trên đề mẫu 17 ô, cách thứ tự cố định không giải được trong 3 triệu lần điền thử, còn hai cách chọn thông minh giải được trong vài chục nghìn.
- Trên đề mẫu 17 ô, DSATUR dùng ít hơn cách "ít ứng viên nhất" khoảng 45% số lần điền thử (45.754 so với 83.425). Đây là một đề duy nhất, và 5.2 phá hòa theo vị trí trong danh sách, nên kết quả này chưa đủ để kết luận cách phá hòa của DSATUR luôn tốt hơn; cần chạy trên tập đề nhiều mức khó.
- Bảng đếm số lần điền thử, **không đo thời gian**. Phá hòa theo đỉnh kề chưa tô tốn thêm công tính ở mỗi bước, nên ít bước hơn chưa chắc nhanh hơn; điều này cần đo trên engine C++ của nhóm khi có.

#### 5.8.3. Các hướng làm khác nhau

##### Hướng A: quay lui chính xác với DSATUR

Đây là hướng đã mô tả ở 5.2 và 5.8.2: chọn đỉnh theo độ bão hòa, thử lần lượt các màu hợp lệ, lùi khi gặp ngõ cụt. Hướng này luôn tìm ra lời giải nếu có, và chứng minh được đề vô nghiệm khi đã thử hết các nhánh. Hướng này khớp với kế hoạch ban đầu: so sánh quay lui thông thường (5.1) với quay lui theo DSATUR.

##### Hướng B: tô màu tham lam, không quay lui

Chọn đỉnh theo DSATUR (hoặc theo một thứ tự cố định) rồi tô màu nhỏ nhất hợp lệ, không bao giờ quay lại. Hướng này rất nhanh và rất ngắn để cài đặt, nhưng không đảm bảo tìm ra lời giải: ở 5.8.2 nó thành công trên đề 30 ô và thất bại trên đề mẫu 17 ô. Giá trị của hướng này với đồ án là làm **mốc so sánh**, cho thấy vì sao phải có quay lui.

##### Hướng C: tô màu theo từng màu (kiểu RLF)

Hai hướng ở trên chọn một đỉnh rồi chọn màu cho nó. Hướng C làm ngược lại: **chọn một màu rồi chọn tất cả các đỉnh nhận màu đó**. Ý tưởng này lấy từ thuật toán RLF (Recursive Largest First, Leighton 1979), vốn xây dựng lần lượt các **tập độc lập** (tập đỉnh đôi một không kề nhau), mỗi tập là một màu.

Với Sudoku, màu d là chữ số d. Chữ số d phải xuất hiện đúng một lần trong mỗi hàng, mỗi cột và mỗi khối, nên tập đỉnh màu d có đúng 9 đỉnh, không hai đỉnh nào cùng hàng, cùng cột hoặc cùng khối. Các bước là:

1. Chọn một chữ số d.
2. Xác định các ô đã cho sẵn chữ số d: chúng đã chiếm một số hàng, cột và khối.
3. Chọn nốt các ô trống còn lại cho chữ số d, mỗi hàng, mỗi cột và mỗi khối còn thiếu đúng một ô.
4. Chuyển sang chữ số kế tiếp, và lùi nếu một chữ số không còn cách đặt hợp lệ.

Ví dụ trên đề ở 5.1: chữ số 5 đã cho sẵn ở ba ô R1C1, R2C6 và R8C9. Ba ô này chiếm các hàng 1, 2, 8, các cột 1, 6, 9 và các khối 1, 2, 9. Cần chọn thêm 6 ô trống nằm ở các hàng 3, 4, 5, 6, 7, 9, các cột 2, 3, 4, 5, 7, 8 và các khối 3, 4, 5, 6, 7, 8, mỗi hàng, mỗi cột và mỗi khối đúng một ô. Hướng này không dùng được độ bão hòa, và việc chọn 6 ô thỏa cả ba điều kiện trên có thể có nhiều cách. (Mô tả RLF ở đây là kiến thức chung của mình về thuật toán; mình chưa đối chiếu với bài báo gốc.)

##### Hướng D: tô màu kết hợp lan truyền ràng buộc

Hướng này vẫn dùng DSATUR để chọn đỉnh, nhưng **sau mỗi lần tô thì suy luận thêm** trước khi đoán, đúng như các luật ở 5.3 và 5.4. Bằng ngôn ngữ của tô màu đồ thị:

- **Luật 1 (ô chỉ còn một ứng viên, 5.3):** sau khi tô một đỉnh, màu đó bị loại khỏi tập màu còn dùng được của 20 đỉnh kề. Nếu một đỉnh chỉ còn đúng một màu thì tô nó luôn. Trong bài toán thỏa mãn ràng buộc, thao tác này gọi là kiểm tra tiến (forward checking).
- **Luật 2 (chữ số chỉ còn một chỗ trong nhóm, 5.3):** một clique 9 đỉnh phải dùng đủ 9 màu khác nhau. Nếu màu d chỉ còn dùng được ở đúng một đỉnh của clique thì đỉnh đó phải nhận màu d.
- **Ứng viên bị khóa (5.4):** kết hợp thông tin của hai clique cắt nhau (một hàng và một khối).

Hướng này mạnh hơn hướng A rất nhiều vì giảm số lần đoán. Nó cũng là cách các solver nhanh ở mục 6 làm, chỉ khác ở cách biểu diễn dữ liệu. Với đề tài, hướng D chuyển trọng tâm từ "chọn đỉnh nào" sang "suy luận gì", nên cần quyết định có đưa vào phạm vi hay không.

##### Hướng E: tìm kiếm cục bộ với số màu cố định là 9

Hướng này không quay lui. Nó bắt đầu từ một phép tô **không hợp lệ** rồi sửa dần cho đến khi hợp lệ. Các bước là:

1. **Tô ban đầu:** giữ nguyên màu của các đỉnh cho sẵn, tô các đỉnh còn lại ngẫu nhiên (có thể ép mỗi khối đủ 9 chữ số để giảm số trường hợp).
2. **Hàm mục tiêu:** số cạnh có hai đầu cùng màu, tính trên cả 810 cạnh. Phép tô hợp lệ khi và chỉ khi giá trị này bằng 0. Đây chính là phép kiểm tra "duyệt 810 cạnh" của bộ kiểm tra lời giải ở kế hoạch ban đầu.
3. **Bước đi:** chọn một đỉnh không cho sẵn đang nằm trên một cạnh xung đột, rồi đổi màu của nó (hoặc hoán đổi màu của hai đỉnh cùng khối), chọn bước làm hàm mục tiêu giảm nhiều nhất.
4. **Thoát khỏi điểm kẹt:** nếu không còn bước nào làm giảm hàm mục tiêu, tìm kiếm tabu cấm đảo ngược các bước vừa làm trong một số bước nhất định; ủ mô phỏng thì chấp nhận bước làm tăng hàm mục tiêu với xác suất giảm dần theo thời gian.

Ví dụ đếm xung đột, trên lời giải đúng của đề ở 5.1: giá trị hàm mục tiêu bằng 0. Nếu đổi chữ số ở R1C3 từ 4 thành 5, hàm mục tiêu thành 2, vì có hai cạnh có hai đầu cùng màu 5:

| Cạnh xung đột | Màu của hai đầu | Lý do |
| --- | --- | --- |
| R1C1 – R1C3 | 5 | Cùng hàng 1 (và cùng khối 1); R1C1 đã cho sẵn chữ số 5 |
| R1C3 – R9C3 | 5 | Cùng cột 3; R9C3 trong lời giải đúng là chữ số 5 |

Hướng này khác về bản chất với các hướng trên: nó **không đảm bảo** tìm ra lời giải dù lời giải tồn tại, không chứng minh được đề vô nghiệm hay có nghiệm duy nhất, và kết quả phụ thuộc vào ngẫu nhiên nên cần chạy nhiều lần. Bù lại nó dùng chính khái niệm "cạnh xung đột" của lý thuyết đồ thị. Các phương pháp tìm kiếm cục bộ như ủ mô phỏng và tabu là những phương pháp tô màu đồ thị bằng metaheuristic đầu tiên, xuất hiện từ những năm 1980.

##### Hướng F: chuyển sang mô hình khác

Biến tô màu thành bài toán quy hoạch tuyến tính nguyên (ILP) hoặc SAT: mỗi cặp (đỉnh v, màu c) là một biến 0/1 (81 × 9 = 729 biến), mỗi đỉnh có đúng một màu, và với mỗi cạnh (u, v) và mỗi màu c thì "u và v không cùng nhận màu c" (810 × 9 = 7.290 ràng buộc cạnh). Sau đó giao cho bộ giải tổng quát. Hướng này gần với 5.6 hơn là với tô màu đồ thị, và việc chạy cũng không thể hiện thuật toán tô màu của nhóm, nên ít phù hợp với đề tài.

##### Bảng tóm tắt các hướng

| Hướng | Đảm bảo tìm ra lời giải nếu có | Chứng minh được đề vô nghiệm | Có quay lui | Ghi chú cho đồ án |
| --- | --- | --- | --- | --- |
| A. Quay lui DSATUR | Có | Có | Có | Hướng chính theo kế hoạch ban đầu |
| B. Tham lam không quay lui | Không | Không | Không | Làm mốc so sánh, rất rẻ để cài |
| C. Theo từng màu (RLF) | Có, nếu thêm quay lui | Có, nếu thêm quay lui | Cần | Cách nhìn khác, nhưng không dùng độ bão hòa |
| D. DSATUR + lan truyền ràng buộc | Có | Có | Có | Mạnh nhất, nhưng chuyển trọng tâm sang suy luận |
| E. Tìm kiếm cục bộ (tabu, ủ mô phỏng) | Không | Không | Không | Dùng khái niệm cạnh xung đột; kết quả ngẫu nhiên |
| F. ILP hoặc SAT | Có | Có | Do bộ giải | Ít gắn với tô màu đồ thị |

#### 5.8.4. Quyết định và nhận định cho đồ án

- **Quyết định của Phúc (2026-10-07): làm theo hướng A và hướng B.** Hướng A là quay lui chính xác với DSATUR, hướng B là tô màu tham lam không quay lui làm mốc so sánh. Các hướng C, D, E, F chưa được chọn, nên hiện nằm ngoài phạm vi và có thể xem lại sau.
- Hướng A gần như chắc chắn nằm trong phạm vi, vì kế hoạch ban đầu đã nêu so sánh quay lui thông thường với quay lui DSATUR.
- Hướng B tốn rất ít công và giúp báo cáo giải thích vì sao phải quay lui, nên có thể là phần thêm rẻ.
- Hướng D và hướng E làm tăng đáng kể khối lượng; hướng D thiên về suy luận và hiệu năng, hướng E thiên về lý thuyết đồ thị và so sánh thuật toán ngẫu nhiên. Phúc cần chọn có đưa hướng nào vào hay không.
- Hướng C và F ít phù hợp với đề tài hơn.
- Quyết định này gắn với trọng số chấm (chưa biết, xem mục 2).

**Nguồn tham khảo cho mục 5.8** (mình chỉ đọc được tóm tắt qua tìm kiếm, chưa đọc toàn văn): [DSatur trên Wikipedia](https://en.wikipedia.org/wiki/DSatur); [Yato và Seta, "Complexity and completeness of finding another solution and its application to puzzles"](https://global.ieice.org/en_transactions/fundamentals/10.1587/e86-a_5_1052/_p); [bài báo tiếng Bồ Đào Nha về mô hình hóa, NP-đầy-đủ và thuật toán cho Sudoku](https://sol.sbc.org.br/index.php/ctic/article/view/10020); [bài báo ERCEMAPI về SaturBFS, kết hợp tìm kiếm theo chiều rộng và DSATUR cho Sudoku](https://sol.sbc.org.br/index.php/ercemapi/article/download/17910/17744); [đồ án KTH 2012 "Sudoku Solvers" so sánh cách giải theo luật, ủ mô phỏng và tìm kiếm](https://www.csc.kth.se/utbildning/kandidatexjobb/datateknik/2012/sammanfattning/Nilsson+Noteberg-eng.html).
