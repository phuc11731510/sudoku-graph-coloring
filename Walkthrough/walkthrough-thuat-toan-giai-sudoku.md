# Các thuật toán giải Sudoku

<!-- markdownlint-disable MD033 MD040 MD034 MD010 MD036 MD013 -->

Sudoku là trò chơi điền chữ số vào một bảng 9 × 9 sao cho mỗi hàng, mỗi cột và mỗi khối 3 × 3 chứa đủ các chữ số từ 1 đến 9 đúng một lần. Một số ô được cho sẵn chữ số; nhiệm vụ là điền các ô còn lại. Bài viết này mô tả các thuật toán để máy tính giải bài toán đó, đi từ cách đơn giản nhất đến các kỹ thuật suy luận của người chơi, rồi trình bày bài toán dưới góc nhìn tô màu đồ thị.

Các bộ giải nhanh nhất hiện nay đều **chính xác và tất định**: chúng tìm kiếm theo chiều sâu, kết hợp với suy luận để loại bớt khả năng sai. Chúng khác nhau chủ yếu ở hai điểm: **cách biểu diễn dữ liệu** (thường bằng số nhị phân) và **bộ suy luận** dùng ở mỗi bước. Các phần của bài viết xây tiếp lên nhau, nên nên đọc theo thứ tự.

**Mục lục**

1. Thuật ngữ và quy ước
2. Quay lui thuần với số nhị phân
3. Chọn ô ít ứng viên nhất (MRV)
4. Lan truyền ràng buộc
5. Ứng viên bị khóa
6. Kỹ thuật của người chơi
7. Tô màu đồ thị
8. Tài liệu tham khảo và phạm vi của bài viết

---

## 1. Thuật ngữ và quy ước

### 1.1. Bảng, ô, nhóm

**Ô, ô cho sẵn và ô trống.** Bảng Sudoku gồm 81 ô, xếp thành 9 hàng và 9 cột. Mỗi ô chứa tối đa một chữ số từ 1 đến 9. Khi đề bài được đưa ra, một số ô đã có chữ số; đó là các **ô cho sẵn**, và chữ số trong chúng không bao giờ đổi. Các ô còn lại là **ô trống**, và nhiệm vụ của thuật toán là tìm chữ số phù hợp cho từng ô trống.

**Ký hiệu ô.** Bài viết gọi ô ở hàng r, cột c là **RrCc**, đếm từ 1. Ví dụ R1C3 là ô ở hàng 1, cột 3.

**Nhóm.** Một nhóm là tập 9 ô nằm trong cùng một hàng, hoặc cùng một cột, hoặc cùng một khối 3 × 3. Bảng có 9 hàng, 9 cột và 9 khối, nên có 9 + 9 + 9 = **27 nhóm**. Luật của Sudoku nói rằng mỗi nhóm phải chứa mỗi chữ số từ 1 đến 9 đúng một lần.

**Ô nhìn thấy nhau.** Hai ô nằm chung ít nhất một nhóm thì "nhìn thấy" nhau. Mỗi ô nhìn thấy đúng **20 ô khác** (8 ô cùng hàng, 8 ô cùng cột và 4 ô còn lại cùng khối).

**Khối ba ô.** Khối ba ô là ba ô nằm liền nhau trong cùng một khối 3 × 3 và cùng một hàng (hoặc cùng một cột). Mỗi khối có 3 khối ba ô nằm ngang và 3 khối ba ô nằm dọc, nên bảng có 9 × 6 = **54 khối ba ô**. Khái niệm này cần cho phần 5.

### 1.2. Ứng viên, điền, suy luận, đoán

**Ứng viên của một ô.** Một chữ số là ứng viên của một ô trống khi nó chưa xuất hiện ở bất kỳ ô nào trong 20 ô nhìn thấy ô đó. Nói cách khác, ứng viên là chữ số mà nếu điền vào ô thì chưa vi phạm luật ở thời điểm hiện tại. Ví dụ, nếu hàng của một ô đã có các chữ số 1, 2, 3, cột của nó đã có 4, 5 và khối của nó đã có 6, thì ứng viên của ô đó chỉ còn {7, 8, 9}. Ứng viên thay đổi trong lúc giải: mỗi khi một ô khác được điền, chữ số đó bị loại khỏi ứng viên của 20 ô nhìn thấy ô vừa điền.

**Điền một ô** nghĩa là ghi một chữ số vào một ô trống và cập nhật ứng viên của các ô liên quan.

**Suy luận** là việc điền một ô, hoặc loại một ứng viên khỏi một ô, bằng một lập luận chắc chắn đúng với mọi lời giải có thể có của đề bài. Vì lập luận chắc chắn đúng nên suy luận không bao giờ phải sửa lại sau này và không cần thử.

**Đoán** là việc chọn một ô trống và thử điền một trong các ứng viên của nó mà không biết chữ số đó có đúng hay không. Thuật toán phải đoán khi không còn suy luận nào làm được mà bảng vẫn còn ô trống. Một lần đoán có thể sai, và phải có cách phát hiện cũng như sửa nếu nó sai.

### 1.3. Ngõ cụt và lùi

**Ngõ cụt** là trạng thái hiện tại của bảng mà không thể điền các ô trống còn lại để được một lời giải hợp lệ. "Trạng thái hiện tại" gồm ba thứ cộng lại: các ô cho sẵn, các chữ số đã đoán và các chữ số đã suy ra từ hai thứ đó. Ngõ cụt là tính chất của **trạng thái hiện tại**, không phải tính chất của đề bài: đề vẫn có thể có lời giải, ngõ cụt chỉ cho biết rằng với những lần đoán đã chọn thì không đi tiếp tới lời giải được.

Thuật toán nhận ra ngõ cụt bằng một trong hai dấu hiệu:

| Dấu hiệu | Câu hỏi kiểm tra |
| --- | --- |
| 1. Ô trống không còn ứng viên | Có ô trống nào mà cả chín chữ số đều đã xuất hiện ở 20 ô nhìn thấy nó không? |
| 2. Nhóm thiếu chỗ cho một chữ số | Có nhóm nào mà một chữ số chưa xuất hiện trong nhóm lại không còn là ứng viên của ô trống nào trong nhóm không? |

**Ví dụ về dấu hiệu 1.** R1C1 và R1C9 đều là ô trống và cùng nằm trong hàng 1. Giả sử ứng viên của R1C1 là {9} và của R1C9 là {6, 9}. Nếu thuật toán đoán 9 cho R1C9 thì chữ số 9 bị loại khỏi ứng viên của R1C1 (cùng hàng), và R1C1 hết ứng viên: ngõ cụt. Thuật toán lùi, xóa chữ số 9 khỏi R1C9 và thử chữ số 6, lần này không gặp ngõ cụt. Đề bài không sai; chữ số 9 chỉ là một lựa chọn sai.

**Ví dụ về dấu hiệu 2.** Hàng 1 còn ba ô trống R1C1, R1C2, R1C3 và ba chữ số còn thiếu là 3, 5, 8. Giả sử ứng viên của cả ba ô đều là {3, 8}. Nhìn từng ô thì mỗi ô vẫn còn ứng viên, nên dấu hiệu 1 chưa xuất hiện. Nhưng chữ số 5 không còn ô nào trong hàng để đặt: hàng 1 cần một chữ số 5 mà không ô nào chứa được, nên đây là ngõ cụt. Hai dấu hiệu mô tả cùng một sự thật, chỉ khác thời điểm phát hiện. Thuật toán chỉ kiểm tra dấu hiệu 1 vẫn phát hiện ra ngõ cụt ở ví dụ này, nhưng muộn hơn: nó phải điền thử một vài ô rồi mới có ô hết ứng viên. Thuật toán kiểm tra cả dấu hiệu 2 phát hiện ngay từ đầu, nên cắt được nhánh sai sớm hơn.

**Vì sao gặp ngõ cụt không có nghĩa là đề sai.** Nếu trạng thái hiện tại phù hợp với một lời giải nào đó thì nó không thể là ngõ cụt, vì chính lời giải đó là một cách hoàn thành. Vậy ngõ cụt nghĩa là trạng thái hiện tại không phù hợp với bất kỳ lời giải nào. Trạng thái có ba thành phần, và chỉ một trong ba có thể là nguồn gốc của sai sót:

| Thành phần | Có thể gây ngõ cụt không? | Lý do |
| --- | --- | --- |
| Ô cho sẵn | Không (khi đề có lời giải) | Là dữ liệu của đề, có mặt trong mọi lời giải |
| Chữ số suy luận | Không tự gây ra | Suy luận chỉ rút ra hệ quả chắc chắn; nó chỉ sai khi một lần đoán trước nó sai |
| Chữ số đoán | **Có** | Là lựa chọn chưa chắc chắn, có thể sai |

Do đó, khi gặp ngõ cụt, nguyên nhân duy nhất còn lại là **ít nhất một lần đoán đã chọn sai**, và việc cần làm là lùi để đổi lần đoán đó. Với đề hợp lệ (có đúng một lời giải), ngõ cụt xảy ra rất nhiều lần trong quá trình giải, và lần nào cũng do một lần đoán sai.

**Khi nào ngõ cụt cho thấy đề vô nghiệm.** Chỉ trong hai trường hợp:

| Tình huống khi gặp ngõ cụt | Kết luận | Thuật toán làm gì |
| --- | --- | --- |
| Còn ít nhất một lần đoán có ô chưa thử hết ứng viên | Một lần đoán đã sai; chưa kết luận gì về đề | Lùi |
| Chưa có lần đoán nào mà đã gặp ngõ cụt | Đề vô nghiệm | Dừng và báo vô nghiệm |
| Đã thử hết mọi ứng viên của lần đoán đầu tiên | Đề vô nghiệm | Dừng và báo vô nghiệm |

Ví dụ trường hợp thứ hai: hàng 1 có các ô cho sẵn 1, 2, 3, 4, 9 (ở C2, C3, C4, C5, C9); cột 1 có 5, 6, 7 (ở R4, R5, R6); và khối đầu tiên có thêm 8 ở R2C2. Ô R1C1 bị cấm đủ chín chữ số {1, 2, 3, 4, 5, 6, 7, 8, 9}, nên hết ứng viên ngay khi đọc đề, trước khi đoán bất cứ thứ gì: đề này vô nghiệm.

**Lùi** là việc thuật toán làm ngay khi gặp ngõ cụt, nhằm quay về lần đoán gần nhất còn chữ số chưa thử và thử chữ số tiếp theo. Cụ thể:

1. Tìm lần đoán gần nhất mà ô được đoán còn ít nhất một ứng viên chưa thử.
2. Xóa mọi thứ đã điền kể từ lần đoán đó, gồm cả chữ số đã đoán và mọi chữ số điền sau (kể cả điền bằng suy luận, vì chúng chỉ đúng nếu lần đoán đó đúng). Trả ứng viên của các ô về đúng trạng thái trước khi đoán.
3. Ở ô đó, thử ứng viên kế tiếp chưa thử.
4. Nếu ô đó đã hết ứng viên để thử thì lần đoán đó thất bại hoàn toàn, và thuật toán lùi tiếp về lần đoán trước nó.
5. Nếu lùi đến mức không còn lần đoán nào, thuật toán đã thử hết mọi khả năng: đề vô nghiệm.

Ví dụ: ô A có ứng viên {3, 7}. Thuật toán đoán A = 3, điền thêm B = 1 và C = 4, rồi gặp một ô D không còn ứng viên. Khi lùi, B và C bị xóa, A trở về trống với ứng viên chưa thử là {7}, rồi thuật toán thử A = 7. Chữ số 3 không còn được thử lại ở A trong nhánh này vì đã biết nó dẫn tới ngõ cụt.

### 1.4. Lùi là tìm kiếm theo chiều sâu

Quá trình trên là **quay lui**, một dạng **tìm kiếm theo chiều sâu (DFS)** trên cây các lần đoán. Nó có ba đặc điểm:

- Thuật toán đi theo **một nhánh duy nhất** (một chuỗi lần đoán) cho đến khi gặp ngõ cụt hoặc tìm được lời giải.
- Khi gặp ngõ cụt, nó quay về **lần đoán gần nhất còn chữ số chưa thử**, và bảng được trả về đúng trạng thái trước lần đoán đó.
- Nó xét các nhánh theo thứ tự và không bỏ sót nhánh nào, nên đảm bảo tìm ra lời giải nếu có và chứng minh được đề vô nghiệm khi đã thử hết các nhánh.

**Lùi về lần đoán gần nhất, dù lỗi nằm ở lần đoán xa hơn.** Ô A có ứng viên {3, 7}, ô B có ứng viên {1, 4}. Giả sử lời giải thật cần A = 7 nhưng thuật toán chưa biết.

| Bước | Thuật toán làm gì | Kết quả |
| --- | --- | --- |
| 1 | Đoán A = 3 (sai, nhưng chưa biết) | Chưa có ngõ cụt |
| 2 | Đoán B = 1 | Ngõ cụt. Nguyên nhân thật là A = 3, không phải B = 1 |
| 3 | Lùi về B, thử B = 4 | Ngõ cụt, vì A = 3 vẫn còn |
| 4 | B hết chữ số. Lùi tiếp về A, xóa A = 3 và mọi thứ sau nó, thử A = 7 | Không còn ngõ cụt |

Ở bước 2 và 3, thuật toán đổi lựa chọn ở B dù lỗi nằm ở A; nó chỉ phát hiện sau khi thử hết chữ số của B. Đây là lý do quay lui thuần chậm trên đề khó: nó thử rất nhiều lựa chọn vô ích ở các ô phía sau trước khi quay về sửa lỗi ở ô phía trước. Thứ tự DFS duyệt các nhánh là (A=3, B=1), (A=3, B=4), (A=7, B=1), (A=7, B=4); nhánh sau chỉ được xét khi các nhánh trước đã hết.

Có những biến thể thông minh hơn, gọi là **nhảy ngược theo xung đột** (backjumping), biết nhảy thẳng về lần đoán gây lỗi. Nhưng cơ chế nền vẫn là tìm kiếm theo chiều sâu, và các thuật toán ở phần 2, 3, 4 đều là DFS thuần quay về lần đoán gần nhất.

### 1.5. Biểu diễn tập hợp chữ số bằng số nhị phân

Nhiều thuật toán dưới đây lưu một tập hợp các chữ số bằng **một số nguyên**, trong đó bit thứ i (đếm từ 0, từ bên phải) bằng 1 nghĩa là chữ số i + 1 có trong tập, và bằng 0 nghĩa là không có. Chỉ 9 bit thấp nhất được dùng.

| Bit thứ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ứng với chữ số | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| Giá trị của bit khi bật | 1 | 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 |

Ví dụ, tập {1, 2, 4} có bit 0, 1, 3 bật nên bằng 1 + 2 + 8 = 11, viết nhị phân là `0b000001011` (chữ số 1 nằm ở **bên phải cùng**). Tập rỗng là 0; tập đủ chín chữ số là 511 = `0b111111111`.

Với cách lưu này, các thao tác trên tập hợp trở thành các phép toán trên bit mà bộ xử lý làm rất nhanh:

| Việc cần làm | Biểu thức |
| --- | --- |
| Giao của hai tập (phần tử có trong cả hai) | `a & b` |
| Hợp của hai tập | `a \| b` |
| Bỏ khỏi `a` mọi phần tử có trong `b` | `a & ~b` |
| Lấy bit thấp nhất đang bật (một phần tử của tập) | `x & (-x)` |
| Bỏ bit thấp nhất đang bật | `x & (x - 1)` |
| Đếm số phần tử | lệnh `popcount` có sẵn trong bộ xử lý hiện đại |
| Tắt hoặc bật đúng một bit đang có giá trị biết trước | `x ^ bit` (XOR) |

**Vì sao hai biểu thức với bit thấp nhất đúng.** Lấy `x = 0b000001010` (tập {2, 4}).

- `x - 1 = 0b000001001`: phép trừ 1 đổi bit 1 thấp nhất của `x` (bit thứ 1) thành 0 và đổi mọi bit 0 nằm dưới nó (bit thứ 0) thành 1, các bit cao hơn giữ nguyên. Vì vậy `x & (x - 1)` giữ nguyên các bit cao và tắt bit thấp nhất: `0b000001000`.
- `-x` là số bù hai, bằng `~x + 1`. `~x` đảo mọi bit; cộng 1 làm "nhớ" lan qua dãy bit 1 ở cuối của `~x` (chính là dãy bit 0 ở cuối của `x`), trả chúng về 0, và dừng ở bit đầu tiên bằng 0 của `~x` (chính là bit 1 thấp nhất của `x`), đặt nó thành 1. Kết quả: `-x` trùng với `~x` ở phía trên bit thấp nhất và trùng với `x` từ bit thấp nhất trở xuống, nên `x & (-x)` chỉ còn đúng bit thấp nhất: `0b000000010`.

Lặp lại hai thao tác (lấy bit thấp nhất, rồi bỏ nó) đến khi số bằng 0 sẽ duyệt qua từng phần tử của tập đúng một lần. Số lượt lặp bằng số phần tử, không phải 9.

---

## 2. Quay lui thuần với số nguyên

Đây là cách giải đơn giản nhất và là điểm xuất phát của mọi cách sau.

### 2.1. Dữ liệu

Thuật toán lưu trạng thái bằng ba mảng, mỗi mảng 9 số nguyên, và một danh sách các ô trống:

- `hang[0..8]`: số `hang[h]` ứng với hàng h (đếm từ 0, nên `hang[0]` ứng với hàng 1).
- `cot[0..8]` và `khoi[0..8]`: tổ chức tương tự cho 9 cột và 9 khối. Khối được đánh số từ 0 đến 8, từ trái sang phải, từ trên xuống dưới; ô ở hàng h, cột c (đếm từ 0) thuộc khối (h chia nguyên cho 3) × 3 + (c chia nguyên cho 3).
- Trong mỗi số nguyên, **bit thứ i bằng 1 nghĩa là chữ số i + 1 chưa xuất hiện trong nhóm đó, tức còn dùng được; bit bằng 0 nghĩa là đã xuất hiện.**
- Danh sách ô trống: mỗi phần tử gồm ba chỉ số (hàng, cột, khối) của một ô trống.

### 2.2. Ví dụ trên một đề cụ thể

Đề dưới đây là một đề nổi tiếng thường dùng làm ví dụ, có 30 ô cho sẵn và 51 ô trống (dấu chấm là ô trống):

```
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

Ô trống đầu tiên khi duyệt từ trái sang phải, từ trên xuống dưới là R1C3: hàng 1 (chỉ số 0), cột 3 (chỉ số 2), khối đầu tiên (chỉ số 0). Ba số nguyên liên quan:

| Số nguyên | Các ô cho sẵn trong nhóm | Chữ số đã xuất hiện | Bit 1 đến 9 (1 = còn dùng được) | Giá trị |
| --- | --- | --- | --- | --- |
| `hang[0]` | R1C1 = 5, R1C2 = 3, R1C5 = 7 | 3, 5, 7 | 1 1 0 1 0 1 0 1 1 | 427 |
| `cot[2]` | R3C3 = 8 | 8 | 1 1 1 1 1 1 1 0 1 | 383 |
| `khoi[0]` | R1C1 = 5, R1C2 = 3, R2C1 = 6, R3C2 = 9, R3C3 = 8 | 3, 5, 6, 8, 9 | 1 1 0 1 0 0 1 0 0 | 75 |

**Tính ứng viên bằng phép AND.** Ứng viên của R1C3 là các chữ số còn dùng được trong cả ba nhóm, tức phép AND của ba số:

| Phép tính | Bit 1 đến 9 | Giá trị | Ý nghĩa |
| --- | --- | --- | --- |
| `hang[0]` | 1 1 0 1 0 1 0 1 1 | 427 | Hàng còn dùng được 1, 2, 4, 6, 8, 9 |
| `cot[2]` | 1 1 1 1 1 1 1 0 1 | 383 | Cột còn dùng được 1 đến 7 và 9 |
| `khoi[0]` | 1 1 0 1 0 0 1 0 0 | 75 | Khối còn dùng được 1, 2, 4, 7 |
| **AND** | **1 1 0 1 0 0 0 0 0** | **11** | **Ứng viên của R1C3 là {1, 2, 4}** |

Chữ số 7 bị loại vì hàng 1 đã có 7 ở R1C5 (bit bằng 0 trong `hang[0]`); chữ số 3 bị loại vì cả hàng và khối đã có 3.

**Điền một chữ số.** Giả sử chọn bit thấp nhất của ứng viên, tức chữ số 1. Thuật toán chỉ tắt bit thứ 0 trong ba số: `hang[0]` từ 427 xuống 426, `cot[2]` từ 383 xuống 382, `khoi[0]` từ 75 xuống 74.

**Ảnh hưởng lên các ô khác.** Chỉ ba số bị đổi, nhưng ứng viên của các ô trống nhìn thấy R1C3 cũng đổi theo vì chữ số 1 không còn dùng được ở các nhóm đó. Với đề này, bảy ô sau mất chữ số 1:

| Ô | Nhóm chung với R1C3 | Ứng viên trước | Ứng viên sau |
| --- | --- | --- | --- |
| R1C7 | Hàng 1 | {1, 4, 8, 9} | {4, 8, 9} |
| R1C8 | Hàng 1 | {1, 2, 4, 9} | {2, 4, 9} |
| R3C1 | Khối 1 | {1, 2} | {2} |
| R4C3 | Cột 3 | {1, 2, 5, 9} | {2, 5, 9} |
| R6C3 | Cột 3 | {1, 3, 5, 9} | {3, 5, 9} |
| R7C3 | Cột 3 | {1, 3, 4, 5, 7, 9} | {3, 4, 5, 7, 9} |
| R9C3 | Cột 3 | {1, 2, 3, 4, 5} | {2, 3, 4, 5} |

Thuật toán **không sửa trực tiếp** bảy ô này. Nó không lưu ứng viên của từng ô mà tính ứng viên bằng phép AND ba số mỗi khi tới ô đó; vì vậy đổi đúng ba số là mọi ô sau đó tự nhìn thấy thay đổi.

**Lùi.** Khi lùi, thuật toán bật lại bit thứ 0 ở ba số (426 về 427, 382 về 383, 74 về 75). Bảng trở về đúng trạng thái trước khi điền.

**Cách tắt bit.** Có hai cách. Cách thứ nhất là AND với một mặt nạ gồm toàn bit 1 trừ bit cần tắt (ví dụ mặt nạ để tắt chữ số 1 là `0b111111110`); cần chuẩn bị chín mặt nạ. Cách thứ hai là XOR với số chỉ có đúng bit cần tắt (`0b000000001`): XOR đảo bit đó từ 1 thành 0 và giữ nguyên các bit khác. Cách thứ hai không cần chuẩn bị mặt nạ, và dùng chính số `bit` vừa lấy ở bước chọn ứng viên. Nó chỉ đúng khi bit đó **đang bằng 1**, điều luôn thỏa ở đây vì `bit` được lấy từ ứng viên, mà ứng viên là phép AND của ba số nên bit đó chắc chắn đang bằng 1 trong cả ba. Khi lùi, XOR lần hai với đúng số `bit` đó bật lại bit.

### 2.3. Thủ tục

**Khởi tạo.** Cả ba mảng bắt đầu với 9 bit đều bằng 1 (giá trị 511). Với mỗi ô cho sẵn có chữ số v, tắt bit tương ứng trong `hang`, `cot`, `khoi`. Nếu khi tắt mà bit đã tắt từ trước thì đề tự mâu thuẫn và vô nghiệm. Mỗi ô trống được thêm vào danh sách theo thứ tự duyệt bảng.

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
        bật lại bit đó trong hang[h], cot[c], khoi[k] # lùi
        ung_vien = ung_vien bỏ bit thấp nhất
```

Thuật toán chưa dùng suy luận, nên mỗi lần chọn một chữ số ở ô còn từ hai ứng viên trở lên là một lần đoán; khi ô chỉ còn một ứng viên thì việc điền không phải đoán. Mỗi lần điền và mỗi lần lùi chỉ đổi ba số nguyên, nên một bước rất rẻ.

**Vì sao vẫn chậm.** Thuật toán xử lý các ô theo một thứ tự cố định, không biết một lần điền sai cho đến khi tới ô gây mâu thuẫn, có thể ở rất xa phía sau. Số lần điền thử có thể rất lớn. Bảng ở mục 7.5 đếm số lần điền thử của cách này trên hai đề: đề 30 ô ở trên mất 4.208 lần điền thử, còn một đề chỉ có 17 ô cho sẵn không giải xong sau ba triệu lần điền thử.

---

## 3. Chọn ô ít ứng viên nhất (MRV)

**Điều thay đổi.** Ở phần 2, thứ tự các ô được lập một lần lúc khởi tạo và không phụ thuộc vào tình hình của bảng. Với đề ví dụ trên, thuật toán bắt đầu bằng R1C3, ô có 3 ứng viên {1, 2, 4}, nên phải đoán ngay từ ô đầu tiên, trong khi bảng có những ô như R5C5 chỉ còn đúng một ứng viên.

Quy tắc **MRV** (Minimum Remaining Values, "ít giá trị còn lại nhất") giữ nguyên toàn bộ phần 2 và chỉ đổi **cách chọn ô xử lý ở mỗi lần gọi hàm**: thay vì lấy ô tiếp theo trong danh sách, thuật toán xem tất cả các ô còn trống trong nhánh hiện tại và chọn ô có **ít ứng viên nhất**. Số ứng viên được đếm bằng cách tính ứng viên (AND của ba số) rồi đếm bit bật bằng `popcount`.

Có thể cài đặt gọn bằng cách dùng danh sách ô trống làm hai phần: các vị trí từ 0 đến i − 1 là ô đã điền, các vị trí từ i trở đi là ô còn trống. Ở đầu `giai(i)`, thuật toán tìm ô tốt nhất trong các vị trí từ i trở đi rồi **đổi chỗ** nó lên vị trí i; phần còn lại của hàm giữ nguyên như ở phần 2.

```
giai(i):
    best = danh_sach[i]; best_count = số ứng viên của best
    với mỗi ô t ở các vị trí i + 1 đến cuối danh sách:
        nếu best_count <= 1: dừng tìm       # 0 là ngõ cụt, 1 là bắt buộc, không thể tốt hơn
        count = số ứng viên của t
        nếu count < best_count: best = t, best_count = count
    đổi chỗ best với danh_sach[i]
    ... phần còn lại giống hệt phần 2
```

**Ví dụ trên đề ở phần 2.** Lúc bắt đầu có 51 ô trống. Số ô có từng số ứng viên là:

| Số ứng viên của ô | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Số ô trống | 4 | 13 | 17 | 14 | 2 | 1 |

Bốn ô chỉ có một ứng viên là R5C5 {5}, R7C6 {7}, R7C9 {4} và R8C8 {3}. Duyệt danh sách từ vị trí 0, thuật toán gặp ô một ứng viên đầu tiên là R5C5 ở vị trí 25 (sau khi đã xem 26 ô) và dừng tìm. R5C5 được đổi chỗ lên vị trí 0. So với phần 2, ô đầu tiên được xử lý thay đổi như sau:

| | Thứ tự cố định (phần 2) | Chọn ô ít ứng viên nhất |
| --- | --- | --- |
| Ô được xử lý đầu tiên | R1C3 | R5C5 |
| Ứng viên | {1, 2, 4} | {5} |
| Có phải đoán không | Có | Không, chỉ có một chữ số để điền |

**Vì sao có hiệu quả lớn.** Ô có ít ứng viên nhất có ba khả năng:

1. **0 ứng viên:** ngõ cụt, thuật toán lùi ngay mà không cần xét ô nào khác. Với thứ tự cố định, nhánh sai này chỉ bị phát hiện sau khi đã điền thử rất nhiều ô khác.
2. **1 ứng viên:** chữ số đó bắt buộc. Đây là suy luận chứ không phải đoán. Sau khi điền, ô khác có thể chuyển thành 1 ứng viên và cứ thế lan ra.
3. **Từ 2 ứng viên trở lên:** vẫn chọn ô có ít nhánh nhất để cây tìm kiếm hẹp nhất.

Mục 7.5 đếm số lần điền thử cho thấy chênh lệch lớn: trên đề 17 ô, thứ tự cố định không giải xong sau ba triệu lần điền thử, còn MRV giải được trong khoảng 257 nghìn lần.

**Giới hạn.** MRV tự động xử lý trường hợp ô chỉ còn một ứng viên, nhưng **không** thấy trường hợp một chữ số chỉ còn một chỗ trong một nhóm. Trường hợp thứ hai là nội dung của phần 4.

**Liên hệ với DSATUR.** Mỗi ô là một đỉnh của đồ thị, chín chữ số là chín màu; một **màu bị cấm** ở một ô là chữ số đã xuất hiện ở một ô nhìn thấy nó. Khi đó số màu bị cấm của một ô bằng 9 trừ số ứng viên của ô đó. Quy tắc "chọn đỉnh có nhiều màu bị cấm nhất" của thuật toán tô màu DSATUR và quy tắc "chọn ô có ít ứng viên nhất" của MRV là **cùng một tiêu chí**. DSATUR chỉ thêm một quy tắc phá hòa; chi tiết ở phần 7.

---

## 4. Lan truyền ràng buộc

Cách này thêm **suy luận trước khi đoán**. Peter Norvig mô tả hai luật:

**Luật 1: ô chỉ còn một ứng viên (naked single, "đơn trần").** Nếu một ô chỉ còn đúng một ứng viên, điền chữ số đó, rồi loại chữ số đó khỏi ứng viên của 20 ô nhìn thấy ô này.

**Luật 2: chữ số chỉ còn một chỗ trong nhóm (hidden single, "đơn ẩn").** Với mỗi nhóm (hàng, cột hoặc khối) và mỗi chữ số, đếm số ô trong nhóm còn có chữ số đó làm ứng viên. Nếu chỉ còn **đúng một ô**, ô đó phải chứa chữ số đó, **dù ô đó còn các ứng viên khác**. Điền chữ số và loại nó khỏi 20 ô nhìn thấy ô đó.

Ví dụ cho luật 2: trong hàng 1, chữ số 2 là ứng viên của đúng một ô, giả sử ô ở cột 6, ô này còn ứng viên {2, 3, 8}. Chín ô của hàng phải chứa chữ số 2 và chỉ ô đó có thể chứa. Vậy ô đó bằng 2, bất kể 3 và 8.

**Lan truyền.** Mỗi lần điền một ô loại ứng viên ở 20 ô khác, có thể làm xuất hiện thêm ô thỏa luật 1 hoặc luật 2, nên lặp lại cho đến khi không còn gì để điền. Nếu có ô không còn ứng viên, hoặc có nhóm với chữ số không còn chỗ để đặt, thì đó là ngõ cụt (hai dấu hiệu ở phần 1.3).

**Tìm kiếm.** Khi không lan truyền thêm được mà vẫn còn ô trống, thuật toán **đoán ở ô có ít ứng viên nhất** (như phần 3). Với mỗi chữ số đoán, nó tạo một **bản sao** của toàn bộ trạng thái ứng viên, điền chữ số đoán vào bản sao và chạy lại lan truyền trên bản sao. Nếu gặp ngõ cụt, nó vứt bản sao đi và quay lại trạng thái gốc, vốn vẫn còn nguyên. Cách này làm bước lùi rất đơn giản vì không cần ghi lại từng ô đã điền để xóa dần: mọi thứ điền sau lần đoán, kể cả các chữ số điền bằng suy luận, đều nằm trong bản sao đã bị vứt.

**Vì sao luật 2 quan trọng.** MRV chỉ tự động xử lý luật 1. Theo phân tích của tác giả bộ giải Tdoku, chỉ với hai luật đơn giản này đã giải được khoảng 45% số đề 17 ô cho sẵn mà không cần đoán lần nào. Con số này lấy từ tài liệu của tác giả đó, không phải do bài viết này đo. Nó giải thích vì sao các đề 17 ô, rất chậm với quay lui thuần, lại thuộc loại dễ đối với bộ giải có luật 2.

**Hiệu năng báo cáo.** Norvig báo cáo bộ giải Python của ông chạy trung bình khoảng 0,01 giây cho một đề dễ và 0,04 giây cho một đề khó, và với đề khó chỉ cần thăm trung bình khoảng 64 khả năng. Các con số này đo trên máy của ông, không so sánh trực tiếp được với số liệu khác.

**Cách cài đặt bằng số nhị phân (luật 2).** Để tìm các chữ số chỉ có đúng một chỗ trong một nhóm, duyệt qua các ô trống của nhóm với mặt nạ ứng viên `m` của từng ô, và giữ hai số: `mot_lan` (chữ số xuất hiện ít nhất một lần) và `hai_lan` (chữ số xuất hiện ít nhất hai lần):

```
mot_lan = 0; hai_lan = 0
với mỗi ô trống trong nhóm, mặt nạ ứng viên m:
    hai_lan |= mot_lan & m
    mot_lan |= m
chi_mot_cho = mot_lan & ~hai_lan       # các chữ số xuất hiện đúng một lần trong nhóm
```

Nếu `chi_mot_cho` khác 0, mỗi bit bật của nó là một chữ số chỉ có đúng một chỗ trong nhóm. Nếu `mot_lan` khác tập các chữ số còn thiếu của nhóm thì có chữ số không còn chỗ nào: ngõ cụt theo dấu hiệu 2.

---

## 5. Ứng viên bị khóa

Đây là luật suy luận thứ ba, mạnh hơn hai luật của phần 4 và vẫn rẻ khi dùng số nhị phân. Nó dùng **khối ba ô** (mục 1.1) và kết hợp hai nhóm cắt nhau (một khối và một hàng, hoặc một khối và một cột).

**Loại 1: "chỉ vào" (pointing).** Trong một khối, nếu mọi ô còn chữ số d làm ứng viên đều nằm trong **cùng một hàng**, thì chữ số d của khối đó chắc chắn nằm trong hàng đó. Vậy **loại d khỏi các ô khác của hàng đó nằm ngoài khối** (tương tự với cột).

**Loại 2: "chiếm" (claiming).** Trong một hàng, nếu mọi ô còn chữ số d làm ứng viên đều nằm trong **cùng một khối**, thì chữ số d của hàng đó chắc chắn nằm trong khối đó. Vậy **loại d khỏi các ô khác của khối đó nằm ngoài hàng** (tương tự với cột).

Ví dụ loại 1: trong khối góc trên trái, chữ số 5 chỉ còn là ứng viên của ba ô ở hàng 1. Khối đó phải có chữ số 5 và 5 chỉ có thể nằm ở hàng 1. Vậy 5 của hàng 1 nằm trong khối đó, nên các ô hàng 1 ở cột 4 đến 9 không thể là 5.

**Ví dụ loại 2 theo hàng (chữ số 3 của hàng 2 trên đề ở phần 2).** Hàng 2 là `6 . . 1 9 5 . . .`, có năm ô trống R2C2, R2C3, R2C7, R2C8, R2C9. Chữ số 3 chưa có trong hàng 2. Các ô có thể chứa 3:

| Ô của hàng 2 | 3 có là ứng viên không | Lý do |
| --- | --- | --- |
| R2C1, R2C4, R2C5, R2C6 | không | Đã có chữ số cho sẵn |
| R2C2, R2C3 | không | Khối 1 đã có chữ số 3 ở R1C2 |
| R2C7 | **có** | Hàng, cột 7 và khối 3 đều chưa có 3 |
| R2C8 | **có** | Hàng, cột 8 và khối 3 đều chưa có 3 |
| R2C9 | không | Cột 9 đã có 3 ở R4C9 |

Chữ số 3 của hàng 2 chỉ có thể nằm ở R2C7 hoặc R2C8, hai ô cùng thuộc khối 3 (hàng 1 đến 3, cột 7 đến 9). Hàng 2 phải có một chữ số 3 và nó nằm trong khối 3. Khối 3 chỉ chứa đúng một chữ số 3, nên chữ số 3 của khối 3 chính là chữ số 3 của hàng 2. Do đó **mọi ô của khối 3 không thuộc hàng 2 không thể chứa 3**. Trên đề này chỉ có một ô như vậy còn giữ 3 làm ứng viên: R3C7 (R1C7 đến R1C9, R2C9, R3C8, R3C9 vốn đã không có 3). Ô R3C7 mất chữ số 3. Luật 1 và luật 2 của phần 4 không tìm ra loại bỏ này vì chúng chỉ nhìn từng ô hoặc từng nhóm riêng lẻ.

**Ví dụ loại 2 theo cột (chữ số 2 của cột 9 trên đề ở phần 2).** Cột 9 có bốn ô trống R1C9, R2C9, R3C9, R7C9. Chữ số 2 chưa có trong cột 9. Ô R7C9 không chứa được 2 vì hàng 7 đã có 2 ở R7C7. Ba ô còn lại R1C9, R2C9, R3C9 đều còn 2 làm ứng viên và cùng thuộc khối 3. Vậy chữ số 2 của cột 9 nằm trong khối 3, và **mọi ô của khối 3 không thuộc cột 9 không thể chứa 2**. Trên đề này hai ô bị loại: R1C8 từ {1, 2, 4, 9} xuống {1, 4, 9} và R2C8 từ {2, 3, 4} xuống {3, 4}.

| | Loại 1 ("chỉ vào") | Loại 2 ("chiếm") |
| --- | --- | --- |
| Nhóm nhìn trước | Một khối | Một hàng (hoặc một cột) |
| Điều kiện | Mọi ô còn chữ số d trong khối cùng nằm trong một hàng | Mọi ô còn chữ số d trong hàng cùng nằm trong một khối |
| Kết luận | Chữ số d của khối nằm trong hàng đó | Chữ số d của hàng nằm trong khối đó |
| Loại d khỏi | Các ô khác của hàng đó, ngoài khối | Các ô khác của khối đó, ngoài hàng |

Luật này cần riêng vì nó kết hợp hai nhóm cùng lúc, nên tìm ra loại bỏ mà các luật chỉ nhìn một ô hoặc một nhóm một lần không thấy.

---

## 6. Kỹ thuật của người chơi

Người chơi giải bằng giấy thường ghi các ứng viên còn lại vào từng ô (gọi là **ghi chú ứng viên**, tiếng Anh "pencil marks") rồi áp dụng các quy tắc để loại bớt ứng viên hoặc xác định một ô. Mỗi **kỹ thuật** là một quy tắc suy luận đã được chứng minh đúng. Chúng khác các thuật toán ở các phần trước ở mục tiêu: người chơi cần mỗi bước **giải thích được** bằng vài câu, trong khi bộ giải nhanh chỉ cần ra lời giải. Các phần mềm như Sudoku Explainer và HoDoKu áp dụng các kỹ thuật này theo thứ tự từ dễ đến khó, ghi lại từng bước để giải thích, và đánh giá độ khó của đề bằng **kỹ thuật khó nhất mà đề buộc phải dùng**.

Kết quả của một bước có hai loại: **điền** một ô, hoặc **loại bỏ** một số ứng viên (sau đó có thể xuất hiện đơn trần hoặc đơn ẩn mới).

### 6.1. Khái niệm bổ sung

- **Ô hai giá trị (bivalue cell):** ô có đúng hai ứng viên.
- **Liên kết mạnh (strong link):** nếu trong một nhóm, chữ số d là ứng viên của **đúng hai ô**, thì **đúng một** trong hai ô đó chứa d. Hai ô này tạo thành một **cặp liên hợp** của d. Nói cách khác "ô này không phải d thì ô kia là d".
- **Liên kết yếu (weak link):** hai ô nhìn thấy nhau cùng có d làm ứng viên thì **nhiều nhất một** trong hai chứa d.
- **Ô trụ và cánh:** trong các kỹ thuật cánh ở mục 6.6, ô trụ là ô trung tâm, hai ô cánh là hai ô còn lại.

Các ví dụ dưới đây là ví dụ minh họa dựng riêng để thấy rõ cơ chế (không lấy từ một đề cụ thể). Mỗi ví dụ chỉ vẽ phần ứng viên liên quan.

### 6.2. Đơn trần, đơn ẩn và ứng viên bị khóa

Đơn trần và đơn ẩn là hai luật ở phần 4; ứng viên bị khóa (chỉ vào, chiếm) ở phần 5. Đây là nhóm kỹ thuật dễ nhất, và phần lớn các đề dành cho người mới chơi chỉ cần chúng. Các mục sau xếp tiếp theo độ phức tạp tăng dần.

### 6.3. Bộ trần và bộ ẩn

**Bộ trần cỡ k (naked subset: cặp trần, bộ ba trần, bộ bốn trần).** Nếu k ô trong cùng một nhóm có tập ứng viên gộp lại chỉ gồm đúng k chữ số, thì k chữ số đó chắc chắn nằm trong k ô này (mỗi ô một chữ số), vì k ô cần k chữ số khác nhau. Do đó **loại k chữ số đó khỏi ứng viên của mọi ô khác trong nhóm**. Mỗi ô trong bộ không nhất thiết chứa đủ k chữ số.

*Ví dụ cặp trần.* Một hàng có năm ô trống (các chữ số còn thiếu là 1, 2, 5, 6, 7):

| Ô | Ứng viên trước | Ứng viên sau |
| --- | --- | --- |
| R4C1 | {2, 6} | {2, 6} |
| R4C4 | {2, 6} | {2, 6} |
| R4C5 | {2, 5, 6} | **{5}** |
| R4C8 | {1, 2, 6, 7} | **{1, 7}** |
| R4C9 | {1, 6, 7} | {1, 7} |

R4C1 và R4C4 có cùng hai ứng viên {2, 6}: hai ô này dùng hết chữ số 2 và 6 của hàng, nên 2 và 6 bị loại khỏi ba ô còn lại. Kết quả R4C5 chỉ còn {5} (đơn trần) và R4C8, R4C9 trở thành cặp trần {1, 7}.

*Ví dụ bộ ba trần.* Một cột có sáu ô trống (các chữ số còn thiếu là 1, 2, 4, 7, 8, 9):

| Ô | Ứng viên trước | Ứng viên sau |
| --- | --- | --- |
| A | {1, 4} | {1, 4} |
| B | {4, 7} | {4, 7} |
| C | {1, 7} | {1, 7} |
| D | {1, 2, 8} | **{2, 8}** |
| E | {2, 4, 7, 9} | **{2, 9}** |
| F | {2, 8, 9} | {2, 8, 9} |

Ba ô A, B, C có tập ứng viên gộp lại là {1, 4, 7}, đúng ba chữ số, dù không ô nào chứa đủ ba. Ba ô này dùng hết 1, 4, 7 của cột, nên ba chữ số đó bị loại khỏi D, E, F.

**Bộ ẩn cỡ k (hidden subset: cặp ẩn, bộ ba ẩn, bộ bốn ẩn).** Nếu k chữ số, trong một nhóm, chỉ có thể đặt ở cùng k ô, thì k ô đó chắc chắn chứa đúng k chữ số này. Do đó **loại mọi ứng viên khác khỏi k ô đó**. (Bộ ẩn cỡ 1 chính là đơn ẩn.)

*Ví dụ cặp ẩn.* Một cột có năm ô trống (các chữ số còn thiếu là 1, 3, 5, 8, 9):

| Ô | Ứng viên trước | Ứng viên sau |
| --- | --- | --- |
| R1 | {1, 5} | {1, 5} |
| R2 | {1, 3, 8, 9} | **{3, 8}** |
| R4 | {1, 5, 9} | {1, 5, 9} |
| R7 | {3, 5, 8} | **{3, 8}** |
| R9 | {5, 9} | {5, 9} |

Chữ số 3 và 8 chỉ còn đặt được ở R2 và R7. Hai ô này phải chứa đúng hai chữ số đó, nên mọi ứng viên khác bị loại khỏi chúng.

**Quan hệ đối ngẫu.** Trong một nhóm có m ô trống, một bộ trần cỡ k luôn đi cùng một bộ ẩn cỡ m − k tạo bởi các ô còn lại, và ngược lại. Ở ví dụ cặp ẩn trên, nhóm có m = 5 ô trống: cặp ẩn {3, 8} ở R2, R7 tương ứng với bộ ba trần {1, 5, 9} ở ba ô còn lại R1, R4, R9 (sau khi loại, ba ô này chỉ còn các chữ số 1, 5, 9). Vì vậy trong thực tế người chơi chỉ cần tìm bộ cỡ nhỏ nhất trong hai dạng.

### 6.4. Cá (fish): X-Wing, Swordfish, Jellyfish

Các kỹ thuật cá làm việc với **một chữ số d** trên nhiều hàng và cột cùng lúc.

**Định nghĩa (dạng theo hàng).** Chọn k hàng, gọi là **hàng cơ sở**. Giả sử trong mỗi hàng cơ sở, chữ số d chỉ còn là ứng viên ở các ô nằm trong **cùng k cột** (gọi là **cột phủ**; mỗi hàng không nhất thiết dùng cả k cột). Khi đó **loại d khỏi mọi ô khác của k cột phủ** (các ô không nằm trong hàng cơ sở). Dạng theo cột là bản đối xứng, đổi vai trò hàng và cột. Cỡ k = 2 gọi là **X-Wing**, k = 3 là **Swordfish**, k = 4 là **Jellyfish**.

**Vì sao đúng.** Mỗi hàng cơ sở phải có đúng một chữ số d, và nó nằm ở một trong k cột phủ. k hàng cần k vị trí d đôi một khác cột (hai chữ số d không cùng cột), nên k vị trí đó dùng hết k cột phủ: mỗi cột phủ đã có chữ số d của mình trong các hàng cơ sở. Vậy các ô khác của các cột phủ không thể chứa d.

*Ví dụ X-Wing.* Chữ số 4 chỉ còn là ứng viên ở các ô được đánh dấu `4` dưới đây (ô khác không có 4):

```
      C1 C2 C3 C4 C5 C6 C7 C8 C9
R2     .  .  4  .  .  .  4  .  .   <- hàng cơ sở
R4     .  .  4  .  4  .  .  .  .   <- 4 ở C3 bị loại
R6     .  .  4  .  .  .  4  .  .   <- hàng cơ sở
R8     .  .  .  .  .  .  4  .  4   <- 4 ở C7 bị loại
```

Ở R2 và R6, chữ số 4 chỉ nằm ở C3 hoặc C7. Nếu R2 đặt 4 ở C3 thì R6 phải đặt ở C7 (vì C3 đã có 4), và ngược lại. Cả hai trường hợp, hai cột C3 và C7 đều đã có chữ số 4 của mình trong R2 và R6. Do đó 4 bị loại khỏi R4C3 và R8C7 (và mọi ô khác của C3, C7).

*Ví dụ Swordfish.* Chữ số 4 chỉ còn ở các ô sau trong ba hàng R1, R4, R8: R1 ở C2, C5; R4 ở C5, C9; R8 ở C2, C9. Cả ba hàng chỉ dùng các cột C2, C5, C9. Ba chữ số 4 của ba hàng nằm ở ba cột đôi một khác nhau trong {C2, C5, C9}, nên ba cột này đã có chữ số 4 của mình; **loại 4 khỏi mọi ô khác của C2, C5, C9.** Jellyfish làm tương tự với bốn hàng và bốn cột.

**Cá có vây (finned fish)** là dạng mở rộng: có thêm một vài ô ứng viên "dư" (vây) nằm trong một hàng cơ sở nhưng ngoài các cột phủ, được giới hạn trong cùng khối; khi đó chỉ loại được những ô phủ nằm trong khối của vây. Bài viết không đi sâu.

### 6.5. Mẫu một chữ số: Skyscraper, 2-String Kite và tô màu đơn giản

Các kỹ thuật này dùng **liên kết mạnh** của cùng một chữ số d và suy ra một ô bị loại khi nó nhìn thấy cả hai "đầu" của một chuỗi.

**Skyscraper ("nhà chọc trời").** Cho hai liên kết mạnh của d, ở hai hàng khác nhau (hoặc hai cột khác nhau). Giả sử hai ô, mỗi ô một liên kết, nằm trong **cùng một cột** (gọi là hai ô "chân"); hai ô còn lại (hai "đỉnh") nằm ở hai cột khác nhau. Khi đó **loại d khỏi mọi ô nhìn thấy cả hai đỉnh.**

*Vì sao đúng.* Gọi hai ô chân là A (hàng 3) và C (hàng 7), cùng một cột, và hai đỉnh là B (đầu kia của liên kết hàng 3) và D (đầu kia của liên kết hàng 7). Vì A và C cùng cột nên không cùng là d. Nếu A là d thì C không phải d, nên D là d (liên kết mạnh hàng 7). Nếu A không phải d thì B là d (liên kết mạnh hàng 3). Vậy **B hoặc D là d**, và mọi ô nhìn thấy cả B lẫn D không thể là d.

*Ví dụ.* Chữ số 7: hàng 3 chỉ có 7 ở C2 và C6 (liên kết mạnh); hàng 7 chỉ có 7 ở C2 và C5 (liên kết mạnh). Chân là R3C2 và R7C2 (cùng cột 2), đỉnh là B = R3C6 và D = R7C5. Các ô nhìn thấy cả hai đỉnh: R8C6 và R9C6 (cùng cột 6 với B, cùng khối với D), R1C5 và R2C5 (cùng cột 5 với D, cùng khối 2 với B). Chữ số 7 bị loại khỏi bốn ô này nếu chúng đang có 7 làm ứng viên.

**2-String Kite ("diều hai dây").** Cho một liên kết mạnh của d trong một **hàng** và một liên kết mạnh của d trong một **cột**. Giả sử một ô của liên kết hàng và một ô của liên kết cột nằm trong **cùng một khối** (hai ô này khác hàng và khác cột). Khi đó **loại d khỏi mọi ô nhìn thấy cả hai ô còn lại.**

*Vì sao đúng.* Gọi hai ô cùng khối là A (liên kết hàng) và C (liên kết cột), hai ô còn lại là B và D. A và C cùng khối nên không cùng là d. Nếu A là d thì C không phải d nên D là d. Nếu A không phải d thì B là d. Vậy B hoặc D là d, và ô nhìn thấy cả hai không thể là d.

*Ví dụ.* Chữ số 5: hàng 4 chỉ có 5 ở R4C3 và R4C8 (liên kết mạnh); cột 1 chỉ có 5 ở R5C1 và R9C1 (liên kết mạnh). R4C3 và R5C1 cùng khối 4. Hai ô còn lại là B = R4C8 và D = R9C1. Ô R9C8 nhìn thấy B (cùng cột 8) và D (cùng hàng 9), nên **R9C8 mất chữ số 5**.

**Tô màu đơn giản (simple coloring).** Với một chữ số d, vẽ mọi liên kết mạnh của d thành một đồ thị, lấy một **thành phần liên thông** của đồ thị đó và tô hai màu xen kẽ (hai ô nối bởi một liên kết mạnh có màu khác nhau). Vì mỗi liên kết mạnh nói rằng đúng một trong hai ô là d, nên **toàn bộ ô của một màu là d, và toàn bộ ô của màu kia không phải d**; chưa biết màu nào. Có hai quy tắc:

- **Bẫy màu (color trap):** một ô không thuộc thành phần đó mà nhìn thấy cả một ô màu này lẫn một ô màu kia thì không thể là d (vì một trong hai ô mà nó nhìn thấy chắc chắn là d).
- **Màu bị bó (color wrap):** nếu hai ô **cùng màu** nhìn thấy nhau thì màu đó không thể là d (hai ô cùng là d thì vi phạm luật). Khi đó **mọi ô màu đó bị loại d, và mọi ô màu kia là d**.

*Ví dụ.* Chữ số 6, có các liên kết mạnh: R1C2 – R1C8 (hàng 1), R1C8 – R6C8 (cột 8), R6C8 – R6C3 (hàng 6). Tô xen kẽ: màu xanh là R1C2 và R6C8; màu lục là R1C8 và R6C3. Ô R1C2 (xanh) và R6C3 (lục) mang hai màu khác nhau, nên một trong hai là 6. Mọi ô nhìn thấy cả hai và không nằm trong chuỗi không thể là 6: R2C3 và R3C3 (cùng khối 1 với R1C2, cùng cột 3 với R6C3), R4C2 và R5C2 (cùng cột 2 với R1C2, cùng khối 4 với R6C3). Bốn ô này mất chữ số 6.

Skyscraper và 2-String Kite thực chất là hai trường hợp riêng của chuỗi gồm ba liên kết (mạnh, yếu, mạnh), và có thể xem là tô màu đơn giản trên một chuỗi ngắn.

### 6.6. Cánh (wings): XY-Wing, XYZ-Wing, W-Wing

Các kỹ thuật cánh dùng các **ô hai giá trị** và suy ra rằng hai ô "cánh" không thể cùng sai.

**XY-Wing.** Gồm ba ô hai giá trị: ô **trụ** có ứng viên {x, y}, ô **cánh A** có {x, z} và ô **cánh B** có {y, z}, với A nhìn thấy trụ và B nhìn thấy trụ. Khi đó **loại z khỏi mọi ô nhìn thấy cả A lẫn B.**

*Vì sao đúng.* Trụ là x hoặc y. Nếu trụ là x thì A (nhìn thấy trụ, cùng có x) không phải x, nên A là z. Nếu trụ là y thì B không phải y, nên B là z. Vậy **A hoặc B là z**, và mọi ô nhìn thấy cả A lẫn B không thể là z.

*Ví dụ.* Trụ R5C5 {3, 7}; cánh A = R5C1 {3, 9} (cùng hàng với trụ); cánh B = R1C5 {7, 9} (cùng cột với trụ). Ở đây z = 9. Ô R1C1 nhìn thấy A (cùng cột 1) và B (cùng hàng 1), nên **R1C1 mất chữ số 9.**

**XYZ-Wing.** Biến thể của XY-Wing, trong đó ô **trụ** có ba ứng viên {x, y, z}, cánh A có {x, z}, cánh B có {y, z}, cả hai cánh nhìn thấy trụ. Khi đó **loại z khỏi mọi ô nhìn thấy cả ba ô** (trụ, A và B).

*Vì sao đúng.* Nếu trụ là z thì ổn. Nếu trụ là x thì A không phải x, nên A là z. Nếu trụ là y thì B không phải y, nên B là z. Vậy **một trong ba ô là z**, và ô nhìn thấy cả ba không thể là z.

*Ví dụ.* Trụ R1C1 {2, 6, 9}; cánh A = R1C5 {2, 9} (cùng hàng 1 với trụ); cánh B = R3C2 {6, 9} (cùng khối 1 với trụ). Các ô nhìn thấy cả ba ô là R1C2 và R1C3 (cùng khối và hàng với trụ, cùng hàng với A, cùng khối với B). Chữ số 9 bị loại khỏi hai ô này.

**W-Wing.** Gồm hai ô hai giá trị **không nhìn thấy nhau** và có **cùng hai ứng viên {x, y}**, cùng một liên kết mạnh của x giữa hai ô U và V, trong đó U nhìn thấy một ô hai giá trị và V nhìn thấy ô còn lại. Khi đó **loại y khỏi mọi ô nhìn thấy cả hai ô hai giá trị.**

*Vì sao đúng.* Gọi hai ô hai giá trị là X1 và X2. Nếu X1 là x thì U (nhìn thấy X1) không phải x, nên V là x (liên kết mạnh), nên X2 không phải x, tức X2 là y. Nếu X1 không phải x thì X1 là y. Vậy **X1 hoặc X2 là y**.

*Ví dụ.* X1 = R2C2 {4, 9} và X2 = R8C7 {4, 9}; liên kết mạnh của 4 trong cột 6 gồm U = R2C6 (cùng hàng 2 với X1) và V = R8C6 (cùng hàng 8 với X2). Ô R2C7 nhìn thấy X1 (cùng hàng 2) và X2 (cùng cột 7); ô R8C2 nhìn thấy X1 (cùng cột 2) và X2 (cùng hàng 8). Hai ô này mất chữ số 9.

### 6.7. Kỹ thuật dựa trên tính duy nhất

Nếu biết đề có **đúng một lời giải**, có thể dùng thêm các quy tắc loại trừ những cấu hình dẫn đến hai lời giải. Kỹ thuật tiêu biểu là **hình chữ nhật duy nhất (Unique Rectangle)**.

**Hình chữ nhật chết.** Bốn ô ở bốn góc của một hình chữ nhật tạo bởi hai hàng và hai cột, nằm trong **đúng hai khối**, và cùng chỉ còn hai ứng viên {a, b}. Nếu bốn ô như vậy tồn tại thì ta có thể hoán đổi a và b ở bốn ô mà vẫn giữ tính hợp lệ, tức đề có ít nhất hai lời giải. Một đề có lời giải duy nhất không bao giờ chứa cấu hình này.

**Loại 1.** Nếu ba góc của hình chữ nhật chỉ có {a, b} còn góc thứ tư có {a, b} cùng các ứng viên khác, thì góc thứ tư **không thể là a hoặc b** (nếu không sẽ tạo hình chữ nhật chết). Loại a và b khỏi góc thứ tư.

*Ví dụ.* R2C3 {4, 7}, R2C8 {4, 7}, R3C3 {4, 7} và R3C8 {4, 7, 9}. Bốn ô nằm trong hai khối (khối 1 và khối 3). R3C8 không thể là 4 hoặc 7, nên **R3C8 = 9**.

Các kỹ thuật dựa trên tính duy nhất **không đúng** nếu đề có nhiều lời giải; chúng dùng thông tin ngoài luật chơi, nên một số người chơi không dùng.

### 6.8. Chuỗi dài và thử giả định

Các kỹ thuật ở trên đều là trường hợp riêng của các suy luận trên **chuỗi** các ứng viên nối nhau bằng liên kết mạnh và liên kết yếu xen kẽ.

- **Chuỗi suy luận xen kẽ (Alternating Inference Chain, AIC):** chuỗi các ứng viên nối liên tiếp bằng liên kết mạnh rồi yếu rồi mạnh... Nếu chuỗi bắt đầu và kết thúc bằng liên kết mạnh và hai đầu cùng là chữ số d, thì ít nhất một đầu là d, nên mọi ô nhìn thấy cả hai đầu mất d. Skyscraper, 2-String Kite và XY-Wing đều là AIC ngắn. AIC khép kín (vòng) còn cho phép loại cả ứng viên khác trên các ô của vòng.
- **Chuỗi ép buộc (forcing chain):** giả sử một ứng viên đúng, lan truyền các hệ quả; làm tương tự với giả sử còn lại (hoặc với mỗi ứng viên của một ô). Nếu mọi khả năng đều dẫn tới cùng một kết luận (một ô bằng chữ số nào đó, hoặc một ứng viên bị loại) thì kết luận đó đúng.
- **Nishio và thử-sai (trial and error):** giả sử một ứng viên đúng và lan truyền; nếu gặp ngõ cụt thì ứng viên đó sai, bị loại. Đây chính là **đoán và lùi** của các thuật toán ở phần 2 đến 4, chỉ khác ở chỗ người chơi giữ độ sâu rất nhỏ và ghi lại bằng tay.

### 6.9. Thứ tự áp dụng và cách một chương trình dùng các kỹ thuật

Các kỹ thuật xếp thành một thang độ khó. Mỗi bậc đòi hỏi nhiều công hơn bậc trước, cả với người và với máy:

| Bậc | Kỹ thuật |
| --- | --- |
| 1 | Đơn trần, đơn ẩn |
| 2 | Ứng viên bị khóa (chỉ vào, chiếm) |
| 3 | Cặp trần, cặp ẩn, bộ ba trần, bộ ba ẩn |
| 4 | Bộ bốn, X-Wing, Swordfish, Skyscraper, 2-String Kite, XY-Wing |
| 5 | Jellyfish, XYZ-Wing, W-Wing, tô màu đơn giản, hình chữ nhật duy nhất |
| 6 | AIC, chuỗi ép buộc, Nishio, thử-sai |

Thang này mang tính tham khảo: các phần mềm chấm điểm xếp hạng chi tiết khác nhau và không hoàn toàn trùng nhau.

**Chương trình áp dụng các kỹ thuật** theo nguyên tắc "rẻ trước, đắt sau; có kết quả thì quay lại từ đầu":

```
lặp:
    nếu áp dụng được đơn trần hoặc đơn ẩn: áp dụng, quay lại đầu vòng lặp
    nếu áp dụng được ứng viên bị khóa: áp dụng, quay lại đầu vòng lặp
    nếu áp dụng được bộ trần hoặc bộ ẩn: áp dụng, quay lại đầu vòng lặp
    ... các kỹ thuật đắt hơn, theo thứ tự tăng dần độ phức tạp ...
    nếu không kỹ thuật nào áp dụng được: thoát khỏi vòng lặp
nếu còn ô trống: đoán một ô (như phần 3 và 4) và lặp lại
```

Quay lại từ đầu sau mỗi bước thành công bảo đảm luôn dùng kỹ thuật dễ nhất đang áp dụng được; đây là điều phần mềm giải thích từng bước cần để đánh giá độ khó. Với bộ giải nhanh thì sự đánh đổi ngược lại: kỹ thuật mạnh hơn loại được nhiều ứng viên hơn và giảm số lần đoán, nhưng mỗi lần kiểm tra tốn nhiều công hơn. Vì vậy hầu hết bộ giải nhanh chỉ cài đơn trần, đơn ẩn và ứng viên bị khóa (đôi khi thêm cặp trần), rồi giao phần còn lại cho tìm kiếm. Các kỹ thuật bậc cao thường chỉ xuất hiện trong phần mềm dạy và chấm độ khó.

**Cách cài đặt bằng số nhị phân.** Mặt nạ ứng viên theo ô cho phép kiểm tra nhiều kỹ thuật bằng vài phép bit:

- **Cặp trần:** trong một nhóm, tìm hai ô có `popcount(m) == 2` và cùng giá trị mặt nạ `m`; sau đó với mọi ô khác trong nhóm, `m_khac &= ~m`.
- **Bộ trần cỡ k:** với các tổ hợp k ô của nhóm, nếu `popcount(m1 | m2 | ... | mk) == k` thì loại `m1 | ... | mk` khỏi các ô còn lại.
- **Bộ ẩn:** dùng mặt nạ theo chữ số (với mỗi chữ số, tập các ô của nhóm còn chứa nó) và xét các tổ hợp k chữ số có hợp tập ô gồm đúng k ô.
- **Cá và mẫu một chữ số:** lưu cho mỗi chữ số một mặt nạ vị trí 81 bit (hoặc theo từng hàng, từng cột); các điều kiện "ứng viên của d trong hàng chỉ nằm trong các cột này" trở thành phép AND và so sánh mặt nạ.

---

## 7. Tô màu đồ thị

### 7.1. Sudoku là một bài toán tô màu đồ thị

**Đồ thị Sudoku.** Đồ thị có 81 **đỉnh** (một đỉnh cho mỗi ô) và 810 **cạnh**. Hai đỉnh được nối bằng một cạnh khi hai ô tương ứng cùng hàng, cùng cột hoặc cùng khối. Mỗi đỉnh có đúng 20 đỉnh kề, và 81 × 20 / 2 = 810. Hai ô vừa cùng hàng vừa cùng khối, như R1C1 và R1C3, chỉ được nối bằng **một** cạnh.

**Clique.** Một clique là tập đỉnh mà hai đỉnh bất kỳ trong tập đều có cạnh nối. Chín ô của một hàng đôi một cùng hàng, nên tạo thành một clique 9 đỉnh; tương tự với mỗi cột và mỗi khối. Đồ thị Sudoku có **27 clique 9 đỉnh**.

**Số màu cần là 9.** Các đỉnh trong một clique phải có màu đôi một khác nhau, nên một clique 9 đỉnh cần đúng 9 màu. Vậy mọi phép tô hợp lệ cần ít nhất 9 màu, và 9 màu là đủ vì mọi đề Sudoku có lời giải đều có phép tô 9 màu. Mỗi chữ số là một màu; các ô cho sẵn là các đỉnh đã có màu từ đầu.

### 7.2. Bài toán tô màu đồ thị cổ điển

Phần này nói về đồ thị bất kỳ.

**Định nghĩa.** Một đồ thị gồm một tập **đỉnh** và một tập **cạnh**, mỗi cạnh nối đúng hai đỉnh. Hai đỉnh được nối bởi một cạnh gọi là **kề nhau**. Một **phép tô màu hợp lệ** gán cho mỗi đỉnh một màu sao cho hai đỉnh kề nhau luôn khác màu. Phép tô **dùng k màu** nếu mọi màu dùng đều nằm trong {1, 2, ..., k}. **Số sắc** của đồ thị là số màu nhỏ nhất mà một phép tô hợp lệ cần. Bài toán có hai dạng:

- **Dạng tối ưu:** tìm một phép tô hợp lệ dùng ít màu nhất, tức dùng đúng số sắc màu.
- **Dạng quyết định:** cho đồ thị và một số k, hỏi đồ thị có tô hợp lệ được bằng k màu hay không.

**Ba ví dụ nhỏ.**

| Đồ thị | Đỉnh | Cạnh | Một phép tô ít màu nhất | Số sắc | Vì sao không thể ít hơn |
| --- | --- | --- | --- | --- | --- |
| Tam giác | A, B, C | AB, BC, CA | A = 1, B = 2, C = 3 | 3 | Ba đỉnh đôi một kề cần ba màu khác nhau |
| Đường 4 đỉnh | A, B, C, D | AB, BC, CD | A = 1, B = 2, C = 1, D = 2 | 2 | Có ít nhất một cạnh nên hai đầu cần hai màu khác nhau |
| Chu trình 5 đỉnh | A, B, C, D, E | AB, BC, CD, DE, EA | A = 1, B = 2, C = 1, D = 2, E = 3 | 3 | Dùng 2 màu thì màu buộc phải xen kẽ A = 1, B = 2, C = 1, D = 2, và E kề cả D (màu 2) lẫn A (màu 1) nên không còn màu nào |

**Cận dưới và cận trên.**

- **Cận dưới từ clique.** Nếu đồ thị có một clique k đỉnh thì cần ít nhất k màu. Với Sudoku, mỗi hàng, cột, khối là clique 9 đỉnh, nên cần ít nhất 9 màu.
- **Cận trên từ bậc lớn nhất.** Gọi Δ là số đỉnh kề lớn nhất của một đỉnh. Thuật toán tham lam (mô tả bên dưới) theo thứ tự đỉnh bất kỳ luôn dùng không quá Δ + 1 màu: khi tô một đỉnh, nó có không quá Δ đỉnh kề, nên không quá Δ màu bị cấm, và trong Δ + 1 màu còn ít nhất một màu dùng được. Cận này không phải lúc nào cũng chặt: tam giác (Δ = 2) có số sắc 3 = Δ + 1, nhưng đường 4 đỉnh (Δ = 2) có số sắc chỉ là 2. Với Sudoku, Δ = 20, nên tham lam theo thứ tự bất kỳ chỉ bảo đảm không quá 21 màu trong khi bài toán cần đúng 9. Khoảng cách từ 21 xuống 9 là lý do tham lam đơn thuần không đủ cho Sudoku.

**Thuật toán tham lam và sự phụ thuộc vào thứ tự.** Tham lam sắp các đỉnh theo một thứ tự; lần lượt với mỗi đỉnh, nó tìm các màu đang bị cấm (màu của các đỉnh kề đã tô) rồi tô đỉnh bằng màu nhỏ nhất không bị cấm. Kết quả phụ thuộc vào thứ tự. Ví dụ, xét đồ thị 6 đỉnh a1, a2, a3, b1, b2, b3, trong đó ai nối với bj khi và chỉ khi i khác j (6 cạnh: a1–b2, a1–b3, a2–b1, a2–b3, a3–b1, a3–b2). Giữa hai đỉnh a không có cạnh và giữa hai đỉnh b cũng không, nên có thể tô mọi a màu 1 và mọi b màu 2: số sắc là 2.

*Thứ tự a1, a2, a3, b1, b2, b3:* a1, a2, a3 đều được màu 1 (không bị cấm gì); b1, b2, b3 đều kề với một đỉnh a màu 1 nên được màu 2. Dùng **2 màu**, đúng số sắc.

*Thứ tự a1, b1, a2, b2, a3, b3:*

| Bước | Đỉnh | Màu bị cấm | Màu được tô |
| --- | --- | --- | --- |
| 1 | a1 | không có | 1 |
| 2 | b1 | không có (b1 không kề a1) | 1 |
| 3 | a2 | {1} (kề b1) | 2 |
| 4 | b2 | {1} (kề a1) | 2 |
| 5 | a3 | {1, 2} (kề b1 và b2) | 3 |
| 6 | b3 | {1, 2} (kề a1 và a2) | 3 |

Dùng **3 màu**, nhiều hơn số sắc, chỉ vì thứ tự khác.

**DSATUR chọn thứ tự động.** Thay vì sắp thứ tự trước, DSATUR chọn đỉnh kế tiếp **sau mỗi lần tô** dựa trên độ bão hòa (định nghĩa ở mục 7.4). Trên đồ thị trên, khi hòa chọn theo thứ tự a1, a2, a3, b1, b2, b3:

| Bước | Đỉnh được chọn | Độ bão hòa | Số đỉnh kề chưa tô | Màu bị cấm | Màu được tô |
| --- | --- | --- | --- | --- | --- |
| 1 | a1 | 0 | 2 | không có | 1 |
| 2 | b2 | 1 | 1 | {1} | 2 |
| 3 | a3 | 1 | 1 | {2} | 1 |
| 4 | b1 | 1 | 1 | {1} | 2 |
| 5 | a2 | 1 | 1 | {2} | 1 |
| 6 | b3 | 1 | 0 | {1} | 2 |

Kết quả dùng 2 màu, đúng số sắc. DSATUR luôn cho đúng số sắc trên **đồ thị hai phía** (đồ thị mà các đỉnh chia được thành hai nhóm sao cho mọi cạnh nối hai nhóm), trong đó có đồ thị này; trên đồ thị tổng quát nó chỉ là heuristic, không bảo đảm tối ưu.

**Các họ thuật toán tô màu.**

- **Tham lam theo thứ tự cho trước**, có thể sắp theo bậc giảm dần.
- **DSATUR** (Brélaz, 1979): chọn đỉnh động theo độ bão hòa.
- **RLF, Recursive Largest First** (Leighton, 1979): tô từng màu một, mỗi màu là một tập đỉnh đôi một không kề nhau.
- **Thuật toán chính xác:** nhánh cận dựa trên DSATUR, thử các màu có thể cho một đỉnh và lùi khi hết cách.
- **Tìm kiếm cục bộ:** tabu, ủ mô phỏng, thuật toán di truyền.

### 7.3. Độ khó

**Sudoku khác bài toán cổ điển ở các điểm sau:**

| | Tô màu đồ thị cổ điển | Sudoku |
| --- | --- | --- |
| Đồ thị | Bất kỳ | Đồ thị Sudoku cố định, 81 đỉnh, 810 cạnh |
| Số màu | Chưa biết, phải tìm số màu ít nhất | Cố định là 9 |
| Đỉnh đã có màu từ đầu | Không có | Có: các ô cho sẵn, màu không được đổi |
| Câu hỏi | Dùng ít nhất bao nhiêu màu, và tô thế nào | Có tô hợp lệ được các đỉnh còn lại bằng 9 màu hay không, và tô thế nào |

Bài toán của Sudoku có tên là **mở rộng phép tô màu dở dang** (precoloring extension): cho trước màu của một số đỉnh, hỏi có mở rộng thành một phép tô hợp lệ cho toàn bộ đồ thị hay không.

**Độ khó tính toán.** Dạng quyết định của tô màu đồ thị với k = 2 giải nhanh: tô lần lượt các đỉnh xen kẽ hai màu và kiểm tra có mâu thuẫn không. Với k từ 3 trở lên, bài toán là **NP-đầy-đủ** (Karp, 1972 cho dạng tổng quát; Garey, Johnson và Stockmeyer, 1976 cho k = 3). Với bảng Sudoku tổng quát n² × n² ô, bài toán hoàn thành một đề cũng là NP-đầy-đủ (Yato và Seta, 2003, dựa trên kết quả của Colbourn, 1984, về hoàn thành hình vuông Latin riêng phần).

**NP-đầy-đủ nghĩa là gì.** Các khái niệm dưới đây dùng cho **bài toán quyết định**, tức bài toán có câu trả lời "có" hoặc "không", chẳng hạn "đề Sudoku này có lời giải không".

- **Thời gian đa thức:** một thuật toán chạy trong thời gian đa thức nếu số bước tăng không nhanh hơn một lũy thừa cố định của kích thước đầu vào (ví dụ không quá n² hoặc n³ khi đầu vào cỡ n). Các bài toán giải được như vậy thuộc lớp **P**.
- **Lớp NP:** bài toán thuộc **NP** nếu khi ai đó đưa ra một đáp án đề xuất thì ta kiểm tra đáp án đó đúng hay sai được trong thời gian đa thức. Chữ N trong NP là "không tất định" (nondeterministic), không có nghĩa là "không đa thức". Mọi bài toán thuộc P đều thuộc NP.
- **NP-đầy-đủ:** bài toán thuộc NP và **khó ít nhất bằng mọi bài toán khác trong NP**: nếu có người tìm được thuật toán đa thức cho một bài toán NP-đầy-đủ thì mọi bài toán trong NP đều giải được trong thời gian đa thức. Cách chứng minh thường dùng là biến đổi một bài toán NP-đầy-đủ đã biết thành bài toán mới trong thời gian đa thức.
- **Câu hỏi chưa có lời đáp:** chưa ai tìm được thuật toán đa thức cho bất kỳ bài toán NP-đầy-đủ nào, và cũng chưa ai chứng minh được rằng không tồn tại. Đó là bài toán "P so với NP".

| Khái niệm | Với Sudoku 9 × 9 | Với tô màu đồ thị |
| --- | --- | --- |
| Kiểm tra một đáp án đề xuất (điều kiện để thuộc NP) | Cho một bảng đã điền kín, duyệt 810 cạnh và so sánh màu hai đầu: 810 phép so sánh, là đa thức | Cho một phép tô, duyệt mọi cạnh và so sánh màu hai đầu |
| Tìm đáp án | Nếu thử mọi cách điền 51 ô trống mà không xét luật thì có 9^51 ≈ 4,6 × 10^48 cách; con số chỉ để thấy cỡ lớn, vì thuật toán thực tế không thử hết | Tìm phép tô dùng đúng k màu, k từ 3 trở lên, là NP-đầy-đủ |
| Câu trả lời "có/không" | Đề này có lời giải không | Đồ thị này có tô được bằng k màu không |

**Điều NP-đầy-đủ không có nghĩa.** NP-đầy-đủ nói về **trường hợp xấu nhất khi kích thước bài toán tăng dần**, không nói rằng mọi đề Sudoku 9 × 9 đều chậm. Bảng 9 × 9 cố định chỉ có hữu hạn trường hợp, và các bộ giải tối ưu giải một đề khó chỉ trong cỡ trăm micro giây (theo số đo của tác giả bộ giải Tdoku, khoảng 77,5 micro giây cho một đề thuộc nhóm khó nhất trên máy của ông). Ngược lại, quay lui thuần vẫn có thể rất chậm ngay trên bảng 9 × 9, như số đếm ở mục 7.5. Vì vậy cách chọn thứ tự xét ô tạo ra khác biệt lớn.

### 7.4. DSATUR cho Sudoku

**Độ bão hòa.** DSATUR do Daniel Brélaz đề xuất năm 1979. **Độ bão hòa** (saturation degree) của một đỉnh chưa tô là số màu khác nhau đang xuất hiện ở các đỉnh kề đã tô của nó. Trong Sudoku, đó là số chữ số khác nhau đã xuất hiện ở 20 ô nhìn thấy ô đó, tức số màu bị cấm:

> độ bão hòa của một ô = số màu bị cấm = 9 − số ứng viên của ô đó.

Ví dụ trên đề ở phần 2: 20 ô nhìn thấy R5C5 đã chứa tám chữ số khác nhau 1, 2, 3, 4, 6, 7, 8, 9, nên độ bão hòa của R5C5 là 8 và ứng viên còn lại chỉ có {5}.

**Thuật toán DSATUR (tham lam, không quay lui).** Sau khi tô xong các đỉnh cho sẵn, lặp lại cho đến khi mọi đỉnh có màu:

1. Trong các đỉnh chưa tô, chọn đỉnh có **độ bão hòa lớn nhất**.
2. Nếu hòa, chọn đỉnh có **nhiều đỉnh kề chưa tô nhất** (bậc lớn nhất trong đồ thị con gồm các đỉnh chưa tô).
3. Nếu vẫn hòa, chọn theo thứ tự cố định (ví dụ chỉ số nhỏ nhất).
4. Tô đỉnh đã chọn bằng **màu nhỏ nhất** không trùng màu của đỉnh kề nào.

(Bản gốc của Brélaz cho bài toán tô màu cổ điển bắt đầu bằng việc tô đỉnh có bậc lớn nhất màu 1; với Sudoku, các đỉnh cho sẵn đã có màu nên bước đó không cần.)

**Ví dụ phá hòa trên đề ở phần 2.** Lúc đầu có bốn đỉnh cùng độ bão hòa lớn nhất là 8:

| Đỉnh | Độ bão hòa | Số đỉnh kề chưa tô | Ứng viên |
| --- | --- | --- | --- |
| R5C5 | 8 | 10 | {5} |
| R7C6 | 8 | 11 | {7} |
| R7C9 | 8 | 11 | {4} |
| R8C8 | 8 | 11 | {3} |

Bước 2 của DSATUR chọn đỉnh có nhiều đỉnh kề chưa tô nhất, là 11; ba đỉnh hòa ở mức đó (R7C6, R7C9, R8C8) nên bước 3 chọn chỉ số nhỏ nhất, R7C6. MRV ở phần 3, duyệt theo thứ tự trong danh sách, chọn R5C5. Cả hai cách đều chọn đỉnh có độ bão hòa 8; chúng chỉ khác ở quy tắc phá hòa.

**Tám lần chọn đầu tiên của DSATUR trên đề này:**

| Lần chọn | Đỉnh | Độ bão hòa | Số đỉnh kề chưa tô | Ứng viên | Màu được tô |
| --- | --- | --- | --- | --- | --- |
| 1 | R7C6 | 8 | 11 | {7} | 7 |
| 2 | R8C8 | 8 | 11 | {3} | 3 |
| 3 | R8C7 | 8 | 11 | {6} | 6 |
| 4 | R5C5 | 8 | 10 | {5} | 5 |
| 5 | R6C4 | 8 | 11 | {9} | 9 |
| 6 | R4C4 | 8 | 10 | {7} | 7 |
| 7 | R5C2 | 8 | 10 | {2} | 2 |
| 8 | R5C8 | 8 | 8 | {9} | 9 |

Mỗi lần tô một đỉnh làm tăng độ bão hòa của các đỉnh kề, nên các đỉnh mới đạt độ bão hòa 8 xuất hiện liên tục. Mọi lần chọn ở đây chỉ còn một màu hợp lệ nên không có lần đoán nào. Trên toàn bộ 51 ô của đề này, DSATUR tham lam tô xong mà không thất bại.

### 7.5. Vì sao tham lam chưa đủ, và DSATUR có quay lui

**Một đề khó: 17 ô cho sẵn.** Đề dưới đây chỉ có 17 ô cho sẵn, có lời giải duy nhất (đã kiểm tra bằng một chương trình đếm lời giải), và 17 là số ô cho sẵn nhỏ nhất có thể có của một đề có lời giải duy nhất:

```
5 . . | . . . | 3 7 .
. . . | 6 . . | . . .
. . . | . . . | . . .
------+-------+------
7 . . | 5 4 . | . . .
. 4 . | . . . | . . 2
. . . | 1 . . | 6 . .
------+-------+------
. 6 . | . 8 3 | . . .
. . . | . . 2 | . 4 .
. . 1 | . . . | . . .
```

Lời giải duy nhất của đề này là:

```
5 8 6 | 2 9 4 | 3 7 1
1 7 3 | 6 5 8 | 4 2 9
4 2 9 | 3 7 1 | 5 6 8
------+-------+------
7 1 2 | 5 4 6 | 9 8 3
6 4 5 | 8 3 9 | 7 1 2
9 3 8 | 1 2 7 | 6 5 4
------+-------+------
2 6 4 | 7 8 3 | 1 9 5
3 5 7 | 9 1 2 | 8 4 6
8 9 1 | 4 6 5 | 2 3 7
```

**Mười một bước đầu của DSATUR tham lam.** Cột "Có phải đoán" là "có" khi ô còn từ hai màu hợp lệ trở lên, vì khi đó màu nhỏ nhất chỉ là một lựa chọn trong số nhiều.

| Bước | Ô | Độ bão hòa | Số ô kề chưa điền | Màu hợp lệ | Có phải đoán | Màu được tô | Màu trong lời giải đúng |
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

**Lỗi nằm ở bước 1 nhưng chỉ lộ ra ở bước 11.**

- **Bước 1 là chỗ sai đầu tiên.** R8C4 còn hai màu hợp lệ là 7 và 9. Tham lam tô màu nhỏ nhất là 7, nhưng lời giải cần 9. Tại bước này không có thông tin nào để biết 7 là sai, vì cả hai màu đều chưa vi phạm gì.
- **Từ bước 2 trở đi bảng đã trái với lời giải đúng.** Chữ số 7 đặt nhầm ở R8C4 làm đổi ứng viên của các ô trong cột 4, hàng 8 và khối 8, nên các bước sau được chọn trên một trạng thái sai. Màu ở các bước 2, 3, 8, 9 khác lời giải đúng là hệ quả của bước 1, không phải các sai sót độc lập.
- **Bước 11: R5C4 hết màu.** R5C4 có độ bão hòa 9, nghĩa là cả chín chữ số đã xuất hiện ở 20 ô nhìn thấy nó: ngõ cụt theo dấu hiệu 1. Cụ thể, cột 4 đã có tám chữ số 1, 3, 4, 5, 6, 7, 8, 9 và R5C4 là ô trống cuối của cột nên chỉ còn thiếu chữ số 2; nhưng hàng 5 đã có 2 ở R5C9. Chữ số 7 chặn ở R8C4, chính là chữ số tô nhầm ở bước 1.

**Vì sao tham lam không sửa được.** Khoảng cách giữa chỗ sai (bước 1) và chỗ phát hiện (bước 11) là 10 lần tô. Thuật toán tham lam không có cơ chế quay lại bước 1 để thử màu 9, nên chỉ có thể dừng và báo thất bại. DSATUR có quay lui xử lý đúng chỗ này: khi gặp ngõ cụt ở bước 11 nó lùi về lần tô gần nhất còn màu chưa thử (bước 8, R1C5, còn màu 9), thử màu đó, và nếu lại gặp ngõ cụt thì lùi dần về các lần tô cũ hơn còn màu chưa thử, cho đến khi đổi đúng bước 1.

**Khi nào tham lam thành công.** Tham lam thành công khi mọi lần tô đều chỉ có một màu hợp lệ, vì khi đó không có lựa chọn nào để chọn sai. Trên đề 30 ô ở phần 2, cả 51 bước chỉ có một màu hợp lệ nên DSATUR tham lam thành công. Trên đề 17 ô, năm trong mười bước đầu có từ hai màu hợp lệ trở lên, và một lựa chọn sai là đủ để thất bại.

**DSATUR chính xác (có quay lui).** Để luôn tìm ra lời giải nếu có, thay bước 4 bằng việc thử **lần lượt mọi màu hợp lệ** của đỉnh đã chọn: tô màu đó, tiếp tục đệ quy, và nếu gặp ngõ cụt thì lùi để thử màu kế tiếp:

```
giai():
    nếu không còn ô trống: ghi nhận lời giải
    chọn ô trống có số màu bị cấm lớn nhất
        (nếu hòa: chọn ô có nhiều ô nhìn thấy còn trống nhất; nếu vẫn hòa: chỉ số nhỏ nhất)
    với mỗi chữ số hợp lệ của ô đó (tăng dần): điền, gọi giai(), rồi lùi (xóa chữ số vừa điền)
```

Trong lý thuyết tô màu đồ thị tổng quát, thuật toán chính xác kiểu này gọi là thuật toán **nhánh cận** dựa trên DSATUR; với Sudoku số màu cố định là 9 nên mỗi nhánh chỉ là một ứng viên của đỉnh.

**Số đếm so sánh.** Bảng dưới so sánh ba cách chọn ô trên hai đề. "Số lần điền thử" là số lần đặt một chữ số vào một ô (kể cả lần sau đó bị lùi). "Số lần đoán" đếm các lần đặt ở ô có từ hai ứng viên trở lên. "Số ngõ cụt" là số lần chọn ra một ô không còn ứng viên. Mọi cách dừng khi tìm ra lời giải đầu tiên, các chữ số của một ô được thử theo thứ tự tăng dần, và có giới hạn 3.000.000 lần điền thử. Ba cách chọn là: (a) **thứ tự cố định**: ô trống theo thứ tự duyệt bảng (phần 2); (b) **ít ứng viên nhất**: khi hòa chọn ô có chỉ số nhỏ nhất (phần 3); (c) **DSATUR**: khi hòa chọn ô có nhiều ô kề chưa tô nhất, rồi chỉ số nhỏ nhất.

| Đề | Cách chọn ô | Số lần điền thử | Số lần đoán | Số ngõ cụt | Kết quả |
| --- | --- | --- | --- | --- | --- |
| 30 ô | (a) Thứ tự cố định | 4.208 | 2.330 | 1.246 | Giải được |
| 30 ô | (b) Ít ứng viên nhất | 51 | 0 | 0 | Giải được |
| 30 ô | (c) DSATUR | 51 | 0 | 0 | Giải được |
| 17 ô | (a) Thứ tự cố định | 3.000.001 (dừng ở giới hạn) | 1.775.271 | 1.029.849 | Chưa giải được khi dừng |
| 17 ô | (b) Ít ứng viên nhất | 257.157 | 73.721 | 36.856 | Giải được |
| 17 ô | (c) DSATUR | 45.754 | 13.270 | 6.632 | Giải được |

Các số đếm do một chương trình ngắn tính ra; kết quả tất định nên có thể lặp lại khi dùng đúng các quy tắc trên. Ba điều rút ra, kèm giới hạn của chúng:

- Việc chọn ô có ảnh hưởng rất lớn: trên đề 17 ô, thứ tự cố định không giải xong trong ba triệu lần điền thử, còn hai cách chọn thông minh giải được trong vài trăm nghìn hoặc vài chục nghìn.
- Trên đề 17 ô này, DSATUR dùng ít lần điền thử hơn nhiều so với cách "ít ứng viên nhất" phá hòa theo chỉ số (45.754 so với 257.157). Đây chỉ là **một đề**, và kết quả phụ thuộc vào luật phá hòa: một cách phá hòa khác của "ít ứng viên nhất" (ví dụ theo vị trí trong một danh sách đã bị đổi chỗ như ở phần 3) cho số khác, nên không thể kết luận luật phá hòa của DSATUR luôn tốt hơn nếu chưa chạy trên một tập đề nhiều mức khó.
- Bảng chỉ đếm số lần điền thử, **không đo thời gian**. Phá hòa theo số ô kề chưa tô tốn thêm công tính ở mỗi bước, nên ít bước hơn chưa chắc nhanh hơn.

### 7.6. Các hướng tiếp cận

Cùng một mô hình tô màu, có nhiều họ thuật toán khác nhau.

**Hướng A: quay lui chính xác với DSATUR.** Chọn đỉnh theo độ bão hòa, thử lần lượt các màu hợp lệ, lùi khi gặp ngõ cụt (mục 7.5). Luôn tìm ra lời giải nếu có, và chứng minh được đề vô nghiệm khi đã thử hết các nhánh.

**Hướng B: tô màu tham lam, không quay lui.** Chọn đỉnh theo DSATUR (hoặc theo một thứ tự cố định) rồi tô màu nhỏ nhất hợp lệ, không bao giờ quay lại. Rất nhanh và rất ngắn để cài đặt, nhưng không bảo đảm tìm ra lời giải: ở mục 7.4 và 7.5 nó thành công trên đề 30 ô và thất bại trên đề 17 ô. Giá trị của hướng này là làm **mốc so sánh**, cho thấy vì sao cần quay lui.

**Hướng C: tô màu theo từng màu (kiểu RLF).** Hai hướng trên chọn một đỉnh rồi chọn màu cho nó. Hướng C làm ngược lại: **chọn một màu rồi chọn tất cả các đỉnh nhận màu đó**. Ý tưởng lấy từ thuật toán RLF (Leighton, 1979), vốn xây dựng lần lượt các **tập độc lập** (tập đỉnh đôi một không kề nhau), mỗi tập là một màu. Với Sudoku, màu d là chữ số d. Chữ số d xuất hiện đúng một lần trong mỗi hàng, cột, khối, nên tập đỉnh màu d có đúng 9 đỉnh, không hai đỉnh nào cùng hàng, cột hoặc khối. Các bước: chọn một chữ số d; xác định các ô đã cho sẵn d (chúng đã chiếm một số hàng, cột, khối); chọn nốt các ô trống còn lại cho d, mỗi hàng, cột và khối còn thiếu đúng một ô; chuyển sang chữ số kế tiếp và lùi nếu một chữ số không còn cách đặt hợp lệ.

*Ví dụ trên đề ở phần 2.* Chữ số 5 đã cho sẵn ở R1C1, R2C6 và R8C9; ba ô này chiếm các hàng 1, 2, 8, các cột 1, 6, 9 và các khối 1, 2, 9. Cần chọn thêm 6 ô trống nằm ở các hàng 3, 4, 5, 6, 7, 9, các cột 2, 3, 4, 5, 7, 8 và các khối 3 đến 8, mỗi hàng, cột và khối đúng một ô. Hướng này không dùng độ bão hòa, và việc chọn 6 ô thỏa cả ba điều kiện có thể có nhiều cách.

**Hướng D: tô màu kết hợp lan truyền ràng buộc.** Vẫn dùng DSATUR để chọn đỉnh, nhưng **sau mỗi lần tô thì suy luận thêm** trước khi đoán, đúng như các luật ở phần 4 và 5. Bằng ngôn ngữ của tô màu đồ thị:

- Luật 1 (phần 4): sau khi tô một đỉnh, màu đó bị loại khỏi tập màu còn dùng được của 20 đỉnh kề. Nếu một đỉnh chỉ còn đúng một màu thì tô nó luôn. Trong bài toán thỏa mãn ràng buộc, thao tác này gọi là **kiểm tra tiến** (forward checking).
- Luật 2 (phần 4): một clique 9 đỉnh phải dùng đủ 9 màu khác nhau. Nếu màu d chỉ còn dùng được ở đúng một đỉnh của clique thì đỉnh đó phải nhận màu d.
- Ứng viên bị khóa (phần 5): kết hợp thông tin của hai clique cắt nhau (một hàng và một khối).

Hướng này mạnh hơn hướng A rất nhiều vì giảm số lần đoán, và là cách các bộ giải nhanh làm, chỉ khác ở cách biểu diễn dữ liệu.

**Hướng E: tìm kiếm cục bộ với số màu cố định là 9.** Hướng này không quay lui. Nó bắt đầu từ một phép tô **không hợp lệ** rồi sửa dần đến khi hợp lệ:

1. **Tô ban đầu:** giữ màu các đỉnh cho sẵn, tô các đỉnh còn lại ngẫu nhiên (có thể ép mỗi khối đủ 9 chữ số để giảm số trường hợp).
2. **Hàm mục tiêu:** số cạnh có hai đầu cùng màu, tính trên cả 810 cạnh. Phép tô hợp lệ khi và chỉ khi giá trị này bằng 0.
3. **Bước đi:** chọn một đỉnh không cho sẵn đang nằm trên một cạnh xung đột rồi đổi màu của nó (hoặc hoán đổi màu của hai đỉnh cùng khối), chọn bước làm hàm mục tiêu giảm nhiều nhất.
4. **Thoát khỏi điểm kẹt:** nếu không còn bước nào làm giảm hàm mục tiêu, **tìm kiếm tabu** cấm đảo ngược các bước vừa làm trong một số bước; **ủ mô phỏng** chấp nhận bước làm tăng hàm mục tiêu với xác suất giảm dần theo thời gian.

*Ví dụ đếm xung đột.* Trên lời giải đúng của đề ở phần 2, hàm mục tiêu bằng 0. Nếu đổi chữ số ở R1C3 từ 4 thành 5, hàm mục tiêu thành 2: cạnh R1C1 – R1C3 (cùng hàng 1 và khối 1; R1C1 đã là 5) và cạnh R1C3 – R9C3 (cùng cột 3; R9C3 trong lời giải đúng là 5) đều có hai đầu cùng màu 5.

Hướng này khác về bản chất: nó **không bảo đảm** tìm ra lời giải dù lời giải tồn tại, không chứng minh được đề vô nghiệm hay có nghiệm duy nhất, và kết quả phụ thuộc vào ngẫu nhiên nên cần chạy nhiều lần. Bù lại nó dùng chính khái niệm "cạnh xung đột" của lý thuyết đồ thị.

**Hướng F: chuyển sang mô hình khác.** Biến tô màu thành bài toán quy hoạch tuyến tính nguyên (ILP) hoặc bài toán thỏa mãn công thức logic (SAT): mỗi cặp (đỉnh v, màu c) là một biến 0/1 (81 × 9 = 729 biến), mỗi đỉnh có đúng một màu, và với mỗi cạnh (u, v) và mỗi màu c thì "u và v không cùng nhận màu c" (810 × 9 = 7.290 ràng buộc cạnh). Sau đó giao cho một bộ giải tổng quát. Hướng này không còn dùng thuật toán tô màu riêng.

**Bảng tóm tắt.**

| Hướng | Bảo đảm tìm ra lời giải nếu có | Chứng minh được đề vô nghiệm | Có quay lui |
| --- | --- | --- | --- |
| A. Quay lui DSATUR | Có | Có | Có |
| B. Tham lam không quay lui | Không | Không | Không |
| C. Theo từng màu (RLF) | Có, nếu thêm quay lui | Có, nếu thêm quay lui | Cần |
| D. DSATUR + lan truyền ràng buộc | Có | Có | Có |
| E. Tìm kiếm cục bộ (tabu, ủ mô phỏng) | Không | Không | Không |
| F. ILP hoặc SAT | Có | Có | Do bộ giải |

---

## 8. Tài liệu tham khảo và phạm vi của bài viết

**Tài liệu tham khảo.**

- Peter Norvig, "Solving Every Sudoku Puzzle", https://norvig.com/sudoku.html (lan truyền ràng buộc và tìm kiếm).
- Daniel Brélaz, "New methods to color the vertices of a graph", Communications of the ACM, 1979 (DSATUR); trang tổng quan: https://en.wikipedia.org/wiki/DSatur
- Frank Thomson Leighton, "A graph coloring algorithm for large scheduling problems", Journal of Research of the National Bureau of Standards, 1979 (RLF).
- Richard Karp, "Reducibility among combinatorial problems", 1972; Michael Garey, David Johnson, Larry Stockmeyer, "Some simplified NP-complete graph problems", Theoretical Computer Science, 1976.
- Charles Colbourn, "The complexity of completing partial Latin squares", Discrete Applied Mathematics, 1984.
- Gary McGuire, Bastian Tugemann, Gilles Civario, "There is no 16-clue Sudoku: solving the Sudoku minimum number of clues problem via hitting set enumeration", Experimental Mathematics, 2014 (không tồn tại đề có lời giải duy nhất với 16 ô cho sẵn).
- Takayuki Yato, Takahiro Seta, "Complexity and completeness of finding another solution and its application to puzzles", IEICE Transactions, 2003: https://global.ieice.org/en_transactions/fundamentals/10.1587/e86-a_5_1052/_p
- Bài viết thiết kế của tác giả bộ giải Tdoku (so sánh các cách biểu diễn và các luật suy luận trong bộ giải nhanh).
- Sudopedia (https://www.sudopedia.org) và hướng dẫn của phần mềm HoDoKu (https://hodoku.sourceforge.net) cho tên gọi và mô tả các kỹ thuật của người chơi; Sudoku Explainer của Nicolas Juillerat cho cách chấm độ khó.

**Phạm vi và độ tin cậy.**

- Các **số đếm** ở phần 2, 3 và mục 7.4, 7.5 (số ứng viên, độ bão hòa, các bước của DSATUR, số lần điền thử, số lời giải của đề 17 ô) được tính bằng một chương trình ngắn trên hai đề cụ thể; kết quả tất định nên kiểm tra lại được. Chúng không phải số đo thời gian.
- Các ví dụ ở phần 6 là ví dụ minh họa dựng riêng, mỗi ví dụ đã được kiểm tra bằng lập luận tại chỗ nhưng không lấy từ một đề cụ thể.
- Các phát biểu về độ phức tạp, các bài báo và các tên kỹ thuật dựa trên kiến thức chung và chưa được đối chiếu từng câu với toàn văn các nguồn; các nguồn ở trên để tra cứu thêm.
- Phát biểu "khoảng 45% đề 17 ô cho sẵn giải được chỉ bằng đơn trần và đơn ẩn" và các số đo của Norvig là của các tác giả đó, không do bài viết này đo.
