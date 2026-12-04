# Ghi chú học Git và GitHub

File này ghi lại những gì bạn đã nắm và những gì cần học tiếp sau mỗi bài của [thuc-hanh-git.md](thuc-hanh-git.md). Mỗi lần bạn xong một bài, mình thêm một mục mới ở cuối.

## Sau Bài 0 (2026-10-12)

### 1. Bài 0 giúp bạn làm được gì

- Mở Git Bash và kiểm tra Git bằng `git --version`.
- Xem tên và email đã khai báo bằng `git config --global user.name` và `git config --global user.email`.
- Vào thư mục thực hành bằng `cd`, liệt kê file bằng `ls` (có `-a` thì hiện cả file ẩn), và đọc nội dung file bằng `cat`.

### 2. Các khái niệm bạn đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| Git | Chương trình cài riêng trên máy (Windows không có sẵn), theo dõi thay đổi của một thư mục dự án. |
| Terminal, shell, dấu nhắc | Terminal là cửa sổ nhận phím và hiện chữ. Shell là chương trình hiểu lệnh bạn gõ. Dấu nhắc là chữ do shell in ra khi sẵn sàng nhận lệnh. |
| Git Bash | Bộ gồm cửa sổ `mintty`, shell `bash`, các lệnh kiểu Linux (`ls`, `cp`, `sed`, `cat`) và `git`. Lệnh `git ...` chạy giống nhau ở PowerShell và Git Bash; các lệnh phụ như `cp`, `sed`, `cat` thì phụ thuộc shell. |
| Khung của một lệnh | `git <lệnh con> [tùy chọn] [đối số]`. Ví dụ `git config --global user.name`: lệnh con là `config`, tùy chọn là `--global`, đối số là `user.name`. |
| Config (thiết lập) | Các file văn bản gồm dòng `[nhóm]` và `tên = giá trị`. Có ba mức: system (cả máy), global (`C:\Users\7\.gitconfig`, áp dụng cho mọi kho của bạn), local (`.git/config`, riêng từng kho). Git đọc theo thứ tự system, global, local, và file đọc sau thắng. |
| `git config` | Không có giá trị phía sau thì đọc, có giá trị thì ghi. `.git/config` không bị gửi đi khi `push`. |
| Kho | Thư mục dự án có kèm thư mục con `.git`. `.git` chỉ xuất hiện sau `git init` hoặc `git clone`. |
| Thư mục `.git` | Thư mục ẩn, nằm trên máy bạn, chứa commit, thiết lập và thông tin nhánh. GitHub giữ một kho riêng ở máy chủ của họ. |
| Commit | Bản ghi cố định gồm nội dung đầy đủ các file tại một thời điểm, tên và email người tạo, thời gian và lời mô tả. Mỗi file có hai bản: bản trên ổ đĩa và bản trong commit. |
| Nhánh | Một cái tên trỏ tới một commit. `init.defaultBranch` là tên nhánh đầu tiên của kho mới (trên máy bạn là `main`). |
| LF và CRLF | Hai kiểu lưu chỗ xuống dòng: LF dùng một ký tự `\n`, CRLF dùng hai ký tự `\r\n`. |
| `.gitattributes` | File quy tắc nằm trong dự án và được commit, nên cả nhóm dùng chung. Dòng `* text=auto eol=lf` nghĩa là mọi file văn bản dùng LF, cả trong commit lẫn trên ổ đĩa. |
| `README` | File giới thiệu dự án ở thư mục gốc. Đuôi `.md` là Markdown (văn bản có dấu hiệu trình bày), đuôi `.txt` là văn bản thường. |
| `nguyen-lieu` | Dự án mẫu 7 file để Git có thứ theo dõi. Bạn không sửa nó, mỗi bài chép nó sang thư mục `baiNN`. |

### 3. Một điều cần nhớ về thư mục thực hành

`thuc-hanh-git` và `nguyen-lieu` là thư mục thường, chưa phải kho. Mỗi `baiNN` sẽ trở thành một kho riêng khi bạn chạy `git init -b main` ở đầu bài.

### 4. Các lệnh đã gặp hoặc đã được giải thích

| Lệnh | Việc làm | Trạng thái |
| --- | --- | --- |
| `git --version` | In phiên bản Git | đã dùng ở Bài 0 |
| `git config --global <khóa>` | Đọc một thiết lập của file global | đã dùng ở Bài 0 |
| `cd`, `ls`, `ls -a`, `cat` | Đổi thư mục, liệt kê file, đọc file | đã dùng ở Bài 0 |
| `git status`, `git diff`, `git add`, `git restore` | Xem file nào đã đổi, xem dòng nào khác, chuẩn bị nội dung cho commit, bỏ sửa chưa commit | đã được giải thích, bạn sẽ tự gõ ở Bài 1 và 2 |
| `git ls-files --eol`, `git check-attr` | Xem kiểu xuống dòng và quy tắc `.gitattributes` của file | chưa cần, gặp lại ở Bài 34 |

### 5. Học tiếp theo thứ tự này

Đường học ngắn nhất (khoảng 199 phút, 3,3 giờ) gồm các bài sau. Bạn đã xong Bài 0.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 1. Kho và commit đầu tiên | Tạo kho bằng `git init`, tạo commit đầu tiên, xem lịch sử bằng `git log --oneline` | kho, commit |
| 2. Ba vùng của Git | Đường đi của một thay đổi qua thư mục làm việc, vùng chuẩn bị, lịch sử; dùng `git status`, `git add` | thư mục làm việc, vùng chuẩn bị, lịch sử |
| 10. Nhánh | Tạo nhánh, commit trên nhánh, chuyển qua lại bằng `git switch` | nhánh |
| 11. Gộp nhánh tiến thẳng | Gộp nhánh bằng `git merge` khi `main` chưa có gì mới | `git merge`, fast-forward |
| 12. Commit gộp | Gộp hai nhánh đã rẽ, thấy commit có hai commit cha | commit gộp |
| 13. Xung đột | Gặp xung đột thật, đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21. Kho từ xa | Dựng kho trung tâm, `clone`, `push` lần đầu | kho từ xa, `origin`, `clone`, `push` |
| 23. Push bị từ chối | Hiểu vì sao `push` bị từ chối và cách xử lý | tiến thẳng khi push |
| 25. Xung đột khi pull | Xung đột ngay lúc `pull`, giải quyết rồi `push` | |
| 38. Kho GitHub | Tạo kho GitHub và đẩy kho thực hành lên (Phần D, mình chưa chạy thử) | `git remote add` |
| 40. Pull request đầu tiên | Một vòng pull request hoàn chỉnh (Phần D, chưa chạy thử) | pull request |

Các bài còn lại là mở rộng, làm khi gặp đúng tình huống trong dự án.

### 6. Những điều bạn chưa cần để làm tiếp

- Cơ chế bên trong của `mintty` và `bash`, cú pháp bash đầy đủ.
- Nội dung từng thư mục trong `.git` và cách mã 40 ký tự được tính (Bài 20 là tùy chọn).
- Các thiết lập Git ngoài `user.name`, `user.email`, `init.defaultBranch`, `core.autocrlf`.
- Chi tiết vì sao `git status` báo chữ `M` ở cột thứ hai mà `git diff` rỗng (Bài 34).

### 7. Việc cần nhớ cho dự án thật (làm sau, không phải bây giờ)

- Khi tạo kho thật ở thư mục dự án, thêm dòng `thuc-hanh-git/` vào `.gitignore` hoặc xóa thư mục thực hành.
- Chép file `.gitattributes` (dòng `* text=auto eol=lf`) vào thư mục gốc của kho thật.
- Tạo `README.md` ở thư mục gốc của kho thật.

## Sau Bài 1 và Bài 2 (2026-10-14)

### 1. Hai bài này giúp bạn làm được gì

- Tạo một kho bằng `git init -b main`, tạo commit bằng `git add` rồi `git commit -m "..."`, xem lịch sử bằng `git log --oneline`.
- Xem tình trạng bằng `git status --short`, xem dòng thay đổi bằng `git diff`, và chọn từng file đưa vào commit.
- Dùng `cp -r ../nguyen-lieu/. .` để chép file mẫu, `git add -A` để chuẩn bị mọi thay đổi một lần, `sed -i` và `echo ... >>` để sửa file theo lệnh.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| `git init -b main` | `git init` tạo thư mục ẩn `.git` trong thư mục hiện tại, biến nó thành kho. `-b main` đặt tên nhánh đầu tiên là `main` để mọi máy cho cùng kết quả. Chạy lại không xóa gì. |
| Mã của commit | Chuỗi 40 ký tự do Git tính ra, dùng làm số định danh của commit. `git log --oneline` chỉ hiện 7 ký tự đầu. |
| Một commit gồm gì | Nội dung đầy đủ của các file tại thời điểm tạo, tên và email người tạo, thời gian, lời mô tả. Xem bằng `git show`. Mốc để quay lại là commit, không phải `push`; chỉ những gì đã commit mới có mốc. |
| Nhánh | Một file nhỏ trong `.git/refs/heads/`, tên file là tên nhánh, nội dung file là mã của một commit. Commit mới trên nhánh thì file đổi sang mã mới, nên nhánh "dời". Gõ tên nhánh có tác dụng như gõ mã commit mới nhất của nhánh. |
| `HEAD` | Con trỏ cho biết bạn đang đứng ở nhánh nào (file `.git/HEAD`, nội dung `ref: refs/heads/main`). |
| Cấu trúc `.git` | Từ ngoài vào trong: kho, `.git`, `refs`, `heads` (các nhánh). Các commit nằm trong `objects`. |
| File được theo dõi và chưa theo dõi | Git thấy file khi quét thư mục, nhưng chỉ theo dõi file đã có bản ghi trong commit hoặc vùng chuẩn bị. File mới là `??` và `git diff` không báo gì về nó cho tới khi `git add`. |
| Vùng chuẩn bị | Nơi Git giữ bản chép các file bạn đã `git add` (file `.git/index`). `git commit` lấy bản trong vùng này, không lấy bản trên ổ đĩa. Sửa file sau khi `add` thì phải `add` lại. |
| Ba nơi của một file | Bản trên ổ đĩa, bản trong vùng chuẩn bị, bản trong commit mới nhất. |
| `git status --short` | Mỗi dòng có hai ký tự rồi tên file. Cột 1 là vùng chuẩn bị so với commit (đã chuẩn bị). Cột 2 là ổ đĩa so với vùng chuẩn bị (chưa chuẩn bị). `M` là sửa, `A` là thêm, `D` là xóa, `??` là file chưa theo dõi, file sạch thì không in. |
| Các dạng `git diff` | `git diff` so ổ đĩa với vùng chuẩn bị. `git diff --staged` (hay `--cached`) so vùng chuẩn bị với commit. `git diff HEAD` so ổ đĩa với commit. |
| `git add -A` | Chuẩn bị mọi thay đổi trong cả kho: file mới, file sửa, file xóa. |

### 3. Lệnh bash mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `echo 'chữ' > file` | Ghi chữ vào file (tạo mới hoặc ghi đè). `>>` thêm vào cuối file. Dấu nháy đơn bảo bash coi mọi thứ bên trong là chữ thường. |
| `cp -r nguồn đích` | Sao chép cả thư mục. Đoạn `/.` ở cuối nguồn lấy luôn file ẩn như `.gitattributes`. Trong Git Bash, `.` là thư mục hiện tại và `..` là thư mục cha. |
| `sed -i 's\|cũ\|mới\|' file` | Thay chữ `cũ` bằng chữ `mới` ngay trong file (chỉ lần xuất hiện đầu tiên trên mỗi dòng). Bạn có thể sửa bằng VS Code thay cho lệnh này; kết quả với Git như nhau. |

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 2: Bài 10, 11, 12, 13, 21, 23, 25, 38, 40. Bài 3 (Đọc lịch sử) không nằm trong đường ngắn nhất nhưng bạn đã chọn làm; nó dạy các cách xem lịch sử nên rất có ích.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 3. Đọc lịch sử | Xem lịch sử toàn bộ, theo file, kèm nội dung thay đổi | `HEAD` là commit mới nhất, `HEAD~1` là commit đứng ngay trước nó |
| 10. Nhánh | Tạo nhánh thứ hai, commit trên nhánh đó, chuyển qua lại bằng `git switch` | `git switch` |
| 11. Gộp nhánh tiến thẳng | Gộp nhánh bằng `git merge` khi `main` chưa có gì mới | `git merge`, fast-forward |
| 12. Commit gộp | Gộp hai nhánh đã rẽ, thấy commit có hai commit cha | commit gộp |
| 13. Xung đột | Gặp xung đột thật, đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21, 23, 25 | Kho từ xa, `clone`, `push`, `push` bị từ chối, xung đột khi `pull` | kho từ xa, `origin` |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Cấu trúc bên trong của `.git/index` và `.git/objects`, cách Git tính mã 40 ký tự.
- Tùy chọn `git commit -a`, sự khác nhau chi tiết giữa `git add -A` và `git add .`, các ký tự trạng thái hiếm như `R` và `U`.
- Cú pháp đầy đủ của `sed`: lệnh này chỉ dùng để chuẩn bị tình huống trong bài.

## Sau Bài 3 (2026-10-14)

### 1. Bài 3 giúp bạn làm được gì

- Tạo nhanh nhiều commit bằng `git commit -am`.
- Xem lịch sử theo nhiều cách: toàn bộ, một dòng mỗi commit, kèm danh sách file đã đổi, và chỉ các commit đã động tới một file.
- Xem chi tiết một commit bất kỳ, và so sánh hai commit với nhau.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| `HEAD`, `HEAD~1`, `HEAD~2` | `HEAD` là commit mới nhất của nhánh bạn đang đứng. `HEAD~1` là commit cha của nó (commit ngay trước đó), `HEAD~2` lùi hai bước. Mỗi commit tự ghi mã của commit cha (dòng `parent`). Hai tên này chỉ đổi khi có commit mới, không đổi khi bạn sửa file mà chưa commit. |
| File "đã được theo dõi" | File mà Git đã có bản ghi (đã `add` và đã commit), xem bằng `git ls-files`. Không liên quan đến việc file là văn bản hay nhị phân. Dòng `text=auto` trong `.gitattributes` chỉ quyết định cách xử lý kiểu xuống dòng. |
| `git commit -am "..."` | Viết gọn của `git add` cho các file đã được theo dõi rồi `git commit`. Lấy cả file đã sửa lẫn file đã xóa, nhưng bỏ qua file mới chưa từng `add`. |
| `git log` | Danh sách nhiều commit, từ mới nhất đi ngược về trước. Mặc định không in nội dung thay đổi. |
| `git show` | Chi tiết một commit (mặc định `HEAD`), kèm nội dung thay đổi (dòng `+` và `-`). `git log -1 -p` cho kết quả giống hệt `git show HEAD`. |

### 3. Các lệnh xem lịch sử đã dùng

| Lệnh | Việc làm |
| --- | --- |
| `git log` | Lịch sử đầy đủ: mã, người tạo, ngày, lời mô tả |
| `git log --oneline` | Mỗi commit một dòng |
| `git log --stat` | Thêm danh sách file đã đổi và số dòng đổi của mỗi commit |
| `git log --oneline -- tên_file` | Chỉ các commit đã động tới file đó (hai dấu gạch ngăn tùy chọn với tên file) |
| `git show HEAD` | Chi tiết commit mới nhất, kèm nội dung thay đổi |
| `git show HEAD~2 --stat` | Chỉ danh sách file của commit lùi hai bước |
| `git diff HEAD~3 HEAD --stat` | So sánh hai commit bất kỳ và liệt kê file khác nhau |

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 3: Bài 10, 11, 12, 13, 21, 23, 25, 38, 40. Bài 4 (`.gitignore`) không nằm trong đường ngắn nhất, nhưng dự án thật có thư mục `build/` nên mình khuyên bạn làm Bài 4 trước khi tạo kho thật.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 4. `.gitignore` | Loại file như `build/` khỏi kho (tùy chọn nhưng sát dự án) | `.gitignore` |
| 10. Nhánh | Tạo nhánh thứ hai, commit trên nhánh đó, chuyển qua lại bằng `git switch` | `git switch` |
| 11. Gộp nhánh tiến thẳng | Gộp nhánh bằng `git merge` khi `main` chưa có gì mới | `git merge`, fast-forward |
| 12. Commit gộp | Gộp hai nhánh đã rẽ, thấy commit có hai commit cha | commit gộp |
| 13. Xung đột | Gặp xung đột thật, đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21, 23, 25 | Kho từ xa, `clone`, `push`, `push` bị từ chối, xung đột khi `pull` | kho từ xa, `origin` |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Commit có hai cha và cách viết `HEAD^` (Bài 12 sẽ cho thấy).
- Cách Git đoán một file là văn bản hay nhị phân.
- Các tùy chọn khác của `git log` như `--graph` (Bài 10 và 12 dùng khi có nhánh) và các bộ lọc theo ngày hay tác giả (Bài 19).

## Sau Bài 4 (2026-10-14)

### 1. Bài 4 giúp bạn làm được gì

- Giả lập kết quả của một lần build (thư mục `build/` có file `.pyd` và `.obj`), rồi loại chúng khỏi kho bằng file `.gitignore`.
- Hỏi Git vì sao một file bị bỏ qua, và xem danh sách các file đang bị bỏ qua.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| `.gitignore` | File văn bản liệt kê các mẫu tên file mà Git bỏ qua, không theo dõi. Mỗi mẫu một dòng, ví dụ `build/`, `__pycache__/`, `*.pyd`, `*.obj`. Chính `.gitignore` phải được commit để cả nhóm dùng chung. |
| Mẫu `build/` | Bỏ qua cả thư mục `build` và mọi thứ bên trong. Mẫu `*.pyd` bỏ qua mọi file có đuôi `.pyd`. |
| Trạng thái `!!` | `git status --short --ignored` đánh dấu `!!` cho file hoặc thư mục bị bỏ qua. |
| Dòng gom thư mục | Khi mọi thứ trong một thư mục cùng trạng thái, `git status` chỉ in tên thư mục (`?? build/` hay `!! build/`). Thêm `-uall` để thấy từng file. Nếu thấy `?? build/` thì có thể có file chưa bị bỏ qua nằm trong đó. |
| Ngoại lệ trong `.gitignore` | Dòng `build/` không cho mở lại từng file bên trong bằng dấu `!`. Muốn giữ một file thì dùng `build/*` rồi `!build/tên_file`. |
| `git add -f` | Ép đưa một file bị bỏ qua vào vùng chuẩn bị. Từ đó Git theo dõi file đó dù nó nằm trong thư mục bị bỏ qua. |
| File đã theo dõi | `.gitignore` chỉ tác động tới file chưa được theo dõi. File đã commit rồi thì vẫn được theo dõi dù sau này bạn thêm nó vào `.gitignore` (Bài 31 xử lý trường hợp đó). |

### 3. Lệnh mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `printf 'a\nb\n' > file` | Ghi nhiều dòng vào file; `\n` là xuống dòng (giống `echo` nhưng hiểu `\n`) |
| `git check-ignore -v tên_file` | Cho biết dòng nào của `.gitignore` đã loại file đó |
| `git status --short --ignored` | Hiện thêm các file bị bỏ qua, đánh dấu `!!` |
| `git status --short -uall` | Liệt kê từng file chưa theo dõi thay vì gom theo thư mục |
| `git ls-files --others --ignored --exclude-standard` | Liệt kê từng file bị bỏ qua, mỗi file một dòng |

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 4: Bài 10, 11, 12, 13, 21, 23, 25, 38, 40. Bài 5 (hoàn tác `git restore`) và các bài 6 đến 9 là mở rộng, làm khi gặp đúng tình huống.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 10. Nhánh | Tạo nhánh thứ hai, commit trên nhánh đó, chuyển qua lại bằng `git switch` | `git switch` |
| 11. Gộp nhánh tiến thẳng | Gộp nhánh bằng `git merge` khi `main` chưa có gì mới | `git merge`, fast-forward |
| 12. Commit gộp | Gộp hai nhánh đã rẽ, thấy commit có hai commit cha | commit gộp |
| 13. Xung đột | Gặp xung đột thật, đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21, 23, 25 | Kho từ xa, `clone`, `push`, `push` bị từ chối, xung đột khi `pull` | kho từ xa, `origin` |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Cú pháp đầy đủ của `.gitignore` (mẫu `**`, thư mục lồng nhau) và cách Git xếp thứ tự ưu tiên các dòng.
- Việc dùng `git add -f`: chỉ cần khi thật sự phải giữ một file trong thư mục bị bỏ qua.

### 6. Việc cần nhớ cho dự án thật (làm sau, không phải bây giờ)

- `.gitignore` của kho thật nên có ít nhất: `build/`, `__pycache__/`, `*.pyd`, `*.obj`, và `thuc-hanh-git/` (nếu bạn giữ thư mục thực hành trong thư mục dự án).
- Nếu cần giữ một file trong thư mục `build/`, hãy đặt file đó ra ngoài `build/`, vì `build/` được CMake tạo lại mỗi lần cấu hình (đây là gợi ý của mình, bạn quyết định).

## Sau Bài 5 (2026-10-14)

### 1. Bài 5 giúp bạn làm được gì

- Cố ý làm hỏng một file (thêm dòng rác), rồi đưa nó về đúng như commit mới nhất bằng `git restore`.
- Gỡ một thay đổi đã `git add` ra khỏi vùng chuẩn bị bằng `git restore --staged`, rồi bỏ nốt phần còn lại trên ổ đĩa.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| `git restore tên_file` | Lấy nội dung từ **vùng chuẩn bị** ghi đè lên file trên **ổ đĩa**. Khi bạn chưa `add`, vùng chuẩn bị bằng commit, nên file về đúng như commit mới nhất. |
| `git restore --staged tên_file` | Lấy bản trong **commit** ghi đè lên **vùng chuẩn bị**, không đụng tới ổ đĩa. Dùng để gỡ thứ bạn lỡ `add`: chữ `M` chuyển từ cột thứ nhất sang cột thứ hai. |
| Bỏ một thay đổi đã `add` | Hai bước: `git restore --staged tên_file` (vùng chuẩn bị về bằng commit), rồi `git restore tên_file` (ổ đĩa về bằng vùng chuẩn bị). Chạy `git restore tên_file` ngay sau `git add` thì không làm mất thay đổi, vì vùng chuẩn bị đang bằng ổ đĩa. |
| `git restore --source=HEAD tên_file` | Lấy từ commit mới nhất thẳng về ổ đĩa. Thêm `--staged --worktree` thì đưa cả vùng chuẩn bị và ổ đĩa về commit. |
| Thay đổi chưa commit thì mất khi `restore` | Git không có bản lưu cho sửa chưa `add` và chưa commit, nên `git restore` ghi đè lên chúng là không lấy lại được bằng Git. |

### 3. Lệnh bash mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `tail -n 2 tên_file` | In 2 dòng cuối của file, không sửa file. `head -n 2` in 2 dòng đầu. |

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 5: Bài 10, 11, 12, 13, 21, 23, 25, 38, 40. Bài 6 đến 9 (sửa commit cuối, cất tạm việc đang làm, lùi commit, đảo ngược commit) là mở rộng, làm khi gặp đúng tình huống. Bài 8 dạy lùi commit bằng `git reset` và cứu bằng `reflog`, còn Bài 9 dạy `git revert` để đảo ngược một commit bằng cách tạo commit mới.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 10. Nhánh | Tạo nhánh thứ hai, commit trên nhánh đó, chuyển qua lại bằng `git switch` | `git switch` |
| 11. Gộp nhánh tiến thẳng | Gộp nhánh bằng `git merge` khi `main` chưa có gì mới | `git merge`, fast-forward |
| 12. Commit gộp | Gộp hai nhánh đã rẽ, thấy commit có hai commit cha | commit gộp |
| 13. Xung đột | Gặp xung đột thật, đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21, 23, 25 | Kho từ xa, `clone`, `push`, `push` bị từ chối, xung đột khi `pull` | kho từ xa, `origin` |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Các nguồn khác của `--source` (một commit cũ hay một nhánh) và tùy chọn `--worktree`.
- Việc lấy lại thay đổi đã bị `restore` ghi đè: Git không làm được, nên cách an toàn là commit thường xuyên.

## Sau Bài 10 (2026-10-14)

### 1. Bài 10 giúp bạn làm được gì

- Xem các nhánh hiện có, tạo một nhánh mới và chuyển sang nó.
- Commit trên nhánh mới, chuyển qua lại giữa hai nhánh và thấy file trên ổ đĩa đổi theo commit mà mỗi nhánh trỏ tới.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| `git branch` | Liệt kê các nhánh; dấu `*` đánh dấu nhánh đang đứng. `git branch tên` chỉ tạo nhánh, không chuyển sang. |
| `git switch tên` | Chuyển sang một nhánh đã có. `git switch -` quay lại nhánh vừa đứng trước đó. |
| `git switch -c tên` | Tạo nhánh mới tại commit hiện tại rồi chuyển sang nó, cùng một lệnh. Tên chưa có thì lỗi `invalid reference` nếu thiếu `-c`; tên đã có thì lỗi `already exists` nếu dùng `-c`. |
| Tên nhánh có dấu `/` | Dấu `/` chỉ là một ký tự trong tên nhánh, thường dùng để gom nhóm (như `an/...`). Git lưu nhánh thành file trong thư mục con của `.git/refs/heads/`. |
| Hai nhánh dùng chung commit | Nhánh mới trỏ vào cùng commit với nhánh cũ lúc được tạo. Sau khi commit riêng, nhánh mới có thêm commit; `main` có 1 commit, nhánh mới có 2, trong đó 1 commit là dùng chung. |
| Chuyển nhánh đổi file | `git switch` làm các file trên ổ đĩa đổi theo commit mà nhánh đích trỏ tới. |

### 3. Lệnh xem lịch sử có nhánh

| Lệnh | Việc làm |
| --- | --- |
| `git log --oneline --graph --all --decorate` | Vẽ đồ thị các commit của mọi nhánh, kèm tên nhánh cạnh commit mà nó trỏ tới |
| `git log --oneline main..nhánh` | Liệt kê các commit có ở `nhánh` mà không có ở `main` |

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 10: Bài 11, 12, 13, 21, 23, 25, 38, 40.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 11. Gộp nhánh tiến thẳng | Gộp nhánh bằng `git merge` khi `main` chưa có gì mới | `git merge`, fast-forward |
| 12. Commit gộp | Gộp hai nhánh đã rẽ, thấy commit có hai commit cha | commit gộp |
| 13. Xung đột | Gặp xung đột thật, đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21, 23, 25 | Kho từ xa, `clone`, `push`, `push` bị từ chối, xung đột khi `pull` | kho từ xa, `origin` |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Bước "Nhìn vào bên trong" của Bài 10 (xem `.git/HEAD` và `.git/refs/heads/...`): nội dung này đã học ở Bài 1.
- Tạo nhánh từ một commit khác (`git switch -c tên mã_commit`).

## Sau Bài 11 (2026-10-14)

### 1. Bài 11 giúp bạn làm được gì

- Tạo một nhánh, commit hai lần trên đó, rồi quay về `main` và gộp nhánh vào `main`.
- Thấy Git gộp mà không tạo commit mới (gộp tiến thẳng), rồi xóa nhánh đã gộp xong.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| `git merge tên_nhánh` | Gộp nhánh `tên_nhánh` vào nhánh bạn đang đứng. Bạn phải đứng ở nhánh nhận (ở Bài 11 là `main`) rồi mới gõ lệnh. |
| Gộp tiến thẳng (fast-forward) | Trường hợp nhánh nhận chưa có commit riêng nào mới. Git chỉ dời tên nhánh nhận tới commit mới nhất của nhánh kia, không tạo commit mới. Git in `Updating X..Y` rồi `Fast-forward`. Tổng số commit của kho không đổi. |
| Gộp khi hai nhánh đã rẽ | Nếu nhánh nhận đã có commit riêng thì không dời tên được, vì sẽ mất commit riêng đó. Git phải tạo commit gộp có hai commit cha (Bài 12). |
| Đọc `(HEAD -> main, tên_khác)` | Mũi tên `->` chỉ nối `HEAD` với nhánh bạn đang đứng. Các tên sau dấu phẩy là nhánh khác cùng trỏ vào commit đó. `HEAD` chỉ đứng ở một nhánh tại một thời điểm (`git branch` chỉ có một dấu `*`). Sau khi gộp tiến thẳng, hai nhánh cùng trỏ vào một commit là bình thường. |
| `git branch -d tên_nhánh` | Xóa nhánh đã gộp xong. Chỉ xóa cái tên, các commit vẫn nằm trong nhánh nhận. Nếu nhánh chưa gộp hết, Git từ chối để bạn không mất công việc. |

### 3. Lệnh mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `git merge tên_nhánh` | Gộp nhánh vào nhánh đang đứng |
| `git branch -d tên_nhánh` | Xóa nhánh đã gộp |
| `git branch --show-current` | In tên nhánh đang đứng |

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 11: Bài 12, 13, 21, 23, 25, 38, 40.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 12. Commit gộp | Gộp hai nhánh đã rẽ, thấy commit có hai commit cha | commit gộp |
| 13. Xung đột | Gặp xung đột thật, đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21, 23, 25 | Kho từ xa, `clone`, `push`, `push` bị từ chối, xung đột khi `pull` | kho từ xa, `origin` |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Ép Git luôn tạo commit gộp (`--no-ff`) và chỉ cho phép tiến thẳng (`--ff-only`).
- Thuật toán gộp bên trong (strategy `ort`).
- Trạng thái `HEAD` không đứng ở nhánh nào (detached HEAD, Bài 36).

## Sau Bài 12 (2026-10-14)

### 1. Bài 12 giúp bạn làm được gì

- Tạo tình huống hai nhánh rẽ nhau: `tinh-nang` sửa `bitops.cpp` (2 commit), `main` sửa `solver.cpp` (1 commit).
- Gộp `tinh-nang` vào `main` bằng `git merge`, thấy Git tạo thêm một commit gộp, rồi nhìn vào bên trong commit đó (hai dòng `parent`).

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| Hai nhánh đã rẽ | Mỗi nhánh có ít nhất một commit mà nhánh kia không có. Lúc này không thể gộp tiến thẳng, vì dời tên nhánh sẽ làm mất commit riêng của nhánh nhận. |
| Commit gộp (merge commit) | Commit mới do `git merge` tạo khi hai nhánh đã rẽ. Nó có **hai** dòng `parent` (hai commit cha). Các commit cũ không bị sửa, Git chỉ thêm một commit nối chúng. Mỗi lần gộp thêm đúng một commit. |
| Thông báo `Merge made by the 'ort' strategy` | Git đã tự gộp được và tạo commit gộp. `ort` chỉ là tên thuật toán gộp. Hai nhánh sửa hai file khác nhau nên Git không cần hỏi bạn. |
| Hai cha: `HEAD^1` và `HEAD^2` | Cha thứ nhất là commit mới nhất của nhánh nhận (`main`) trước khi gộp. Cha thứ hai là commit mới nhất của nhánh được gộp vào (`tinh-nang`). |
| `git log --first-parent` | Chỉ đi theo cha thứ nhất, nên cho thấy "đường chính" của `main` và không đi vào các commit của nhánh đã gộp. |
| `git log` chỉ in lịch sử của commit mà `HEAD` trỏ tới | Bắt đầu từ `HEAD`, in commit đó rồi đi ngược sang commit cha, cứ thế đến commit đầu tiên. Commit của nhánh khác chưa gộp thì không nằm trên đường đi ngược này, nên không hiện. Đó không phải là mất commit. |
| `--all` | Tùy chọn của `git log` bảo Git bắt đầu từ mọi nhánh, không chỉ từ `HEAD`. Có thể thay bằng cách nêu tên một nhánh, ví dụ `git log --oneline tinh-nang`. |

Tình huống bạn đã gặp: trước khi gộp, `git log --oneline --graph --all --decorate` in 4 commit còn `git log --oneline` chỉ in 2 commit (`main: m1` và `Khoi tao engine mau`). Kho không đổi giữa hai lệnh; hai commit của `tinh-nang` chưa nằm trong lịch sử của `main`. Sau khi gộp, `git log --oneline` in đủ vì commit gộp có hai cha nên Git đi ngược theo cả hai.

### 3. Lệnh mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `git merge tên_nhánh -m "lời mô tả"` | Gộp nhánh vào nhánh đang đứng, kèm lời mô tả cho commit gộp (thiếu `-m` thì Git mở trình soạn thảo để bạn viết) |
| `git cat-file -p HEAD` | In nội dung thô của commit mới nhất, gồm các dòng `tree`, `parent`, `author`, lời mô tả |
| `git log --first-parent --oneline` | Chỉ đi theo cha thứ nhất của mỗi commit |
| `git log --oneline --grep='chữ'` | Chỉ liệt kê commit có lời mô tả chứa chữ đó |
| `git log --oneline -- tên_file` | Chỉ liệt kê commit đã động tới file đó |
| `git show mã_commit:tên_file` | In nội dung file đúng như ở commit đó |

Ba lệnh cuối chỉ là cách tìm commit đã nói ở phần hỏi đáp; Bài 12 không bắt bạn dùng.

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 12: Bài 13, 21, 23, 25, 38, 40.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 13. Xung đột | Gặp xung đột thật (hai nhánh sửa cùng một dòng), đọc dấu `<<<<<<<`, giải quyết | xung đột, dấu hiệu xung đột |
| 21, 23, 25 | Kho từ xa, `clone`, `push`, `push` bị từ chối, xung đột khi `pull` | kho từ xa, `origin` |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Cách đọc các đồ thị lịch sử lớn: muốn quay lại một commit, bạn chỉ cần chỉ ra commit đó (mã, tên nhánh, `HEAD~N`, hoặc tìm bằng `--grep` và `-- tên_file`), không cần lần theo đồ thị.
- Các bài lùi cả dự án về commit cũ (Bài 8, 9, 36): làm khi gặp đúng tình huống.
- Thuật toán gộp bên trong (strategy `ort`).

## Sau Bài 13 (2026-10-14)

### 1. Bài 13 giúp bạn làm được gì

- Tạo xung đột thật: hai nhánh sửa cùng một dòng của `solver.cpp` theo hai cách khác nhau, rồi `git merge` bị dừng giữa chừng.
- Đọc đoạn tranh chấp trong file, tự sửa thành kết quả mong muốn, báo cho Git bằng `git add`, rồi hoàn tất bằng `git commit` (commit gộp có hai cha).
- Thử hủy một lần gộp dở bằng `git merge --abort`.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| Xung đột (conflict) | Hai nhánh sửa **cùng một chỗ** theo hai cách khác nhau nên Git không biết chọn bên nào. Hai nhánh sửa hai chỗ xa nhau thì Git tự gộp (như Bài 12). Nếu hai thay đổi nằm sát nhau, Git có thể gom chúng thành một chỗ xung đột (mình thấy trong một kho thử). |
| Dấu hiệu xung đột | Git ghi thẳng vào **file trên ổ đĩa** cả hai phiên bản, kèm ba loại dòng: `<<<<<<< HEAD`, `=======`, `>>>>>>> tên_nhánh`. Phần giữa `<<<<<<< HEAD` và `=======` là bản của nhánh bạn đang đứng; phần giữa `=======` và `>>>>>>> tên_nhánh` là bản của nhánh được gộp vào. Phần file còn lại không tranh chấp nên được gộp sẵn. |
| Không mất gì | Hai phiên bản vẫn còn nguyên trong commit của mỗi nhánh. Chỉ file trên ổ đĩa mang dấu hiệu, và nó là việc dở dang của lần gộp. |
| Phần không xung đột đã được gộp sẵn | Ngay khi `git merge` dừng, các file chỉ một bên sửa (hoặc file mới của nhánh kia) đã nằm trên ổ đĩa và trong vùng chuẩn bị (`git status --short` hiện chữ `M` hoặc `A` ở cột thứ nhất). Chúng chưa nằm trong commit nào cho đến khi bạn `git commit`. |
| `UU` trong `git status --short` | File còn xung đột. Sửa file xong mà chưa `git add` thì vẫn là `UU`. |
| "Đang gộp dở" | Git nhớ lần gộp dang dở bằng file `.git/MERGE_HEAD` (mã commit đang được gộp vào). Có file này thì `git commit` tạo **commit gộp có hai cha**; không có thì tạo commit thường có một cha. |
| Giải quyết xung đột | Sửa file thành kết quả bạn muốn (xóa ba loại dòng dấu hiệu, giữ nội dung đúng), rồi `git add tên_file` (báo "file này xong rồi"; `git status` chuyển sang `All conflicts fixed but you are still merging`), rồi `git commit`. |
| Hủy lần gộp | `git merge --abort` đưa mọi thứ về đúng trước khi gộp, kể cả các phần đã tự gộp và các sửa đổi bạn đã làm trong lúc gộp. |

Hai điều cần nhớ riêng:

- **Phải gộp bằng `git merge`.** Nếu bạn tự sửa file cho giống kết quả rồi commit thường (một cha), nhánh kia **không** được tính là đã gộp: `git branch --merged` không liệt kê nó và lần `git merge` sau lại xung đột lại. Muốn một commit thường thì `git merge --abort` **trước**, rồi mới sửa; abort sau khi đã sửa sẽ xóa phần sửa đó.
- **Muốn nhận thay đổi của nhánh kia thì không abort.** Nếu mục đích là gộp, hãy đi tiếp bằng `git add` và `git commit`.

### 3. Lệnh mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `git merge --abort` | Hủy lần gộp đang dở, về trạng thái trước khi gộp |
| `git add tên_file` (khi đang xung đột) | Báo đã giải quyết xong file đó |
| `git commit` (khi đang gộp dở) | Hoàn tất lần gộp bằng commit gộp |
| `git rev-list --max-parents=0 HEAD` | In mã commit đầu tiên (commit không có cha) của lịch sử |
| `grep -n 'mẫu' tên_file` | Tìm dòng chứa mẫu và in kèm số dòng (dùng để tìm dấu hiệu còn sót) |
| `grep -c 'mẫu' tên_file` | Đếm số dòng chứa mẫu |
| `sed -n '6,10p' tên_file` | In riêng dòng 6 đến dòng 10, không sửa file |

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 13: Bài 21, 23, 25, 38, 40. Bài 14 đến 20 (xung đột có thêm bản gốc `diff3`, `cherry-pick`, `tag`, `bisect`, `rebase`, `blame`, nhìn vào bên trong `.git`) và Bài 22 (`fetch` và `pull`) là phần mở rộng; làm khi cần.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 21. Kho từ xa | Dựng kho trung tâm, `clone`, `push` lần đầu để người thứ hai lấy về | kho từ xa, `origin`, `git clone`, `git push` |
| 23. Bị từ chối khi push | Hiểu vì sao `push` bị từ chối, rồi gộp và đẩy lại | `git pull` |
| 25. Xung đột khi pull | Gặp xung đột ngay khi `git pull`, giải quyết, đẩy kết quả | cách giải quyết như Bài 13 |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Nội dung bên trong `.git/MERGE_HEAD` và ba bản của file trong vùng chuẩn bị khi xung đột (`git show :1:tên_file`, `:2:`, `:3:`).
- Công cụ gộp có giao diện (`git mergetool`) và `git merge --continue`.
- Quy tắc chính xác Git dùng để nhóm các dòng sát nhau thành một chỗ xung đột.

### 6. Nhắc cho dự án thật

- Xung đột sẽ xảy ra khi hai người sửa cùng một dòng. Gặp thì đừng hoảng: cả hai bản vẫn nằm trong commit của mỗi nhánh, và `git merge --abort` luôn là lối thoát.
- Sau khi sửa, hãy mở lại file kiểm tra không còn dòng `<<<<<<<`, `=======`, `>>>>>>>` (dùng `grep -n`) rồi mới `git add`; và nhớ chạy lại bản dựng (build) để chắc kết quả vẫn biên dịch được.

## Sau Bài 21 và Bài 22 (2026-10-15)

### 1. Bài 21 và 22 giúp bạn làm được gì

- Bài 21: dựng một kho dùng chung (`remote.git`) và hai kho riêng (`phuc`, `an`) trên cùng một máy; `clone` kho dùng chung về hai thư mục; Phuc commit rồi `git push` lên kho dùng chung; An `clone` và nhận được commit đó.
- Bài 22: An đẩy một commit mới lên kho dùng chung; Phuc `git fetch` để biết có commit mới nhưng chưa đụng vào nhánh của mình, rồi `git pull` để đưa commit mới vào nhánh `main` và vào file.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| Kho dùng chung và kho riêng | Là các thư mục tách biệt nhau. Commit chỉ đi từ kho này sang kho kia khi có người chạy `clone`, `push`, `fetch` hoặc `pull`. Kho dùng chung là kho bị động: nó không biết có những kho riêng nào và không tự gửi gì đi. |
| Kho dùng chung (`git init --bare`) | Thư mục chỉ chứa lịch sử (phần `.git`), không có file làm việc để mở và sửa. Bài dùng tên `remote.git`. |
| `git clone địa_chỉ tên_thư_mục` | Tạo thư mục mới có `.git`, ghi lại tên `origin`, tải các commit về, rồi tạo file trong thư mục làm việc theo commit mới nhất. Clone kho còn trống thì có cảnh báo `cloned an empty repository`, và thư mục chỉ có `.git`. |
| `origin` | Chỉ là một cái tên ngắn gắn với địa chỉ của kho dùng chung, lưu trong `.git/config` của kho riêng. Nó không phải commit, nhánh hay thư mục. `git remote -v` in ra cặp tên và địa chỉ, mỗi dòng kèm `(fetch)` hoặc `(push)`. |
| Mỗi kho có danh sách nhánh riêng | "Nhánh `main` của kho dùng chung" và "nhánh `main` của `phuc`" là hai nhánh khác nhau, nằm ở hai nơi, có thể trỏ tới hai commit khác nhau. |
| Nhánh là con trỏ | Nhánh là một cái tên trỏ tới đúng **một commit**; nó không chứa commit. Các commit nằm trong vùng commit (`.git`). |
| `git push -u origin main` | Sao chép các commit của nhánh `main` lên kho dùng chung (`origin`) và dời nhánh `main` ở đó. Phải nêu tên nhánh khi nhánh chưa có nơi theo dõi; gõ `git push` trần thì Git báo `fatal: The current branch ... has no upstream branch`. Tùy chọn `-u` ghi vào `.git/config` rằng `main` theo dõi `origin/main`; clone kho trống đã ghi sẵn điều này, nên ở Bài 21 `-u` là thừa. |
| Cùng commit thì cùng mã ở mọi kho | Mã commit được tính từ nội dung commit, và sao chép giữ nguyên nội dung. Vì vậy `540a8a4` trong Bài 21 ở kho dùng chung, `phuc` và `an` là **một** commit. |
| `origin/main` (nhánh theo dõi từ xa) | Một cái tên nằm trong kho riêng, ghi lại nhánh `main` của kho dùng chung đang trỏ tới commit nào **vào lần cuối bạn liên lạc**. Chỉ được dời bởi `fetch`, `pull`, `push`; bạn không commit trực tiếp lên nó được (`git switch origin/main` bị từ chối). Có thể coi `main` và `origin/main` là hai nhánh khác nhau. |
| `git status` chỉ so hai cái tên trong chính kho | Nó so `main` với `origin/main` mà không hỏi kho dùng chung. Vì thế nó có thể báo `up to date` dù kho dùng chung đã có commit mới, và vẫn chạy được khi `remote.git` bị đổi tên (chỉ `push` thì thất bại). |
| `git fetch` | Làm đúng hai việc: tải các commit còn thiếu vào vùng commit, và dời `origin/main` tới commit mới nhất vừa biết. **Không** đổi `main`, không đổi vùng chuẩn bị, không đổi file trên ổ đĩa. Có commit mới thì in dòng dạng `3daaebc..771f697  main  -> origin/main`; không có gì mới thì không in gì. |
| Sau `fetch`, vùng chuẩn bị giống commit của `main` | Vùng chuẩn bị theo commit mà `HEAD` đang trỏ tới (tức `main`), không theo commit mới vừa tải. Mình đo bốn nơi (vùng đĩa, vùng chuẩn bị, commit của `main`, commit của `origin/main`): ba nơi đầu cùng mã nội dung của `README.md`, nơi thứ tư khác. |
| `git pull` | Là `git fetch` rồi gộp `origin/main` vào nhánh hiện tại. Khi nhánh của bạn chưa có commit riêng, Git chỉ dời tên `main` lên cùng commit với `origin/main` và in `Fast-forward`. |
| Sau `pull` tiến thẳng | `main` dời tới commit của `origin/main`, và Git **tự cập nhật luôn** vùng chuẩn bị và file trên ổ đĩa theo commit đó (bạn không phải làm gì thêm). Mình đo: sau `pull`, mã nội dung `README.md` ở cả bốn nơi đều giống nhau, `git diff` và `git diff --cached` đều trống, và file có dòng mới của An. Mình đo khi thư mục làm việc của Phuc sạch (chưa sửa dở gì). |
| `git push` bị từ chối | Nếu kho dùng chung có commit mà kho riêng của bạn chưa có, `push` bị từ chối (`! [rejected] main -> main (fetch first)`). Kho dùng chung không đổi và commit của bạn không mất. Cách xử lý (Bài 23): `git pull` để gộp, rồi `git push` lại. |
| `git config user.name "An"` (không có `--global`) | Chỉ đặt tên tác giả cho đúng kho đang đứng, ghi vào `.git/config` của kho đó. Trong bài chỉ để commit của "An" mang tên khác commit của "Phuc"; nếu bỏ đi, bài vẫn chạy nhưng các commit đều mang tên toàn máy của bạn. |

Kết quả `git pull` khi lịch sử đã rẽ (xem trước Bài 23): người bị từ chối chạy `git pull` thì Git tạo một commit gộp ở **kho của người đó**; khi người đó `push` lại thì kho dùng chung nhận commit gộp; người kia `git pull` sẽ nhận commit gộp bằng tiến thẳng. Mình đã chạy thử trong một thư mục tạm, hai người sửa hai file khác nhau nên không có xung đột.

### 3. Lệnh mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `git init --bare -b main remote.git` | Tạo kho dùng chung chỉ có lịch sử, nhánh đầu tiên tên `main` |
| `git clone remote.git phuc` | Tạo kho riêng `phuc` từ kho dùng chung |
| `git remote -v` | In tên (`origin`) và địa chỉ của kho từ xa |
| `git push -u origin main` | Đẩy nhánh `main` lên `origin` và ghi nhánh theo dõi |
| `git push` | Đẩy nhánh hiện tại lên nơi nó theo dõi |
| `git branch -a` | Liệt kê cả nhánh của bạn lẫn các nhánh `origin/...` |
| `git log --oneline origin/main` | In lịch sử tính từ `origin/main` |
| `git fetch` | Tải commit mới và dời `origin/main`, không đổi `main` |
| `git pull` | `fetch` rồi gộp `origin/main` vào nhánh hiện tại |
| `git -C đường_dẫn lệnh` | Chạy lệnh Git như thể đang đứng ở thư mục đó (Bài 21 dùng để xem log của `remote.git`) |
| `git config user.name "tên"` | Đặt tên tác giả chỉ cho kho đang đứng |

Mấy lệnh để quan sát thêm, bài không bắt dùng: `git log --oneline main..origin/main` (commit `origin/main` có mà `main` chưa có), `git log --oneline origin/main..main` (commit bạn có mà chưa đẩy), `git diff --stat main origin/main`, và `git ls-remote origin` (hỏi trực tiếp kho dùng chung xem nhánh đang ở commit nào, không tải gì và không đổi `origin/main`).

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 22: Bài 23, 25, 38, 40.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 23. Bị từ chối khi push | Hiểu vì sao `push` bị từ chối, rồi `pull` để gộp và đẩy lại | tiến thẳng khi push |
| 25. Xung đột khi pull | Gặp xung đột ngay khi `git pull`, giải quyết như Bài 13, đẩy kết quả | cách giải quyết như Bài 13 |
| 38, 40 | GitHub: tạo kho, pull request (Phần D, chưa chạy thử) | pull request |

### 5. Những điều bạn chưa cần

- Cách Git tính mã commit từ nội dung (`git cat-file`, `git hash-object`) và cách lưu commit bên trong `.git`.
- Nội dung các dòng `[core]` trong `.git/config`, và thứ tự ưu tiên giữa cấu hình toàn máy với cấu hình riêng của kho.
- `git pull --rebase` (Bài 26) và cấu hình `pull.rebase`.
- Thử đổi tên `remote.git` để xem kho riêng còn chạy lệnh nào: chỉ là thí nghiệm phụ.

### 6. Nhắc cho dự án thật

- Dự án thật không cần hai dòng `git config user.name/email` riêng cho từng thư mục: mỗi người có tên của mình trong cấu hình toàn máy. Chỉ bài tập cần chúng vì hai "người" ở cùng một máy.
- Trước khi `push`, nên `git pull` (hoặc `git fetch` rồi xem `git status`) để biết kho dùng chung có commit mới hay không. `git status` trước khi `fetch` có thể báo `up to date` dù kho dùng chung đã đi xa hơn.

## Sau Bài 23 và Bài 25 (2026-10-15)

### 1. Bài 23 và 25 giúp bạn làm được gì

- Bài 23: An đẩy lên trước, Phuc commit rồi `git push` bị **từ chối**; Phuc `fetch`, gộp `origin/main` vào `main`, đẩy lại thành công; An `pull` để nhận kết quả.
- Bài 25: An và Phuc sửa **cùng một dòng** nên `git pull` của Phuc dừng với `CONFLICT`; Phuc sửa file, `git add`, `git commit`, `git push`; An `pull` và nhận kết quả mà không có xung đột.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| Điều kiện để kho dùng chung nhận `push` | Commit mà `main` của kho dùng chung đang trỏ tới phải nằm trong lịch sử của commit bạn đẩy lên, nghĩa là lịch sử chỉ được dài thêm, không được rẽ (gọi là "tiến thẳng khi push"). Không thỏa thì Git từ chối bằng `! [rejected] main -> main (fetch first)`. |
| `push` bị từ chối không làm gì cả | Mình so trạng thái trước và sau lần bị từ chối trong kho thử: không kho nào thay đổi. Kho dùng chung vẫn giữ commit của người đẩy trước, và commit của người bị từ chối vẫn còn nguyên trong kho của họ. |
| Lịch sử đã rẽ (`diverged`) | Mỗi bên có một commit mà bên kia chưa có. Sau `fetch`, `git status` báo `ahead 1, behind 1` (mình thấy trong kho thử). Lúc này Git không thể chỉ dời tên nhánh mà phải gộp. |
| Cách xử lý khi `push` bị từ chối | `git fetch`, rồi `git merge origin/main` (hoặc `git pull` làm cả hai việc), rồi `git push` lại. Gộp xong, `main` của bạn có commit gộp với **hai cha**: commit của bạn và commit của người kia. |
| Gộp xong thì ba vùng cùng được cập nhật | Khi gộp tự động thành công, thay đổi của người kia có mặt cùng lúc ở vùng đĩa, vùng chuẩn bị và vùng commit của kho bạn. Kho dùng chung chưa có commit gộp cho đến khi bạn `push`. |
| `push` sau khi gộp được nhận | Vì commit mà kho dùng chung đang giữ (commit của người đẩy trước) nằm trong lịch sử của commit gộp. |
| Người đẩy trước không phải làm gì thêm | Người đẩy trước chỉ cần `git pull` để nhận commit gộp; lần `pull` này là tiến thẳng (`Fast-forward`) vì họ không có commit riêng chưa đẩy. |
| `git pull` gặp xung đột | `pull` là `fetch` rồi gộp, nên xung đột xử lý đúng như Bài 13. Git dừng với `CONFLICT (content): Merge conflict in tên_file` và `You have unmerged paths`; trong file có ba loại dòng dấu hiệu. Phần giữa `<<<<<<< HEAD` và `=======` là bản của **bạn**, phần giữa `=======` và `>>>>>>>` là bản đến từ kho dùng chung (dòng cuối ghi mã commit đầy đủ thay vì tên nhánh). |
| Giải quyết xung đột khi pull | Sửa file thành kết quả mong muốn và xóa ba loại dòng dấu hiệu; kiểm tra bằng `grep -c '<<<<<<<' tên_file` (kết quả phải là `0`); `git add tên_file`; `git commit`; `git push`. Muốn hủy giữa chừng thì `git merge --abort`. |
| Ba trường hợp khi `pull` | **Tiến thẳng**: chỉ một bên có commit mới, Git chỉ dời tên nhánh, không thể xung đột. **Gộp tự động**: cả hai bên có commit riêng nhưng sửa chỗ khác nhau, Git tạo commit gộp. **Xung đột**: cả hai bên có commit riêng và sửa **cùng chỗ**, Git dừng để bạn quyết. |
| Vì sao An không xung đột ở cuối Bài 25 | Lúc An `pull`, An không có commit nào mà kho dùng chung chưa có: `git log --oneline origin/main..main` rỗng, còn `main` của An là tổ tiên của `origin/main`. Việc chọn giữa hai cách sửa đã được Phuc làm xong và nằm sẵn trong commit gộp. |
| Người đẩy sau thường là người giải quyết xung đột | Người đẩy trước không bị gì. Người đẩy sau bị từ chối (hoặc gặp xung đột khi `pull`), tự gộp, rồi đẩy kết quả. |

Mỗi lệnh dời con trỏ nào (rút từ bảng mình đo ở Bài 23):

| Lệnh | Thay đổi gì |
| --- | --- |
| `git commit` | Chỉ dời `main` của kho đang đứng (và cập nhật cả ba vùng của kho đó) |
| `git push` | Dời `main` của kho dùng chung và `origin/main` của người đẩy; kho của người khác không đổi |
| `git fetch` | Chỉ dời `origin/main` của người chạy và thêm commit vào vùng commit của họ |
| `git merge` hoặc phần gộp của `git pull` | Dời `main` của người chạy; vùng chuẩn bị và vùng đĩa cập nhật theo |
| `git push` bị từ chối | Không đổi gì ở bất kỳ kho nào |

### 3. Lệnh mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `git merge origin/main -m "lời mô tả"` | Gộp nhánh theo dõi từ xa vào nhánh đang đứng |
| `git log --oneline --graph --all` | Vẽ lịch sử của mọi nhánh, kể cả `origin/main` |
| `git pull` (khi có xung đột) | Dừng ở trạng thái đang gộp dở; giải quyết như Bài 13 |
| `git status` (khi `diverged`) | Báo `Your branch and 'origin/main' have diverged` kèm số commit mỗi bên |
| `sed -n '7,15p' tên_file` | In riêng dòng 7 đến 15 để xem đoạn tranh chấp |
| `sed -i '/^<<<<<<< /,/^>>>>>>> /c\dòng_mới' tên_file` | Thay cả đoạn từ dòng `<<<<<<<` đến dòng `>>>>>>>` bằng một dòng mới (nội dung viết ngay sau `c\`; cách nhanh mà Bài 25 dùng; ở dự án thật, nên mở VS Code và sửa tay) |

Lệnh để quan sát thêm, bài không bắt dùng: `git merge-base --is-ancestor A B` (kiểm tra commit `A` có nằm trong lịch sử của `B` hay không) và `git log --oneline main..origin/main`.

### 4. Học tiếp theo thứ tự này

Đường học ngắn nhất còn lại sau Bài 25: Bài 38, 40. Cả hai thuộc Phần D (GitHub thật), chưa chạy thử vì cần tài khoản GitHub của bạn.

| Bài | Bạn sẽ học | Từ mới chính |
| --- | --- | --- |
| 38. Tạo kho trên GitHub | Tạo kho trống trên GitHub, nối kho trên máy với nó bằng `git remote add`, đẩy lần đầu; kiểm tra đăng nhập lưu sẵn trên máy | `git remote add`, kho GitHub |
| 40. Pull request đầu tiên | Một vòng pull request: nhánh, đẩy nhánh, mở pull request, xem thay đổi, gộp, dọn dẹp | pull request |

Các bài còn lại là phần mở rộng, làm khi cần: Bài 24 (Git gộp theo đoạn dòng), Bài 26 (`pull --rebase`), Bài 27 (nhánh tính năng trên kho từ xa), Bài 28 (`--force-with-lease`), Bài 29 (gộp sạch nhưng hỏng build), Bài 30 (đi trước hay đứng sau bao nhiêu commit), Phần C (bài 31 đến 37).

### 5. Những điều bạn chưa cần

- `git pull --rebase` và cấu hình `pull.rebase` (Bài 26).
- Quy tắc chính xác Git dùng để nhóm các dòng sát nhau thành một chỗ xung đột (Bài 24).
- Cách Git kiểm tra "tổ tiên" bên trong (`git merge-base`).
- Đẩy ép (`git push --force`): ở dự án này không dùng; nếu cần thì Bài 28 nói cách an toàn hơn.

### 6. Nhắc cho dự án thật

- Bị `rejected (fetch first)` không phải là mất dữ liệu: Git đang bảo vệ commit của người đẩy trước. Cứ `git pull`, giải quyết xung đột nếu có, rồi `git push` lại.
- Sau khi gộp xong (nhất là sau khi giải quyết xung đột), hãy chạy lại bản dựng (build) rồi mới `git push`, để chắc mã vẫn biên dịch được.
- Trước khi bắt đầu một buổi làm việc, nên `git pull` để nhận commit mới của đồng đội; làm vậy giảm số lần phải gộp.

## Sau Bài 38 và Bài 40 (2026-10-16)

### 1. Bài 38 và 40 giúp bạn làm được gì

- Bài 38: tạo một kho trống trên GitHub (chế độ riêng tư), nối kho trên máy với nó bằng `git remote add`, và đẩy lần đầu lên bằng `git push -u origin main`.
- Bài 40: làm trên nhánh riêng `phuc/them-ghi-chu`, đẩy nhánh lên, mở pull request trên trang web, xem thay đổi, bấm gộp, rồi đồng bộ kết quả về máy bằng `git pull`.

### 2. Các khái niệm mới đã nắm

| Khái niệm | Nghĩa |
| --- | --- |
| GitHub | Một dịch vụ trên Internet, gồm các máy chủ giữ kho Git (giống `remote.git` ở Bài 21) và trang web `github.com` để tạo kho, mở pull request, xem kết quả. Bạn không cài nó trên máy. |
| Hai loại đăng nhập khác nhau | (1) Đăng nhập trên **trình duyệt** vào `github.com`, cần để làm mọi việc trên trang web. (2) Đăng nhập của **Git Credential Manager** (chương trình `manager` đi kèm Git for Windows), cần để `git push` chứng minh với GitHub bạn là ai. Hai loại này tách nhau. |
| Kiểm tra máy đã sẵn sàng | `git config --show-origin --get-all credential.helper` (kết quả `manager`), `git credential-manager --version`, `git credential-manager github list` (liệt kê tên tài khoản đã lưu). Lệnh cuối chỉ cho tên tài khoản, **không** cho biết mã truy cập còn dùng được hay không. |
| Lần `push` đầu tiên cho biết mã còn dùng được không | Nếu lệnh chạy thẳng, mã đã lưu còn dùng được. Nếu một cửa sổ trình duyệt mở ra, mã không còn dùng được; bạn đăng nhập một lần và mã mới được lưu. |
| `git remote add origin <địa chỉ>` | Khai báo cho kho trên máy biết địa chỉ kho trên GitHub, đặt tên là `origin`. Dùng khi kho trên máy tạo bằng `git init` (khác với `git clone`, vốn tự ghi `origin`). |
| Vì sao tạo kho GitHub trống | Không tích `Add a README file`, `Add .gitignore`, `Choose a license`. Nếu GitHub tạo sẵn một commit thì kho trên máy có lịch sử khác, và lần `push` đầu bị từ chối như Bài 23. |
| Pull request (PR) | Một **trang trên GitHub** gắn với hai nhánh: nhánh có thay đổi (`compare`) và nhánh nhận thay đổi (`base`). Trang cho xem thay đổi (thẻ `Files changed`), thảo luận, và bấm nút gộp. **Mở PR chưa gộp gì**; trạng thái đang mở hay đã gộp là thông tin của GitHub, không nằm trong Git. |
| `Merge pull request` | Nút gộp nằm ở **cuối** thẻ `Conversation` của pull request. Bấm nó rồi bấm `Confirm merge` thì **máy chủ GitHub** gộp nhánh vào `main`, tạo một commit gộp có hai cha (như Bài 12), lời mô tả dạng `Merge pull request #1 from <tên-tài-khoản>/phuc/them-ghi-chu`. Đây là gộp nhánh thật, thao tác bằng nút thay vì lệnh Git. |
| `Delete branch` | Nút dọn dẹp tùy chọn sau khi gộp, xóa nhánh `phuc/them-ghi-chu` trên GitHub. Không bấm thì chỉ còn thừa một nhánh, không hỏng gì. |
| Sau khi gộp trên web, kho trên máy chưa có commit gộp | Commit gộp chỉ nằm trên GitHub. Bạn chạy `git switch main` rồi `git pull`; lần `pull` này là tiến thẳng (`Fast-forward`) vì `main` trên máy chưa có commit riêng. |
| `git branch -d tên_nhánh` | Xóa nhánh **trên máy** (an toàn: chỉ xóa nhánh đã được gộp). Báo `error: branch '...' not found` nghĩa là trên máy không có nhánh tên đó; không có gì cần xóa. |
| `git fetch --prune` | Như `git fetch`, và còn xóa các bản ghi `origin/tên_nhánh` mà nhánh `tên_nhánh` không còn trên GitHub. `git fetch` thường không bao giờ xóa các bản ghi này. Nếu nhánh vẫn còn trên GitHub thì lệnh không in gì; nếu nhánh đã bị xóa thì in `- [deleted] (none) -> origin/tên_nhánh`. |
| Danh sách nhánh trên máy và trên GitHub có thể khác nhau | Đây là bình thường, vì mỗi kho có danh sách nhánh riêng. `git status`, `git log` và `git pull` không tạo lại nhánh đã xóa trên máy. `git pull` vẫn cập nhật bản ghi `origin/...` của nhánh còn trên GitHub. |
| Lấy lại nhánh từ GitHub về máy | `git switch tên_nhánh`: khi máy chưa có nhánh đó nhưng có bản ghi `origin/tên_nhánh`, Git tự tạo nhánh trên máy từ bản ghi đó và thiết lập theo dõi. |

### 3. Lệnh mới đã gặp

| Lệnh | Việc làm |
| --- | --- |
| `git remote add origin <địa chỉ>` | Khai báo kho từ xa tên `origin` |
| `git push -u origin tên_nhánh` | Đẩy nhánh lên lần đầu và ghi nhánh theo dõi |
| `git branch -a` | Liệt kê nhánh trên máy và các bản ghi `origin/...` |
| `git branch -r` | Chỉ liệt kê các bản ghi `origin/...` |
| `git branch -d tên_nhánh` | Xóa nhánh đã gộp trên máy |
| `git fetch --prune` | Tải về và xóa bản ghi của nhánh đã bị xóa trên GitHub |
| `git switch tên_nhánh` | Chuyển sang nhánh; nếu chỉ có `origin/tên_nhánh` thì tạo nhánh trên máy |
| `git credential-manager github list` | Liệt kê tên tài khoản GitHub mà Git Credential Manager đã lưu |

### 4. Học tiếp theo thứ tự này

Bạn đã hoàn thành đường học ngắn nhất (Bài 0, 1, 2, 10, 11, 12, 13, 21, 23, 25, 38, 40 và thêm Bài 3, 4, 5, 22). Các bài còn lại là phần mở rộng, làm khi cần: Bài 6 đến 9 (sửa commit, `stash`, `reset`, `revert`), Bài 14 đến 20 (`cherry-pick`, `tag`, `bisect`, `rebase`, `blame`), Bài 24 và 26 đến 30 (gộp theo đoạn dòng, `pull --rebase`, nhánh tính năng trên kho từ xa, `--force-with-lease`, gộp sạch nhưng hỏng build), Phần C (bài 31 đến 37, các cái bẫy của dự án), Bài 39 và 41 đến 47 (GitHub: ba kiểu gộp pull request, issue, xung đột trong pull request, GitHub Actions, bảo vệ `main`, Release, `gh`).

### 5. Những điều bạn chưa cần

- Bình luận từng dòng và `Review changes` (`Approve`, `Request changes`) trong pull request.
- `Squash and merge` và `Rebase and merge` (Bài 41).
- Cách Git Credential Manager cất mã truy cập, và hai lệnh `login`, `logout` (chỉ dùng khi gặp lỗi đăng nhập).
- Cấu hình để `fetch` luôn tự tỉa bản ghi nhánh đã xóa.

### 6. Nhắc cho dự án thật

- Mỗi thành viên cần một lần đăng nhập Git Credential Manager trên máy mình trước khi `push` lên kho chung (trình duyệt sẽ mở ra ở lần `push` đầu tiên nếu chưa có mã hợp lệ).
- Gộp pull request là thao tác bấm nút trên web GitHub (hoặc `gh pr merge` ở Bài 47), rồi mỗi người `git pull` để nhận kết quả về máy.
- Những điều nhóm còn phải quyết định (kho riêng tư hay công khai, tài khoản cá nhân hay tổ chức, kiểu gộp pull request, bảo vệ nhánh `main`...) nằm ở mục 7.19 của `walkthrough.md`.
