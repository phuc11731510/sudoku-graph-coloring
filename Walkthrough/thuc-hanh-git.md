# Thực hành Git và GitHub

<!-- markdownlint-disable MD033 MD040 MD034 MD010 MD036 MD024 -->

File này là bộ bài thực hành để bạn **tự gõ lệnh** và hiểu cách nhiều người làm chung một dự án bằng Git và GitHub. Nó đi cùng [mục 7 của walkthrough.md](walkthrough.md#7-git-và-github-nhiều-người-làm-chung-một-dự-án): mục 7 giải thích khái niệm, còn file này cho bạn làm. Mỗi bài chỉ thêm vài thuật ngữ mới, nên bạn có thể làm từng bài một và dừng bất cứ lúc nào.

## Cách dùng tài liệu này

**Môi trường: Git for Windows, gõ lệnh trong Git Bash.** Bạn chọn dùng Git của Windows ngày 2026-10-12 sau khi mình so sánh nó với Git trong WSL trên máy bạn. **Git Bash** là cửa sổ dòng lệnh kiểu bash đi kèm Git for Windows; các lệnh `git` gõ trong đó chính là Git của Windows. Lý do dùng bash là các lệnh phụ trợ trong bài (`echo`, `sed`, `cat`, `tail`) là lệnh bash chuẩn. Bảng dưới là kết quả đo thật trên ổ `D:` của bạn, mỗi phép đo chạy một lần:

| Tiêu chí | Git Windows (Git Bash) | Git trong WSL |
| --- | --- | --- |
| Kho 200 file: `add` rồi `commit` | 1,1 giây | 10,9 giây |
| Kho 200 file: `status` | 0,15 giây | 0,67 giây |
| Kho 3.000 file: `add` | 6,5 giây | 57 giây |
| Kho 3.000 file: `commit` | 0,15 giây | 21 giây |
| Bảng Source Control của VS Code | dùng ngay | cần cài thêm tiện ích WSL |
| Công cụ build của dự án (Python 3.13, `g++` của MSYS2) | cùng môi trường | khác môi trường |
| Đăng nhập GitHub | đã có (Git Credential Manager) | đã có (`gh`) |

Git trong WSL vẫn dùng được và các lệnh `git` hoàn toàn giống nhau. Điểm khác là đường dẫn (ổ `D:` là `/mnt/d` thay vì `/d`). Nếu bạn dùng cả hai bản Git trên cùng một kho, hãy chạy `git config --global core.autocrlf input` trong WSL; mình đã thử luân phiên hai bản Git như vậy và `git status` luôn sạch.

**Mở Git Bash.** Mở menu Start rồi gõ `Git Bash`, hoặc trong VS Code mở terminal (menu Terminal, New Terminal) rồi chọn `Git Bash` ở danh sách thả xuống cạnh nút `+`. Bài 0 hướng dẫn chi tiết.

**Mỗi bài là một thư mục riêng.** Mỗi bài bắt đầu bằng khối "Chuẩn bị" tạo một thư mục `baiNN` trong `thuc-hanh-git` và (từ Bài 1) chạy `git init -b main` để biến thư mục đó thành một kho; lệnh này được giải thích ở Bài 1. Từ Bài 2, khối này còn có `cp -r ../nguyen-lieu/. .` (chép file mẫu vào), `git add -A` (chuẩn bị mọi thay đổi) và một lệnh `git commit`, đều được giải thích ở Bài 2. Các bài độc lập nhau, nên bạn làm bài nào trước cũng được (trừ Phần D, xem ở đó). Để làm lại một bài, vào thư mục `thuc-hanh-git` rồi xóa thư mục của bài đó, ví dụ `rm -rf bai05`, và chạy lại khối chuẩn bị. Chỉ xóa bên trong `thuc-hanh-git`.

**Cách đọc kết quả.** Dưới mỗi khối lệnh có khối "Bạn sẽ thấy": đó là kết quả thật mình lấy khi chạy đúng các lệnh đó trong Git Bash với Git for Windows 2.51.0. Có năm điều sẽ khác trên máy bạn và là bình thường:

- **Mã commit** (bảy ký tự như `4bfd3d7`) và **ngày giờ** khác nhau, vì chúng được tính từ nội dung và thời điểm.
- **Tên và email** hiển thị `Ten Cua Ban <email@cua.ban>`; trên máy bạn là tên và email bạn đã khai báo.
- **Đường dẫn** hiển thị `/d/Sudoku final project graph theory/thuc-hanh-git/...` (hoặc `D:/...` khi Git in đường dẫn).
- Thứ tự một số dòng trong `ls` có thể khác chút.
- Trên cửa sổ Git Bash, các lệnh như `git log` thêm tên nhánh trong ngoặc, ví dụ `(HEAD -> main)`, vì Git chỉ thêm khi in ra cửa sổ terminal. Phần lớn kết quả mẫu trong tài liệu này không có đoạn đó, vì mình ghi kết quả khi chạy tự động.

**Sửa file.** Ở nhiều bài, bước sửa file được viết bằng lệnh `sed` hoặc `echo ... >> file` để mọi người có cùng kết quả. Bạn cũng có thể mở file bằng VS Code (`code tên_file` trong Git Bash, hoặc dùng File, Open File với đường dẫn Windows như `D:\Sudoku final project graph theory\thuc-hanh-git\bai13\solver.cpp`), sửa tay, rồi lưu bằng Ctrl+S. Với các bài về xung đột, nên sửa tay ít nhất một lần.

**Các lệnh bash không phải của Git.** Ngoài `git`, các bài dùng một số lệnh bash để chuẩn bị tình huống. Chúng không phải kiến thức Git; bạn chỉ cần biết mỗi lệnh làm gì để gõ theo. Khi một lệnh xuất hiện lần đầu, bài đó sẽ nhắc lại. Mọi lệnh dưới đây đều có dạng `lệnh [tùy chọn] [đối tượng]`, giống khung của lệnh Git.

| Lệnh | Tác dụng | Gặp lần đầu ở |
| --- | --- | --- |
| `cd thư_mục` | đổi thư mục hiện tại sang `thư_mục` | Bài 0 |
| `ls` | liệt kê các file và thư mục trong thư mục hiện tại; `ls -a` hiện cả file ẩn (tên bắt đầu bằng dấu chấm) | Bài 0 |
| `cat tên_file` | in nội dung file ra màn hình, **không sửa file** | Bài 0 |
| `mkdir tên` | tạo một thư mục mới tên `tên` | Bài 1 |
| `echo "chữ"` | in dòng chữ ra màn hình; `echo "chữ" > file` ghi đè file bằng dòng đó; `echo "chữ" >> file` thêm dòng đó vào cuối file | Bài 1 |
| `cp nguồn đích` | sao chép file; `cp -r` sao chép cả thư mục | Bài 2 |
| `sed -i 's\|cũ\|mới\|' file` | thay chữ `cũ` bằng chữ `mới` ngay trong file | Bài 2 |
| `printf` | giống `echo` nhưng hiểu `\n` là xuống dòng, dùng để tạo file nhiều dòng | Bài 4 |
| `tail -n 3 file` | in 3 dòng cuối của file | Bài 5 |
| `grep chữ file` | in những dòng của file có chứa `chữ` | Bài 13 |
| `rm tên_file` | xóa file; `rm -rf thư_mục` xóa thư mục cùng mọi thứ bên trong, **không qua thùng rác** | đoạn "Mỗi bài là một thư mục riêng" ở đầu file, và Bài 34 |

**Phần nào chưa chạy thử.** Mọi lệnh trong Phần A, B, C đã được chạy thật; Bài 37 chỉ chạy thử phần lệnh Git, còn thao tác trong VS Code mô tả theo hiểu biết của mình. **Phần D (GitHub thật) chưa chạy thử**, vì cần tài khoản GitHub của bạn và mình không thao tác trên tài khoản của bạn. Các lệnh Git trong Phần D giống các bài đã chạy; còn thao tác trên trang web GitHub được mô tả theo hiểu biết của mình và tài liệu GitHub, nên tên nút có thể khác chút khi giao diện đổi.

**Về thư mục `thuc-hanh-git`.** Thư mục này nằm trong thư mục dự án và mỗi bài tạo ra một kho Git lồng bên trong. Khi bạn tạo kho Git thật của dự án ở thư mục cha, hãy thêm dòng `thuc-hanh-git/` vào `.gitignore` hoặc xóa thư mục này (xem Bài 32 vì sao).

## Bản đồ các bài

| Bài | Chủ đề | Thời gian | Phần |
| --- | --- | --- | --- |
| 0 | Mở Git Bash và kiểm tra Git | 10 phút | A |
| 1 | Kho và commit đầu tiên | 10 phút | A |
| 2 | Ba vùng của Git: thư mục làm việc, vùng chuẩn bị, lịch sử | 15 phút | A |
| 3 | Đọc lịch sử | 15 phút | A |
| 4 | Loại file khỏi kho bằng .gitignore | 10 phút | A |
| 5 | Bỏ thay đổi chưa lưu: git restore | 8 phút | A |
| 6 | Sửa commit cuối: git commit --amend | 8 phút | A |
| 7 | Cất tạm việc đang làm: git stash | 8 phút | A |
| 8 | Lùi commit: git reset ba kiểu, và cứu bằng reflog | 15 phút | A |
| 9 | Đảo ngược một commit: git revert | 8 phút | A |
| 10 | Nhánh | 12 phút | A |
| 11 | Gộp nhánh tiến thẳng (fast-forward) | 10 phút | A |
| 12 | Gộp nhánh khi lịch sử đã rẽ: commit gộp | 12 phút | A |
| 13 | Xung đột và cách giải quyết | 20 phút | A |
| 14 | Xung đột có thêm bản gốc: diff3 | 12 phút | A |
| 15 | Lấy đúng một commit: git cherry-pick | 10 phút | A |
| 16 | Đánh dấu phiên bản bằng tag | 8 phút | A |
| 17 | Tìm commit gây lỗi bằng git bisect | 15 phút | A |
| 18 | Rebase: đặt công việc của bạn lên đầu nhánh khác | 12 phút | A |
| 19 | Ai làm gì: log theo người, blame, tìm theo nội dung | 12 phút | A |
| 20 | Nhìn vào bên trong .git (tùy chọn) | 12 phút | A |
| 21 | Kho từ xa: tạo, clone, push lần đầu | 40 phút | B |
| 22 | Lấy thay đổi của người khác: fetch và pull | 12 phút | B |
| 23 | Bị từ chối khi push, và cách xử lý | 15 phút | B |
| 24 | Cùng sửa một file: khi nào Git tự gộp được | 15 phút | B |
| 25 | Xung đột khi pull, và giải quyết | 20 phút | B |
| 26 | Pull bằng rebase: lịch sử thẳng | 12 phút | B |
| 27 | Nhánh tính năng trên kho từ xa, và dọn dẹp | 20 phút | B |
| 28 | Đẩy ép an toàn: --force-with-lease | 15 phút | B |
| 29 | Gộp sạch nhưng hỏng build | 15 phút | B |
| 30 | Mình đi trước hay đứng sau bao nhiêu commit | 12 phút | B |
| 31 | Lỡ commit thư mục build/ rồi mới tạo .gitignore | 10 phút | C |
| 32 | Kho Git nằm trong kho Git (như thư mục reference/) | 10 phút | C |
| 33 | File lớn làm kho phình mãi | 10 phút | C |
| 34 | Kiểu xuống dòng CRLF và LF trên Windows | 12 phút | C |
| 35 | Lỡ commit lên main thay vì nhánh riêng | 8 phút | C |
| 36 | Trạng thái detached HEAD | 10 phút | C |
| 37 | Nhìn cùng một kho bằng VS Code | 15 phút | C |
| 38 | Tạo kho trên GitHub và đẩy kho thực hành lên | 15 phút | D |
| 39 | Đóng vai người thứ hai bằng một bản clone khác | 15 phút | D |
| 40 | Pull request đầu tiên | 20 phút | D |
| 41 | Ba kiểu gộp pull request | 30 phút | D |
| 42 | Issue và tự động đóng bằng pull request | 15 phút | D |
| 43 | Xung đột trong pull request | 25 phút | D |
| 44 | GitHub Actions: kiểm tra tự động đầu tiên | 25 phút | D |
| 45 | Bảo vệ nhánh main | 15 phút | D |
| 46 | Đẩy tag và tạo Release | 15 phút | D |
| 47 | Cài gh trên Windows và làm pull request bằng dòng lệnh | 20 phút | D |

Tổng cộng có 48 bài, khoảng 688 phút (11,5 giờ): Phần A 242 phút, Phần B 176 phút, Phần C 75 phút, Phần D 195 phút. Bạn không cần làm hết trong một lần; mỗi buổi 3 đến 4 bài là hợp lý.

### Đường học ngắn nhất

Nếu bạn chỉ muốn nắm quy trình làm việc chung, hãy làm đúng các bài sau theo thứ tự, khoảng 199 phút (3,3 giờ):

- **Bài 0.** Mở Git Bash và kiểm tra Git.
- **Bài 1.** Kho và commit đầu tiên.
- **Bài 2.** Ba vùng của Git: thư mục làm việc, vùng chuẩn bị, lịch sử.
- **Bài 10.** Nhánh.
- **Bài 11.** Gộp nhánh tiến thẳng (fast-forward). Bài 12 dùng lệnh `git merge` được định nghĩa ở bài này.
- **Bài 12.** Gộp nhánh khi lịch sử đã rẽ: commit gộp.
- **Bài 13.** Xung đột và cách giải quyết.
- **Bài 21.** Kho từ xa: tạo, clone, push lần đầu.
- **Bài 23.** Bị từ chối khi push, và cách xử lý.
- **Bài 25.** Xung đột khi pull, và giải quyết.
- **Bài 38.** Tạo kho trên GitHub và đẩy kho thực hành lên.
- **Bài 40.** Pull request đầu tiên.

Các bài còn lại là mở rộng. Bạn có thể làm khi gặp đúng tình huống đó trong dự án (ví dụ Bài 8 khi lỡ lùi commit, Bài 31 khi lỡ commit thư mục `build/`).

---

## Phần A: một người trên một máy (Bài 0 đến 20)

Các bài trong phần này chỉ dùng một kho trên máy bạn, chưa cần mạng. Bạn học commit, ba vùng của Git, đọc lịch sử, hoàn tác, nhánh, gộp và xung đột. Phần này là nền cho mọi thứ sau đó.

### Bài 0. Mở Git Bash và kiểm tra Git

**Mục tiêu:** Biết mở Git Bash, kiểm tra Git và thông tin tên, email, và vào được thư mục thực hành.

**Thuật ngữ mới:** **Git Bash** là cửa sổ dòng lệnh kiểu bash đi kèm Git for Windows; các lệnh `git` gõ trong đó chính là Git của Windows. **`git config --global`** đọc hoặc ghi một thiết lập của Git áp dụng cho mọi kho của người dùng hiện tại.

**Thời gian:** khoảng 10 phút.


**Bước 1.** Mở Git Bash. Có hai cách, chọn một cách: (1) mở menu Start rồi gõ `Git Bash`; (2) trong VS Code mở terminal (menu Terminal, New Terminal) rồi chọn `Git Bash` ở danh sách thả xuống cạnh nút `+`. Sau đó kiểm tra phiên bản Git.

```bash
git --version
```

Bạn sẽ thấy:

```text
git version 2.51.0.windows.2
```

Máy của bạn mình đã kiểm tra có `git version 2.51.0.windows.2`. Nếu bạn thấy số khác nhưng bắt đầu bằng `git version 2.` thì vẫn dùng được.

**Bước 2.** Kiểm tra tên và email đã khai báo. Một **commit** là một lần Git lưu lại toàn bộ trạng thái của dự án kèm lời mô tả (bạn sẽ tạo commit đầu tiên ở Bài 1), và Git ghi tên và email này vào mọi commit bạn tạo. Máy bạn đã khai báo sẵn, nên bạn sẽ thấy tên và email **của chính bạn** (kết quả bên dưới là giá trị mẫu).

```bash
git config --global user.name
git config --global user.email
```

Bạn sẽ thấy:

```text
Ten Cua Ban
email@cua.ban
```

Nếu một trong hai lệnh không in gì, bạn chưa khai báo; hãy chạy `git config --global user.name "Ten Cua Ban"` và `git config --global user.email "email@cua.ban"` với tên và email của bạn. Nếu kho của bạn sau này đăng lên GitHub công khai, email này sẽ hiển thị cùng commit.

**Bước 3 (chỉ để xem, có thể bỏ qua).** Bước này chỉ cho bạn xem hai thiết lập đang có trên máy; bạn **chưa cần hiểu** chúng để làm các bài tiếp theo, vì các bài đều tự tạo kho bằng lệnh `git init -b main` nên không phụ thuộc vào chúng. Ý nghĩa của hai thiết lập, để bạn tra khi muốn:

- `init.defaultBranch` là tên của **nhánh đầu tiên** khi tạo một kho mới. **Kho** là thư mục dự án mà Git theo dõi (bạn tạo kho đầu tiên ở Bài 1). **Nhánh** là một cái tên trỏ tới một commit; mỗi khi bạn tạo commit mới, tên nhánh đang dùng dịch sang commit mới đó (Bài 10 học kỹ về nhánh).
- `core.autocrlf` quyết định cách Git xử lý **kiểu xuống dòng**. Trong file văn bản, chỗ xuống dòng được lưu bằng ký tự vô hình: Windows dùng hai ký tự gọi là CRLF, còn Linux dùng một ký tự gọi là LF. Bài 34 giải thích chi tiết.

```bash
git config --global init.defaultBranch
git config --global core.autocrlf
```

Bạn sẽ thấy:

```text
main
true
```

Trên máy bạn mình đã kiểm tra hai giá trị là `main` và `true`. Bạn không cần đổi gì.

**Bước 4.** Vào thư mục thực hành. Ổ `D:` của Windows có tên `/d` trong Git Bash. Đường dẫn có dấu cách nên phải đặt trong dấu nháy kép.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
ls
```

Bạn sẽ thấy:

```text
nguyen-lieu
README.txt
```

Bạn thấy thư mục `nguyen-lieu` và file `README.txt`. Hai thứ này có vai trò như sau.

- **`nguyen-lieu`** (nghĩa là "nguyên liệu") chứa một **dự án mẫu rất nhỏ** (7 file, tổng cộng 58 dòng) mô phỏng cấu trúc của engine thật: `bitops.h` và `bitops.cpp` có hàm đếm số bit 1 (số ứng viên của một ô), `solver.h` và `solver.cpp` có hàm chọn ô ít ứng viên nhất, `bindings.cpp` là chỗ nối với Python bằng pybind11, và `CMakeLists.txt` là file mô tả cách build. Dự án thật của bạn chưa có mã, nên các bài tập cần một dự án giả để Git có thứ mà theo dõi. Mỗi bài sẽ **chép** các file này vào một thư mục `baiNN` mới, để bài nào cũng bắt đầu từ cùng một trạng thái và bạn thoải mái làm hỏng mà không ảnh hưởng bài khác. Bạn **không sửa** thư mục `nguyen-lieu`, vì nếu sửa thì các bài sau bắt đầu từ trạng thái khác và kết quả trên màn hình của bạn sẽ không khớp với tài liệu. Bạn không cần hiểu mã C++ trong đó.
- **`README.txt`** là một **file ghi chú** của mình dành cho bạn, giải thích thư mục `thuc-hanh-git` dùng để làm gì. Tên `README` nghĩa là "hãy đọc tôi". Đó là quy ước: file đặt tên như vậy ở thư mục gốc của một dự án chứa phần giới thiệu đầu tiên cho người mới (dự án này là gì, build và chạy thế nào). Phần đuôi `.txt` cho biết đây là văn bản thường. Dự án mẫu cũng có file riêng `nguyen-lieu/README.md`, với đuôi `.md` là định dạng Markdown (văn bản có dấu hiệu đơn giản như `#` cho tiêu đề), là cách giới thiệu dự án mẫu. Dự án thật của bạn sau này nên có `README.md` ở thư mục gốc; GitHub hiển thị file này ở trang chính của kho.

Từ giờ mỗi bài sẽ bắt đầu bằng đúng dòng `cd` này.

**Bước 5.** Xem các file mẫu. Tham số `-a` của `ls` hiện cả file ẩn có tên bắt đầu bằng dấu chấm. Lệnh `cat tên_file` in nội dung file ra màn hình để bạn đọc; nó **không sửa** file, nên gõ bao nhiêu lần cũng an toàn.

```bash
ls -a nguyen-lieu
cat nguyen-lieu/.gitattributes
cat nguyen-lieu/solver.cpp
```

Bạn sẽ thấy:

```text
.
..
.gitattributes
bindings.cpp
bitops.cpp
bitops.h
CMakeLists.txt
README.md
solver.cpp
solver.h
# Moi file van ban dung kieu xuong dong LF, bat ke may Windows hay Linux.
* text=auto eol=lf
#include "solver.h"
#include "bitops.h"

int chon_o_it_ung_vien_nhat(const std::vector<std::uint32_t>& tap_ung_vien) {
    int vi_tri_tot_nhat = 0;
    int so_it_nhat = dem_ung_vien(tap_ung_vien[0]);
    for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
        int so = dem_ung_vien(tap_ung_vien[i]);
        if (so < so_it_nhat) {
            so_it_nhat = so;
            vi_tri_tot_nhat = i;
        }
    }
    return vi_tri_tot_nhat;
}
```

**File `.gitattributes`.** Đây là file văn bản nằm ở thư mục gốc của dự án và được commit như mọi file khác, nên đi cùng kho khi `push` và `clone` (khác với `.git/config`). Nó chứa các quy tắc riêng cho từng loại file của dự án. Mỗi dòng có dạng `mẫu_tên_file  thuộc_tính  thuộc_tính ...`; dòng bắt đầu bằng `#` là chú thích. Dòng quy tắc trong file mẫu là:

```text
* text=auto eol=lf
```

Trước khi đọc dòng này cần nhớ rằng mỗi file có **hai bản**: bản trong **thư mục làm việc** (file trên ổ đĩa mà bạn và VS Code mở) và bản **lưu trong commit** (nằm trong thư mục `.git`). Một commit là một bản ghi gồm bốn thứ: danh sách các file cùng **nội dung đầy đủ của từng file** tại thời điểm đó, tên và email người tạo, thời gian và lời mô tả. Sau khi commit được tạo, bản này đứng yên; bạn sửa file trên ổ đĩa thì bản trong commit không đổi (Bài 1 và Bài 2 cho bạn thấy điều này). Git có thể đổi kiểu xuống dòng khi chuyển nội dung giữa hai bản này, theo hai hướng: từ ổ đĩa vào commit (lúc `git add`) và từ commit ra ổ đĩa (lúc `git restore`, `git switch`, `git clone`).

- `*` là mẫu khớp **mọi file**.
- `text=auto` bảo Git tự xem nội dung từng file để quyết định nó là văn bản hay không (ảnh, file nhị phân thì Git không đụng tới). Với file văn bản, bản **lưu trong commit** luôn dùng LF: nếu file trên ổ đĩa đang là CRLF thì Git đổi sang LF lúc `add`. Đây là hướng **ổ đĩa vào commit**.
- `eol=lf` quy định kiểu xuống dòng của bản **trên ổ đĩa** khi Git ghi file ra từ commit: dùng LF, kể cả trên Windows. Đây là hướng **commit ra ổ đĩa**. Nếu đổi thành `eol=crlf` thì file trên ổ đĩa là CRLF, còn bản trong commit vẫn là LF.

**Kiểu xuống dòng và cảnh báo CRLF.** Mỗi chỗ xuống dòng trong file văn bản là ký tự thật: **LF** là một ký tự (`\n`), **CRLF** là hai ký tự (`\r` rồi `\n`); Windows thường dùng CRLF, Linux dùng LF. Thiết lập `core.autocrlf = true` trên máy bạn khiến Git trên Windows đổi LF thành CRLF khi lấy file ra. Nếu file của bạn đang là LF, Git in cảnh báo sau mỗi lần `git add`:

```text
warning: in the working copy of 'a.cpp', LF will be replaced by CRLF the next time Git touches it
```

Câu này nghĩa là: file đang dùng LF, nhưng lần tới Git ghi file sẽ đổi sang CRLF. Cảnh báo này vô hại, nhưng làm rối mắt. Khi kho có `.gitattributes` với `eol=lf`, quy tắc này thắng `core.autocrlf` và cảnh báo không còn. Bài 34 làm thí nghiệm này chi tiết.

**File `solver.cpp`** là một đoạn mã C++ rất nhỏ của engine; các bài sau sẽ sửa nó nhiều lần. Bạn chưa cần hiểu mã, chỉ cần biết dòng 5 là `int vi_tri_tot_nhat = 0;` và dòng 14 là `return vi_tri_tot_nhat;`. Lệnh `cat -n solver.cpp` in file kèm số thứ tự dòng, để bạn đối chiếu.

**Tự kiểm tra.**

1. Tên và email bạn khai báo có tác dụng gì?

<details><summary>Xem đáp án</summary>

Git ghi chúng vào mọi commit bạn tạo, để lịch sử cho biết ai đã thực hiện thay đổi nào.

</details>

**Nếu gặp lỗi.**

- Nếu `cd` báo `No such file or directory`, kiểm tra bạn gõ đúng `/d/Sudoku final project graph theory/thuc-hanh-git` và có dấu nháy kép bao quanh.
- Nếu bạn dùng PowerShell thay vì Git Bash, các lệnh `git` vẫn chạy được nhưng các lệnh phụ trợ như `echo ... >>`, `sed`, `cat` sẽ khác. Hãy dùng Git Bash cho các bài này.

### Bài 1. Kho và commit đầu tiên

**Mục tiêu:** Tạo một kho Git, lưu hai phiên bản của một file, và xem lịch sử.

**Thuật ngữ mới:** **Kho** (repository) là một thư mục mà Git đang ghi lại lịch sử thay đổi của các file trong đó. **Commit** là một lần lưu lại nội dung các file đã chọn, kèm một dòng mô tả do bạn viết.

**Thời gian:** khoảng 10 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này; lệnh `git init -b main` tạo kho và được giải thích ngay dưới khối kết quả.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai01
cd bai01
git init -b main
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai01/.git/
```

**Lệnh `git init -b main` làm gì.** Lệnh này tạo một kho mới ngay trong thư mục hiện tại, ở đây là `bai01`. Lệnh gồm ba phần.

- Phần `git init` là lệnh con biến thư mục hiện tại thành kho. Nó tạo bên trong thư mục này một thư mục ẩn tên `.git`, nơi Git sẽ cất mọi commit về sau. Bạn thấy sự khác nhau bằng `ls -a`: trước lệnh, `bai01` chỉ có `.` và `..`, còn sau lệnh có thêm `.git`.
- Phần `-b main` là một tùy chọn có tên đầy đủ là `--initial-branch=main`. Tùy chọn này bảo Git rằng nhánh đầu tiên của kho mới có tên là `main`. Nhánh là một cái tên mà Git gắn với mã của một commit; phần "Nhìn kỹ một commit và một nhánh" ở cuối bài này cho ví dụ. Kho vừa tạo chưa có commit nào, nên tên `main` chưa ghi mã của commit nào. Vì vậy `git status` in `On branch main`, rồi in `No commits yet`.
- Dòng kết quả `Initialized empty Git repository in .../.git/` nghĩa là Git đã tạo xong kho và kho còn rỗng, tức là chưa có commit nào.

**Vì sao luôn ghi `-b main` dù máy bạn đã đặt `init.defaultBranch` là `main`.** Thiết lập `init.defaultBranch` chỉ quyết định tên nhánh khi bạn **không** ghi `-b`. Mình đã thử trong thư mục tạm: `git init` không có `-b` cho nhánh `main` khi thiết lập đó là `main`, và cho nhánh `master` khi thiết lập đó không có (Git for Windows lúc đó dùng `master`). Ghi `-b main` trong lệnh làm kết quả luôn là `main` trên mọi máy, nên các bài của tài liệu giống nhau trên máy của bạn và của bất kỳ ai làm theo.

**Hai điều cần biết thêm.**

- Chạy lại `git init` trong một thư mục đã là kho không xóa gì. Git báo `Reinitialized existing Git repository`, và với `-b main` còn báo `warning: re-init: ignored --initial-branch=main` (nhánh không bị đổi).
- Chỉ chạy `git init` trong thư mục của bài (như `bai01`). Đừng chạy trong `thuc-hanh-git` hay thư mục dự án, vì sẽ tạo thêm kho lồng nhau (Bài 32 nói về chuyện này).

**Bước 1.** Tạo một file có một dòng, rồi hỏi Git về tình trạng thư mục.

```bash
echo 'int main() { return 0; }' > solver.cpp
git status
```

Bạn sẽ thấy:

```text
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	solver.cpp

nothing added to commit but untracked files present (use "git add" to track)
```

Dòng `Untracked files:` nghĩa là Git **thấy** file `solver.cpp` nằm trong thư mục, nhưng **chưa theo dõi** nó. Hai việc này khác nhau. Git thấy file vì nó quét thư mục. Còn một file được gọi là **được theo dõi** (tracked) khi Git đã có một bản ghi nội dung của file đó, trong lần commit gần nhất hoặc trong vùng chuẩn bị (vùng này là danh sách các thay đổi bạn đã chọn cho commit kế tiếp, Bài 2 dạy). Git phát hiện "file đã thay đổi" bằng cách **so file trên ổ đĩa với bản ghi đó**. File chưa được theo dõi thì chưa có bản ghi nào để so, nên Git chỉ nói được rằng đây là file mới, chưa thể nói nó đã đổi ở dòng nào. Bạn có thể kiểm tra bằng `git ls-files` (lệnh này liệt kê các file Git đang theo dõi): lúc này nó không in gì. Nếu bạn thêm một dòng vào `solver.cpp` lúc này, `git status` vẫn chỉ báo file là mới và `git diff` không in gì. Sau `git add` và `git commit` thì Git mới có bản ghi để so, và từ đó mọi thay đổi mới đều hiện ra.

**Bước 2.** Chọn file để đưa vào lần lưu kế tiếp.

```bash
git add solver.cpp
git status
```

Bạn sẽ thấy:

```text
warning: in the working copy of 'solver.cpp', LF will be replaced by CRLF the next time Git touches it
On branch main

No commits yet

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   solver.cpp
```

Dòng `Changes to be committed:` nghĩa là file đã được chọn cho commit kế tiếp nhưng chưa được lưu.

**Bước 3.** Lưu, rồi xem lịch sử.

```bash
git commit -m "Tao file solver.cpp"
git log --oneline
```

Bạn sẽ thấy:

```text
[main (root-commit) e9b0c68] Tao file solver.cpp
 1 file changed, 1 insertion(+)
 create mode 100644 solver.cpp
e9b0c68 (HEAD -> main) Tao file solver.cpp
```

Mã `e9b0c68` là mã do máy mình tạo ra; mã trên máy bạn sẽ khác, và điều đó là bình thường. Dòng cuối trên cửa sổ Git Bash của bạn có thêm đoạn `(HEAD -> main)` (Git chỉ thêm đoạn này khi in ra cửa sổ terminal).

**Cách đọc lệnh `git commit -m "Tao file solver.cpp"`.** Lệnh con `commit` tạo một commit mới từ những gì đã nằm trong vùng chuẩn bị (ở Bước 2 bạn đã `git add solver.cpp`). Tùy chọn `-m` (viết tắt của "message", nghĩa là lời mô tả) cho Git biết lời mô tả của commit, và lời mô tả đó là đối số đứng ngay sau, đặt trong dấu nháy kép vì có dấu cách. Nếu bạn quên `-m`, Git mở một trình soạn thảo chữ để bạn gõ lời mô tả, và bạn sẽ thấy cửa sổ lạ hiện ra.

**Cách đọc ba dòng Git in sau khi commit.**

1. `[main (root-commit) e9b0c68] Tao file solver.cpp` gồm bốn phần. `main` là nhánh mà commit vừa được tạo trên đó. `(root-commit)` cho biết đây là **commit gốc**, tức commit đầu tiên của kho, chưa có commit nào đứng trước; từ commit thứ hai trở đi dòng này chỉ còn `[main 1bec1ad] ...` mà không có `(root-commit)`. `e9b0c68` là bảy ký tự đầu của mã commit. Phần còn lại là lời mô tả.
2. `1 file changed, 1 insertion(+)` cho biết commit này khác với trạng thái trước nó ở một file và có một dòng được thêm vào. Vì kho chưa có gì trước đó, mọi dòng của file mới đều tính là dòng thêm.
3. `create mode 100644 solver.cpp` cho biết commit này tạo ra file `solver.cpp`. Con số `100644` là kiểu của file: một file thường, không phải chương trình chạy được.

**Cách đọc dòng của `git log --oneline`.** Tùy chọn `--oneline` làm Git in **mỗi commit trên một dòng**, gồm mã ngắn rồi lời mô tả. Dòng `e9b0c68 (HEAD -> main) Tao file solver.cpp` có ba phần:

1. `e9b0c68` là mã ngắn của commit, trùng với mã Git in ngay sau lệnh `commit`.
2. `(HEAD -> main)` cho biết nhánh `main` đang trỏ tới commit này, và `HEAD` (con trỏ này cho biết bạn đang đứng ở nhánh nào) đang ở nhánh `main`. Trong kho, `HEAD` là file `.git/HEAD` có nội dung `ref: refs/heads/main`, tức là "nhánh hiện tại là `main`".
3. `Tao file solver.cpp` là lời mô tả.

Nếu bạn gõ `git log` không có `--oneline`, Git in mỗi commit trên nhiều dòng: dòng `commit` với mã đầy đủ 40 ký tự, dòng `Author` (tên và email), dòng `Date` (ngày giờ) và lời mô tả thụt vào. Nó cho cùng thông tin với `git show`, trừ phần thay đổi.

**Bước 4.** Thêm một dòng vào cuối file rồi xem Git nhận ra gì.

```bash
echo "// them dong ghi chu" >> solver.cpp
git status
git diff
```

Bạn sẽ thấy:

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   solver.cpp

no changes added to commit (use "git add" and/or "git commit -a")
warning: in the working copy of 'solver.cpp', LF will be replaced by CRLF the next time Git touches it
diff --git a/solver.cpp b/solver.cpp
index 76e8197..170d18d 100644
--- a/solver.cpp
+++ b/solver.cpp
@@ -1 +1,2 @@
 int main() { return 0; }
+// them dong ghi chu
```

`git status` báo `modified: solver.cpp`, nghĩa là file đã khác lần lưu gần nhất. `git diff` in các dòng khác nhau; dòng có dấu `+` ở đầu là dòng mới thêm.

**Bước 5.** Lưu lần thứ hai.

```bash
git add solver.cpp
git commit -m "Them dong ghi chu"
git log --oneline
```

Bạn sẽ thấy:

```text
warning: in the working copy of 'solver.cpp', LF will be replaced by CRLF the next time Git touches it
[main b21c93f] Them dong ghi chu
 1 file changed, 1 insertion(+)
b21c93f Them dong ghi chu
e9b0c68 Tao file solver.cpp
```

Bây giờ lịch sử có hai commit, commit mới nằm trên cùng. Vòng lặp của cả bài là: sửa file, `git add`, `git commit`.

**Vì sao lần thứ hai vẫn phải `git add`.** Lệnh `git commit` chỉ lấy những gì đang nằm trong vùng chuẩn bị, không tự lấy file trên ổ đĩa. Sau lần commit thứ nhất, vùng chuẩn bị trùng với commit đó. Khi bạn sửa `solver.cpp` thì chỉ file trên ổ đĩa đổi; vùng chuẩn bị vẫn giữ bản cũ cho tới khi bạn chạy `git add` lại. Mình thử trong thư mục tạm: sửa `solver.cpp` rồi chạy ngay `git commit -m "..."` mà không `add` thì Git không tạo commit và in:

```text
On branch main
Changes not staged for commit:
	modified:   solver.cpp

no changes added to commit (use "git add" and/or "git commit -a")
```

Câu cuối nghĩa là chưa có thay đổi nào được đưa vào vùng chuẩn bị. `git log --oneline` sau đó vẫn chỉ có một commit.

Thiết kế này cho bạn chọn từng file đưa vào commit. Khi mình sửa cả `solver.cpp` lẫn `README.md` nhưng chỉ `git add solver.cpp`, `git status --short` in `M  solver.cpp` (chữ `M` ở cột thứ nhất, đã chuẩn bị) và ` M README.md` (chữ `M` ở cột thứ hai, chưa chuẩn bị). Commit chỉ chứa `solver.cpp`, và sau commit `README.md` vẫn báo đã sửa. Bài 2 làm kỹ điều này. Dòng cảnh báo `LF will be replaced by CRLF` ở khối kết quả phía trên là cảnh báo về kiểu xuống dòng đã nói ở Bài 0; nó vô hại trong bài này vì thư mục `bai01` chưa có `.gitattributes`.

**Nhìn kỹ một commit và một nhánh.** Phần này chạy trong chính thư mục `bai01` của bạn, sau khi bạn đã tạo hai commit. Mã commit và ngày giờ trên máy bạn sẽ khác với các giá trị mẫu bên dưới (mình lấy mẫu từ một kho thử có hai commit); hãy thay mã mẫu bằng mã của bạn, xem bằng `git log --oneline`.

**Một commit trông như thế nào.** Lệnh `git show` in commit mới nhất. Kết quả mẫu như sau:

```text
commit d886ae0e8380e91ba1f78d2186fdd773a06977e7
Author: Ten Cua Ban <email@cua.ban>
Date:   Tue Oct 13 09:08:20 2026 +0700

    Them dong 2

diff --git a/a.txt b/a.txt
--- a/a.txt
+++ b/a.txt
@@ -1 +1,2 @@
 dong 1
+dong 2
```

Cách đọc từng phần:

- Dòng `commit d886ae0e...` là **mã** của commit, một chuỗi 40 ký tự mà Git tính ra và dùng làm số định danh của commit. Lệnh `git log --oneline` chỉ hiện 7 ký tự đầu (`d886ae0`).
- Dòng `Author` là tên và email của người tạo, và dòng `Date` là thời gian tạo.
- Dòng thụt vào `Them dong 2` là lời mô tả bạn viết sau `-m`.
- Phần từ `diff` trở xuống cho thấy commit này **khác commit trước ở chỗ nào**: dòng bắt đầu bằng `+` là dòng mới thêm (`dong 2`). Đây chỉ là cách `git show` trình bày để bạn dễ đọc. Thật ra mỗi commit lưu nội dung **đầy đủ** của các file: lệnh `git show d886ae0:a.txt` in cả hai dòng `dong 1` và `dong 2`, còn `git show cf8ab49:a.txt` (với `cf8ab49` là mã của commit thứ nhất) chỉ in `dong 1`.

**Thư mục `.git/refs/heads/` là gì.** Đây là một đường dẫn đọc từ trái sang phải: `.git` là thư mục Git của kho; bên trong nó có thư mục `refs` (viết tắt của "references", nghĩa là các tên mà Git dùng để chỉ tới commit); bên trong `refs` có thư mục `heads`, nơi Git cất các nhánh. Trong kho thử, mình xem lần lượt:

1. `ls .git/refs` in `heads tags` (hai thư mục con).
2. `ls .git/refs/heads` in `main`, nghĩa là trong `heads` có một file tên `main`.
3. `cat .git/refs/heads/main` in `d886ae0e8380e91ba1f78d2186fdd773a06977e7`, đúng mã đầy đủ của commit mới nhất ở trên.

Bạn không cần nhớ đường dẫn này; nó chỉ là nơi Git ghi lại nhánh.

**Các thư mục lồng nhau, từ ngoài vào trong.** Đây là phần chính của kho thử (mình bỏ ba thư mục `hooks`, `info`, `logs` vì bạn chưa cần), vẽ theo mức lồng nhau của thư mục:

```text
kho-thu/                  thư mục kho, nơi bạn làm việc
├── a.txt                 file của bạn
└── .git/                 thư mục Git, nơi Git cất dữ liệu về lịch sử
    ├── HEAD              file cho biết bạn đang đứng ở nhánh nào
    ├── config            thiết lập riêng của kho này
    ├── objects/          nơi cất nội dung các file và chính các commit
    │   ├── cf/8ab490df...    một commit (commit thứ nhất)
    │   ├── d8/86ae0e83...    một commit (commit thứ hai)
    │   └── ...               các mục còn lại là nội dung file và danh sách file
    └── refs/             nơi cất các tên chỉ tới commit
        ├── heads/        các nhánh, mỗi nhánh một file
        │   └── main      file của nhánh main
        └── tags/         các tag (Bài 16)
```

Nghĩa của từng cấp, từ ngoài vào trong:

1. `kho-thu` là thư mục dự án của bạn. Nó chứa file của bạn (`a.txt`) và thư mục `.git`.
2. `.git` là nơi Git cất mọi thứ nó nhớ.
3. `refs` nằm trong `.git`, chứa các **tên** mà Git dùng để chỉ tới commit.
4. `heads` nằm trong `refs`, chứa các **nhánh**. Mỗi nhánh là một file; kho thử chỉ có nhánh `main` nên `heads` chỉ có file `main`. Nếu bạn tạo thêm nhánh `thu` (Bài 10), `heads` sẽ có thêm file `thu`.
5. `tags` nằm trong `refs`, chứa các tag, bạn chưa cần.

**Commit nằm ở đâu.** Các commit nằm trong thư mục `objects`. Tên file là mã của commit, được tách ra: hai ký tự đầu là tên thư mục con, 38 ký tự còn lại là tên file. Commit có mã `d886ae0e8380e91ba1f78d2186fdd773a06977e7` nằm ở `.git/objects/d8/86ae0e8380e91ba1f78d2186fdd773a06977e7` (mình kiểm tra bằng `find`; lệnh `git cat-file -t d886ae0` trả về `commit`). Vì vậy chuỗi liên kết là: bạn gõ tên `main`, Git mở file `.git/refs/heads/main` để đọc mã `d886ae0e...`, rồi lấy commit có mã đó trong `.git/objects`.

**Nhánh cho phép gọi một commit bằng tên.** Mỗi chỗ Git hỏi bạn muốn nói tới commit nào, bạn có thể gõ mã hoặc gõ tên nhánh. Nhánh `main` là file ở trên và nội dung của nó là mã của commit mới nhất, nên hai lệnh sau cho ra cùng một commit:

1. `git show --no-patch --format='%H %s' d886ae0` (gọi bằng mã) in `d886ae0e8380e91ba1f78d2186fdd773a06977e7 Them dong 2`.
2. `git show --no-patch --format='%H %s' main` (gọi bằng tên) cũng in `d886ae0e8380e91ba1f78d2186fdd773a06977e7 Them dong 2`.

Dùng tên có lợi vì mã đổi sau mỗi commit mới, còn tên `main` không đổi. Trong một kho thử khác, nội dung file `main` là `1e3facf...` sau commit thứ nhất và đổi thành `fde146a...` sau commit thứ hai. Bạn vẫn gõ `main`, và Git tự đọc mã mới trong file. Ta nói nhánh `main` "dời sang commit mới". Kho vừa tạo bằng `git init -b main` chưa có commit nào, nên chưa có file `main` trong `heads` và `git status` in `No commits yet`.

Bài 10 làm kỹ hơn: bạn sẽ tạo thêm nhánh thứ hai và thấy hai tên cùng trỏ tới hai commit khác nhau.

**Tự kiểm tra.**

1. Sau khi sửa file nhưng trước `git add`, thay đổi đã nằm trong lịch sử chưa? Bạn dựa vào đâu để biết?

<details><summary>Xem đáp án</summary>

Chưa. `git status` báo `Changes not staged for commit`, và `git log --oneline` vẫn chỉ có commit cũ. Chỉ khi chạy `git commit` thì thay đổi mới vào lịch sử.

</details>

2. Vì sao mã commit trên máy bạn khác với mã trong bài?

<details><summary>Xem đáp án</summary>

Mã được tính từ nội dung commit, trong đó có thời điểm và tên người tạo, nên mỗi lần tạo ra một mã khác.

</details>

**Nếu gặp lỗi.**

- Nếu `git log` hiện dấu `:` ở cuối màn hình, bấm phím `q` để thoát.
- Nếu báo `Please tell me who you are`, bạn chưa khai báo tên và email (xem Bài 0, bước 2).

### Bài 2. Ba vùng của Git: thư mục làm việc, vùng chuẩn bị, lịch sử

**Mục tiêu:** Hiểu một thay đổi đi qua ba nơi nào trước khi vào lịch sử, và vì sao `git add` tồn tại.

**Thuật ngữ mới:** **Thư mục làm việc** là các file thật bạn đang sửa. **Vùng chuẩn bị** (staging area) là danh sách các thay đổi bạn đã chọn cho commit kế tiếp. **Lịch sử** là chuỗi các commit đã lưu.

**Thời gian:** khoảng 15 phút.

**Ví dụ ngắn trước khi làm: một file ở ba nơi cùng lúc.** Sau lần commit đầu tiên, file `solver.cpp` tồn tại ở **ba nơi**: bản trên ổ đĩa (thư mục làm việc), bản trong vùng chuẩn bị, và bản trong commit mới nhất. Vùng chuẩn bị là nơi giữ một **bản chép** của file, chụp vào lúc bạn chạy `git add`; nó nằm trong file `.git/index` của kho. Mình đã chạy ví dụ sau trong một kho thử. Cột "vùng chuẩn bị" lấy bằng `git show :solver.cpp` (dấu `:` đứng trước tên file nghĩa là "bản trong vùng chuẩn bị"), cột "commit" lấy bằng `git show HEAD:solver.cpp`.

| Bước | Bản trên ổ đĩa | Bản trong vùng chuẩn bị | Bản trong commit mới nhất | `git status --short` |
| --- | --- | --- | --- | --- |
| 1. Vừa commit xong | dòng A | dòng A | dòng A | (không in gì) |
| 2. Sửa file, thêm dòng B, chưa `git add` | dòng A, dòng B | dòng A | dòng A | `M` ở cột thứ hai, tên file `solver.cpp` |
| 3. `git add solver.cpp` | dòng A, dòng B | dòng A, dòng B | dòng A | `M  solver.cpp` |
| 4. Sửa tiếp, thêm dòng C, chưa `git add` lại | dòng A, B, C | dòng A, dòng B | dòng A | `MM solver.cpp` |
| 5. `git commit` | dòng A, B, C | dòng A, dòng B | dòng A, dòng B | `M` ở cột thứ hai, tên file `solver.cpp` |

Ba điều rút ra từ bảng:

1. `git add` chép bản trên ổ đĩa vào vùng chuẩn bị (bước 3).
2. Sửa file sau khi `add` không đổi bản trong vùng chuẩn bị (bước 4: dòng C chưa vào đó). Hai chữ `MM` nghĩa là chữ `M` thứ nhất báo vùng chuẩn bị khác commit, chữ `M` thứ hai báo ổ đĩa khác vùng chuẩn bị.
3. `git commit` lấy bản **trong vùng chuẩn bị**, không lấy bản trên ổ đĩa (bước 5: commit chỉ có A và B, còn dòng C vẫn chỉ nằm trên ổ đĩa). Vì vậy sau commit, `git status --short` vẫn báo chữ `M` ở cột thứ hai, cho dòng C chưa được lưu.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai02
cd bai02
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai02/.git/
[main (root-commit) 019d9aa] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Giải thích khối "Chuẩn bị".** Hai lệnh mới ở đây là `cp -r ../nguyen-lieu/. .` và `git add -A`; khối này lặp lại ở đầu hầu hết các bài sau.

- **`cp -r ../nguyen-lieu/. .`** sao chép file mẫu vào thư mục hiện tại. Lệnh `cp` (viết tắt của "copy") có dạng `cp [tùy chọn] nguồn đích`. Tùy chọn `-r` (viết tắt của "recursive", nghĩa là đệ quy) làm `cp` chép cả thư mục cùng mọi thứ bên trong, không chỉ file đơn lẻ. Nguồn là `../nguyen-lieu/.` và đích là `.`. Trong Git Bash, `.` là thư mục hiện tại (ở đây là `bai02`) và `..` là thư mục cha của nó (ở đây là `thuc-hanh-git`). Vậy `../nguyen-lieu` là thư mục `nguyen-lieu` nằm cạnh `bai02`. Đoạn `/.` ở cuối nguồn có nghĩa là "mọi thứ bên trong thư mục này, kể cả file ẩn có tên bắt đầu bằng dấu chấm". Đây là chỗ quan trọng, vì `nguyen-lieu` có file ẩn `.gitattributes`. Mình đã thử trong thư mục tạm: `ls -a` sau `cp -r ../nguyen-lieu/. .` cho thấy cả `.gitattributes` lẫn bảy file còn lại, còn `cp -r ../nguyen-lieu/* .` bỏ sót `.gitattributes` (dấu `*` của bash không khớp tên bắt đầu bằng dấu chấm). Thư mục `.git` vừa được `git init` tạo ra không bị đụng tới, vì `nguyen-lieu` không có `.git`.
- **`git add -A`** đưa vào vùng chuẩn bị **mọi thay đổi trong toàn bộ kho** một lần, thay vì từng file. Chữ `-A` là viết tắt của `--all` (tất cả). "Mọi thay đổi" gồm file mới, file đã sửa và file đã xóa. Mình thử trong thư mục tạm: sau khi tạo `moi.txt`, sửa `README.md` và xóa `bitops.h`, `git status --short` trước khi add in `?? moi.txt` (file mới chưa theo dõi), một dòng có chữ `M` ở cột thứ hai cho `README.md` (đã sửa) và một dòng có chữ `D` ở cột thứ hai cho `bitops.h` (đã xóa). Sau `git add -A` ba dòng đó thành `A  moi.txt`, `M  README.md` và `D  bitops.h`, nghĩa là cả ba đã vào vùng chuẩn bị. Còn `git add solver.cpp` chỉ đưa đúng file `solver.cpp` vào.
- Lệnh `git commit -m "Khoi tao engine mau"` sau đó tạo commit gốc chứa cả tám file (kết quả `8 files changed` ở khối trên).

**Bước 1.** Sửa dòng 5 của `solver.cpp` thành `int vi_tri_tot_nhat = -1;`. Cách nhanh là chạy lệnh `sed` sau (nó thay đoạn chữ cũ bằng đoạn chữ mới trong file). Bạn cũng có thể mở file bằng VS Code, sửa tay rồi lưu bằng Ctrl+S. Sau đó xem trạng thái và nội dung thay đổi.

```bash
sed -i 's|int vi_tri_tot_nhat = 0;|int vi_tri_tot_nhat = -1;|' solver.cpp
git status --short
git diff
```

Bạn sẽ thấy:

```text
 M solver.cpp
diff --git a/solver.cpp b/solver.cpp
index 4f83ba9..a9799de 100644
--- a/solver.cpp
+++ b/solver.cpp
@@ -2,7 +2,7 @@
 #include "bitops.h"
 
 int chon_o_it_ung_vien_nhat(const std::vector<std::uint32_t>& tap_ung_vien) {
-    int vi_tri_tot_nhat = 0;
+    int vi_tri_tot_nhat = -1;
     int so_it_nhat = dem_ung_vien(tap_ung_vien[0]);
     for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
         int so = dem_ung_vien(tap_ung_vien[i]);
```

Trong `git status --short`, hai ký tự đầu là hai cột. Chữ `M` ở cột thứ **hai** nghĩa là file đã sửa trong thư mục làm việc nhưng chưa được chuẩn bị.

**Hai lệnh này so sánh cái gì với cái gì.** Lệnh `git diff` so thư mục làm việc với **vùng chuẩn bị**, không so với commit. Ở lúc này bạn chưa `git add`, nên vùng chuẩn bị còn giống hệt commit mới nhất; vì vậy kết quả trông như so với commit. Lệnh `git status` so hai lần: cột thứ nhất là vùng chuẩn bị so với commit, cột thứ hai là thư mục làm việc so với vùng chuẩn bị. Mình đã kiểm tra bằng ba dạng `diff` ở hai tình huống:

| Lệnh | So sánh | Tình huống 1: vừa sửa, chưa `add` | Tình huống 2: đã `add` dòng B, rồi sửa thêm dòng C |
| --- | --- | --- | --- |
| `git diff` | thư mục làm việc với vùng chuẩn bị | dòng B | dòng C |
| `git diff --staged` (cùng nghĩa với `--cached`) | vùng chuẩn bị với commit | không có gì | dòng B |
| `git diff HEAD` | thư mục làm việc với commit | dòng B | dòng B và dòng C |

Cột "tình huống 1" là trường hợp của bạn bây giờ: `git diff` và `git diff HEAD` cho cùng kết quả, vì vùng chuẩn bị bằng commit. Cột "tình huống 2" cho thấy chúng khác nhau khi bạn đã `add` rồi sửa thêm, và bạn sẽ gặp đúng tình huống đó ở Bước 3.

**Cách đọc `git status --short`.** Mỗi file có thay đổi được in trên một dòng: hai ký tự trạng thái, một dấu cách, rồi tên file. Hai ký tự là hai cột, ứng với hai lần so sánh ở trên. Cột thứ nhất cho biết vùng chuẩn bị đã khác commit chưa, tức là thay đổi **đã được chuẩn bị**. Cột thứ hai cho biết thư mục làm việc đã khác vùng chuẩn bị chưa, tức là còn thay đổi **chưa được chuẩn bị**. Chữ cái trong mỗi cột có nghĩa: `M` là đã sửa (Modified), `A` là file mới được thêm (Added), `D` là file đã xóa (Deleted); cột để trống nghĩa là không có khác biệt ở lần so sánh đó. Riêng `??` nghĩa là file mới và Git chưa theo dõi. Một file sạch (không khác gì) thì không được in.

Mình dựng một kho thử có năm file đã commit (`a.txt`, `b.txt`, `c.txt`, `d.txt`, `g.txt`) rồi tạo đủ các trạng thái. `git status --short` in:

```text
 M a.txt
M  b.txt
MM c.txt
 D d.txt
A  e.txt
D  g.txt
?? f.txt
```

| File | Việc đã làm | Cột 1 (đã chuẩn bị?) | Cột 2 (chưa chuẩn bị?) |
| --- | --- | --- | --- |
| `a.txt` | sửa, chưa `git add` | trống | `M` |
| `b.txt` | sửa, rồi `git add` | `M` | trống |
| `c.txt` | sửa, `git add`, rồi sửa tiếp | `M` | `M` |
| `d.txt` | xóa file, chưa `git add` | trống | `D` |
| `e.txt` | tạo file mới, rồi `git add` | `A` | trống |
| `g.txt` | xóa file, rồi `git add` | `D` | trống |
| `f.txt` | tạo file mới, chưa `git add` | `?` | `?` (cách viết riêng `??`) |

Để nhìn nhanh: chữ cái ở cột thứ nhất là thứ sẽ vào commit tiếp theo; chữ cái ở cột thứ hai là thứ còn phải `git add` nếu bạn muốn nó vào commit. Dòng chỉ có chữ ở cột thứ nhất là đã sẵn sàng để `git commit`.

**Bước 2.** Chuyển thay đổi vào vùng chuẩn bị, rồi xem lại bằng ba lệnh.

```bash
git add solver.cpp
git status --short
git diff
git diff --cached
```

Bạn sẽ thấy:

```text
M  solver.cpp
diff --git a/solver.cpp b/solver.cpp
index 4f83ba9..a9799de 100644
--- a/solver.cpp
+++ b/solver.cpp
@@ -2,7 +2,7 @@
 #include "bitops.h"
 
 int chon_o_it_ung_vien_nhat(const std::vector<std::uint32_t>& tap_ung_vien) {
-    int vi_tri_tot_nhat = 0;
+    int vi_tri_tot_nhat = -1;
     int so_it_nhat = dem_ung_vien(tap_ung_vien[0]);
     for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
         int so = dem_ung_vien(tap_ung_vien[i]);
```

Chữ `M` bây giờ ở cột thứ **nhất**: thay đổi đã vào vùng chuẩn bị. Lệnh `git diff` (so thư mục làm việc với vùng chuẩn bị) không còn in gì. Lệnh `git diff --cached` (so vùng chuẩn bị với lịch sử) in ra thay đổi vừa chuẩn bị.

**Bước 3.** Sửa thêm dòng 14 mà **không** `git add`: thêm `// chi so o` vào cuối dòng `return vi_tri_tot_nhat;`.

```bash
sed -i 's|return vi_tri_tot_nhat;|return vi_tri_tot_nhat; // chi so o|' solver.cpp
git status --short
git diff
git diff --cached
```

Bạn sẽ thấy:

```text
MM solver.cpp
diff --git a/solver.cpp b/solver.cpp
index a9799de..18b0835 100644
--- a/solver.cpp
+++ b/solver.cpp
@@ -11,5 +11,5 @@ int chon_o_it_ung_vien_nhat(const std::vector<std::uint32_t>& tap_ung_vien) {
             vi_tri_tot_nhat = i;
         }
     }
-    return vi_tri_tot_nhat;
+    return vi_tri_tot_nhat; // chi so o
 }
diff --git a/solver.cpp b/solver.cpp
index 4f83ba9..a9799de 100644
--- a/solver.cpp
+++ b/solver.cpp
@@ -2,7 +2,7 @@
 #include "bitops.h"
 
 int chon_o_it_ung_vien_nhat(const std::vector<std::uint32_t>& tap_ung_vien) {
-    int vi_tri_tot_nhat = 0;
+    int vi_tri_tot_nhat = -1;
     int so_it_nhat = dem_ung_vien(tap_ung_vien[0]);
     for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
         int so = dem_ung_vien(tap_ung_vien[i]);
```

Cùng một file xuất hiện ở cả hai cột (`MM`). Thay đổi dòng 5 đang ở vùng chuẩn bị, còn thay đổi dòng 14 mới chỉ ở thư mục làm việc. Hai lệnh `diff` cho thấy riêng từng phần.

**Bước 4.** Lưu commit, rồi xem điều gì đã được lưu và điều gì chưa.

```bash
git commit -m "Khoi tao bien vi_tri_tot_nhat = -1"
git status --short
git diff
```

Bạn sẽ thấy:

```text
[main 2f57130] Khoi tao bien vi_tri_tot_nhat = -1
 1 file changed, 1 insertion(+), 1 deletion(-)
 M solver.cpp
diff --git a/solver.cpp b/solver.cpp
index a9799de..18b0835 100644
--- a/solver.cpp
+++ b/solver.cpp
@@ -11,5 +11,5 @@ int chon_o_it_ung_vien_nhat(const std::vector<std::uint32_t>& tap_ung_vien) {
             vi_tri_tot_nhat = i;
         }
     }
-    return vi_tri_tot_nhat;
+    return vi_tri_tot_nhat; // chi so o
 }
```

Commit chỉ chứa thay đổi **dòng 5**, vì chỉ nó nằm trong vùng chuẩn bị. Thay đổi dòng 14 vẫn còn ở thư mục làm việc và `git diff` vẫn hiển thị nó.

**Bước 5.** Lưu nốt phần còn lại.

```bash
git add -A
git commit -m "Ghi chu o dong return"
git log --oneline
```

Bạn sẽ thấy:

```text
[main d574909] Ghi chu o dong return
 1 file changed, 1 insertion(+), 1 deletion(-)
d574909 Ghi chu o dong return
2f57130 Khoi tao bien vi_tri_tot_nhat = -1
019d9aa Khoi tao engine mau
```

Lệnh `git add -A` chuẩn bị mọi thay đổi trong thư mục. Bây giờ có ba commit.

**Tự kiểm tra.**

1. Ở bước 4, commit đã chứa thay đổi dòng 14 chưa? Vì sao?

<details><summary>Xem đáp án</summary>

Chưa. Commit chỉ lấy những gì nằm trong vùng chuẩn bị tại lúc chạy `git commit`, và thay đổi dòng 14 được sửa sau lần `git add`.

</details>

2. `git diff` và `git diff --cached` khác nhau ở chỗ nào?

<details><summary>Xem đáp án</summary>

`git diff` so thư mục làm việc với vùng chuẩn bị. `git diff --cached` so vùng chuẩn bị với lịch sử (commit mới nhất).

</details>

**Nếu gặp lỗi.**

- Nếu lệnh `sed` không đổi gì (file vẫn như cũ), kiểm tra bạn đã `cd` vào đúng thư mục `bai02` và dòng 5 đúng là `int vi_tri_tot_nhat = 0;` (xem bằng `sed -n 5p solver.cpp`).

### Bài 3. Đọc lịch sử

**Mục tiêu:** Biết xem lịch sử theo nhiều cách: toàn bộ, theo file, kèm nội dung thay đổi.

**Thuật ngữ mới:** **`HEAD`** là tên chỉ commit mới nhất trên nhánh bạn đang đứng; `HEAD~1` là commit đứng ngay trước nó.

**Thời gian:** khoảng 15 phút.

**`git log` và `git show` khác nhau thế nào.** `git log` cho bạn **danh sách nhiều commit**, từ mới nhất đi ngược về trước, mỗi commit một khối ngắn (mã, người tạo, ngày, lời mô tả). Mặc định nó **không** in nội dung thay đổi. `git show` cho bạn **một commit duy nhất**, mặc định là `HEAD`, kèm thông tin đầy đủ và **nội dung thay đổi** (các dòng `+` và `-`). Hai lệnh dùng chung nhiều tùy chọn: `git log -1 -p` (xem đúng một commit mới nhất, kèm nội dung thay đổi) cho kết quả giống hệt `git show HEAD` (mình đã so sánh hai kết quả và thấy trùng nhau). Cách chọn:

| Bạn muốn | Dùng |
| --- | --- |
| xem lịch sử, tìm xem có những commit nào | `git log` hoặc `git log --oneline` |
| xem mỗi commit đã đổi những file nào | `git log --stat` |
| xem lịch sử chỉ của một file | `git log --oneline -- tên_file` |
| xem chi tiết một commit cụ thể | `git show` kèm tên commit, ví dụ `git show HEAD~2` |

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai03
cd bai03
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai03/.git/
[main (root-commit) f252652] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo thêm ba commit, mỗi commit sửa một file khác nhau. Lệnh `git commit -am` là viết gọn của `git add` cho các file đã được theo dõi rồi `git commit`. File **đã được theo dõi** là file mà Git đã có bản ghi, tức là đã từng `git add` và đã commit (xem danh sách bằng `git ls-files`); điều này không liên quan đến việc file là văn bản hay nhị phân. Lệnh này lấy cả file đã sửa lẫn file đã xóa, nhưng **bỏ qua file mới chưa từng `git add`** (dòng `??` trong `git status --short`). Mình thử trong thư mục tạm: sau khi sửa `a.txt` và một file nhị phân đã theo dõi, xóa `c.txt` và tạo thêm `b.txt` mới, `git commit -am` đưa ba file đầu vào commit và để `b.txt` ở trạng thái `??`.

```bash
echo "// ghi chu 1" >> bitops.cpp
git commit -am "bitops: them ghi chu 1"
echo "// ghi chu 2" >> solver.cpp
git commit -am "solver: them ghi chu 2"
echo "Cap nhat 3" >> README.md
git commit -am "README: cap nhat 3"
```

Bạn sẽ thấy:

```text
[main b8f04b3] bitops: them ghi chu 1
 1 file changed, 1 insertion(+)
[main 765a742] solver: them ghi chu 2
 1 file changed, 1 insertion(+)
[main 5d5f8de] README: cap nhat 3
 1 file changed, 1 insertion(+)
```

Bạn có bốn commit. Các bước sau chỉ đọc, không thay đổi gì.

**Bước 2.** Xem lịch sử đầy đủ và dạng một dòng.

```bash
git log
git log --oneline
```

Bạn sẽ thấy:

```text
commit 5d5f8de57b5591cb593761cfbbc45f759b5bfcf8
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    README: cap nhat 3

commit 765a742d9796e8e944231890d553ae9c5e342cf5
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    solver: them ghi chu 2

commit b8f04b3c9d7cda03fcb6c6e3d3b65d48e852c30e
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    bitops: them ghi chu 1

commit f252652258c1cc03dcab3414421e9774c4f7c4bd
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:24 2026 +0700

    Khoi tao engine mau
5d5f8de README: cap nhat 3
765a742 solver: them ghi chu 2
b8f04b3 bitops: them ghi chu 1
f252652 Khoi tao engine mau
```

Dạng đầy đủ cho mỗi commit: mã đầy đủ 40 ký tự, tên người tạo, ngày và dòng mô tả. Tên và email là cấu hình Git của bạn (ở đây là giá trị mẫu).

**Bước 3.** Xem mỗi commit đã đổi những file nào.

```bash
git log --stat
```

Bạn sẽ thấy:

```text
commit 5d5f8de57b5591cb593761cfbbc45f759b5bfcf8
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    README: cap nhat 3

 README.md | 1 +
 1 file changed, 1 insertion(+)

commit 765a742d9796e8e944231890d553ae9c5e342cf5
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    solver: them ghi chu 2

 solver.cpp | 1 +
 1 file changed, 1 insertion(+)

commit b8f04b3c9d7cda03fcb6c6e3d3b65d48e852c30e
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    bitops: them ghi chu 1

 bitops.cpp | 1 +
 1 file changed, 1 insertion(+)

commit f252652258c1cc03dcab3414421e9774c4f7c4bd
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:24 2026 +0700

    Khoi tao engine mau

 .gitattributes |  2 ++
 CMakeLists.txt | 15 +++++++++++++++
 README.md      |  4 ++++
 bindings.cpp   |  9 +++++++++
 bitops.cpp     |  4 ++++
 bitops.h       |  5 +++++
 solver.cpp     | 15 +++++++++++++++
 solver.h       |  6 ++++++
 8 files changed, 60 insertions(+)
```

Dưới mỗi commit là danh sách file đã đổi và số dòng thêm hoặc bớt.

**Bước 4.** Xem nội dung thay đổi của commit mới nhất, và danh sách file của một commit cũ hơn.

```bash
git show HEAD
git show HEAD~2 --stat
```

Bạn sẽ thấy:

```text
commit 5d5f8de57b5591cb593761cfbbc45f759b5bfcf8
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    README: cap nhat 3

diff --git a/README.md b/README.md
index f73b73b..419fe38 100644
--- a/README.md
+++ b/README.md
@@ -2,3 +2,4 @@
 
 Du an mau de luyen tap Git.
 Ham chinh: chon_o_it_ung_vien_nhat (chon o co it ung vien nhat).
+Cap nhat 3
commit b8f04b3c9d7cda03fcb6c6e3d3b65d48e852c30e
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:25 2026 +0700

    bitops: them ghi chu 1

 bitops.cpp | 1 +
 1 file changed, 1 insertion(+)
```

`git show` in thông tin commit kèm nội dung thay đổi. Tham số `--stat` chỉ in danh sách file. `HEAD~2` là commit lùi hai bước tính từ commit mới nhất.

**Bước 5.** Chỉ xem các commit đã động tới một file.

```bash
git log --oneline -- solver.cpp
git log --oneline -- bitops.cpp
```

Bạn sẽ thấy:

```text
765a742 solver: them ghi chu 2
f252652 Khoi tao engine mau
b8f04b3 bitops: them ghi chu 1
f252652 Khoi tao engine mau
```

Hai dấu gạch `--` ngăn cách phần tham số với tên file. Kết quả chỉ liệt kê commit nào có sửa file đó, tính cả commit đầu tiên tạo ra nó.

**Bước 6.** So sánh hai commit bất kỳ.

```bash
git diff HEAD~3 HEAD --stat
```

Bạn sẽ thấy:

```text
 README.md  | 1 +
 bitops.cpp | 1 +
 solver.cpp | 1 +
 3 files changed, 3 insertions(+)
```

Lệnh này in tổng các thay đổi từ cách đây ba commit đến commit mới nhất.

**Tự kiểm tra.**

1. Muốn biết ai đã sửa `README.md` lần cuối và khi nào, bạn dùng lệnh nào?

<details><summary>Xem đáp án</summary>

`git log -1 -- README.md` (hoặc `git log --oneline -- README.md` để chỉ xem dòng mô tả).

</details>

2. `HEAD~3` trỏ tới commit nào trong bài này?

<details><summary>Xem đáp án</summary>

Commit đầu tiên có dòng mô tả `Khoi tao engine mau`, vì `HEAD` là commit thứ tư, lùi ba bước là commit thứ nhất.

</details>

**Nếu gặp lỗi.**

- Nếu `git log` hiện dấu `:` ở cuối màn hình, bấm phím `q` để thoát.

### Bài 4. Loại file khỏi kho bằng .gitignore

**Mục tiêu:** Không đưa file sinh ra khi build vào kho.

**Thuật ngữ mới:** **`.gitignore`** là file liệt kê các mẫu tên file mà Git sẽ bỏ qua, không theo dõi.

**Thời gian:** khoảng 10 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai04
cd bai04
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai04/.git/
[main (root-commit) 53b7e0d] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Giả lập kết quả của một lần build: tạo thư mục `build` có hai file, rồi xem Git nghĩ gì.

```bash
mkdir build
echo "gia lap file pyd" > build/sudoku_engine.cp313-win_amd64.pyd
echo "gia lap file obj" > build/solver.cpp.obj
git status --short
```

Bạn sẽ thấy:

```text
?? build/
```

Git thấy thư mục `build/` là mới và đề nghị theo dõi nó. File sinh ra khi build không nên vào kho (mục 7.8 của walkthrough).

**Bước 2.** Tạo file `.gitignore` với bốn mẫu, rồi xem lại. Lệnh `printf` ghi mỗi mẫu trên một dòng (`\n` là xuống dòng).

```bash
printf 'build/\n__pycache__/\n*.pyd\n*.obj\n' > .gitignore
cat .gitignore
git status --short
```

Bạn sẽ thấy:

```text
build/
__pycache__/
*.pyd
*.obj
?? .gitignore
```

Thư mục `build/` biến mất khỏi danh sách. Chỉ còn `.gitignore` là file mới, vì chính file `.gitignore` cần được lưu vào kho để mọi người dùng chung.

**Bước 3.** Hỏi Git vì sao một file bị bỏ qua.

```bash
git check-ignore -v build/sudoku_engine.cp313-win_amd64.pyd
git status --short --ignored
```

Bạn sẽ thấy:

```text
.gitignore:1:build/	build/sudoku_engine.cp313-win_amd64.pyd
?? .gitignore
!! build/
```

`check-ignore -v` nói dòng nào của file nào đã loại file đó. Tham số `--ignored` của `status` hiển thị thêm các file bị bỏ qua, đánh dấu `!!`.

**Vì sao `status` chỉ hiện `build/` mà không hiện từng file.** Khi mọi thứ trong một thư mục đều cùng trạng thái (cùng chưa theo dõi, hoặc cùng bị bỏ qua), `git status` gom lại và chỉ in tên thư mục. Dòng `!! build/` vẫn nghĩa là **mọi file bên trong** bị bỏ qua. Muốn thấy từng file, thêm tùy chọn `-uall` (`-u` là "untracked", `all` là liệt kê hết): `git status --short --ignored -uall` in `!! build/sudoku_engine.cp313-win_amd64.pyd` và `!! build/solver.cpp.obj`, mỗi file một dòng.

**Nếu trong `build/` có một file không muốn bỏ qua.** Kết quả phụ thuộc cách viết `.gitignore`. Mình đã thử với một thư mục `build/` có `a.pyd`, `b.obj` và `ghi-chu.txt`:

| Nội dung `.gitignore` | Kết quả của `git status --short --ignored -uall` |
| --- | --- |
| `build/` | cả ba file đều bị bỏ qua (`!!`); thêm dòng `!build/ghi-chu.txt` cũng **không** giữ lại được, vì Git không cho mở lại file khi thư mục cha đã bị loại |
| `*.pyd` và `*.obj` (không có `build/`) | `a.pyd`, `b.obj` bị bỏ qua, còn `ghi-chu.txt` hiện là `??` (chưa theo dõi); lệnh `git status --short` không có `-uall` chỉ in `?? build/`, nên nếu thấy `?? build/` hãy chạy lại với `-uall` |
| `build/*` rồi `!build/ghi-chu.txt` | `a.pyd`, `b.obj` bị bỏ qua, `ghi-chu.txt` hiện là `??` và có thể `git add` bình thường |

Còn một cách khác: giữ dòng `build/` và ép đưa đúng một file vào bằng `git add -f build/ghi-chu.txt` (`-f` là "force"). Sau đó Git theo dõi file đó dù nó nằm trong thư mục bị bỏ qua: mình sửa file rồi `git status --short` báo chữ `M` ở cột thứ hai cho nó.

**Bước 4.** Lưu `.gitignore`.

```bash
git add .gitignore
git commit -m "Them .gitignore"
git ls-files
```

Bạn sẽ thấy:

```text
[main 52e910b] Them .gitignore
 1 file changed, 4 insertions(+)
 create mode 100644 .gitignore
.gitattributes
.gitignore
CMakeLists.txt
README.md
bindings.cpp
bitops.cpp
bitops.h
solver.cpp
solver.h
```

`git ls-files` liệt kê các file Git đang theo dõi. Không có file nào trong `build/`.

**Tự kiểm tra.**

1. Nếu bạn đã lỡ commit thư mục `build/` trước khi tạo `.gitignore`, thêm `.gitignore` có đủ không?

<details><summary>Xem đáp án</summary>

Không đủ. `.gitignore` chỉ tác động tới file chưa được theo dõi. File đã được theo dõi phải được gỡ khỏi sự theo dõi bằng `git rm -r --cached build` (xem Bài 31).

</details>

2. Mẫu `*.pyd` khác mẫu `build/` ở điểm nào?

<details><summary>Xem đáp án</summary>

`*.pyd` loại mọi file có đuôi `.pyd` ở bất kỳ thư mục nào. `build/` loại cả thư mục có tên `build`.

</details>

### Bài 5. Bỏ thay đổi chưa lưu: git restore

**Mục tiêu:** Quay một file về trạng thái của commit gần nhất, và bỏ một file khỏi vùng chuẩn bị.

**Thuật ngữ mới:** **`git restore`** đưa file về nội dung của lần lưu gần nhất, hoặc bỏ nó khỏi vùng chuẩn bị.

**Thời gian:** khoảng 8 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai05
cd bai05
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai05/.git/
[main (root-commit) c279bcf] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Cố ý làm hỏng `solver.cpp` bằng cách thêm một dòng rác, rồi xác nhận Git thấy sự thay đổi.

```bash
echo "dong rac khong bien dich duoc" >> solver.cpp
git status --short
tail -n 2 solver.cpp
```

Bạn sẽ thấy:

```text
 M solver.cpp
}
dong rac khong bien dich duoc
```

File đã bị sửa và dòng rác nằm ở cuối. Lệnh `tail -n 2` in hai dòng cuối của file.

**Bước 2.** Bỏ thay đổi.

```bash
git restore solver.cpp
git status --short
tail -n 2 solver.cpp
```

Bạn sẽ thấy:

```text
    return vi_tri_tot_nhat;
}
```

Dòng rác biến mất và `git status --short` không in gì. **Lưu ý quan trọng:** những thay đổi chưa commit mà `git restore` đã bỏ **không lấy lại được** bằng Git.

**Bước 3.** Làm hỏng lần nữa, lần này đã `git add`, rồi bỏ khỏi vùng chuẩn bị.

```bash
echo "dong rac thu hai" >> solver.cpp
git add solver.cpp
git status --short
git restore --staged solver.cpp
git status --short
```

Bạn sẽ thấy:

```text
M  solver.cpp
 M solver.cpp
```

`git restore --staged` lấy bản trong **commit** ghi đè lên **vùng chuẩn bị**, nên vùng chuẩn bị trở về bằng commit. Nó **không đụng tới file trên ổ đĩa**, nên dòng rác thứ hai vẫn còn ở đó: chữ `M` chuyển từ cột thứ nhất sang cột thứ hai.

**Bước 4.** Bỏ nốt thay đổi còn lại.

```bash
git restore solver.cpp
git status --short
```

Các lệnh này không in gì ra màn hình.

Thư mục lại sạch.

**Theo dõi dòng cuối của file ở cả ba nơi qua Bước 3 và Bước 4.** Bảng dưới ghi dòng cuối của `solver.cpp` ở ổ đĩa, vùng chuẩn bị và commit sau từng lệnh (mình chạy thật và đọc bằng `tail`, `git show :solver.cpp` và `git show HEAD:solver.cpp`). Lúc đầu cả ba nơi đều kết thúc bằng `}`.

| Sau lệnh | Ổ đĩa | Vùng chuẩn bị | Commit | `git status --short` |
| --- | --- | --- | --- | --- |
| `echo "dong rac thu hai" >> solver.cpp` | dòng rác | `}` | `}` | `M` ở cột thứ hai |
| `git add solver.cpp` | dòng rác | dòng rác | `}` | `M` ở cột thứ nhất |
| `git restore --staged solver.cpp` (hết Bước 3) | dòng rác | `}` | `}` | `M` ở cột thứ hai |
| `git restore solver.cpp` (Bước 4) | `}` | `}` | `}` | (không in gì) |

Cuối Bước 3, vùng chuẩn bị **bằng commit**, không bằng ổ đĩa: `--staged` đã đưa nó về `}`. Vì vậy `git restore solver.cpp` ở Bước 4 (lệnh này lấy nội dung từ vùng chuẩn bị ghi đè lên ổ đĩa) kéo ổ đĩa về `}` và dòng rác biến mất. Nếu vùng chuẩn bị bằng ổ đĩa (trạng thái ngay sau `git add`), `git restore solver.cpp` không làm mất dòng rác: mình thử thêm dòng rác, `git add`, rồi `git restore solver.cpp`, và dòng rác vẫn còn ở cả ổ đĩa lẫn vùng chuẩn bị.

**Tự kiểm tra.**

1. `git restore solver.cpp` và `git restore --staged solver.cpp` khác nhau ở chỗ nào?

<details><summary>Xem đáp án</summary>

Lệnh đầu bỏ thay đổi ở thư mục làm việc (mất nội dung đã sửa). Lệnh sau chỉ bỏ file khỏi vùng chuẩn bị và vẫn giữ nội dung đã sửa trong thư mục làm việc.

</details>

### Bài 6. Sửa commit cuối: git commit --amend

**Mục tiêu:** Sửa dòng mô tả hoặc thêm file bị quên vào commit vừa tạo.

**Thuật ngữ mới:** **`--amend`** thay commit mới nhất bằng một commit mới có nội dung đã sửa.

**Thời gian:** khoảng 8 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai06
cd bai06
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai06/.git/
[main (root-commit) 26840b5] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Sửa `solver.cpp`, lưu với một dòng mô tả chưa tốt, rồi ghi lại mã commit.

```bash
sed -i 's|int vi_tri_tot_nhat = 0;|int vi_tri_tot_nhat = -1;|' solver.cpp
git commit -am "Sua loi bien"
git rev-parse --short HEAD
git log --oneline
```

Bạn sẽ thấy:

```text
[main 1f4498b] Sua loi bien
 1 file changed, 1 insertion(+), 1 deletion(-)
1f4498b
1f4498b Sua loi bien
26840b5 Khoi tao engine mau
```

Lệnh `git rev-parse --short HEAD` in bảy ký tự đầu của mã commit mới nhất. Hãy nhớ mã này.

**Bước 2.** Bạn quên thêm một file ghi chú. Tạo nó, rồi sửa commit cuối để chứa luôn file này và có dòng mô tả đúng.

```bash
echo "Doi gia tri khoi tao thanh -1" > ghi_chu.txt
git add ghi_chu.txt
git commit --amend -m "solver: khoi tao vi_tri_tot_nhat = -1"
git rev-parse --short HEAD
git log --oneline
git show --stat HEAD
```

Bạn sẽ thấy:

```text
[main e22ad04] solver: khoi tao vi_tri_tot_nhat = -1
 Date: Mon Oct 12 20:09:27 2026 +0700
 2 files changed, 2 insertions(+), 1 deletion(-)
 create mode 100644 ghi_chu.txt
e22ad04
e22ad04 solver: khoi tao vi_tri_tot_nhat = -1
26840b5 Khoi tao engine mau
commit e22ad04244d86e8ef095cd0726c68442fe126f30
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:27 2026 +0700

    solver: khoi tao vi_tri_tot_nhat = -1

 ghi_chu.txt | 1 +
 solver.cpp  | 2 +-
 2 files changed, 2 insertions(+), 1 deletion(-)
```

Lịch sử vẫn chỉ có **hai** commit nhưng mã của commit mới nhất đã **đổi**, và nó chứa cả hai file. Lý do: `--amend` không sửa commit cũ mà tạo một commit mới thay thế nó, và mã commit được tính từ nội dung.

**Tự kiểm tra.**

1. Vì sao không nên `--amend` một commit đã được đẩy lên kho chung?

<details><summary>Xem đáp án</summary>

Vì người khác có thể đã lấy commit cũ về. Commit sau khi amend có mã khác, nên lịch sử của bạn và của họ rẽ nhau, và lần `git push` sau sẽ bị từ chối (xem Bài 28).

</details>

### Bài 7. Cất tạm việc đang làm: git stash

**Mục tiêu:** Chuyển sang việc khác khi việc hiện tại chưa xong, rồi quay lại.

**Thuật ngữ mới:** **Stash** là chỗ Git cất tạm các thay đổi chưa commit để thư mục làm việc trở về sạch.

**Thời gian:** khoảng 8 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai07
cd bai07
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai07/.git/
[main (root-commit) 26840b5] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Giả sử bạn đang sửa dở `solver.cpp`.

```bash
echo "// y tuong dang lam do" >> solver.cpp
git status --short
```

Bạn sẽ thấy:

```text
 M solver.cpp
```

Thư mục có một thay đổi chưa commit.

**Bước 2.** Cất tạm việc dở, rồi xem thư mục và danh sách đã cất.

```bash
git stash push -m "dang lam do y tuong A"
git status --short
git stash list
tail -n 1 solver.cpp
```

Bạn sẽ thấy:

```text
Saved working directory and index state On main: dang lam do y tuong A
stash@{0}: On main: dang lam do y tuong A
}
```

Thư mục sạch, dòng `// y tuong dang lam do` biến mất khỏi file. Việc dở được giữ trong danh sách stash với tên bạn đặt.

**Bước 3.** Làm việc gấp khác: sửa `README.md` rồi commit.

```bash
echo "Sua gap" >> README.md
git commit -am "README: sua gap"
git log --oneline
```

Bạn sẽ thấy:

```text
[main 3512171] README: sua gap
 1 file changed, 1 insertion(+)
3512171 README: sua gap
26840b5 Khoi tao engine mau
```

Bạn đã xử lý xong việc gấp mà không lẫn với việc dở.

**Bước 4.** Lấy việc dở trở lại.

```bash
git stash pop
git status --short
tail -n 1 solver.cpp
git stash list
```

Bạn sẽ thấy:

```text
On branch main
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   solver.cpp

no changes added to commit (use "git add" and/or "git commit -a")
Dropped refs/stash@{0} (704e79cf06a0035c3b03025e917811152c87c901)
 M solver.cpp
// y tuong dang lam do
```

Dòng `// y tuong dang lam do` quay lại và danh sách stash trống. Lệnh `pop` lấy thay đổi gần nhất ra khỏi stash và áp vào thư mục làm việc.

**Tự kiểm tra.**

1. Khi nào nên dùng `git stash` thay vì commit luôn việc dở?

<details><summary>Xem đáp án</summary>

Khi việc chưa ở trạng thái đáng lưu vào lịch sử (đang dở, chưa biên dịch được) nhưng bạn cần thư mục sạch ngay, ví dụ để chuyển nhánh hoặc `git pull`.

</details>

### Bài 8. Lùi commit: git reset ba kiểu, và cứu bằng reflog

**Mục tiêu:** Hiểu ba kiểu `reset` giữ lại những gì, và lấy lại commit vừa lỡ mất.

**Thuật ngữ mới:** **`git reset`** dời nhánh hiện tại về một commit cũ hơn. **`git reflog`** là nhật ký các lần `HEAD` đổi chỗ trên máy bạn.

**Thời gian:** khoảng 15 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai08
cd bai08
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai08/.git/
[main (root-commit) 69c85ec] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo ba commit, mỗi commit thêm một dòng ghi chú vào `solver.cpp`.

```bash
echo "// c1" >> solver.cpp
git commit -am "commit 1"
echo "// c2" >> solver.cpp
git commit -am "commit 2"
echo "// c3" >> solver.cpp
git commit -am "commit 3"
git log --oneline
```

Bạn sẽ thấy:

```text
[main 8293979] commit 1
 1 file changed, 1 insertion(+)
[main d71170e] commit 2
 1 file changed, 1 insertion(+)
[main 30c7c6f] commit 3
 1 file changed, 1 insertion(+)
30c7c6f commit 3
d71170e commit 2
8293979 commit 1
69c85ec Khoi tao engine mau
```

Bạn có bốn commit. Commit mới nhất là `commit 3`.

**Bước 2.** Kiểu 1, `--soft`: lùi một commit nhưng giữ thay đổi **trong vùng chuẩn bị**.

```bash
git reset --soft HEAD~1
git log --oneline
git status --short
```

Bạn sẽ thấy:

```text
d71170e commit 2
8293979 commit 1
69c85ec Khoi tao engine mau
M  solver.cpp
```

`commit 3` biến mất khỏi lịch sử nhưng thay đổi của nó (`// c3`) vẫn ở vùng chuẩn bị (`M` ở cột thứ nhất). Chạy `git commit` là có lại.

**Bước 3.** Lưu lại, rồi thử kiểu 2, `--mixed`: lùi một commit và giữ thay đổi **trong thư mục làm việc**.

```bash
git commit -m "commit 3 (lai)"
git reset --mixed HEAD~1
git log --oneline
git status --short
tail -n 1 solver.cpp
```

Bạn sẽ thấy:

```text
[main 38d8547] commit 3 (lai)
 1 file changed, 1 insertion(+)
Unstaged changes after reset:
M	solver.cpp
d71170e commit 2
8293979 commit 1
69c85ec Khoi tao engine mau
 M solver.cpp
// c3
```

Thay đổi vẫn còn trong file (dòng cuối là `// c3`) nhưng đã ra khỏi vùng chuẩn bị (`M` ở cột thứ hai). `--mixed` là kiểu mặc định khi bạn gõ `git reset` không kèm tham số.

**Bước 4.** Lưu lại, rồi thử kiểu 3, `--hard`: lùi một commit và **bỏ luôn** thay đổi.

```bash
git commit -am "commit 3 (lai lan hai)"
git reset --hard HEAD~1
git log --oneline
git status --short
tail -n 1 solver.cpp
```

Bạn sẽ thấy:

```text
[main 79975e0] commit 3 (lai lan hai)
 1 file changed, 1 insertion(+)
HEAD is now at d71170e commit 2
d71170e commit 2
8293979 commit 1
69c85ec Khoi tao engine mau
// c2
```

`commit 3` mất khỏi lịch sử, thư mục sạch và dòng cuối file là `// c2`. Đây là kiểu duy nhất làm mất nội dung ở thư mục làm việc.

**Bước 5.** Lấy lại commit vừa mất bằng nhật ký `reflog`.

```bash
git reflog
git reset --hard 'HEAD@{1}'
git log --oneline
tail -n 1 solver.cpp
```

Bạn sẽ thấy:

```text
d71170e HEAD@{0}: reset: moving to HEAD~1
79975e0 HEAD@{1}: commit: commit 3 (lai lan hai)
d71170e HEAD@{2}: reset: moving to HEAD~1
38d8547 HEAD@{3}: commit: commit 3 (lai)
d71170e HEAD@{4}: reset: moving to HEAD~1
30c7c6f HEAD@{5}: commit: commit 3
d71170e HEAD@{6}: commit: commit 2
8293979 HEAD@{7}: commit: commit 1
69c85ec HEAD@{8}: commit (initial): Khoi tao engine mau
HEAD is now at 79975e0 commit 3 (lai lan hai)
79975e0 commit 3 (lai lan hai)
d71170e commit 2
8293979 commit 1
69c85ec Khoi tao engine mau
// c3
```

`git reflog` liệt kê các vị trí `HEAD` đã đi qua, mỗi dòng có dạng `HEAD@{số}`. `HEAD@{1}` là vị trí trước lần `reset` cuối, tức là commit đã mất. Sau `reset --hard 'HEAD@{1}'`, commit và dòng `// c3` quay lại.

**Tự kiểm tra.**

1. Ba kiểu `reset` khác nhau ở điểm nào?

<details><summary>Xem đáp án</summary>

Cả ba đều dời nhánh về commit cũ hơn. `--soft` giữ thay đổi ở vùng chuẩn bị, `--mixed` giữ ở thư mục làm việc, `--hard` bỏ cả hai.

</details>

2. `reflog` có cứu được thay đổi chưa từng được commit không?

<details><summary>Xem đáp án</summary>

Không. Nó chỉ ghi các vị trí của `HEAD`, nên chỉ cứu được commit. Thay đổi chưa commit mà bị `--hard` hoặc `restore` bỏ thì mất.

</details>

**Nếu gặp lỗi.**

- Nếu `git reset --hard 'HEAD@{1}'` báo lỗi hoặc quay về sai chỗ, chạy `git reflog` rồi dùng mã bảy ký tự của dòng `commit 3 (lai lan hai)`: `git reset --hard <mã>`.

### Bài 9. Đảo ngược một commit: git revert

**Mục tiêu:** Hủy tác dụng của một commit mà không viết lại lịch sử.

**Thuật ngữ mới:** **`git revert`** tạo một commit **mới** làm ngược lại những gì một commit cũ đã làm.

**Thời gian:** khoảng 8 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai09
cd bai09
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai09/.git/
[main (root-commit) 307dfce] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo một commit mà sau đó bạn nhận ra là sai.

```bash
echo "// thay doi sai" >> solver.cpp
git commit -am "Them thay doi sai"
git log --oneline
```

Bạn sẽ thấy:

```text
[main 597574d] Them thay doi sai
 1 file changed, 1 insertion(+)
597574d Them thay doi sai
307dfce Khoi tao engine mau
```

Commit sai nằm trên cùng.

**Bước 2.** Đảo ngược nó.

```bash
git revert --no-edit HEAD
git log --oneline
tail -n 2 solver.cpp
```

Bạn sẽ thấy:

```text
[main 10f7a59] Revert "Them thay doi sai"
 Date: Mon Oct 12 20:09:30 2026 +0700
 1 file changed, 1 deletion(-)
10f7a59 Revert "Them thay doi sai"
597574d Them thay doi sai
307dfce Khoi tao engine mau
    return vi_tri_tot_nhat;
}
```

Lịch sử **dài thêm** một commit có tên `Revert "Them thay doi sai"`, và dòng `// thay doi sai` đã biến mất khỏi file. Commit sai vẫn còn trong lịch sử. Tham số `--no-edit` giữ dòng mô tả mặc định, không mở trình soạn thảo.

**Bước 3.** So với `reset --hard`: lịch sử hiện thế nào?

```bash
git log --oneline --stat
```

Bạn sẽ thấy:

```text
10f7a59 Revert "Them thay doi sai"
 solver.cpp | 1 -
 1 file changed, 1 deletion(-)
597574d Them thay doi sai
 solver.cpp | 1 +
 1 file changed, 1 insertion(+)
307dfce Khoi tao engine mau
 .gitattributes |  2 ++
 CMakeLists.txt | 15 +++++++++++++++
 README.md      |  4 ++++
 bindings.cpp   |  9 +++++++++
 bitops.cpp     |  4 ++++
 bitops.h       |  5 +++++
 solver.cpp     | 15 +++++++++++++++
 solver.h       |  6 ++++++
 8 files changed, 60 insertions(+)
```

Mỗi commit đều còn nguyên. Chính vì lịch sử chỉ dài ra, người khác `pull` được bình thường, nên `revert` là cách an toàn cho commit đã được đẩy lên kho chung.

**Tự kiểm tra.**

1. Khi nào dùng `revert`, khi nào dùng `reset`?

<details><summary>Xem đáp án</summary>

`revert` cho commit đã chia sẻ với người khác (đã đẩy lên). `reset` hoặc `amend` cho việc chỉ còn trên máy bạn.

</details>

### Bài 10. Nhánh

**Mục tiêu:** Tạo nhánh, commit trên nhánh, chuyển qua lại và thấy file đổi theo.

**Thuật ngữ mới:** **Nhánh** (branch) là một cái tên trỏ tới một commit và tự dời sang commit mới mỗi khi bạn commit trên nhánh đó. **`git switch`** chuyển thư mục làm việc sang một nhánh khác.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai10
cd bai10
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai10/.git/
[main (root-commit) 8068ad6] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Xem các nhánh hiện có, rồi tạo nhánh mới và chuyển sang nó.

```bash
git branch
git switch -c an/chon-o-mrv
git branch
```

Bạn sẽ thấy:

```text
* main
Switched to a new branch 'an/chon-o-mrv'
* an/chon-o-mrv
  main
```

Dấu `*` đánh dấu nhánh đang đứng. Hai nhánh đang trỏ vào cùng một commit.

**Cách đọc `git switch -c an/chon-o-mrv`.** Lệnh con `switch` mặc định chỉ **chuyển** sang một nhánh đã có (ví dụ `git switch main`). Tùy chọn `-c` (viết tắt của "create", nghĩa là tạo) làm lệnh **tạo nhánh mới rồi chuyển sang nó** trong một bước. Nó tương đương hai lệnh `git branch an/chon-o-mrv` (chỉ tạo nhánh, bạn vẫn đứng ở nhánh cũ) rồi `git switch an/chon-o-mrv` (chuyển sang). Nhánh mới trỏ vào commit mà bạn đang đứng, nên lúc này `main` và `an/chon-o-mrv` cùng trỏ tới một commit. Mình đã thử:

| Lệnh | Kết quả |
| --- | --- |
| `git switch main` | `Switched to branch 'main'` (nhánh `main` đã có sẵn) |
| `git switch -` | quay lại nhánh bạn đứng ngay trước đó |
| `git switch khong-co` (nhánh chưa tồn tại, không có `-c`) | `fatal: invalid reference: khong-co` |
| `git switch -c main` (tên đã có) | `fatal: a branch named 'main' already exists` |

Dấu gạch chéo trong tên `an/chon-o-mrv` chỉ là một ký tự trong tên nhánh; người ta dùng nó để gom nhánh theo nhóm (ở đây `an/` chỉ nhánh của An). Trong thư mục `.git`, Git lưu nhánh này thành file `.git/refs/heads/an/chon-o-mrv`, tức là thư mục con `an` chứa file `chon-o-mrv`.

**Bước 2.** Commit trên nhánh mới.

```bash
echo "// bat dau MRV" >> solver.cpp
git commit -am "solver: bat dau MRV"
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
[an/chon-o-mrv f05c312] solver: bat dau MRV
 1 file changed, 1 insertion(+)
* f05c312 (HEAD -> an/chon-o-mrv) solver: bat dau MRV
* 8068ad6 (main) Khoi tao engine mau
```

Nhánh `an/chon-o-mrv` đã dời lên commit mới, còn `main` vẫn ở commit cũ. Phần `(HEAD -> an/chon-o-mrv)` cho biết bạn đang đứng ở nhánh nào.

**Bước 3.** Chuyển về `main` và xem file.

```bash
git switch main
tail -n 1 solver.cpp
```

Bạn sẽ thấy:

```text
Switched to branch 'main'
}
```

Dòng cuối của file là `}`: dòng `// bat dau MRV` không còn. Chuyển nhánh làm nội dung các file trong thư mục đổi theo commit mà nhánh trỏ tới.

**Bước 4.** Chuyển lại nhánh kia và xem file.

```bash
git switch an/chon-o-mrv
tail -n 1 solver.cpp
```

Bạn sẽ thấy:

```text
Switched to branch 'an/chon-o-mrv'
// bat dau MRV
```

Dòng `// bat dau MRV` quay lại.

**Bước 5.** Nhìn vào bên trong: một nhánh thực chất là gì?

```bash
cat .git/HEAD
cat .git/refs/heads/main
cat .git/refs/heads/an/chon-o-mrv
```

Bạn sẽ thấy:

```text
ref: refs/heads/an/chon-o-mrv
8068ad6e0ff9bd8b2df70ce2f29aa6261cd741f2
f05c31225d17d63a72aa419905fb8a44ededf21e
```

File `.git/HEAD` ghi nhánh hiện tại. Mỗi nhánh là một file nhỏ chỉ chứa mã băm 40 ký tự của commit mà nó trỏ tới. Hai mã ở hai nhánh khác nhau vì nhánh `an/chon-o-mrv` đã đi trước một commit.

**Tự kiểm tra.**

1. Khi bạn chuyển từ nhánh này sang nhánh khác, Git làm gì với các file trong thư mục?

<details><summary>Xem đáp án</summary>

Git đổi nội dung các file cho đúng với commit mà nhánh mới trỏ tới.

</details>

2. Một nhánh thực chất lưu thông tin gì?

<details><summary>Xem đáp án</summary>

Chỉ mã băm của một commit. Vì vậy tạo nhánh rất nhanh và rẻ.

</details>

**Nếu gặp lỗi.**

- Nếu `git switch` báo `Your local changes ... would be overwritten`, bạn đang có thay đổi chưa commit. Hãy commit hoặc cất tạm bằng `git stash` (Bài 7) trước khi chuyển.

### Bài 11. Gộp nhánh tiến thẳng (fast-forward)

**Mục tiêu:** Gộp một nhánh vào `main` khi `main` chưa có gì mới, và xóa nhánh đã xong.

**Thuật ngữ mới:** **`git merge`** gộp một nhánh khác vào nhánh bạn đang đứng. **Tiến thẳng** (fast-forward) là trường hợp nhánh đích chưa có commit mới nào, nên Git chỉ cần dời nhánh đó tới trước, không tạo commit mới.

**Thời gian:** khoảng 10 phút.

**Ví dụ ngắn về "tiến thẳng".** Khi bạn gộp nhánh `B` vào nhánh `A` (lệnh `git merge B` khi đang đứng ở `A`), có hai trường hợp. Trường hợp thứ nhất: `A` **chưa có commit nào mới** kể từ lúc `B` rẽ ra, nên mọi commit của `A` đều đã nằm trong lịch sử của `B`. Khi đó Git chỉ cần **dời tên nhánh `A` tới commit mới nhất của `B`**; nó không tạo commit nào, vì `B` đã chứa sẵn mọi thứ `A` có. Cách gộp đó gọi là tiến thẳng. Mình đã thử đúng tình huống của bài này trong thư mục tạm: `main` có một commit `3f12a60`, nhánh `an/them-ghi-chu` thêm hai commit nữa (`027e2aa` rồi `0b4a66d`).

| Thời điểm | `main` trỏ tới | `an/them-ghi-chu` trỏ tới | Số commit của kho | `README.md` trên `main` có ghi chú 1 |
| --- | --- | --- | --- | --- |
| Trước khi gộp | `3f12a60` | `0b4a66d` | 3 | không |
| Sau `git merge an/them-ghi-chu` | `0b4a66d` | `0b4a66d` | 3 (không thêm) | có |

Git in `Updating 3f12a60..0b4a66d` rồi `Fast-forward`. Tên `main` chỉ dời từ `3f12a60` sang `0b4a66d`; tổng số commit vẫn là 3, và hai nhánh giờ trỏ vào cùng một commit.

Trường hợp thứ hai: `A` **đã có commit riêng** mà `B` không có. Khi đó không thể chỉ dời tên nhánh, vì làm vậy sẽ bỏ mất commit riêng của `A`. Git phải tạo một **commit gộp** mới có hai commit cha. Mình thử và thấy `Merge made by the 'ort' strategy`, kèm đồ thị có chỗ rẽ rồi nhập lại. Trường hợp đó là nội dung của Bài 12.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai11
cd bai11
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai11/.git/
[main (root-commit) 8068ad6] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo nhánh `an/them-ghi-chu` và commit hai lần trên đó.

```bash
git switch -c an/them-ghi-chu
echo "Ghi chu 1" >> README.md
git commit -am "README: ghi chu 1"
echo "// ghi chu 2" >> bitops.cpp
git commit -am "bitops: ghi chu 2"
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to a new branch 'an/them-ghi-chu'
[an/them-ghi-chu fabd3c5] README: ghi chu 1
 1 file changed, 1 insertion(+)
[an/them-ghi-chu 1206260] bitops: ghi chu 2
 1 file changed, 1 insertion(+)
* 1206260 (HEAD -> an/them-ghi-chu) bitops: ghi chu 2
* fabd3c5 README: ghi chu 1
* 8068ad6 (main) Khoi tao engine mau
```

Nhánh `an/them-ghi-chu` đi trước `main` hai commit và hai nhánh nằm trên **cùng một đường thẳng**. Đây là điều kiện để tiến thẳng.

**Bước 2.** Về `main` rồi gộp nhánh kia vào.

```bash
git switch main
git merge an/them-ghi-chu
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to branch 'main'
Updating 8068ad6..1206260
Fast-forward
 README.md  | 1 +
 bitops.cpp | 1 +
 2 files changed, 2 insertions(+)
* 1206260 (HEAD -> main, an/them-ghi-chu) bitops: ghi chu 2
* fabd3c5 README: ghi chu 1
* 8068ad6 Khoi tao engine mau
```

Git in `Fast-forward`. Nó chỉ dời nhánh `main` lên cùng commit với `an/them-ghi-chu`; **không có commit gộp mới**, và lịch sử vẫn là một đường thẳng.

**Bước 3.** Xóa nhánh đã gộp xong.

```bash
git branch -d an/them-ghi-chu
git branch
```

Bạn sẽ thấy:

```text
Deleted branch an/them-ghi-chu (was 1206260).
* main
```

Lệnh `git branch -d` chỉ xóa được nhánh đã gộp hết vào nhánh hiện tại; nếu chưa, Git từ chối để bạn không mất công việc. Xóa nhánh chỉ xóa cái tên, các commit vẫn nằm trong `main`.

**Tự kiểm tra.**

1. Vì sao ở bước 2 không có commit gộp?

<details><summary>Xem đáp án</summary>

Vì `main` chưa có commit nào mới kể từ lúc nhánh rẽ ra, nên Git chỉ cần dời `main` lên trước.

</details>

### Bài 12. Gộp nhánh khi lịch sử đã rẽ: commit gộp

**Mục tiêu:** Thấy một commit gộp có hai commit cha, và hiểu Git đã làm gì.

**Thuật ngữ mới:** **Commit gộp** (merge commit) là commit tạo ra khi gộp hai nhánh đã rẽ; nó có hai dòng `parent`, mỗi dòng trỏ tới một nhánh.

**Thời gian:** khoảng 12 phút.

**Ví dụ ngắn: vì sao cần commit gộp.** Giả sử commit đầu `C0` tạo `a.txt`. Từ `C0`, nhánh `nhanh` thêm commit `B1` (tạo `b.txt`), còn `main` thêm commit `M1` (tạo `c.txt`). Lúc này hai nhánh đã **rẽ**: mỗi bên có một commit mà bên kia không có.

```text
* M1 (main)
| * B1 (nhanh)
|/
* C0
```

Nếu Git chỉ dời tên `main` tới `B1` thì lịch sử của `main` sẽ thành `C0, B1` và **mất commit `M1`** (file `c.txt` biến mất khỏi `main`). Vì vậy Git từ chối tiến thẳng: mình thử `git merge --ff-only nhanh` và nhận `fatal: Not possible to fast-forward, aborting.` Thay vào đó, `git merge nhanh` tạo một commit mới `G` (gọi là **commit gộp**, có hai commit cha). Commit này không dời commit nào đi; nó nối hai nhánh lại.

```text
*   G (main)  gộp nhánh vào main
|\
| * B1 (nhanh)
* | M1
|/
* C0
```

Kết quả mình đo được: Git in `Merge made by the 'ort' strategy` (`ort` chỉ là tên thuật toán gộp, bạn chưa cần biết). Kho có 4 commit (`C0`, `B1`, `M1`, `G`). Trên `main` có đủ ba file `a.txt`, `b.txt`, `c.txt`. Lệnh `git cat-file -p HEAD` cho thấy commit `G` có **hai dòng `parent`**: dòng thứ nhất là `M1` (commit mới nhất của `main` trước khi gộp), dòng thứ hai là `B1` (commit mới nhất của `nhanh`). Hai cha này có thể viết là `HEAD^1` và `HEAD^2`. Nhờ có hai cha, từ `G` đi ngược lên, Git tìm thấy cả hai nhánh. Lệnh `git merge` không có `-m` sẽ mở một trình soạn thảo để bạn viết lời mô tả cho `G`; bài này dùng `-m` để tránh điều đó.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai12
cd bai12
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai12/.git/
[main (root-commit) 3d6daf4] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo tình huống rẽ nhánh: `tinh-nang` sửa `bitops.cpp`, trong khi `main` sửa `solver.cpp`.

```bash
git switch -c tinh-nang
echo "// t1" >> bitops.cpp
git commit -am "tinh-nang: t1"
echo "// t2" >> bitops.cpp
git commit -am "tinh-nang: t2"
git switch main
echo "// m1" >> solver.cpp
git commit -am "main: m1"
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to a new branch 'tinh-nang'
[tinh-nang 5aa7492] tinh-nang: t1
 1 file changed, 1 insertion(+)
[tinh-nang bd7b985] tinh-nang: t2
 1 file changed, 1 insertion(+)
Switched to branch 'main'
[main 7ce0a2a] main: m1
 1 file changed, 1 insertion(+)
* 7ce0a2a (HEAD -> main) main: m1
| * bd7b985 (tinh-nang) tinh-nang: t2
| * 5aa7492 tinh-nang: t1
|/  
* 3d6daf4 Khoi tao engine mau
```

Lịch sử rẽ làm hai nhánh từ commit khởi tạo. Lúc này không thể tiến thẳng vì `main` đã có commit riêng.

**Bước 2.** Gộp.

```bash
git merge tinh-nang -m "Gop tinh-nang vao main"
git log --oneline --graph
```

Bạn sẽ thấy:

```text
Merge made by the 'ort' strategy.
 bitops.cpp | 2 ++
 1 file changed, 2 insertions(+)
*   bcd5477 Gop tinh-nang vao main
|\  
| * bd7b985 tinh-nang: t2
| * 5aa7492 tinh-nang: t1
* | 7ce0a2a main: m1
|/  
* 3d6daf4 Khoi tao engine mau
```

Git in `Merge made by the 'ort' strategy`, liệt kê file đã đổi, và tạo một commit gộp. Hai nhánh sửa hai file khác nhau nên Git tự gộp được mà không cần hỏi bạn. Hình vẽ cho thấy hai đường nhập lại làm một.

**Bước 3.** Nhìn vào bên trong commit gộp.

```bash
git cat-file -p HEAD
git log --first-parent --oneline
```

Bạn sẽ thấy:

```text
tree 3cf5df9625361e60e0fbe212d1a81dbeff5d215a
parent 7ce0a2a451b54122ec59a8da85180e74a63c1468
parent bd7b985663221c5dc53b09ffcfbc7200884b4bff
author Ten Cua Ban <email@cua.ban> 1791810573 +0700
committer Ten Cua Ban <email@cua.ban> 1791810573 +0700

Gop tinh-nang vao main
bcd5477 Gop tinh-nang vao main
7ce0a2a main: m1
3d6daf4 Khoi tao engine mau
```

Commit gộp có **hai** dòng `parent`: dòng đầu là commit của `main`, dòng sau là commit cuối của `tinh-nang`. Lệnh `git log --first-parent` đi theo dòng `parent` đầu tiên, nên chỉ cho thấy đường của `main` mà không đi vào các commit của `tinh-nang`.

**Tự kiểm tra.**

1. Commit gộp khác commit thường ở điểm nào?

<details><summary>Xem đáp án</summary>

Nó có hai dòng `parent` thay vì một, vì nó nối hai nhánh lại với nhau.

</details>

2. Lệnh `git merge` có sửa các commit cũ không?

<details><summary>Xem đáp án</summary>

Không. Hai commit cuối của `tinh-nang` và `main` giữ nguyên mã; Git chỉ thêm một commit mới nối chúng.

</details>

### Bài 13. Xung đột và cách giải quyết

**Mục tiêu:** Gặp một xung đột thật, đọc dấu hiệu xung đột, giải quyết nó, và biết cách hủy lần gộp.

**Thuật ngữ mới:** **Xung đột** (conflict) xảy ra khi hai nhánh sửa cùng một chỗ theo hai cách khác nhau, nên Git không biết chọn bên nào. **Dấu hiệu xung đột** là các dòng `<<<<<<<`, `=======`, `>>>>>>>` mà Git ghi vào file để đánh dấu đoạn tranh chấp.

**Thời gian:** khoảng 20 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai13
cd bai13
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai13/.git/
[main (root-commit) dd31df6] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo xung đột: cả hai nhánh sửa **cùng một dòng** (dòng 8 của `solver.cpp`) theo hai cách khác nhau.

```bash
git switch -c nhanh-a
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|int so = dem_ung_vien(tap_ung_vien.at(i));|' solver.cpp
git commit -am "nhanh-a: dung at(i)"
git switch main
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|const int so = dem_ung_vien(tap_ung_vien[i]);|' solver.cpp
git commit -am "main: dung const"
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to a new branch 'nhanh-a'
[nhanh-a 1dd1394] nhanh-a: dung at(i)
 1 file changed, 1 insertion(+), 1 deletion(-)
Switched to branch 'main'
[main 1874ab9] main: dung const
 1 file changed, 1 insertion(+), 1 deletion(-)
* 1874ab9 (HEAD -> main) main: dung const
| * 1dd1394 (nhanh-a) nhanh-a: dung at(i)
|/  
* dd31df6 Khoi tao engine mau
```

Hai nhánh đã rẽ, mỗi nhánh có một cách sửa dòng 8.

**Bước 2.** Gộp `nhanh-a` vào `main`.

```bash
git merge nhanh-a -m "Gop nhanh-a"
git status
```

Bạn sẽ thấy:

```text
Auto-merging solver.cpp
CONFLICT (content): Merge conflict in solver.cpp
Automatic merge failed; fix conflicts and then commit the result.
On branch main
You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   solver.cpp

no changes added to commit (use "git add" and/or "git commit -a")
```

Git báo `CONFLICT (content): Merge conflict in solver.cpp` và dừng giữa chừng. `git status` cho biết `You have unmerged paths` và liệt kê `both modified: solver.cpp`, nghĩa là file này cả hai bên đều sửa.

**Bước 3.** Xem file đang có dấu hiệu xung đột.

```bash
cat solver.cpp
```

Bạn sẽ thấy:

```text
#include "solver.h"
#include "bitops.h"

int chon_o_it_ung_vien_nhat(const std::vector<std::uint32_t>& tap_ung_vien) {
    int vi_tri_tot_nhat = 0;
    int so_it_nhat = dem_ung_vien(tap_ung_vien[0]);
    for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
<<<<<<< HEAD
        const int so = dem_ung_vien(tap_ung_vien[i]);
=======
        int so = dem_ung_vien(tap_ung_vien.at(i));
>>>>>>> nhanh-a
        if (so < so_it_nhat) {
            so_it_nhat = so;
            vi_tri_tot_nhat = i;
        }
    }
    return vi_tri_tot_nhat;
}
```

Đoạn tranh chấp có ba phần. Phần giữa `<<<<<<< HEAD` và `=======` là phiên bản của **nhánh bạn đang đứng** (`main`). Phần giữa `=======` và `>>>>>>> nhanh-a` là phiên bản của **nhánh được gộp vào**. Phần còn lại của file không tranh chấp nên Git đã tự gộp.

**Bước 4.** Giải quyết: giữ cả hai ý tưởng, tức là viết dòng cuối cùng là `        const int so = dem_ung_vien(tap_ung_vien.at(i));`, và **xóa ba dòng dấu hiệu**. Cách đúng tinh thần của bài là mở file bằng VS Code (đường dẫn Windows là `D:\Sudoku final project graph theory\thuc-hanh-git\bai13\solver.cpp`), sửa tay, rồi bấm Ctrl+S. Cách nhanh là chạy lệnh `sed` sau, thay cả đoạn tranh chấp bằng một dòng.

```bash
sed -i '/^<<<<<<< /,/^>>>>>>> /c\        const int so = dem_ung_vien(tap_ung_vien.at(i));' solver.cpp
sed -n '6,10p' solver.cpp
grep -c '<<<<<<<' solver.cpp
```

Bạn sẽ thấy:

```text
    int so_it_nhat = dem_ung_vien(tap_ung_vien[0]);
    for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
        const int so = dem_ung_vien(tap_ung_vien.at(i));
        if (so < so_it_nhat) {
            so_it_nhat = so;
0
```

Đoạn tranh chấp được thay bằng đúng một dòng, và không còn dấu hiệu nào (`grep -c` đếm được 0). Git chưa biết bạn đã giải quyết xong; bạn phải báo cho nó ở bước sau.

**Bước 5.** Báo đã giải quyết bằng `git add`, rồi hoàn tất lần gộp.

```bash
git add solver.cpp
git status
git commit -m "Giai quyet xung dot: giu at(i) va const"
git log --oneline --graph
```

Bạn sẽ thấy:

```text
On branch main
All conflicts fixed but you are still merging.
  (use "git commit" to conclude merge)

Changes to be committed:
	modified:   solver.cpp

[main ab5ce73] Giai quyet xung dot: giu at(i) va const
*   ab5ce73 Giai quyet xung dot: giu at(i) va const
|\  
| * 1dd1394 nhanh-a: dung at(i)
* | 1874ab9 main: dung const
|/  
* dd31df6 Khoi tao engine mau
```

`git status` bây giờ báo `All conflicts fixed but you are still merging`. Lệnh `git commit` ghi commit gộp. Lịch sử cho thấy hai nhánh nhập lại.

**Bước 6.** Thử hủy một lần gộp giữa chừng. Tạo nhánh thứ ba sửa lại dòng 8 theo cách khác từ commit khởi tạo, rồi gộp vào `main`.

```bash
git switch -c nhanh-b $(git rev-list --max-parents=0 HEAD)
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|unsigned so = dem_ung_vien(tap_ung_vien[i]);|' solver.cpp
git commit -am "nhanh-b: dung unsigned"
git switch main
git merge nhanh-b -m "Gop nhanh-b"
git status --short
git merge --abort
git status --short
git log --oneline -1
```

Bạn sẽ thấy:

```text
Switched to a new branch 'nhanh-b'
[nhanh-b 323245a] nhanh-b: dung unsigned
 1 file changed, 1 insertion(+), 1 deletion(-)
Switched to branch 'main'
Auto-merging solver.cpp
CONFLICT (content): Merge conflict in solver.cpp
Automatic merge failed; fix conflicts and then commit the result.
UU solver.cpp
ab5ce73 Giai quyet xung dot: giu at(i) va const
```

Lần gộp này cũng xung đột (`UU solver.cpp`). Lệnh `git merge --abort` hủy lần gộp và đưa mọi thứ về đúng trạng thái trước khi gộp: `status` trống và commit mới nhất vẫn là commit gộp ở bước 5. Đây là lối thoát khi bạn không muốn giải quyết ngay.

**Tự kiểm tra.**

1. Phần nào của dấu hiệu xung đột là phiên bản của bạn?

<details><summary>Xem đáp án</summary>

Phần giữa `<<<<<<< HEAD` và `=======`. `HEAD` là nhánh bạn đang đứng khi chạy `git merge`.

</details>

2. Sau khi sửa file xong, vì sao vẫn phải chạy `git add` rồi `git commit`?

<details><summary>Xem đáp án</summary>

`git add` báo cho Git rằng file đã giải quyết xong, và `git commit` ghi lần gộp vào lịch sử. Chỉ sửa file thôi thì Git vẫn coi là đang gộp dở.

</details>

3. Nếu không muốn giải quyết xung đột lúc này thì làm gì?

<details><summary>Xem đáp án</summary>

Chạy `git merge --abort` để hủy lần gộp và quay về trạng thái trước đó.

</details>

**Nếu gặp lỗi.**

- Nếu `git merge` không báo xung đột, bạn có thể đã chạy lệnh sửa dòng 8 hai lần hoặc quên `git commit -am` ở một nhánh. Xóa thư mục `bai13` và làm lại từ đầu.
- Nếu bạn sửa tay trong VS Code mà vẫn còn dòng `<<<<<<<` hay `>>>>>>>`, chạy `grep -n '<<<<<<<\|=======\|>>>>>>>' solver.cpp` để tìm chúng.

### Bài 14. Xung đột có thêm bản gốc: diff3

**Mục tiêu:** Thấy phiên bản gốc ngay trong đoạn xung đột để biết mỗi bên đã sửa gì.

**Thuật ngữ mới:** **Bản gốc** là commit gần nhất mà cả hai nhánh cùng có; Git so cả hai nhánh với nó khi gộp. **`diff3`** là kiểu hiển thị xung đột có thêm phần bản gốc.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai14
cd bai14
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai14/.git/
[main (root-commit) 97cc356] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo lại tình huống xung đột như Bài 13 (hai nhánh sửa cùng dòng 8).

```bash
git switch -c nhanh-a
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|int so = dem_ung_vien(tap_ung_vien.at(i));|' solver.cpp
git commit -am "nhanh-a: dung at(i)"
git switch main
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|const int so = dem_ung_vien(tap_ung_vien[i]);|' solver.cpp
git commit -am "main: dung const"
git merge-base main nhanh-a
git log --oneline
```

Bạn sẽ thấy:

```text
Switched to a new branch 'nhanh-a'
[nhanh-a 49cfa8c] nhanh-a: dung at(i)
 1 file changed, 1 insertion(+), 1 deletion(-)
Switched to branch 'main'
[main fb4bb4f] main: dung const
 1 file changed, 1 insertion(+), 1 deletion(-)
97cc35691459a96babe5bf5ae8d9cb7c0b8aaeb3
fb4bb4f main: dung const
97cc356 Khoi tao engine mau
```

Lệnh `git merge-base` in mã commit gốc của hai nhánh. Bạn sẽ thấy mã đó trùng với commit `Khoi tao engine mau` ở cuối `git log`.

**Bước 2.** Gộp theo kiểu mặc định và xem đoạn xung đột.

```bash
git merge nhanh-a -m "Gop"
sed -n '7,15p' solver.cpp
git merge --abort
```

Bạn sẽ thấy:

```text
Auto-merging solver.cpp
CONFLICT (content): Merge conflict in solver.cpp
Automatic merge failed; fix conflicts and then commit the result.
    for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
<<<<<<< HEAD
        const int so = dem_ung_vien(tap_ung_vien[i]);
=======
        int so = dem_ung_vien(tap_ung_vien.at(i));
>>>>>>> nhanh-a
        if (so < so_it_nhat) {
            so_it_nhat = so;
            vi_tri_tot_nhat = i;
```

Kiểu mặc định chỉ có hai phần: phiên bản của bạn và phiên bản kia. Bạn không biết dòng gốc ban đầu là gì. Lệnh `git merge --abort` hủy lần gộp để thử lại.

**Bước 3.** Bật kiểu `diff3` cho kho này, gộp lại và xem.

```bash
git config merge.conflictStyle diff3
git merge nhanh-a -m "Gop"
sed -n '7,17p' solver.cpp
git merge --abort
```

Bạn sẽ thấy:

```text
Auto-merging solver.cpp
CONFLICT (content): Merge conflict in solver.cpp
Automatic merge failed; fix conflicts and then commit the result.
    for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
<<<<<<< HEAD
        const int so = dem_ung_vien(tap_ung_vien[i]);
||||||| 97cc356
        int so = dem_ung_vien(tap_ung_vien[i]);
=======
        int so = dem_ung_vien(tap_ung_vien.at(i));
>>>>>>> nhanh-a
        if (so < so_it_nhat) {
            so_it_nhat = so;
            vi_tri_tot_nhat = i;
```

Bây giờ đoạn xung đột có **ba** phần: bản của bạn, bản gốc (sau dòng `|||||||`), bản của người kia. Nhìn bản gốc `int so = ...[i]`, bạn thấy một bên đã thêm `const` còn bên kia đã đổi `[i]` thành `.at(i)`; hai thay đổi này không loại trừ nhau và có thể giữ cả hai.

**Bước 4.** Tắt kiểu `diff3` nếu bạn không muốn dùng nó nữa.

```bash
git config --unset merge.conflictStyle
git config --get merge.conflictStyle
echo "(het; neu khong in gi la da tat)"
```

Bạn sẽ thấy:

```text
(het; neu khong in gi la da tat)
```

Thiết lập này chỉ áp dụng cho kho `bai14` vì bạn không dùng `--global`.

**Tự kiểm tra.**

1. Vì sao biết bản gốc giúp giải quyết xung đột dễ hơn?

<details><summary>Xem đáp án</summary>

Vì khi so từng bên với bản gốc, bạn thấy mỗi người đã **thay đổi gì**, thay vì chỉ thấy hai phiên bản khác nhau mà không biết ai đã đổi.

</details>

### Bài 15. Lấy đúng một commit: git cherry-pick

**Mục tiêu:** Chép một commit từ nhánh khác sang nhánh hiện tại mà không lấy cả nhánh.

**Thuật ngữ mới:** **`git cherry-pick`** sao chép một commit từ nơi khác sang nhánh hiện tại, thành một commit mới.

**Thời gian:** khoảng 10 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai15
cd bai15
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai15/.git/
[main (root-commit) 472539a] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo nhánh `thu-nghiem` có hai commit riêng: một thêm file mới, một đổi tên biến.

```bash
git switch -c thu-nghiem
echo "Y tuong B" > y_tuong_b.txt
git add y_tuong_b.txt
git commit -m "Them y_tuong_b.txt"
sed -i 's|so_it_nhat|so_it_nhat_hien_tai|g' solver.cpp
git commit -am "solver: doi ten bien so_it_nhat"
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to a new branch 'thu-nghiem'
[thu-nghiem e0f0ed4] Them y_tuong_b.txt
 1 file changed, 1 insertion(+)
 create mode 100644 y_tuong_b.txt
[thu-nghiem ffa7ca9] solver: doi ten bien so_it_nhat
 1 file changed, 3 insertions(+), 3 deletions(-)
* ffa7ca9 (HEAD -> thu-nghiem) solver: doi ten bien so_it_nhat
* e0f0ed4 Them y_tuong_b.txt
* 472539a (main) Khoi tao engine mau
```

Nhánh `thu-nghiem` có hai commit mà `main` chưa có.

**Bước 2.** Về `main` và chỉ lấy commit **mới nhất** của `thu-nghiem` (commit đổi tên biến).

```bash
git switch main
git cherry-pick thu-nghiem
git log --oneline --graph --all --decorate
ls
```

Bạn sẽ thấy:

```text
Switched to branch 'main'
[main fee4a70] solver: doi ten bien so_it_nhat
 Date: Mon Oct 12 20:09:37 2026 +0700
 1 file changed, 3 insertions(+), 3 deletions(-)
* fee4a70 (HEAD -> main) solver: doi ten bien so_it_nhat
| * ffa7ca9 (thu-nghiem) solver: doi ten bien so_it_nhat
| * e0f0ed4 Them y_tuong_b.txt
|/  
* 472539a Khoi tao engine mau
bindings.cpp
bitops.cpp
bitops.h
CMakeLists.txt
README.md
solver.cpp
solver.h
```

Git sao chép commit đổi tên biến sang `main` thành một commit **mới** với mã khác. File `y_tuong_b.txt` của commit đầu **không** theo sang: `ls` không có nó. Khi bạn đưa tên nhánh vào `cherry-pick`, Git lấy commit mới nhất của nhánh đó.

**Tự kiểm tra.**

1. Khác biệt giữa `git merge thu-nghiem` và `git cherry-pick thu-nghiem` là gì?

<details><summary>Xem đáp án</summary>

`merge` đưa toàn bộ công việc của nhánh vào, còn `cherry-pick` chỉ chép một commit (commit mới nhất của nhánh) và không kéo theo các commit trước đó.

</details>

### Bài 16. Đánh dấu phiên bản bằng tag

**Mục tiêu:** Gắn một cái tên cố định vào một commit, ví dụ bản nộp bài.

**Thuật ngữ mới:** **Tag** là một cái tên cố định gắn vào một commit; khác với nhánh, nó không tự dời đi khi có commit mới.

**Thời gian:** khoảng 8 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai16
cd bai16
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai16/.git/
[main (root-commit) 63476e7] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo hai kiểu tag: tag nhẹ và tag có chú thích.

```bash
git tag v0.1
git tag -a v0.2 -m "Ban nop thu lan 1"
git tag
```

Bạn sẽ thấy:

```text
v0.1
v0.2
```

Tag nhẹ chỉ là cái tên. Tag có chú thích (`-a`) lưu thêm người tạo, ngày và lời nhắn.

**Bước 2.** Thêm một commit nữa rồi xem tag nằm ở đâu.

```bash
echo "// sau tag" >> solver.cpp
git commit -am "Them sau khi tag"
git log --oneline --decorate
```

Bạn sẽ thấy:

```text
[main 03976ad] Them sau khi tag
 1 file changed, 1 insertion(+)
03976ad (HEAD -> main) Them sau khi tag
63476e7 (tag: v0.2, tag: v0.1) Khoi tao engine mau
```

Nhánh `main` đã đi tiếp, còn hai tag vẫn đứng ở commit cũ. Đó là điểm khác nhánh.

**Bước 3.** Xem thông tin của tag có chú thích.

```bash
git show v0.2 --stat
```

Bạn sẽ thấy:

```text
tag v0.2
Tagger: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:38 2026 +0700

Ban nop thu lan 1

commit 63476e7a49d41e9bef5578a07b8b3a44b67860b8
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:37 2026 +0700

    Khoi tao engine mau

 .gitattributes |  2 ++
 CMakeLists.txt | 15 +++++++++++++++
 README.md      |  4 ++++
 bindings.cpp   |  9 +++++++++
 bitops.cpp     |  4 ++++
 bitops.h       |  5 +++++
 solver.cpp     | 15 +++++++++++++++
 solver.h       |  6 ++++++
 8 files changed, 60 insertions(+)
```

Phần đầu là thông tin tag (người tạo, ngày, lời nhắn) rồi đến thông tin commit mà nó trỏ tới.

**Tự kiểm tra.**

1. Tag khác nhánh ở điểm nào?

<details><summary>Xem đáp án</summary>

Nhánh tự dời theo commit mới, còn tag đứng yên ở commit đã gắn. Vì vậy tag hợp để đánh dấu bản đã nộp hay đã phát hành.

</details>

**Nếu gặp lỗi.**

- Mặc định `git push` **không** đẩy tag lên kho từ xa; muốn đẩy một tag, dùng `git push origin v0.2` (xem Bài 46).

### Bài 17. Tìm commit gây lỗi bằng git bisect

**Mục tiêu:** Để Git tự tìm commit đầu tiên làm hỏng một điều kiện, bằng tìm kiếm nhị phân.

**Thuật ngữ mới:** **Bisect** là cách Git chọn các commit ở giữa đoạn nghi ngờ để bạn kiểm tra, nhờ đó thu hẹp một nửa mỗi lần. **Mã thoát** của một chương trình là số nó trả về khi kết thúc: `0` nghĩa là thành công, số khác `0` nghĩa là thất bại.

**Thời gian:** khoảng 15 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai17
cd bai17
git init -b main
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai17/.git/
```

**Bước 1.** Tạo một lịch sử gồm 9 commit. Trong đó commit số 5 đổi giá trị `so_buoc` từ 100 thành 900 (giả lập một thay đổi làm engine chậm đi).

```bash
cp ../nguyen-lieu/.gitattributes .
echo "so_buoc=100" > cau_hinh.txt
git add -A
git commit -m "commit 0"
for i in 1 2 3 4 5 6 7 8; do
  if [ $i = 5 ]; then echo "so_buoc=900" > cau_hinh.txt; else echo "ghi chu $i" >> ghi_chu.txt; fi
  git add -A
  git commit -q -m "commit $i"
done
git log --oneline
```

Bạn sẽ thấy:

```text
[main (root-commit) 1f9df06] commit 0
 2 files changed, 3 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 cau_hinh.txt
31be3a7 commit 8
85a7c09 commit 7
724374e commit 6
a3486ce commit 5
9ae95ea commit 4
d42438f commit 3
f1f2276 commit 2
cd5533b commit 1
1f9df06 commit 0
```

Lệnh đầu chép file `.gitattributes` mẫu vào để tránh cảnh báo về kiểu xuống dòng. Lệnh `for` lặp tám lần. Bạn có chín commit. Tham số `-q` của `commit` làm Git bớt in thông báo.

**Bước 2.** Tạo một script kiểm tra: nó thoát với mã `0` nếu `so_buoc` không lớn hơn 500, và mã khác `0` nếu lớn hơn. Script này **không** được `git add`.

```bash
cat > kiem_tra.sh << 'EOF'
#!/bin/sh
v=$(sed 's/so_buoc=//' cau_hinh.txt)
[ "$v" -le 500 ]
EOF
sh kiem_tra.sh; echo "ma thoat: $?"
```

Bạn sẽ thấy:

```text
ma thoat: 1
```

Ở commit mới nhất, `so_buoc` là 900 nên script thoát với mã `1` (xấu). Dấu `$?` là mã thoát của lệnh vừa chạy.

**Bước 3.** Bảo Git tìm commit đầu tiên làm script thất bại. Ta nói commit mới nhất là xấu và commit đầu tiên là tốt, rồi để `bisect run` tự chạy script ở các commit ở giữa.

```bash
git bisect start HEAD $(git rev-list --max-parents=0 HEAD)
git bisect run sh kiem_tra.sh
```

Bạn sẽ thấy:

```text
Bisecting: 3 revisions left to test after this (roughly 2 steps)
[9ae95eab760b3de71d93f137bff86eec993d2f9a] commit 4
running 'sh' 'kiem_tra.sh'
Bisecting: 1 revision left to test after this (roughly 1 step)
[724374e7a81149e9d2f3e59b508cbaceab1a01fb] commit 6
running 'sh' 'kiem_tra.sh'
Bisecting: 0 revisions left to test after this (roughly 0 steps)
[a3486cee035797021bb066b7b30325042059c0bb] commit 5
running 'sh' 'kiem_tra.sh'
a3486cee035797021bb066b7b30325042059c0bb is the first bad commit
commit a3486cee035797021bb066b7b30325042059c0bb
Author: Ten Cua Ban <email@cua.ban>
Date:   Mon Oct 12 20:09:39 2026 +0700

    commit 5

 cau_hinh.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
bisect found first bad commit
```

Git chạy script **hai lần** trên các commit ở giữa, rồi kết luận `... is the first bad commit` và in commit `commit 5`. Với 9 commit chỉ cần 2 lần kiểm tra, vì mỗi lần giảm một nửa đoạn nghi ngờ.

**Bước 4.** Thoát chế độ bisect để trở lại nhánh `main`.

```bash
git bisect reset
git status --short
```

Bạn sẽ thấy:

```text
Previous HEAD position was a3486ce commit 5
Switched to branch 'main'
?? kiem_tra.sh
```

`git status --short` chỉ hiện `?? kiem_tra.sh` vì script chưa được theo dõi. Nếu quên `bisect reset`, thư mục sẽ còn ở commit cũ.

**Tự kiểm tra.**

1. Với 1.000 commit, bisect cần khoảng bao nhiêu lần kiểm tra?

<details><summary>Xem đáp án</summary>

Khoảng 10 lần (vì 2^10 = 1024), do mỗi lần giảm một nửa đoạn nghi ngờ.

</details>

2. Có thể dùng bisect để tìm commit làm engine chậm đi không?

<details><summary>Xem đáp án</summary>

Có, nếu có script chạy một bộ đề cố định và thoát với mã khác `0` khi thời gian giải vượt ngưỡng. Mình chưa thử với engine thật vì engine chưa tồn tại.

</details>

**Nếu gặp lỗi.**

- Nếu `bisect run` báo script không chạy được, kiểm tra bạn đang ở thư mục `bai17` và file `kiem_tra.sh` còn tồn tại.

### Bài 18. Rebase: đặt công việc của bạn lên đầu nhánh khác

**Mục tiêu:** Thấy rebase cho lịch sử thẳng, và mã commit đổi sau khi rebase.

**Thuật ngữ mới:** **Rebase** là lấy các commit của nhánh bạn rồi **phát lại** chúng lên đầu của một nhánh khác, như thể bạn bắt đầu công việc từ commit mới nhất của nhánh đó.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai18
cd bai18
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai18/.git/
[main (root-commit) ffeb9da] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo tình huống rẽ nhánh như Bài 12.

```bash
git switch -c tinh-nang
echo "// t1" >> bitops.cpp
git commit -am "tinh-nang: t1"
echo "// t2" >> bitops.cpp
git commit -am "tinh-nang: t2"
git switch main
echo "// m1" >> solver.cpp
git commit -am "main: m1"
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to a new branch 'tinh-nang'
[tinh-nang 5c21119] tinh-nang: t1
 1 file changed, 1 insertion(+)
[tinh-nang 62df57a] tinh-nang: t2
 1 file changed, 1 insertion(+)
Switched to branch 'main'
[main bf9b94d] main: m1
 1 file changed, 1 insertion(+)
* bf9b94d (HEAD -> main) main: m1
| * 62df57a (tinh-nang) tinh-nang: t2
| * 5c21119 tinh-nang: t1
|/  
* ffeb9da Khoi tao engine mau
```

Hãy ghi nhớ mã của hai commit trên nhánh `tinh-nang` (`tinh-nang: t1` và `tinh-nang: t2`).

**Bước 2.** Chuyển sang `tinh-nang` và rebase lên `main`.

```bash
git switch tinh-nang
git rebase main
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to branch 'tinh-nang'
Rebasing (1/2)Rebasing (2/2)Successfully rebased and updated refs/heads/tinh-nang.
* 9dc990a (HEAD -> tinh-nang) tinh-nang: t2
* 8f1368f tinh-nang: t1
* bf9b94d (main) main: m1
* ffeb9da Khoi tao engine mau
```

Git in `Successfully rebased and updated refs/heads/tinh-nang`. Lịch sử bây giờ là **một đường thẳng**: hai commit của `tinh-nang` nằm sau commit `main: m1`. So với bước 1, hai commit `tinh-nang: t1` và `tinh-nang: t2` có **mã mới**.

**Bước 3.** Gộp vào `main`.

```bash
git switch main
git merge tinh-nang
git log --oneline --graph --all --decorate
```

Bạn sẽ thấy:

```text
Switched to branch 'main'
Updating bf9b94d..9dc990a
Fast-forward
 bitops.cpp | 2 ++
 1 file changed, 2 insertions(+)
* 9dc990a (HEAD -> main, tinh-nang) tinh-nang: t2
* 8f1368f tinh-nang: t1
* bf9b94d main: m1
* ffeb9da Khoi tao engine mau
```

Vì lịch sử đã thẳng nên lần gộp là tiến thẳng (`Fast-forward`), không có commit gộp.

**Tự kiểm tra.**

1. Vì sao mã của hai commit trên `tinh-nang` đổi sau rebase?

<details><summary>Xem đáp án</summary>

Mã commit được tính cả từ commit cha, mà cha của chúng đã đổi (giờ là `main: m1`), nên Git phải tạo hai commit mới có cùng nội dung thay đổi nhưng khác mã.

</details>

2. Nên rebase nhánh nào, không nên rebase nhánh nào?

<details><summary>Xem đáp án</summary>

Chỉ rebase nhánh riêng của bạn chưa ai khác dùng. Không rebase `main` hay nhánh mà người khác đã lấy về (xem Bài 28).

</details>

### Bài 19. Ai làm gì: log theo người, blame, tìm theo nội dung

**Mục tiêu:** Truy vết thay đổi theo người, theo dòng và theo nội dung.

**Thuật ngữ mới:** **`git blame`** cho biết mỗi dòng của một file được sửa lần cuối bởi commit nào, của ai.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai19
cd bai19
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai19/.git/
[main (root-commit) d3ed736] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo lịch sử có hai tác giả. Tham số `--author` cho phép ghi commit dưới tên người khác (ở đây giả lập tác giả `An`).

```bash
echo "// phuc 1" >> bitops.cpp
git commit -am "bitops: phuc 1"
echo "// an 1" >> solver.cpp
git commit -am "solver: an 1" --author="An <an@example.com>"
echo "Cap nhat cua An" >> README.md
git commit -am "README: an 2" --author="An <an@example.com>"
git log --format='%h %an %s'
```

Bạn sẽ thấy:

```text
[main fa605b4] bitops: phuc 1
 1 file changed, 1 insertion(+)
[main 990d322] solver: an 1
 Author: An <an@example.com>
 1 file changed, 1 insertion(+)
[main 8b3b727] README: an 2
 Author: An <an@example.com>
 1 file changed, 1 insertion(+)
8b3b727 An README: an 2
990d322 An solver: an 1
fa605b4 Ten Cua Ban bitops: phuc 1
d3ed736 Ten Cua Ban Khoi tao engine mau
```

Cột giữa là tên tác giả. Bạn có hai commit của `Ten Cua Ban` (tên của bạn trong Git: commit khởi tạo và `bitops: phuc 1`) và hai commit của `An`.

**Bước 2.** Đếm commit theo người.

```bash
git shortlog -sn HEAD
```

Bạn sẽ thấy:

```text
     2	An
     2	Ten Cua Ban
```

Mỗi dòng là số commit của một người, tính từ `HEAD` trở về trước. Hãy nhớ đây chỉ là số commit, không đo chất lượng đóng góp.

**Bước 3.** Lọc lịch sử theo người, và theo chữ trong dòng mô tả.

```bash
git log --author="An" --oneline
git log --grep="README" --oneline
```

Bạn sẽ thấy:

```text
8b3b727 README: an 2
990d322 solver: an 1
8b3b727 README: an 2
```

`--author` lọc theo tác giả, `--grep` lọc theo dòng mô tả.

**Bước 4.** Xem từng dòng của `solver.cpp` do ai sửa lần cuối.

```bash
git blame -L 12,16 solver.cpp
```

Bạn sẽ thấy:

```text
^d3ed736 (Ten Cua Ban 2026-10-12 20:09:41 +0700 12)         }
^d3ed736 (Ten Cua Ban 2026-10-12 20:09:41 +0700 13)     }
^d3ed736 (Ten Cua Ban 2026-10-12 20:09:41 +0700 14)     return vi_tri_tot_nhat;
^d3ed736 (Ten Cua Ban 2026-10-12 20:09:41 +0700 15) }
990d322e (An          2026-10-12 20:09:41 +0700 16) // an 1
```

Mỗi dòng bắt đầu bằng mã commit, rồi tên tác giả, ngày và số dòng. Tham số `-L 12,16` chỉ xem từ dòng 12 đến dòng 16. Những dòng do commit khởi tạo viết có mã bắt đầu bằng dấu `^`.

**Bước 5.** Tìm commit nào đã **thêm hoặc bớt** một đoạn chữ cụ thể.

```bash
git log -S"phuc 1" --oneline
```

Bạn sẽ thấy:

```text
fa605b4 bitops: phuc 1
```

Tham số `-S` tìm các commit làm số lần xuất hiện của đoạn chữ thay đổi, tức là thêm hoặc xóa nó.

**Tự kiểm tra.**

1. `git shortlog -sn` có cho biết ai đóng góp nhiều nhất không?

<details><summary>Xem đáp án</summary>

Nó chỉ đếm số commit. Một commit lớn và một commit sửa một ký tự được tính như nhau, nên không nên dùng nó một mình để đánh giá đóng góp.

</details>

### Bài 20. Nhìn vào bên trong .git (tùy chọn)

**Mục tiêu:** Thấy commit, cây thư mục và nội dung file thực chất được lưu thế nào.

**Thuật ngữ mới:** **Mã băm** là chuỗi 40 chữ số thập lục phân do Git tính từ nội dung; cùng nội dung thì cùng mã. **Cây** (tree) là danh sách các file và thư mục của một commit, mỗi mục kèm mã băm nội dung của nó.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai20
cd bai20
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai20/.git/
[main (root-commit) 6b17d53] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Xem thư mục `.git` chứa gì.

```bash
ls .git
```

Bạn sẽ thấy:

```text
COMMIT_EDITMSG
config
description
HEAD
hooks
index
info
logs
objects
refs
```

`objects` chứa nội dung mọi commit và file. `refs` chứa các nhánh và tag. `HEAD` ghi nhánh hiện tại.

**Bước 2.** Xem loại và nội dung của commit mới nhất.

```bash
git cat-file -t HEAD
git cat-file -p HEAD
```

Bạn sẽ thấy:

```text
commit
tree 21c4f640e07de112626da1cc9aeffb1e9cc2c212
author Ten Cua Ban <email@cua.ban> 1791810582 +0700
committer Ten Cua Ban <email@cua.ban> 1791810582 +0700

Khoi tao engine mau
```

Commit gồm `tree` (cây thư mục tại thời điểm đó), `author`, `committer` và dòng mô tả. Commit đầu tiên chưa có dòng `parent`.

**Bước 3.** Xem cây thư mục của commit.

```bash
git cat-file -p 'HEAD^{tree}'
```

Bạn sẽ thấy:

```text
100644 blob 4b2a3b4de1c73dfb518b7cf5987a49d131328ca3	.gitattributes
100644 blob cff27a792f3a6bbe5cdd27543f3f2edcd7261636	CMakeLists.txt
100644 blob f73b73b353d2415816ecdd419388dd9fb9ee3132	README.md
100644 blob 4f2fed83905ab1a24ccc0fb34a340c8f8cb92e7e	bindings.cpp
100644 blob 12bde2c5398c484fe1ca94bebdd35d8a4aff78e8	bitops.cpp
100644 blob 217775485735d964b1a861200eb6cc2d047edecb	bitops.h
100644 blob 4f83ba98f430f0dc4c7ecb92f17bda04c7411b6b	solver.cpp
100644 blob dcb4bed2397d41f6f8e943ded4618ea94b37a738	solver.h
```

Mỗi dòng có dạng: quyền, loại (`blob` là nội dung file), mã băm, tên file. Mã ở đây là mã **nội dung** của từng file.

**Bước 4.** Kiểm tra mã nội dung được tính từ chính nội dung.

```bash
git hash-object solver.cpp
git ls-tree HEAD solver.cpp
```

Bạn sẽ thấy:

```text
4f83ba98f430f0dc4c7ecb92f17bda04c7411b6b
100644 blob 4f83ba98f430f0dc4c7ecb92f17bda04c7411b6b	solver.cpp
```

Hai mã giống nhau: mã của file trong cây chính là mã băm tính từ nội dung `solver.cpp`.

**Bước 5.** Sửa `solver.cpp`, commit, rồi so mã nội dung các file ở hai commit.

```bash
echo "// sua" >> solver.cpp
git commit -am "Sua solver"
git ls-tree HEAD~1
git ls-tree HEAD
```

Bạn sẽ thấy:

```text
[main 409320a] Sua solver
 1 file changed, 1 insertion(+)
100644 blob 4b2a3b4de1c73dfb518b7cf5987a49d131328ca3	.gitattributes
100644 blob cff27a792f3a6bbe5cdd27543f3f2edcd7261636	CMakeLists.txt
100644 blob f73b73b353d2415816ecdd419388dd9fb9ee3132	README.md
100644 blob 4f2fed83905ab1a24ccc0fb34a340c8f8cb92e7e	bindings.cpp
100644 blob 12bde2c5398c484fe1ca94bebdd35d8a4aff78e8	bitops.cpp
100644 blob 217775485735d964b1a861200eb6cc2d047edecb	bitops.h
100644 blob 4f83ba98f430f0dc4c7ecb92f17bda04c7411b6b	solver.cpp
100644 blob dcb4bed2397d41f6f8e943ded4618ea94b37a738	solver.h
100644 blob 4b2a3b4de1c73dfb518b7cf5987a49d131328ca3	.gitattributes
100644 blob cff27a792f3a6bbe5cdd27543f3f2edcd7261636	CMakeLists.txt
100644 blob f73b73b353d2415816ecdd419388dd9fb9ee3132	README.md
100644 blob 4f2fed83905ab1a24ccc0fb34a340c8f8cb92e7e	bindings.cpp
100644 blob 12bde2c5398c484fe1ca94bebdd35d8a4aff78e8	bitops.cpp
100644 blob 217775485735d964b1a861200eb6cc2d047edecb	bitops.h
100644 blob e3888b5403c70970f809fbe6d3e3b2d5df61ea27	solver.cpp
100644 blob dcb4bed2397d41f6f8e943ded4618ea94b37a738	solver.h
```

Chỉ mã của `solver.cpp` đổi. Các file còn lại giữ nguyên mã, nghĩa là Git chỉ lưu nội dung đó **một lần** dù có mặt trong nhiều commit.

**Tự kiểm tra.**

1. Vì sao các file không đổi không làm kho phình ra qua mỗi commit?

<details><summary>Xem đáp án</summary>

Vì Git đặt tên nội dung theo mã băm: cùng nội dung thì cùng mã, nên chỉ được lưu một lần và các commit cùng trỏ tới nó.

</details>

---

## Phần B: hai người làm chung (Bài 21 đến 30)

Phần này mô phỏng hai người, **Phuc** và **An**, cùng làm việc qua một kho trung tâm đặt trên ổ đĩa. Kho trung tâm đóng vai trò giống kho trên GitHub. Bạn gặp lần lượt: đẩy và lấy về, bị từ chối khi đẩy, gộp, xung đột, rebase, nhánh tính năng và đẩy ép.

### Bài 21. Kho từ xa: tạo, clone, push lần đầu

**Mục tiêu:** Đưa một commit từ kho trên máy bạn lên một kho chung, rồi để người thứ hai lấy về. Bạn gõ lệnh theo từng bước; ngay dưới mỗi lệnh có giải thích kết quả, và sau mỗi bước có một bảng cho biết mỗi kho đang có gì.

**Thuật ngữ mới:** mỗi thuật ngữ chỉ được giới thiệu ở đúng bước cần đến nó, theo thứ tự: **kho trung tâm** (Bước 1), **kho riêng** và **`git clone`** (Bước 2), **địa chỉ**, **kho từ xa** và **`origin`** (Bước 3), **`git push`** (Bước 5), **nhánh theo dõi từ xa** như `origin/main` (Bước 6). Bạn không phải học trước.

**Thời gian:** khoảng 40 phút.

**Cách làm bài này.** Với mỗi bước: gõ lệnh, đọc kết quả, đọc phần "Đọc kết quả" ngay dưới, rồi nhìn bảng "Mỗi kho đang có gì". Cuối bước có mục "Chỉ cần nhớ" nói bạn mang gì sang bước sau. Nếu giữa chừng bạn không nhớ mình đang ở đâu, hãy nhìn bảng của bước gần nhất. Cuối bài có phần "Đọc khi thắc mắc"; bạn không cần đọc nó khi đang làm các bước.

**Bài này làm gì, trong vài dòng.** Phuc và An cùng làm một dự án. Mỗi người có một kho trên máy mình, và hai người dùng chung một kho nằm ở chỗ cả hai tới được để chuyển commit cho nhau. Trong bài này cả ba kho đều là thư mục trên ổ đĩa của bạn, và bạn đóng cả hai người:

```text
bai21/
├── remote.git/    kho dùng chung
├── phuc/          kho của Phuc
└── an/            kho của An
```

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai21
cd bai21
```

#### Bước 1. Tạo kho dùng chung

Gõ:

```bash
git init --bare -b main remote.git
ls remote.git
ls remote.git/refs/heads
```

Bạn sẽ thấy (dòng đầu có thể khác đường dẫn, và danh sách file có thể xếp thứ tự khác chút):

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git/
config
description
HEAD
hooks
info
objects
refs
```

Lệnh thứ ba, `ls remote.git/refs/heads`, không in gì.

**Đọc kết quả.**

- Lệnh `git init` bạn đã dùng từ Bài 1 để tạo một kho. Lần này có thêm tùy chọn `--bare`, nên kho tạo ra là **kho trung tâm** (kho trung tâm này là một kho Git đặt ở chỗ cả hai người cùng tới được, chỉ dùng để cất lịch sử commit, và không ai sửa file trực tiếp trong đó). Kho trên GitHub, mà bạn sẽ dùng ở Bài 38, cũng là một kho trung tâm, chỉ khác là nó nằm trên Internet. Ở bài này `remote.git` là một thư mục trên ổ đĩa đóng vai nó, nên bạn không cần mạng hay tài khoản.
- Tùy chọn `--bare` tạo một kho **không có thư mục làm việc**, tức là không có chỗ để chứa file dự án như `solver.cpp`; chỉ có phần lịch sử bên trong. Đó là lý do danh sách ở trên chỉ có `config`, `objects`, `refs`... mà không có file nào của dự án. Dù về sau kho này nhận commit chứa `solver.cpp`, bạn cũng sẽ không thấy `solver.cpp` nằm ngoài trong thư mục `remote.git`.
- Tùy chọn `-b main` đặt tên nhánh đầu tiên là `main` (như ở Bài 1).
- Thư mục `refs/heads` là nơi Git lưu các nhánh (bạn đã gặp ở Bài 1: mỗi nhánh là một file chứa mã commit). Lệnh `ls remote.git/refs/heads` không in gì nghĩa là kho dùng chung **chưa có nhánh nào, và do đó chưa có commit nào**.

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | tồn tại nhưng rỗng: chưa có nhánh, chưa có commit |
| `phuc` | chưa có kho |
| `an` | chưa có kho |

**Chỉ cần nhớ.** Kho trung tâm `remote.git` đang rỗng.

#### Bước 2. Phuc tạo kho của mình bằng `git clone`

Gõ:

```bash
git clone remote.git phuc
cd phuc
ls -A
```

Bạn sẽ thấy:

```text
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
.git
```

**Đọc kết quả.**

- `git clone remote.git phuc` là lệnh tạo **kho riêng** (kho riêng này là kho nằm trên máy một người, nơi người đó mở ra để sửa file và commit). Lệnh có hai đối số: `remote.git` là nơi lấy về, `phuc` là tên thư mục mới.
- Lệnh làm bốn việc liên tiếp. Việc một: tạo thư mục `phuc` có thư mục `.git` bên trong. Việc hai: ghi vào `.git` đó rằng kho nguồn là `remote.git` (Bước 3 sẽ cho bạn thấy). Việc ba: sao chép về mọi commit của `remote.git`. Việc bốn: đưa file của commit mới nhất ra thư mục `phuc`.
- Vì `remote.git` đang rỗng, việc ba và việc bốn không có gì để làm: không có commit để sao chép, không có file để đưa ra. Do đó Git in cảnh báo `You appear to have cloned an empty repository` (cảnh báo này nghĩa là "bạn vừa clone một kho rỗng"). Cảnh báo này là bình thường ở bước này, không phải lỗi.
- Lệnh `cd phuc` đưa bạn vào thư mục mới. Lệnh `ls -A` (lệnh này liệt kê cả file ẩn) chỉ thấy `.git`: thư mục `phuc` có kho nhưng chưa có file dự án nào.

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | vẫn rỗng |
| `phuc` | chỉ có `.git`; chưa có commit, chưa có file dự án |
| `an` | chưa có kho |

**Chỉ cần nhớ.** `git clone <nơi lấy> <thư mục mới>` tạo một kho riêng. Kho nguồn rỗng thì kho mới cũng rỗng.

#### Bước 3. Xem kho `phuc` nhớ kho dùng chung thế nào

Bạn vẫn đang ở trong thư mục `phuc`. Gõ:

```bash
git remote -v
```

Bạn sẽ thấy (đường dẫn là của máy bạn):

```text
origin	D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git (fetch)
origin	D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git (push)
```

**Đọc kết quả.** Mỗi dòng có ba phần, theo thứ tự từ trái sang phải:

| Phần | Giá trị ở dòng đầu | Nghĩa |
| --- | --- | --- |
| Tên | `origin` | Một cái tên ngắn mà kho `phuc` dùng để gọi kho dùng chung |
| Địa chỉ | `D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git` | Nơi thật của kho dùng chung trên ổ đĩa |
| Mục đích | `(fetch)` | Địa chỉ này dùng khi lấy commit **về**; dòng thứ hai `(push)` là địa chỉ dùng khi đẩy commit **lên** |

Hai dòng giống nhau (chỉ khác mục đích) là bình thường. Dưới đây giải thích từng khái niệm vừa xuất hiện, theo đúng thứ tự cần:

1. **Địa chỉ** (địa chỉ này là chuỗi chỉ ra vị trí của một kho). Ở Bài 21 nó là đường dẫn trên ổ đĩa. Ở Bài 38 nó sẽ là một dòng bắt đầu bằng `https://github.com/`. Khi bạn gõ `git clone remote.git phuc` ở Bước 2, `remote.git` là địa chỉ viết ngắn (đường dẫn tính từ thư mục bạn đang đứng); Git đổi nó thành đường dẫn đầy đủ khi ghi nhớ, nên bạn thấy dòng dài ở trên.
2. **Vì sao kho `phuc` phải nhớ địa chỉ.** Ở Bước 5 bạn sẽ dùng lệnh `git push` để đưa commit từ `phuc` sang `remote.git`, và lệnh đó phải biết đích đến ở đâu. Nếu kho không nhớ gì, bạn phải gõ lại địa chỉ đầy đủ mỗi lần, ví dụ `git push "D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git" main` (địa chỉ có dấu cách nên phải đặt trong dấu ngoặc kép). Mình đã thử gõ như vậy trong một kho thử đặt ở thư mục có dấu cách trong tên và nó đẩy được, nhưng rất dài và dễ gõ sai.
3. **Kho từ xa và `origin`.** Để khỏi gõ địa chỉ dài, kho `phuc` lưu sẵn một cặp gồm **một tên ngắn và một địa chỉ**. Cặp đó gọi là **kho từ xa** (remote) của kho `phuc`, hiểu là "kho kia, nhìn từ kho này". Tên ngắn mặc định là **`origin`**. Sau khi có cặp này, lệnh `git push origin main` có cùng tác dụng với lệnh dài ở trên: Git tra tên `origin` trong file cấu hình `.git/config` của `phuc` để tìm địa chỉ rồi đẩy đến đó. Chữ `origin` chỉ là một cái tên; nó **không** phải thư mục, không phải nhánh, cũng không phải commit.
4. **Ai lưu cặp đó.** Chính lệnh `git clone` ở Bước 2 đã tự lưu nó: tên `origin`, địa chỉ là nơi bạn chỉ vào. Vì vậy bạn không gõ lệnh khai báo nào. Ngược lại, một kho tạo bằng `git init` chưa lưu cặp nào; muốn nối kho đó với một kho khác bạn phải tự khai báo bằng `git remote add` (lệnh bạn sẽ gặp ở Bài 38).
5. **Cú pháp `git remote -v`.** Lệnh gồm ba phần: `git`; `remote` (lệnh con: làm việc với danh sách các cặp tên và địa chỉ kho từ xa); `-v` (tùy chọn: in thêm địa chỉ; `-v` là viết tắt của "verbose", nghĩa là in chi tiết). Không có `-v` thì chỉ in tên, tức `origin`. Lệnh này chỉ xem, không sửa gì và không kết nối tới kho dùng chung.

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | vẫn rỗng |
| `phuc` | chỉ có `.git`; nhớ rằng `origin` là địa chỉ của `remote.git` |
| `an` | chưa có kho |

**Chỉ cần nhớ.** `origin` là một cái tên ngắn mà kho `phuc` dùng thay cho địa chỉ của kho dùng chung; `git clone` tự lưu nó; `git remote -v` xem nó.

#### Bước 4. Phuc tạo commit đầu tiên

Gõ (bạn vẫn đang ở trong `phuc`):

```bash
cp -r ../../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git log --oneline
ls ../remote.git/refs/heads
```

Bạn sẽ thấy (mã `540a8a4` sẽ khác trên máy bạn vì mã phụ thuộc thời điểm commit):

```text
[main (root-commit) 540a8a4] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
540a8a4 Khoi tao engine mau
```

Lệnh cuối cùng `ls ../remote.git/refs/heads` không in gì.

**Đọc kết quả.**

- Ba lệnh đầu bạn đã dùng từ Bài 0 và Bài 1: `cp -r ../../nguyen-lieu/. .` chép 8 file mẫu vào `phuc`, `git add -A` đưa chúng vào vùng chuẩn bị, `git commit` tạo commit đầu tiên. Dòng `[main (root-commit) 540a8a4]` cho biết commit đó có mã `540a8a4`. Lệnh `git log --oneline` xác nhận kho `phuc` có đúng một commit.
- Lệnh cuối xem thư mục nhánh của **kho dùng chung** từ trong `phuc` (`..` nghĩa là thư mục cha, tức `bai21`). Nó vẫn không in gì: **kho dùng chung chưa có nhánh nào**. Điều này cho thấy một điều quan trọng: `git commit` trong `phuc` chỉ ghi vào `.git` của `phuc`. Hai kho không nối với nhau liên tục; kho `remote.git` hoàn toàn không biết commit vừa tạo. Commit chỉ đi sang kho khác khi bạn gõ một lệnh nói rõ việc đó, và lệnh đó là `git push` ở bước sau.

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | vẫn rỗng |
| `phuc` | 8 file mẫu; 1 commit `540a8a4`; nhánh `main` trỏ vào nó |
| `an` | chưa có kho |

**Chỉ cần nhớ.** Commit mới chỉ nằm trong kho nơi bạn commit. Kho dùng chung vẫn rỗng.

#### Bước 5. Phuc đẩy commit lên kho dùng chung bằng `git push`

Gõ:

```bash
git push -u origin main
```

Bạn sẽ thấy:

```text
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git
 * [new branch]      main -> main
```

**Đọc lệnh.** `git push` là lệnh sao chép các commit của một nhánh từ kho hiện tại sang một kho khác. Lệnh `git push -u origin main` đọc theo từng phần như sau:

| Phần | Nghĩa |
| --- | --- |
| `git push` | Sao chép commit từ kho hiện tại (`phuc`) sang một kho khác |
| `origin` | Kho nhận. Git tra tên này (Bước 3) ra địa chỉ của `remote.git` |
| `main` | Nhánh cần đẩy: Git sao chép các commit của nhánh `main` trong `phuc` |
| `-u` | Ghi nhớ rằng nhánh `main` của `phuc` gắn với nhánh `main` bên `origin`, để các lần sau gõ `git push` là đủ (xem "Đọc khi thắc mắc", mục B) |

Vì sao phải nêu tên nhánh `main`? Vì mỗi kho có **danh sách nhánh riêng** (nhánh là một cái tên trỏ tới một commit, như bạn đã học ở Bài 10), và một kho có thể có nhiều nhánh. Mỗi lần `git push` chỉ sao chép commit của **một** nhánh, nên lệnh phải nói nhánh nào. Ví dụ: giả sử `phuc` có hai nhánh `main` và `tinh-nang`, còn kho dùng chung mới nhận `main`; lệnh `git push origin main` chỉ cập nhật `main` của kho dùng chung và kho đó vẫn chưa có `tinh-nang`, còn `git push origin tinh-nang` mới đưa `tinh-nang` sang (mình thử đúng tình huống này trong một kho thử và thấy kết quả như vậy).

Quan trọng: kho `phuc` và kho `remote.git` đều sẽ có một nhánh tên `main`, nhưng đó là **hai nhánh khác nhau**, mỗi nhánh nằm trong một kho và có thể trỏ tới hai commit khác nhau. Để khỏi lẫn, từ đây bài viết đầy đủ "nhánh `main` của kho `phuc`" hoặc "nhánh `main` của kho `remote.git`".

**Đọc kết quả.** Dòng `* [new branch] main -> main` nghĩa là kho dùng chung vừa **tạo mới** một nhánh `main` từ nhánh `main` của bạn. Dòng `branch 'main' set up to track 'origin/main'` là kết quả của `-u`; bạn sẽ hiểu `origin/main` ở Bước 6.

**Kiểm tra kho dùng chung đã nhận.** Gõ tiếp:

```bash
ls ../remote.git/refs/heads
git -C ../remote.git log --oneline
git log --oneline
```

Bạn sẽ thấy:

```text
main
540a8a4 Khoi tao engine mau
540a8a4 Khoi tao engine mau
```

- Lệnh đầu in `main`: thư mục nhánh của kho dùng chung giờ có một nhánh (ở Bước 4 nó rỗng).
- Lệnh thứ hai dùng tùy chọn `-C ../remote.git` (tùy chọn này bảo Git chạy lệnh như thể bạn đang đứng trong thư mục `remote.git`). Nó in lịch sử của chính kho dùng chung, và thấy một commit `540a8a4`. Đây là cách xem kho dùng chung mà không cần `cd` sang đó.
- Lệnh thứ ba in lịch sử của kho `phuc`, cũng `540a8a4`.

Hai kho có **cùng mã `540a8a4`**. Lý do: mã commit (mã này là chuỗi 40 ký tự dùng để gọi một commit, khi in ngắn chỉ thấy 7 ký tự đầu) không do ai đặt mà được Git **tính từ nội dung của commit** (các file, tác giả, thời điểm, lời mô tả, và commit cha nếu có). Lệnh `push` sao chép nguyên nội dung nên mã giữ nguyên. Cùng một commit thì cùng mã ở mọi kho. Mã chỉ khác khi hai commit được **tạo riêng** ở hai nơi, vì khi đó thời điểm tạo khác nhau. Mục A trong "Đọc khi thắc mắc" có cách tự xem nội dung đó.

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | nhánh `main` trỏ vào commit `540a8a4` |
| `phuc` | nhánh `main` trỏ vào `540a8a4` |
| `an` | chưa có kho |

**Chỉ cần nhớ.** `git push origin main` sao chép các commit của nhánh `main` sang kho nhận; sau lệnh đó kho dùng chung có cùng commit, cùng mã. Mỗi kho có nhánh `main` riêng.

#### Bước 6. Đọc `git status` và `git branch -a` sau khi push

Gõ:

```bash
git status
git branch -a
git log --oneline origin/main
```

Bạn sẽ thấy:

```text
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
* main
  remotes/origin/main
540a8a4 Khoi tao engine mau
```

**Đọc kết quả.** Ba dòng đầu của `git status` đọc là:

1. `On branch main`: bạn đang đứng ở nhánh `main` của kho `phuc`.
2. `Your branch is up to date with 'origin/main'`: nhánh `main` đó khớp với `origin/main`. Câu này cần hiểu kỹ, nên giải thích ngay dưới.
3. `nothing to commit, working tree clean`: không có thay đổi nào chưa commit.

**`origin/main` là gì.** Đây là một **nhánh theo dõi từ xa** (nhánh theo dõi từ xa này là một nhánh nằm trong kho `phuc`, mà Git dùng để ghi nhớ nhánh `main` của kho `origin` đang trỏ tới commit nào vào lần cuối kho `phuc` trao đổi với nó). Tên gồm hai phần ghép bằng dấu `/`: `origin` là tên kho từ xa (Bước 3), `main` là tên nhánh bên kho đó. Dòng `git branch -a` (`-a` nghĩa là liệt kê cả nhánh thường lẫn nhánh theo dõi từ xa) cho bạn thấy cả hai: `* main` là nhánh thường bạn đang đứng, `remotes/origin/main` là nhánh theo dõi từ xa. Nhánh thứ hai chỉ hiện khi có `-a`. Dòng cuối, `git log --oneline origin/main`, in các commit mà `origin/main` trỏ tới.

Ba điều cần chắc chắn về nó:

- **Nó nằm trong kho `phuc`, trên máy bạn**, không nằm trong kho dùng chung. Chữ "từ xa" trong tên chỉ nói nó ghi lại điều gì (về nhánh `main` bên kho kia), không nói nó nằm ở đâu.
- **Bạn không làm việc trên nó.** Git tự dịch chuyển nó khi bạn `push`, `fetch` hoặc `clone`. Khi bạn commit thêm trong `phuc`, chỉ nhánh `main` của `phuc` dịch chuyển; `origin/main` vẫn đứng yên cho tới lần `push` kế tiếp.
- **`git status` chỉ so hai nhánh nằm trong kho `phuc`**: nhánh `main` và `origin/main`. Nó không hỏi kho dùng chung. "Up to date" chỉ nghĩa là hai nhánh đó trỏ cùng một commit, tức là mọi commit của bạn đã được đẩy lên. Mục D trong "Đọc khi thắc mắc" có thí nghiệm để bạn tự kiểm chứng điều này.

Bảng sau phân biệt các thứ có chữ `main` hoặc `origin`, tại thời điểm này (cả ba nhánh đều trỏ `540a8a4`):

| Thứ | Nằm ở đâu | Nó là gì |
| --- | --- | --- |
| `origin` | trong kho `phuc` | Tên ngắn của địa chỉ kho dùng chung; không trỏ tới commit |
| Nhánh `main` của kho `phuc` | trong kho `phuc` | Nhánh bạn làm việc, trỏ tới một commit |
| `origin/main` | trong kho `phuc` | Nhánh theo dõi từ xa: ghi nhớ nhánh `main` của kho dùng chung ở lần trao đổi cuối |
| Nhánh `main` của kho `remote.git` | trong kho `remote.git` | Nhánh `main` thật bên kho dùng chung |

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | nhánh `main` trỏ `540a8a4` |
| `phuc` | nhánh `main` trỏ `540a8a4`; nhánh theo dõi từ xa `origin/main` cũng trỏ `540a8a4` |
| `an` | chưa có kho |

**Chỉ cần nhớ.** `origin/main` nằm trong kho riêng, ghi lại lần trao đổi cuối với kho dùng chung. `git status` chỉ so nhánh `main` với nó.

#### Bước 7. An tạo kho của mình bằng `git clone`

Gõ:

```bash
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
ls -A
git log --oneline
git branch -a
```

Bạn sẽ thấy:

```text
Cloning into 'an'...
done.
.git
.gitattributes
bindings.cpp
bitops.cpp
bitops.h
CMakeLists.txt
README.md
solver.cpp
solver.h
540a8a4 Khoi tao engine mau
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
```

**Đọc kết quả.**

- `cd ..` đưa bạn ra thư mục `bai21`, rồi `git clone remote.git an` tạo kho `an` giống cách ở Bước 2. Lần này kho dùng chung đã có commit, nên **không còn cảnh báo kho rỗng**, và việc ba, việc bốn của `git clone` thật sự làm việc: kho `an` có đủ 8 file của Phuc (cùng thư mục `.git`) và đúng commit `540a8a4`.
- Hai lệnh `git config` khai báo tên và email của An **chỉ cho kho này** (không dùng `--global`), nhờ đó hai thư mục `phuc` và `an` đóng vai hai người khác nhau trên một máy.
- Commit trong `an` có mã `540a8a4`, **cùng mã** với commit trong `phuc` và trong `remote.git`. Đây là cùng một commit được sao chép đi (Bước 5 đã giải thích vì sao).
- Kho `an` cũng tự lưu `origin` (giống Bước 3) và có nhánh theo dõi từ xa `origin/main`. Dòng thừa `remotes/origin/HEAD -> origin/main` ghi nhớ nhánh mặc định của kho dùng chung; bạn chưa cần quan tâm tới nó.

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | nhánh `main` trỏ `540a8a4` |
| `phuc` | nhánh `main` và `origin/main` trỏ `540a8a4` |
| `an` | 8 file; nhánh `main` và `origin/main` trỏ `540a8a4`; biết `origin` là `remote.git` |

**Chỉ cần nhớ.** Người thứ hai lấy dự án về bằng `git clone`, và nhận đúng commit của người thứ nhất.

#### Bước 8. Quan sát: hai kho không tự đồng bộ

Bước này cho bạn thấy trực tiếp điều ở Bước 4: kho này không tự biết kho kia có gì. Phuc commit thêm một lần; trong lúc đó bạn xem cả ba kho. Gõ:

```bash
cd ../phuc
echo "// ghi chu cua Phuc" >> solver.cpp
git commit -am "Phuc: them ghi chu"
git status
git log --oneline
git -C ../remote.git log --oneline
git -C ../an log --oneline
```

Bạn sẽ thấy (mã `4a9f12a` sẽ khác trên máy bạn):

```text
[main 4a9f12a] Phuc: them ghi chu
 1 file changed, 1 insertion(+)
On branch main
Your branch is ahead of 'origin/main' by 1 commit.
  (use "git push" to publish your local commits)

nothing to commit, working tree clean
4a9f12a Phuc: them ghi chu
540a8a4 Khoi tao engine mau
540a8a4 Khoi tao engine mau
540a8a4 Khoi tao engine mau
```

**Đọc kết quả.**

- Dòng `Your branch is ahead of 'origin/main' by 1 commit` nghĩa là nhánh `main` của `phuc` đi trước `origin/main` một commit, tức là bạn có một commit chưa đẩy. Đây là công dụng thực tế của `origin/main`: so nó với `main` để biết đã đẩy tới đâu.
- Ba nhóm dòng cuối là lịch sử của ba kho, theo thứ tự lệnh: `phuc` có hai commit; `remote.git` chỉ có một; `an` chỉ có một. Commit `4a9f12a` mới chỉ nằm trong `phuc`.

Bây giờ đẩy lên và xem lại:

```bash
git push
git status
git -C ../remote.git log --oneline
git -C ../an log --oneline
git -C ../an status
```

Bạn sẽ thấy:

```text
To D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git
   540a8a4..4a9f12a  main -> main
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
4a9f12a Phuc: them ghi chu
540a8a4 Khoi tao engine mau
540a8a4 Khoi tao engine mau
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

**Đọc kết quả.**

- Lần này `git push` trần (không có `origin main`) chạy được, vì `-u` ở Bước 5 đã ghi nhớ cặp nhánh.
- Dòng `540a8a4..4a9f12a  main -> main` nghĩa là nhánh `main` của kho dùng chung vừa dời từ `540a8a4` tới `4a9f12a`. Sau `push`, kho dùng chung có hai commit và `git status` của `phuc` lại báo `up to date`.
- Kho `an` **vẫn chỉ có một commit**, và `git status` của `an` vẫn báo `up to date`. Lý do: `an` chưa trao đổi gì với kho dùng chung kể từ khi `clone`, nên nhánh theo dõi từ xa `origin/main` của nó chưa đổi, và `git status` chỉ so với nó. Hai kho chỉ khớp nhau vào đúng lúc bạn chạy lệnh. Việc để `an` lấy commit mới về là Bài 22.

**Mỗi kho đang có gì.**

| Kho | Có gì |
| --- | --- |
| `remote.git` | nhánh `main` trỏ `4a9f12a` (hai commit) |
| `phuc` | nhánh `main` và `origin/main` trỏ `4a9f12a` |
| `an` | nhánh `main` và `origin/main` vẫn trỏ `540a8a4` (một commit) |

**Chỉ cần nhớ.** `push` đưa commit lên kho dùng chung; kho khác không biết cho tới khi chính nó trao đổi với kho dùng chung.

#### Bản đồ cả bài

Bảng dưới gom trạng thái ba kho sau từng bước (mỗi ô là commit mà nhánh `main` của kho đó đang trỏ tới; "không có" nghĩa là kho chưa có commit nào; "chưa có kho" nghĩa là thư mục chưa tạo). Mã `540a8a4` và `4a9f12a` là của lần mình chạy thử; mã trên máy bạn sẽ khác nhưng ý nghĩa từng ô không đổi.

| Sau bước | Việc làm | `remote.git` | `phuc` | `an` |
| --- | --- | --- | --- | --- |
| 1 | Tạo kho dùng chung | không có | chưa có kho | chưa có kho |
| 2 | Phuc `git clone` | không có | không có | chưa có kho |
| 3 | Xem `git remote -v` | không có | không có | chưa có kho |
| 4 | Phuc commit đầu tiên | không có | `540a8a4` | chưa có kho |
| 5 | Phuc `git push -u origin main` | `540a8a4` | `540a8a4` | chưa có kho |
| 6 | Đọc `git status` | `540a8a4` | `540a8a4` | chưa có kho |
| 7 | An `git clone` | `540a8a4` | `540a8a4` | `540a8a4` |
| 8 | Phuc commit thêm, rồi `push` | `4a9f12a` | `4a9f12a` | vẫn `540a8a4` |

#### Đọc khi thắc mắc

Phần này không nằm trong các bước. Hãy đọc mục nào bạn đang thắc mắc.

**A. Vì sao cùng một commit thì cùng mã?** Đứng trong thư mục `phuc` và gõ (thay `540a8a4` bằng mã commit đầu tiên trên máy bạn):

```bash
git cat-file -p 540a8a4
git cat-file commit 540a8a4 | git hash-object -t commit --stdin
git -C ../remote.git cat-file -p 540a8a4
```

Mình chạy thì thấy (mã `tree` và thời điểm sẽ khác trên máy bạn):

```text
tree 21c4f640e07de112626da1cc9aeffb1e9cc2c212
author Ten Cua Ban <email@cua.ban> 1791994233 +0700
committer Ten Cua Ban <email@cua.ban> 1791994233 +0700

Khoi tao engine mau
540a8a4ed0557f6f3978f2257ccce0dde56c772b
tree 21c4f640e07de112626da1cc9aeffb1e9cc2c212
author Ten Cua Ban <email@cua.ban> 1791994233 +0700
committer Ten Cua Ban <email@cua.ban> 1791994233 +0700

Khoi tao engine mau
```

Lệnh đầu in nội dung thô của commit: dòng `tree` là mã đại diện cho toàn bộ file, hai dòng `author` và `committer` có tên, email và thời điểm (số `1791994233` là số giây), cuối cùng là lời mô tả. Lệnh thứ hai đưa đúng khối nội dung đó cho lệnh tính mã của Git (`git hash-object`) và nhận về `540a8a4ed0557f6f...`, bắt đầu bằng đúng `540a8a4`; nghĩa là mã được tính từ nội dung. Lệnh thứ ba cho thấy nội dung commit trong kho dùng chung giống từng dòng với trong `phuc`, nên mã cũng giống. Mình cũng thử với hai kho độc lập, cùng file, cùng lời mô tả, cùng tác giả và cùng giờ: mã vẫn trùng; chỉ lệch một giây là mã khác. Vậy hai commit tạo riêng ở hai nơi, dù nhìn giống nhau, thường có mã khác nhau.

**B. Chữ `-u` làm gì, và nó có thật sự cần không?** `-u` ghi vào `.git/config` của kho `phuc` (file cấu hình riêng của kho đó) rằng nhánh `main` ứng với nhánh `main` của `origin`. Bạn xem bằng `cat .git/config`; đoạn liên quan là:

```text
[remote "origin"]
	url = D:/Sudoku final project graph theory/thuc-hanh-git/bai21/remote.git
	fetch = +refs/heads/*:refs/remotes/origin/*
[branch "main"]
	remote = origin
	merge = refs/heads/main
```

Đoạn `[remote "origin"]` là cặp tên và địa chỉ (Bước 3); dòng `fetch` bạn chưa cần đọc. Đoạn `[branch "main"]` là phần ghi nhớ cặp nhánh. Có đoạn này thì `git push` trần chạy được. Mình thử một kho tạo bằng `git init` rồi `git remote add origin ...` (cách bạn sẽ làm ở Bài 38), đẩy lần đầu không có `-u`, rồi gõ `git push` trần: Git báo `fatal: The current branch main has no upstream branch.` Với `-u` thì chạy được. Riêng ở Bài 21, vì kho `phuc` tạo bằng `git clone`, mình thấy đoạn `[branch "main"]` đã có sẵn ngay sau `clone`, nên `-u` ở đây không thật sự cần; bài vẫn dùng nó cho quen, vì Bài 38 cần.

**C. `git clone` thực chất tương đương những lệnh nào?** Nó gộp bốn việc: tạo thư mục kèm `.git`; ghi `origin` cùng địa chỉ; tải toàn bộ commit về; đưa file của commit mới nhất ra. Trong lần thử của mình, làm tay từng việc (tạo kho bằng `git init`, khai báo `origin` bằng `git remote add origin ...`, tải về, đưa file ra) cho cùng kết quả với `git clone`.

**D. Thí nghiệm: `git status` không hỏi kho dùng chung.** Đứng trong thư mục `phuc`, đổi tên thư mục kho dùng chung, chạy lệnh, và **đổi tên lại sau khi xong**:

```bash
mv ../remote.git ../remote_tam.git
git status
git log --oneline origin/main
git push
mv ../remote_tam.git ../remote.git
```

Mình thử như vậy thì `git status` vẫn in `Your branch is up to date with 'origin/main'`, `git log --oneline origin/main` vẫn in commit, còn `git push` báo lỗi `fatal: ... does not appear to be a git repository` (vì `push` thật sự phải đi tới kho dùng chung, mà nó không còn ở địa chỉ cũ). Lệnh `mv` cuối đặt lại tên để các bước sau không lỗi. Vậy chỉ `push`, `clone` và `fetch`/`pull` mới đi tới kho dùng chung; còn `git status`, `git log origin/main`, `git branch -a` chỉ đọc kho trên máy bạn.

**E. "Up to date" có đảm bảo khớp với kho dùng chung không?** Không; nó chỉ nghĩa là khớp với điều kho riêng đã ghi nhớ ở lần trao đổi cuối. Bước 8 đã cho thấy hiện tượng này với `an`. Trong một lần thử khác của mình, An đẩy một commit lên kho dùng chung khi `phuc` chưa trao đổi gì: `origin/main` trong `phuc` vẫn trỏ commit cũ (`dc47993`), nhánh `main` thật của kho dùng chung đã dời sang `116e026`, và `git status` trong `phuc` vẫn báo `up to date`. Cách cập nhật `origin/main` bằng `git fetch` nằm ở Bài 22.

#### Hiểu tới đâu là đủ

**Cần nắm** (nếu bạn trả lời được các ý này thì đã đủ để sang Bài 22 và Bài 23):

1. Kho dùng chung (kho trung tâm, `remote.git`) chỉ cất commit; Phuc và An mỗi người có một kho riêng (`phuc`, `an`). Mỗi kho có danh sách nhánh riêng, nên "nhánh `main` của kho `phuc`" và "nhánh `main` của kho `remote.git`" là hai nhánh khác nhau.
2. `git clone <nơi lấy> <thư mục>` tạo kho riêng bằng cách sao chép commit về và tự lưu `origin` (tên ngắn của địa chỉ kho nguồn).
3. `git push origin main` sao chép các commit của nhánh `main` sang kho nhận. Chữ `-u` chỉ giúp các lần sau gõ `git push` là đủ.
4. Cùng một commit ở mọi kho thì có cùng mã.
5. `origin/main` là nhánh theo dõi từ xa nằm trong kho riêng; `git status` chỉ so `main` với nó, không hỏi kho dùng chung.
6. Hai kho chỉ khớp nhau khi bạn chạy lệnh; commit mới của người này không tự tới kho của người kia.

**Chưa cần:**

- Nội dung đầy đủ của `.git/config`, dòng `fetch = +refs/heads/*:refs/remotes/origin/*`, dòng `remotes/origin/HEAD -> origin/main`.
- Cách Git tính mã commit và các lệnh `git cat-file`, `git hash-object` (chúng chỉ để bạn kiểm chứng ở mục A).
- Cách lấy commit mới của người khác về (`git fetch`, `git pull`): Bài 22.
- Chuyện `push` bị từ chối khi lịch sử đã rẽ: Bài 23.

**Tự kiểm tra.**

1. Vì sao ngay sau `git clone remote.git phuc` ở Bước 2, thư mục `phuc` chỉ có `.git`?

<details><summary>Xem đáp án</summary>

Vì lúc đó kho dùng chung `remote.git` rỗng, chưa có commit nào để sao chép và chưa có file nào để đưa ra. Git vẫn tạo `phuc` và ghi nhớ `origin`, nên mới có cảnh báo `cloned an empty repository`.

</details>

2. Ở cuối Bước 4, kho dùng chung có commit chưa? Làm sao kiểm tra mà không cần `cd` sang đó?

<details><summary>Xem đáp án</summary>

Chưa. `ls ../remote.git/refs/heads` không in gì. Sau `push` ở Bước 5, lệnh đó in `main`, và `git -C ../remote.git log --oneline` in commit `540a8a4`.

</details>

3. `origin` và `origin/main` khác nhau thế nào?

<details><summary>Xem đáp án</summary>

`origin` là tên ngắn của địa chỉ kho dùng chung, không trỏ tới commit. `origin/main` là nhánh theo dõi từ xa nằm trong kho riêng, trỏ tới commit mà nhánh `main` của kho dùng chung đứng ở lần trao đổi cuối.

</details>

4. Sau Bước 8, vì sao `git status` trong `an` vẫn báo `up to date` dù kho dùng chung đã có commit mới?

<details><summary>Xem đáp án</summary>

Vì `git status` chỉ so nhánh `main` của `an` với `origin/main` trong chính `an`, và `an` chưa trao đổi gì với kho dùng chung kể từ khi `clone`, nên `origin/main` của nó chưa cập nhật.

</details>

5. Mã commit `540a8a4` ở `remote.git`, `phuc` và `an` là một commit hay ba commit?

<details><summary>Xem đáp án</summary>

Là một commit duy nhất được sao chép sang các kho, nên cùng mã. Mã được tính từ nội dung commit, và sao chép giữ nguyên nội dung.

</details>

**Nếu gặp lỗi.**

- Nếu `git push` báo `rejected`, kho dùng chung đã có commit mà kho của bạn chưa có; ở bài này không xảy ra nếu bạn chạy theo đúng thứ tự trong thư mục `bai21` mới. Bài 23 giải thích cách xử lý.
- Nếu `cp -r ../../nguyen-lieu/. .` báo `No such file or directory`, bạn đang đứng sai thư mục. Hãy kiểm tra bằng `pwd`: kết quả phải kết thúc bằng `/thuc-hanh-git/bai21/phuc`.
- Nếu `git -C ../remote.git log --oneline` báo `does not have any commits yet`, bạn chưa chạy `git push -u origin main` ở Bước 5, hoặc đã đổi tên `remote.git` ở mục D mà quên đổi lại.
- Nếu muốn làm lại từ đầu: thoát ra thư mục `thuc-hanh-git`, xóa thư mục `bai21` bằng `rm -rf bai21` (xóa cả thư mục này, nên chỉ chạy khi bạn chắc đang ở `thuc-hanh-git`), rồi làm lại từ Chuẩn bị.

### Bài 22. Lấy thay đổi của người khác: fetch và pull

**Mục tiêu:** Phân biệt `fetch` (chỉ tải về) và `pull` (tải về rồi đưa vào nhánh).

**Thuật ngữ mới:** **`git fetch`** tải các commit mới từ kho từ xa về nhưng **không** thay đổi nhánh hay file của bạn. **`git pull`** là `git fetch` rồi gộp nhánh theo dõi từ xa vào nhánh hiện tại.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai22"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai22/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) 3daaebc] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai22/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** An sửa `README.md`, commit và đẩy lên.

```bash
cd an
echo "Ghi chu cua An" >> README.md
git commit -am "README: ghi chu cua An"
git push
```

Bạn sẽ thấy:

```text
[main 771f697] README: ghi chu cua An
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai22/remote.git
   3daaebc..771f697  main -> main
```

Kho trung tâm có thêm một commit mà thư mục `phuc` chưa biết.

**Bước 2.** Phuc chưa lấy gì về. Hãy xem Phuc có biết gì không.

```bash
cd ../phuc
git status
git log --oneline --all
```

Bạn sẽ thấy:

```text
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
3daaebc Khoi tao engine mau
```

Phuc vẫn thấy `up to date with 'origin/main'` và lịch sử chỉ có một commit. Git không tự hỏi kho từ xa; nó chỉ nhớ lần cuối bạn liên lạc.

**Bước 3.** Phuc `fetch`: tải thông tin mới về nhưng chưa đụng vào nhánh của mình.

```bash
git fetch
git status
git log --oneline --all
tail -n 2 README.md
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai22/remote
   3daaebc..771f697  main       -> origin/main
On branch main
Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
  (use "git pull" to update your local branch)

nothing to commit, working tree clean
771f697 README: ghi chu cua An
3daaebc Khoi tao engine mau
Du an mau de luyen tap Git.
Ham chinh: chon_o_it_ung_vien_nhat (chon o co it ung vien nhat).
```

Bây giờ `git status` báo `Your branch is behind 'origin/main' by 1 commit` (nhánh của bạn đứng sau 1 commit). `git log --all` hiện commit của An nằm ở `origin/main`, còn nhánh `main` của Phuc vẫn ở commit cũ. File `README.md` của Phuc **chưa** có dòng của An.

**Bước 4.** Phuc đưa thay đổi vào nhánh của mình bằng `pull`.

```bash
git pull
git log --oneline
tail -n 2 README.md
```

Bạn sẽ thấy:

```text
Updating 3daaebc..771f697
Fast-forward
 README.md | 1 +
 1 file changed, 1 insertion(+)
771f697 README: ghi chu cua An
3daaebc Khoi tao engine mau
Ham chinh: chon_o_it_ung_vien_nhat (chon o co it ung vien nhat).
Ghi chu cua An
```

Git in `Fast-forward`: nhánh `main` của Phuc chỉ cần dời lên cùng commit với `origin/main`, vì Phuc chưa có commit riêng nào. File `README.md` bây giờ có dòng của An.

**Tự kiểm tra.**

1. `git fetch` và `git pull` khác nhau ở chỗ nào?

<details><summary>Xem đáp án</summary>

`fetch` chỉ tải thông tin về và không đổi nhánh hay file của bạn. `pull` tải về rồi gộp vào nhánh hiện tại, nên thay đổi cả file.

</details>

2. Vì sao `git status` ở bước 2 vẫn nói nhánh của Phuc cập nhật?

<details><summary>Xem đáp án</summary>

Vì Git chỉ biết trạng thái kho từ xa vào lần liên lạc gần nhất. Cho tới khi bạn `fetch`, nó chưa biết An đã đẩy gì.

</details>

### Bài 23. Bị từ chối khi push, và cách xử lý

**Mục tiêu:** Hiểu vì sao `git push` bị từ chối, rồi gộp và đẩy lại.

**Thuật ngữ mới:** **Tiến thẳng** (fast-forward) khi push: kho từ xa chỉ nhận lần đẩy nếu commit nó đang giữ là tổ tiên của commit bạn đẩy lên, tức là lịch sử chỉ được nối dài, không được rẽ.

**Thời gian:** khoảng 15 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai23"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) a7015df] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** An và Phuc cùng bắt đầu từ một commit. An sửa `bitops.cpp`, commit và đẩy lên **trước**.

```bash
cd an
echo "// ghi chu cua An" >> bitops.cpp
git commit -am "bitops: ghi chu cua An"
git push
```

Bạn sẽ thấy:

```text
[main 467dd64] bitops: ghi chu cua An
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote.git
   a7015df..467dd64  main -> main
```

Kho trung tâm đã có commit của An.

**Bước 2.** Phuc sửa `solver.cpp` (một file khác), commit rồi thử đẩy.

```bash
cd ../phuc
echo "// ghi chu cua Phuc" >> solver.cpp
git commit -am "solver: ghi chu cua Phuc"
git push
```

Bạn sẽ thấy:

```text
[main 64fa1f0] solver: ghi chu cua Phuc
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to 'D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

Git từ chối: `! [rejected] main -> main (fetch first)`. Lý do là kho trung tâm đang giữ commit của An mà Phuc chưa có, nên commit mà kho giữ không phải tổ tiên của commit của Phuc. Nếu cho phép đẩy, commit của An sẽ bị mất.

**Bước 3.** Phuc lấy thông tin về và xem lịch sử đã rẽ ra sao.

```bash
git fetch
git log --oneline --graph --all
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote
   a7015df..467dd64  main       -> origin/main
* 64fa1f0 solver: ghi chu cua Phuc
| * 467dd64 bitops: ghi chu cua An
|/  
* a7015df Khoi tao engine mau
```

Hình vẽ cho thấy lịch sử rẽ thành hai nhánh từ commit khởi tạo: một là commit của Phuc, một là commit của An (`origin/main`).

**Bước 4.** Phuc gộp thay đổi của An vào nhánh của mình, rồi đẩy lại.

```bash
git merge origin/main -m "Gop thay doi cua An"
git push
git log --oneline --graph
```

Bạn sẽ thấy:

```text
Merge made by the 'ort' strategy.
 bitops.cpp | 1 +
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote.git
   467dd64..3205753  main -> main
*   3205753 Gop thay doi cua An
|\  
| * 467dd64 bitops: ghi chu cua An
* | 64fa1f0 solver: ghi chu cua Phuc
|/  
* a7015df Khoi tao engine mau
```

Hai người sửa hai file khác nhau nên Git tự gộp được (`Merge made by the 'ort' strategy`) và tạo một commit gộp. Lần `push` này được chấp nhận vì commit của An bây giờ nằm trong lịch sử của Phuc.

**Bước 5.** An lấy kết quả về để hai bên khớp nhau.

```bash
cd ../an
git pull
git log --oneline --graph
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai23/remote
   467dd64..3205753  main       -> origin/main
Updating 467dd64..3205753
Fast-forward
 solver.cpp | 1 +
 1 file changed, 1 insertion(+)
*   3205753 Gop thay doi cua An
|\  
| * 467dd64 bitops: ghi chu cua An
* | 64fa1f0 solver: ghi chu cua Phuc
|/  
* a7015df Khoi tao engine mau
```

Lần này `pull` của An là tiến thẳng (`Fast-forward`) vì An chưa có commit mới nào. Hai thư mục `phuc` và `an` giờ có cùng lịch sử.

**Tự kiểm tra.**

1. Quy trình khi `git push` bị từ chối vì `fetch first` là gì?

<details><summary>Xem đáp án</summary>

Lấy thay đổi của người kia về (`git fetch` rồi `git merge origin/main`, hoặc `git pull`), giải quyết xung đột nếu có, rồi đẩy lại.

</details>

2. Vì sao Git từ chối thay vì ghi đè?

<details><summary>Xem đáp án</summary>

Để không làm mất commit của người đẩy trước. Git chỉ nhận lần đẩy làm lịch sử dài thêm, không nhận lần đẩy làm lịch sử rẽ.

</details>

### Bài 24. Cùng sửa một file: khi nào Git tự gộp được

**Mục tiêu:** Thấy Git gộp theo từng đoạn dòng, và biết hai dòng liền kề đã được coi là chạm nhau.

**Thuật ngữ mới:** **Đoạn thay đổi** (hunk) là một cụm dòng liền nhau mà một commit đã sửa; Git gộp bằng cách so các đoạn thay đổi của hai bên với bản gốc.

**Thời gian:** khoảng 15 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai24"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) 6c633c7] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** Vòng 1: Phuc sửa **dòng 5**, An sửa **dòng 14** của cùng file `solver.cpp`. An đẩy trước.

```bash
cd an
sed -i 's|return vi_tri_tot_nhat;|return vi_tri_tot_nhat; // chi so o|' solver.cpp
git commit -am "An: dong 14"
git push
cd ../phuc
sed -i 's|int vi_tri_tot_nhat = 0;|int vi_tri_tot_nhat = -1;|' solver.cpp
git commit -am "Phuc: dong 5"
git fetch
git merge origin/main -m "Gop vong 1"
```

Bạn sẽ thấy:

```text
[main 5cde91c] An: dong 14
 1 file changed, 1 insertion(+), 1 deletion(-)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote.git
   6c633c7..5cde91c  main -> main
[main 7c7d998] Phuc: dong 5
 1 file changed, 1 insertion(+), 1 deletion(-)
From D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote
   6c633c7..5cde91c  main       -> origin/main
Auto-merging solver.cpp
Merge made by the 'ort' strategy.
 solver.cpp | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

Git gộp tự động (`Merge made by the 'ort' strategy`) dù hai người sửa cùng một file, vì hai đoạn thay đổi nằm ở hai chỗ cách xa nhau.

**Bước 2.** Xem cả hai thay đổi đều có trong file.

```bash
grep -n 'vi_tri_tot_nhat = -1\|chi so o' solver.cpp
```

Bạn sẽ thấy:

```text
5:    int vi_tri_tot_nhat = -1;
14:    return vi_tri_tot_nhat; // chi so o
```

Dòng 5 có `-1` của Phuc và dòng 14 có `// chi so o` của An.

**Bước 3.** Vòng 2: Phuc sửa **dòng 6** và An sửa **dòng 7**, hai dòng liền kề nhau. Phuc đẩy kết quả vòng 1 trước để cả hai cùng xuất phát từ một chỗ.

```bash
git push
cd ../an
git pull
sed -i 's|dem_ung_vien(tap_ung_vien\[0\])|dem_ung_vien(tap_ung_vien.front())|' solver.cpp
git commit -am "An: dong 6"
git push
cd ../phuc
sed -i 's|++i) {|i++) {|' solver.cpp
git commit -am "Phuc: dong 7"
git fetch
git merge origin/main -m "Gop vong 2"
```

Bạn sẽ thấy:

```text
To D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote.git
   5cde91c..5e92a2b  main -> main
From D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote
   5cde91c..5e92a2b  main       -> origin/main
Updating 5cde91c..5e92a2b
Fast-forward
 solver.cpp | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
[main ccb590b] An: dong 6
 1 file changed, 1 insertion(+), 1 deletion(-)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote.git
   5e92a2b..ccb590b  main -> main
[main 42ed2ee] Phuc: dong 7
 1 file changed, 1 insertion(+), 1 deletion(-)
From D:/Sudoku final project graph theory/thuc-hanh-git/bai24/remote
   5e92a2b..ccb590b  main       -> origin/main
Auto-merging solver.cpp
CONFLICT (content): Merge conflict in solver.cpp
Automatic merge failed; fix conflicts and then commit the result.
```

Lần này Git báo `CONFLICT (content): Merge conflict in solver.cpp`: hai dòng liền kề nhau đã bị coi là chạm nhau, dù chúng là hai dòng khác nhau.

**Bước 4.** Hủy lần gộp này (cách giải quyết xung đột đã học ở Bài 13).

```bash
git merge --abort
git status --short
git log --oneline -1
```

Bạn sẽ thấy:

```text
42ed2ee Phuc: dong 7
```

Mọi thứ quay về trước lúc gộp.

**Tự kiểm tra.**

1. Hai người sửa cùng file `solver.cpp` ở dòng 5 và dòng 14, vì sao Git không báo xung đột?

<details><summary>Xem đáp án</summary>

Vì Git gộp theo đoạn dòng, và hai đoạn không chạm nhau nên áp dụng được cả hai.

</details>

2. Làm sao giảm khả năng xung đột trong dự án?

<details><summary>Xem đáp án</summary>

Chia việc để mỗi người sửa file khác nhau khi có thể, và `git pull` thường xuyên để thay đổi của người khác tới sớm lúc còn nhỏ.

</details>

### Bài 25. Xung đột khi pull, và giải quyết

**Mục tiêu:** Gặp xung đột ngay khi `git pull`, giải quyết, rồi đẩy kết quả.

**Thời gian:** khoảng 20 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai25"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai25/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) 46031c8] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai25/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** An và Phuc sửa **cùng một dòng** (dòng 8 của `solver.cpp`) theo hai cách khác nhau. An đẩy trước.

```bash
cd an
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|const int so = dem_ung_vien(tap_ung_vien[i]);|' solver.cpp
git commit -am "An: dung const"
git push
cd ../phuc
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|int so = dem_ung_vien(tap_ung_vien.at(i));|' solver.cpp
git commit -am "Phuc: dung at(i)"
```

Bạn sẽ thấy:

```text
[main 88b3862] An: dung const
 1 file changed, 1 insertion(+), 1 deletion(-)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai25/remote.git
   46031c8..88b3862  main -> main
[main bc4ddcc] Phuc: dung at(i)
 1 file changed, 1 insertion(+), 1 deletion(-)
```

Phuc đã có commit riêng chưa đẩy, và kho trung tâm có commit của An.

**Bước 2.** Phuc chạy `git pull`.

```bash
git pull
git status
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai25/remote
   46031c8..88b3862  main       -> origin/main
Auto-merging solver.cpp
CONFLICT (content): Merge conflict in solver.cpp
Automatic merge failed; fix conflicts and then commit the result.
On branch main
Your branch and 'origin/main' have diverged,
and have 1 and 1 different commits each, respectively.
  (use "git pull" if you want to integrate the remote branch with yours)

You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   solver.cpp

no changes added to commit (use "git add" and/or "git commit -a")
```

`git pull` là `fetch` rồi gộp nên nó dừng với `CONFLICT (content): Merge conflict in solver.cpp`. Git ghi cả hai phiên bản vào file để bạn quyết.

**Bước 3.** Xem đoạn tranh chấp trong file.

```bash
sed -n '7,15p' solver.cpp
```

Bạn sẽ thấy:

```text
    for (int i = 1; i < static_cast<int>(tap_ung_vien.size()); ++i) {
<<<<<<< HEAD
        int so = dem_ung_vien(tap_ung_vien.at(i));
=======
        const int so = dem_ung_vien(tap_ung_vien[i]);
>>>>>>> 88b38628b209563022671e11b6cd013d009b47f6
        if (so < so_it_nhat) {
            so_it_nhat = so;
            vi_tri_tot_nhat = i;
```

Phần giữa `<<<<<<< HEAD` và `=======` là phiên bản của **Phuc** (nhánh bạn đang đứng). Phần giữa `=======` và `>>>>>>>` là phiên bản của **An** đến từ kho trung tâm.

**Bước 4.** Giải quyết bằng cách giữ cả hai ý (dòng cuối cùng là `        const int so = dem_ung_vien(tap_ung_vien.at(i));`) và xóa ba dòng dấu hiệu. Cách đúng tinh thần là mở file `D:\Sudoku final project graph theory\thuc-hanh-git\bai25\phuc\solver.cpp` bằng VS Code và sửa tay; cách nhanh là lệnh `sed` dưới đây.

```bash
sed -i '/^<<<<<<< /,/^>>>>>>> /c\        const int so = dem_ung_vien(tap_ung_vien.at(i));' solver.cpp
grep -c '<<<<<<<' solver.cpp
git add solver.cpp
git commit -m "Giai quyet xung dot: giu at(i) va const"
git push
git log --oneline --graph
```

Bạn sẽ thấy:

```text
0
[main 16ef379] Giai quyet xung dot: giu at(i) va const
To D:/Sudoku final project graph theory/thuc-hanh-git/bai25/remote.git
   88b3862..16ef379  main -> main
*   16ef379 Giai quyet xung dot: giu at(i) va const
|\  
| * 88b3862 An: dung const
* | bc4ddcc Phuc: dung at(i)
|/  
* 46031c8 Khoi tao engine mau
```

Số `0` là số dấu hiệu xung đột còn lại. Sau `add` và `commit`, lần `push` được chấp nhận và lịch sử cho thấy hai nhánh nhập lại.

**Bước 5.** An lấy kết quả về để hai bên khớp nhau.

```bash
cd ../an
git pull
sed -n '8p' solver.cpp
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai25/remote
   88b3862..16ef379  main       -> origin/main
Updating 88b3862..16ef379
Fast-forward
 solver.cpp | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
        const int so = dem_ung_vien(tap_ung_vien.at(i));
```

An thấy dòng 8 là phiên bản đã được Phuc gộp.

**Tự kiểm tra.**

1. `git pull` gặp xung đột thì Git dừng ở trạng thái nào?

<details><summary>Xem đáp án</summary>

Ở trạng thái đang gộp dở (`You have unmerged paths`). Bạn sửa file, `git add`, `git commit`, hoặc hủy bằng `git merge --abort`.

</details>

2. Sau khi giải quyết xung đột, vì sao phải `git push`?

<details><summary>Xem đáp án</summary>

Vì commit gộp mới chỉ nằm trên máy của Phuc. Muốn An và mọi người khác thấy nó, phải đẩy lên kho trung tâm.

</details>

### Bài 26. Pull bằng rebase: lịch sử thẳng

**Mục tiêu:** Dùng `git pull --rebase` để không tạo commit gộp, và thấy mã commit của mình đổi.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai26"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai26/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) d6431ef] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai26/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** An sửa `bitops.cpp` rồi đẩy; Phuc sửa `solver.cpp` và commit (chưa đẩy). Ghi lại mã commit của Phuc.

```bash
cd an
echo "// ghi chu cua An" >> bitops.cpp
git commit -am "bitops: ghi chu cua An"
git push
cd ../phuc
echo "// ghi chu cua Phuc" >> solver.cpp
git commit -am "solver: ghi chu cua Phuc"
git rev-parse --short HEAD
```

Bạn sẽ thấy:

```text
[main cce1263] bitops: ghi chu cua An
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai26/remote.git
   d6431ef..cce1263  main -> main
[main ff1c4e7] solver: ghi chu cua Phuc
 1 file changed, 1 insertion(+)
ff1c4e7
```

Mã in ra là mã commit của Phuc **trước** khi rebase. Hãy nhớ nó.

**Bước 2.** Phuc lấy về bằng `rebase`: Git đặt commit của Phuc lên **sau** commit của An.

```bash
git pull --rebase
git rev-parse --short HEAD
git log --oneline --graph --all
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai26/remote
   d6431ef..cce1263  main       -> origin/main
Rebasing (1/1)Successfully rebased and updated refs/heads/main.
1eec028
* 1eec028 solver: ghi chu cua Phuc
* cce1263 bitops: ghi chu cua An
* d6431ef Khoi tao engine mau
```

Git in `Successfully rebased and updated refs/heads/main`. Lịch sử là **một đường thẳng** và không có commit gộp. Mã commit của Phuc **đã đổi** so với bước 1, dù nội dung thay đổi như cũ: mã được tính cả từ commit cha, mà cha của nó bây giờ là commit của An.

**Bước 3.** Đẩy lên.

```bash
git push
git status
```

Bạn sẽ thấy:

```text
To D:/Sudoku final project graph theory/thuc-hanh-git/bai26/remote.git
   cce1263..1eec028  main -> main
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

`push` được chấp nhận vì lịch sử là đường thẳng nối dài từ commit của An.

**Tự kiểm tra.**

1. Khác biệt giữa `git pull` và `git pull --rebase` trong lịch sử là gì?

<details><summary>Xem đáp án</summary>

`git pull` (khi lịch sử rẽ) tạo một commit gộp, còn `git pull --rebase` phát lại commit của bạn lên sau commit của người kia, cho lịch sử thẳng và mã commit của bạn đổi.

</details>

2. Khi nào không nên rebase?

<details><summary>Xem đáp án</summary>

Khi commit đã được đẩy lên và người khác có thể đã lấy về. Khi đó dùng gộp bình thường (Bài 23).

</details>

### Bài 27. Nhánh tính năng trên kho từ xa, và dọn dẹp

**Mục tiêu:** Làm một việc trên nhánh riêng, đẩy nhánh đó lên, để người khác xem, gộp vào `main` rồi xóa nhánh.

**Thuật ngữ mới:** **`--prune`** làm `git fetch` xóa luôn các nhánh theo dõi từ xa mà kho từ xa đã xóa.

**Thời gian:** khoảng 20 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai27"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai27/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) 0132b03] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai27/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** Phuc làm việc trên nhánh riêng và đẩy nhánh đó lên kho từ xa.

```bash
cd phuc
git switch -c phuc/them-ghi-chu
echo "Ghi chu moi" >> README.md
git commit -am "README: ghi chu moi"
git push -u origin phuc/them-ghi-chu
```

Bạn sẽ thấy:

```text
Switched to a new branch 'phuc/them-ghi-chu'
[phuc/them-ghi-chu 9905338] README: ghi chu moi
 1 file changed, 1 insertion(+)
branch 'phuc/them-ghi-chu' set up to track 'origin/phuc/them-ghi-chu'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai27/remote.git
 * [new branch]      phuc/them-ghi-chu -> phuc/them-ghi-chu
```

Git in `* [new branch] phuc/them-ghi-chu -> phuc/them-ghi-chu`. Trên GitHub, đây là lúc bạn có thể mở pull request cho nhánh này.

**Bước 2.** An lấy nhánh đó về để xem.

```bash
cd ../an
git fetch
git branch -a
git switch phuc/them-ghi-chu
git log --oneline
git diff main --stat
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai27/remote
 * [new branch]      phuc/them-ghi-chu -> origin/phuc/them-ghi-chu
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
  remotes/origin/phuc/them-ghi-chu
branch 'phuc/them-ghi-chu' set up to track 'origin/phuc/them-ghi-chu'.
Switched to a new branch 'phuc/them-ghi-chu'
9905338 README: ghi chu moi
0132b03 Khoi tao engine mau
 README.md | 1 +
 1 file changed, 1 insertion(+)
```

Sau `fetch`, An thấy `remotes/origin/phuc/them-ghi-chu`. `git switch phuc/them-ghi-chu` tự tạo nhánh ở máy theo nhánh từ xa. `git diff main --stat` cho An thấy nhánh này khác `main` ở đâu: đây chính là điều mà trang pull request hiển thị.

**Bước 3.** Phuc gộp nhánh vào `main` và đẩy. Tham số `--no-ff` luôn tạo commit gộp, kể cả khi có thể tiến thẳng, để lịch sử ghi lại rằng có một nhánh đã được gộp.

```bash
cd ../phuc
git switch main
git merge --no-ff phuc/them-ghi-chu -m "Gop nhanh phuc/them-ghi-chu"
git push
git log --oneline --graph
```

Bạn sẽ thấy:

```text
Your branch is up to date with 'origin/main'.
Switched to branch 'main'
Merge made by the 'ort' strategy.
 README.md | 1 +
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai27/remote.git
   0132b03..ecbcbc3  main -> main
*   ecbcbc3 Gop nhanh phuc/them-ghi-chu
|\  
| * 9905338 README: ghi chu moi
|/  
* 0132b03 Khoi tao engine mau
```

Trên GitHub, bước này tương ứng với việc bấm nút gộp pull request.

**Bước 4.** Dọn dẹp: xóa nhánh ở máy và trên kho từ xa.

```bash
git branch -d phuc/them-ghi-chu
git push origin --delete phuc/them-ghi-chu
git branch -a
```

Bạn sẽ thấy:

```text
Deleted branch phuc/them-ghi-chu (was 9905338).
To D:/Sudoku final project graph theory/thuc-hanh-git/bai27/remote.git
 - [deleted]         phuc/them-ghi-chu
* main
  remotes/origin/main
```

Nhánh `phuc/them-ghi-chu` biến mất ở cả máy lẫn `origin`. Các commit của nó vẫn nằm trong `main`.

**Bước 5.** An cũng dọn nhánh của mình. Trước hết An thử xóa nhánh ngay khi mới `fetch`, chưa `pull`.

```bash
cd ../an
git switch main
git fetch --prune
git branch -a
git branch -d phuc/them-ghi-chu
```

Bạn sẽ thấy:

```text
Your branch is up to date with 'origin/main'.
Switched to branch 'main'
From D:/Sudoku final project graph theory/thuc-hanh-git/bai27/remote
 - [deleted]         (none)     -> origin/phuc/them-ghi-chu
   0132b03..ecbcbc3  main       -> origin/main
* main
  phuc/them-ghi-chu
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
error: the branch 'phuc/them-ghi-chu' is not fully merged
hint: If you are sure you want to delete it, run 'git branch -D phuc/them-ghi-chu'
hint: Disable this message with "git config set advice.forceDeleteBranch false"
```

Tham số `--prune` xóa `remotes/origin/phuc/them-ghi-chu` vì nó không còn trên kho từ xa. Nhưng `git branch -d` **từ chối** với `the branch 'phuc/them-ghi-chu' is not fully merged`. Lý do là nhánh `main` ở máy An vẫn chưa có lần gộp của Phuc (An mới `fetch`, chưa `pull`), nên theo mắt Git, các commit của nhánh này chưa nằm trong `main` của An.

**Bước 6.** An lấy `main` mới về rồi xóa nhánh.

```bash
git pull
git branch -d phuc/them-ghi-chu
git branch -a
```

Bạn sẽ thấy:

```text
Updating 0132b03..ecbcbc3
Fast-forward
 README.md | 1 +
 1 file changed, 1 insertion(+)
Deleted branch phuc/them-ghi-chu (was 9905338).
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
```

Sau `git pull`, `main` của An đã có lần gộp, nên `git branch -d` chạy được. Bài học: muốn xóa nhánh đã gộp, hãy `pull` `main` trước.

**Tự kiểm tra.**

1. Trên GitHub, bước nào trong bài này tương ứng với 'mở pull request' và 'bấm gộp'?

<details><summary>Xem đáp án</summary>

Bước 1 (đẩy nhánh) là lúc có thể mở pull request, bước 2 là lúc người khác xem nhánh, và bước 3 tương ứng với việc bấm nút gộp.

</details>

### Bài 28. Đẩy ép an toàn: --force-with-lease

**Mục tiêu:** Hiểu vì sao rebase nhánh đã đẩy cần đẩy ép, và vì sao nên dùng `--force-with-lease`.

**Thuật ngữ mới:** **Đẩy ép** (force push) là đẩy lên và ghi đè lịch sử đang có trên kho từ xa. **`--force-with-lease`** chỉ đẩy ép nếu nhánh trên kho từ xa vẫn đúng như lần cuối bạn thấy.

**Thời gian:** khoảng 15 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai28"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) 4a19b80] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** Phuc tạo nhánh `tinh-nang` và đẩy lên. Sau đó `main` có thêm một commit khác.

```bash
cd phuc
git switch -c tinh-nang
echo "// t1" >> bitops.cpp
git commit -am "tinh-nang: t1"
git push -u origin tinh-nang
git switch main
echo "// m1" >> solver.cpp
git commit -am "main: m1"
git push
git log --oneline --graph --all
```

Bạn sẽ thấy:

```text
Switched to a new branch 'tinh-nang'
[tinh-nang 2f6c4ab] tinh-nang: t1
 1 file changed, 1 insertion(+)
branch 'tinh-nang' set up to track 'origin/tinh-nang'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git
 * [new branch]      tinh-nang -> tinh-nang
Your branch is up to date with 'origin/main'.
Switched to branch 'main'
[main dc7d388] main: m1
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git
   4a19b80..dc7d388  main -> main
* dc7d388 main: m1
| * 2f6c4ab tinh-nang: t1
|/  
* 4a19b80 Khoi tao engine mau
```

Hai nhánh đã rẽ nhau. Phuc muốn đặt `tinh-nang` lên sau commit mới của `main`.

**Bước 2.** Phuc rebase `tinh-nang` rồi thử đẩy.

```bash
git switch tinh-nang
git rebase main
git push
```

Bạn sẽ thấy:

```text
Your branch is up to date with 'origin/tinh-nang'.
Switched to branch 'tinh-nang'
Rebasing (1/1)Successfully rebased and updated refs/heads/tinh-nang.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git
 ! [rejected]        tinh-nang -> tinh-nang (non-fast-forward)
error: failed to push some refs to 'D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git'
hint: Updates were rejected because the tip of your current branch is behind
hint: its remote counterpart. If you want to integrate the remote changes,
hint: use 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

Sau rebase, commit `tinh-nang: t1` có mã mới, nên commit đang nằm trên kho từ xa không còn là tổ tiên của nó. Git từ chối với `! [rejected] tinh-nang -> tinh-nang (non-fast-forward)`.

**Bước 3.** Đẩy ép an toàn.

```bash
git push --force-with-lease
git log --oneline --graph --all
```

Bạn sẽ thấy:

```text
To D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git
 + 2f6c4ab...1f055fb tinh-nang -> tinh-nang (forced update)
* 1f055fb tinh-nang: t1
* dc7d388 main: m1
* 4a19b80 Khoi tao engine mau
```

Git in `+ ...  tinh-nang -> tinh-nang (forced update)`. Kho từ xa bị ghi đè bằng lịch sử mới. Cờ `--force-with-lease` cho phép vì nhánh từ xa vẫn đúng như Phuc đã thấy.

**Bước 4.** Bây giờ mô phỏng điều nguy hiểm: An đẩy thêm một commit lên `tinh-nang` mà Phuc chưa thấy, rồi Phuc sửa commit của mình và thử đẩy ép lần nữa.

```bash
cd ../an
git fetch
git switch tinh-nang
echo "// an" >> bitops.cpp
git commit -am "tinh-nang: commit cua An"
git push
cd ../phuc
git commit --amend -m "tinh-nang: t1 (sua)"
git push --force-with-lease
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote
   4a19b80..dc7d388  main       -> origin/main
 * [new branch]      tinh-nang  -> origin/tinh-nang
branch 'tinh-nang' set up to track 'origin/tinh-nang'.
Switched to a new branch 'tinh-nang'
[tinh-nang 6ad9c6a] tinh-nang: commit cua An
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git
   1f055fb..6ad9c6a  tinh-nang -> tinh-nang
[tinh-nang 5820645] tinh-nang: t1 (sua)
 Date: Mon Oct 12 20:10:01 2026 +0700
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git
 ! [rejected]        tinh-nang -> tinh-nang (stale info)
error: failed to push some refs to 'D:/Sudoku final project graph theory/thuc-hanh-git/bai28/remote.git'
```

Lần này `--force-with-lease` **từ chối** (`stale info`), vì nhánh từ xa đã có commit của An mà Phuc chưa thấy. Nếu Phuc dùng `--force` thuần, commit của An sẽ bị xóa mà không ai cảnh báo.

**Tự kiểm tra.**

1. Vì sao nên dùng `--force-with-lease` thay cho `--force`?

<details><summary>Xem đáp án</summary>

Vì `--force-with-lease` kiểm tra nhánh từ xa chưa có gì mới mà bạn chưa thấy. `--force` thuần ghi đè bất kể, nên có thể xóa mất commit của người khác.

</details>

2. Khi nào cần đẩy ép?

<details><summary>Xem đáp án</summary>

Khi bạn đã viết lại lịch sử của một nhánh đã đẩy (rebase hoặc amend). Chỉ làm với nhánh riêng của bạn.

</details>

### Bài 29. Gộp sạch nhưng hỏng build

**Mục tiêu:** Thấy Git gộp không báo lỗi nhưng mã không còn biên dịch được, và vì sao cần build sau mỗi lần gộp.

**Thời gian:** khoảng 15 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai29"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai29/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) 58b494b] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai29/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** Phuc đổi tên hàm `dem_ung_vien` thành `dem_so_bit` ở mọi nơi đang dùng nó. Phuc chưa đẩy.

```bash
cd phuc
sed -i 's/dem_ung_vien/dem_so_bit/g' bitops.h bitops.cpp solver.cpp bindings.cpp
git commit -am "Doi ten dem_ung_vien thanh dem_so_bit"
```

Bạn sẽ thấy:

```text
[main f64d2aa] Doi ten dem_ung_vien thanh dem_so_bit
 4 files changed, 5 insertions(+), 5 deletions(-)
```

Phuc đã sửa bốn file.

**Bước 2.** An thêm một file **mới** `kiem_tra.cpp` có gọi `dem_ung_vien` (tên cũ, vì An chưa biết Phuc đổi tên), rồi đẩy lên.

```bash
cd ../an
cat > kiem_tra.cpp << 'EOF'
#include "bitops.h"

int tong_hai_o(std::uint32_t a, std::uint32_t b) { return dem_ung_vien(a) + dem_ung_vien(b); }
EOF
git add kiem_tra.cpp
git commit -m "Them kiem_tra.cpp"
git push
```

Bạn sẽ thấy:

```text
[main ec8f690] Them kiem_tra.cpp
 1 file changed, 3 insertions(+)
 create mode 100644 kiem_tra.cpp
To D:/Sudoku final project graph theory/thuc-hanh-git/bai29/remote.git
   58b494b..ec8f690  main -> main
```

Kho trung tâm giờ có file `kiem_tra.cpp` dùng tên cũ.

**Bước 3.** Phuc gộp thay đổi của An.

```bash
cd ../phuc
git fetch
git merge origin/main -m "Gop kiem_tra.cpp"
git status --short
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai29/remote
   58b494b..ec8f690  main       -> origin/main
Merge made by the 'ort' strategy.
 kiem_tra.cpp | 3 +++
 1 file changed, 3 insertions(+)
 create mode 100644 kiem_tra.cpp
```

Git gộp **không báo xung đột** (`Merge made by the 'ort' strategy`, `create mode 100644 kiem_tra.cpp`) và `git status` sạch. Hai bên sửa các file khác nhau nên Git thấy không có gì chạm nhau.

**Bước 4.** Biên dịch thử để kiểm tra mã còn đúng không. Tham số `-fsyntax-only` chỉ kiểm tra cú pháp, không tạo file.

```bash
g++ -std=c++20 -fsyntax-only kiem_tra.cpp
```

Bạn sẽ thấy:

```text
kiem_tra.cpp: In function 'int tong_hai_o(uint32_t, uint32_t)':
kiem_tra.cpp:3:59: error: 'dem_ung_vien' was not declared in this scope
    3 | int tong_hai_o(std::uint32_t a, std::uint32_t b) { return dem_ung_vien(a) + dem_ung_vien(b); }
      |                                                           ^~~~~~~~~~~~
```

Trình biên dịch báo `error: 'dem_ung_vien' was not declared in this scope`. Tên `dem_ung_vien` không còn tồn tại, trong khi `kiem_tra.cpp` vẫn gọi nó. Git gộp theo dòng chữ và **không hiểu mã**, nên không thể phát hiện lỗi này.

**Bước 5.** Sửa lỗi, kiểm tra lại, rồi commit.

```bash
sed -i 's/dem_ung_vien/dem_so_bit/g' kiem_tra.cpp
g++ -std=c++20 -fsyntax-only kiem_tra.cpp && echo 'bien dich duoc'
git commit -am "Sua kiem_tra.cpp theo ten moi"
git push
```

Bạn sẽ thấy:

```text
bien dich duoc
[main e75ca63] Sua kiem_tra.cpp theo ten moi
 1 file changed, 1 insertion(+), 1 deletion(-)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai29/remote.git
   ec8f690..e75ca63  main -> main
```

Sau khi sửa, lệnh biên dịch không báo lỗi và in `bien dich duoc`.

**Tự kiểm tra.**

1. Vì sao gộp không báo xung đột mà mã vẫn hỏng?

<details><summary>Xem đáp án</summary>

Git chỉ so sánh các dòng chữ, không hiểu ý nghĩa mã. Hai bên sửa những chỗ không chạm nhau nên gộp được, nhưng ý nghĩa của hai thay đổi lại mâu thuẫn.

</details>

2. Việc nào bạn nên làm sau mỗi lần gộp?

<details><summary>Xem đáp án</summary>

Build lại và chạy kiểm tra. Đây cũng là lý do để dùng pull request có người xem xét và kiểm tra tự động (xem phần GitHub Actions).

</details>

**Nếu gặp lỗi.**

- Nếu lệnh `g++` báo không tìm thấy, `g++` của MSYS2 chưa có trong PATH của Git Bash. Thử mở lại Git Bash từ VS Code, hoặc kiểm tra bằng `which g++`.

### Bài 30. Mình đi trước hay đứng sau bao nhiêu commit

**Mục tiêu:** So sánh nhánh của mình với kho từ xa bằng nhiều cách.

**Thuật ngữ mới:** **`A..B`** là cách viết nghĩa là 'các commit có trong B mà không có trong A'.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Bài này cần hai người. Bạn đóng vai **Phuc** (thư mục `phuc`) và **An** (thư mục `an`), cùng làm việc qua một kho trung tâm `remote.git` đặt ngay trên ổ đĩa. Khối lệnh dưới tạo cả ba thư mục; hãy chạy nguyên khối từ trên xuống dưới.

```bash
TH="/d/Sudoku final project graph theory/thuc-hanh-git"
B="bai30"
cd "$TH"
mkdir "$B"
cd "$B"
git init --bare -b main remote.git
git clone remote.git phuc
cd phuc
cp -r "$TH"/nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
git push -u origin main
cd ..
git clone remote.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
cd ..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai30/remote.git/
Cloning into 'phuc'...
warning: You appear to have cloned an empty repository.
done.
[main (root-commit) 5aad550] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
branch 'main' set up to track 'origin/main'.
To D:/Sudoku final project graph theory/thuc-hanh-git/bai30/remote.git
 * [new branch]      main -> main
Cloning into 'an'...
done.
```

**Bước 1.** Phuc tạo hai commit chưa đẩy. An tạo một commit và đẩy.

```bash
cd phuc
echo "// p1" >> solver.cpp
git commit -am "Phuc: p1"
echo "// p2" >> solver.cpp
git commit -am "Phuc: p2"
cd ../an
echo "// a1" >> bitops.cpp
git commit -am "An: a1"
git push
cd ../phuc
```

Bạn sẽ thấy:

```text
[main 88687ff] Phuc: p1
 1 file changed, 1 insertion(+)
[main 17df813] Phuc: p2
 1 file changed, 1 insertion(+)
[main 0244206] An: a1
 1 file changed, 1 insertion(+)
To D:/Sudoku final project graph theory/thuc-hanh-git/bai30/remote.git
   5aad550..0244206  main -> main
```

Phuc đang có hai commit mà kho từ xa chưa có.

**Bước 2.** Trước khi `fetch`: Git chưa biết gì về commit của An.

```bash
git status
```

Bạn sẽ thấy:

```text
On branch main
Your branch is ahead of 'origin/main' by 2 commits.
  (use "git push" to publish your local commits)

nothing to commit, working tree clean
```

Git báo `Your branch is ahead of 'origin/main' by 2 commits` (đi trước 2 commit). Nó chưa biết đến commit của An.

**Bước 3.** Sau khi `fetch`: Git biết cả hai phía.

```bash
git fetch
git status
```

Bạn sẽ thấy:

```text
From D:/Sudoku final project graph theory/thuc-hanh-git/bai30/remote
   5aad550..0244206  main       -> origin/main
On branch main
Your branch and 'origin/main' have diverged,
and have 2 and 1 different commits each, respectively.
  (use "git pull" if you want to integrate the remote branch with yours)

nothing to commit, working tree clean
```

Bây giờ Git báo `have diverged, and have 2 and 1 different commits each`: lịch sử đã rẽ, Phuc có 2 commit riêng và kho từ xa có 1 commit riêng.

**Bước 4.** Xem chính xác từng bên có gì mà bên kia chưa có.

```bash
git log --oneline origin/main..HEAD
git log --oneline HEAD..origin/main
git branch -vv
```

Bạn sẽ thấy:

```text
17df813 Phuc: p2
88687ff Phuc: p1
0244206 An: a1
* main 17df813 [origin/main: ahead 2, behind 1] Phuc: p2
```

Lệnh đầu liệt kê commit **của Phuc mà kho từ xa chưa có** (hai commit). Lệnh thứ hai liệt kê commit **của kho từ xa mà Phuc chưa có** (một commit của An). `git branch -vv` hiện mỗi nhánh gắn với nhánh từ xa nào và đang đi trước hay đứng sau bao nhiêu commit.

**Bước 5.** Xem sự khác biệt về file giữa hai phía.

```bash
git diff --stat HEAD origin/main
```

Bạn sẽ thấy:

```text
 bitops.cpp | 1 +
 solver.cpp | 2 --
 2 files changed, 1 insertion(+), 2 deletions(-)
```

Lệnh in file nào khác nhau giữa hai phía.

**Tự kiểm tra.**

1. Làm sao biết commit nào của mình chưa được đẩy lên?

<details><summary>Xem đáp án</summary>

`git log --oneline origin/main..HEAD`.

</details>

---

## Phần C: các cái bẫy gặp trong dự án này (Bài 31 đến 37)

Mỗi bài trong phần này tái hiện một tình huống thật mà dự án của bạn có thể gặp: lỡ commit thư mục `build/`, thư mục `reference/` có kho Git riêng, file `data.zip` lớn, kiểu xuống dòng của Windows, lỡ commit lên `main`, và dùng VS Code cùng với Git Bash.

### Bài 31. Lỡ commit thư mục build/ rồi mới tạo .gitignore

**Mục tiêu:** Gỡ khỏi kho một thư mục đã lỡ theo dõi mà không xóa nó trên đĩa.

**Thuật ngữ mới:** **`git rm --cached`** bỏ một file khỏi sự theo dõi của Git nhưng giữ nguyên file trên đĩa.

**Thời gian:** khoảng 10 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai31
cd bai31
git init -b main
cp -r ../nguyen-lieu/. .
mkdir build
echo "gia lap file pyd" > build/sudoku_engine.cp313-win_amd64.pyd
git add -A
git commit -m "Lan dau (lo them ca build)"
git ls-files
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai31/.git/
[main (root-commit) 25af682] Lan dau (lo them ca build)
 9 files changed, 61 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 build/sudoku_engine.cp313-win_amd64.pyd
 create mode 100644 solver.cpp
 create mode 100644 solver.h
.gitattributes
CMakeLists.txt
README.md
bindings.cpp
bitops.cpp
bitops.h
build/sudoku_engine.cp313-win_amd64.pyd
solver.cpp
solver.h
```

**Bước 1.** Bạn đã lỡ commit thư mục `build/`. Tạo `.gitignore` rồi xem Git có tự bỏ qua nó không.

```bash
printf 'build/\n__pycache__/\n*.pyd\n*.obj\n' > .gitignore
git status --short
echo "them mot dong" >> build/sudoku_engine.cp313-win_amd64.pyd
git status --short
```

Bạn sẽ thấy:

```text
?? .gitignore
 M build/sudoku_engine.cp313-win_amd64.pyd
?? .gitignore
```

Lần `status` đầu chỉ có `.gitignore` là file mới. Nhưng sau khi sửa file trong `build/`, `git status` vẫn báo dòng `M build/sudoku_engine.cp313-win_amd64.pyd` (chữ `M` nằm ở cột thứ hai): Git **vẫn theo dõi** file này, vì `.gitignore` chỉ áp dụng cho file chưa được theo dõi.

**Bước 2.** Gỡ `build/` khỏi sự theo dõi (không xóa trên đĩa), rồi commit.

```bash
git rm -r --cached build
git commit -am "Bo build/ khoi Git"
git add .gitignore
git commit -m "Them .gitignore"
git ls-files
git status --short
ls build
```

Bạn sẽ thấy:

```text
rm 'build/sudoku_engine.cp313-win_amd64.pyd'
[main 21218ce] Bo build/ khoi Git
 1 file changed, 1 deletion(-)
 delete mode 100644 build/sudoku_engine.cp313-win_amd64.pyd
[main 2c89fce] Them .gitignore
 1 file changed, 4 insertions(+)
 create mode 100644 .gitignore
.gitattributes
.gitignore
CMakeLists.txt
README.md
bindings.cpp
bitops.cpp
bitops.h
solver.cpp
solver.h
sudoku_engine.cp313-win_amd64.pyd
```

Bây giờ `git ls-files` không còn file nào trong `build/`, `git status` sạch, và `ls build` vẫn thấy file trên đĩa. Tuy nhiên file đó **vẫn nằm trong các commit cũ** (xem Bài 33 về điều này).

**Tự kiểm tra.**

1. Vì sao thêm `.gitignore` sau khi đã commit thì chưa đủ?

<details><summary>Xem đáp án</summary>

Vì `.gitignore` chỉ có tác dụng với file chưa được theo dõi. File đã được theo dõi phải được gỡ bằng `git rm --cached`.

</details>

### Bài 32. Kho Git nằm trong kho Git (như thư mục reference/)

**Mục tiêu:** Thấy điều gì xảy ra khi `git add` một thư mục có `.git` riêng, và cách xử lý.

**Thuật ngữ mới:** **Kho lồng nhau** (embedded repository) là một thư mục có thư mục `.git` riêng nằm trong một kho khác.

**Thời gian:** khoảng 10 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai32
cd bai32
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai32/.git/
[main (root-commit) 4b802fa] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Giả lập thư mục `reference/tdoku` là một kho đã `clone` từ nơi khác (có `.git` riêng).

```bash
mkdir -p reference/tdoku
cd reference/tdoku
git init -b main
echo "code ben ngoai" > README
git add -A
git commit -m "goc"
cd ../..
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai32/reference/tdoku/.git/
warning: in the working copy of 'README', LF will be replaced by CRLF the next time Git touches it
[main (root-commit) 8abe503] goc
 1 file changed, 1 insertion(+)
 create mode 100644 README
```

Thư mục `reference/tdoku` bây giờ là một kho độc lập. Dòng cảnh báo về CRLF là bình thường vì kho lồng này không có `.gitattributes` (xem Bài 34).

**Bước 2.** Thử đưa `reference` vào kho cha.

```bash
git add reference
git status --short
git ls-files -s reference
```

Bạn sẽ thấy:

```text
warning: adding embedded git repository: reference/tdoku
hint: You've added another git repository inside your current repository.
hint: Clones of the outer repository will not contain the contents of
hint: the embedded repository and will not know how to obtain it.
hint: If you meant to add a submodule, use:
hint:
hint: 	git submodule add <url> reference/tdoku
hint:
hint: If you added this path by mistake, you can remove it from the
hint: index with:
hint:
hint: 	git rm --cached reference/tdoku
hint:
hint: See "git help submodule" for more information.
hint: Disable this message with "git config set advice.addEmbeddedRepo false"
A  reference/tdoku
160000 8abe50370b53811e135dee1b7f8a26a44e89471a 0	reference/tdoku
```

Git cảnh báo `adding embedded git repository: reference/tdoku` và giải thích rằng các bản `clone` của kho ngoài sẽ **không chứa** nội dung kho lồng bên trong. `git ls-files -s` cho thấy Git chỉ ghi một mục kiểu `160000` (một mã commit), **không** có file nào bên trong.

**Bước 3.** Gỡ khỏi chỉ mục và loại thư mục `reference/` bằng `.gitignore`.

```bash
git rm -f --cached reference/tdoku
echo 'reference/' >> .gitignore
git status --short
```

Bạn sẽ thấy:

```text
rm 'reference/tdoku'
?? .gitignore
```

Bây giờ `reference/` không còn bị theo dõi; thư mục trên đĩa vẫn nguyên. Nếu cần người khác dùng được các kho tham khảo, hãy ghi địa chỉ gốc của chúng vào `README.md`.

**Tự kiểm tra.**

1. Vì sao người khác `clone` kho của bạn sẽ nhận thư mục `reference/tdoku` rỗng nếu bạn lỡ `git add` nó?

<details><summary>Xem đáp án</summary>

Vì Git chỉ ghi lại một mã commit trỏ tới kho lồng, không ghi file bên trong. Muốn lấy nội dung, người khác phải biết địa chỉ gốc của kho đó.

</details>

**Nếu gặp lỗi.**

- Nếu `git rm -f --cached reference/tdoku` báo không có gì để xóa, nghĩa là bạn chưa chạy `git add reference` ở bước 2.

### Bài 33. File lớn làm kho phình mãi

**Mục tiêu:** Thấy file lớn đã commit thì xóa đi vẫn còn trong lịch sử, và kho không nhỏ lại.

**Thuật ngữ mới:** **Lịch sử** giữ mọi phiên bản đã commit, nên một file lớn đã vào commit thì mọi người `clone` kho đều phải tải nó.

**Thời gian:** khoảng 10 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai33
cd bai33
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai33/.git/
[main (root-commit) 182674f] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Đo kích thước thư mục `.git` lúc đầu (đơn vị KB).

```bash
du -sk .git
```

Bạn sẽ thấy:

```text
83	.git
```

Kho mới rất nhỏ. Con số trên máy bạn có thể khác chút.

**Bước 2.** Tạo một file ngẫu nhiên 20 MB (giả lập `data.zip`), commit, rồi đo lại.

```bash
head -c 20000000 /dev/urandom > data.bin
git add data.bin
git commit -m "Them data.bin 20 MB"
du -sk .git
```

Bạn sẽ thấy:

```text
[main 72a6fda] Them data.bin 20 MB
 1 file changed, 0 insertions(+), 0 deletions(-)
 create mode 100644 data.bin
19625	.git
```

Thư mục `.git` phình thêm khoảng 20 MB (hơn 19.000 KB).

**Bước 3.** Xóa file đi, commit, rồi đo lại và dọn kho.

```bash
git rm data.bin
git commit -m "Xoa data.bin"
ls
du -sk .git
git gc -q
du -sk .git
```

Bạn sẽ thấy:

```text
rm 'data.bin'
[main 828e127] Xoa data.bin
 1 file changed, 0 insertions(+), 0 deletions(-)
 delete mode 100644 data.bin
bindings.cpp
bitops.cpp
bitops.h
CMakeLists.txt
README.md
solver.cpp
solver.h
19626	.git
19628	.git
```

File đã biến mất khỏi thư mục (`ls` không còn `data.bin`) nhưng `.git` **không nhỏ lại**, kể cả sau `git gc` (dọn kho).

**Bước 4.** Lấy chính file đó ra từ commit cũ.

```bash
git cat-file -s HEAD~1:data.bin
```

Bạn sẽ thấy:

```text
20000000
```

Git in `20000000`: kích thước của file trong commit cũ. Nghĩa là file vẫn còn nguyên trong lịch sử.

**Tự kiểm tra.**

1. Vì sao cần quyết định có đưa file lớn vào kho hay không **trước** khi commit?

<details><summary>Xem đáp án</summary>

Vì khi đã commit, lịch sử giữ nó mãi. Xóa file ở commit sau không làm kho nhỏ lại, và mọi người `clone` đều phải tải cả file đó.

</details>

2. GitHub giới hạn thế nào?

<details><summary>Xem đáp án</summary>

Theo tài liệu của GitHub: cảnh báo khi một file lớn hơn 50 MiB, chặn khi lớn hơn 100 MiB, và khuyến nghị kho nhỏ hơn 1 GB. File `data.zip` của Tdoku nặng 73 MB nên nằm giữa mức cảnh báo và mức chặn.

</details>

### Bài 34. Kiểu xuống dòng CRLF và LF trên Windows

**Mục tiêu:** Hiểu cảnh báo `LF will be replaced by CRLF`, và cách `.gitattributes` đồng nhất kiểu xuống dòng cho mọi máy.

**Thuật ngữ mới:** **CRLF** là kiểu xuống dòng dùng hai ký tự (Windows thường dùng), còn **LF** dùng một ký tự (Linux và macOS). **`.gitattributes`** là file trong kho quy định cách Git xử lý từng loại file, ví dụ kiểu xuống dòng.

**Thời gian:** khoảng 12 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai34
cd bai34
git init -b main
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai34/.git/
```

**Bước 1.** Tạo một file kiểu LF và một file kiểu CRLF, đưa vào vùng chuẩn bị, rồi xem kiểu xuống dòng Git ghi nhận.

```bash
printf 'int a;\nint b;\n' > lf.cpp
printf 'int a;\r\nint b;\r\n' > crlf.cpp
git add lf.cpp crlf.cpp
git ls-files --eol
```

Bạn sẽ thấy:

```text
warning: in the working copy of 'lf.cpp', LF will be replaced by CRLF the next time Git touches it
i/lf    w/crlf  attr/                 	crlf.cpp
i/lf    w/lf    attr/                 	lf.cpp
```

Với `core.autocrlf=true` trên máy bạn, Git báo `warning: in the working copy of 'lf.cpp', LF will be replaced by CRLF the next time Git touches it`. Đây chỉ là **cảnh báo**: Git cho biết nó sẽ đổi file sang CRLF khi bạn `checkout` lại. `git ls-files --eol` cho thấy mỗi file ở hai nơi: `i/` là trong kho, `w/` là trên đĩa. Cả hai file đều được lưu vào kho dưới dạng `i/lf`.

**Bước 2.** Thêm `.gitattributes` để mọi file văn bản trong kho luôn là LF, rồi lưu lại.

```bash
printf '* text=auto eol=lf\n' > .gitattributes
git add -A
git commit -m "Dong nhat kieu xuong dong"
git ls-files --eol
```

Bạn sẽ thấy:

```text
warning: in the working copy of 'crlf.cpp', CRLF will be replaced by LF the next time Git touches it
[main (root-commit) e76e52a] Dong nhat kieu xuong dong
 3 files changed, 5 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 crlf.cpp
 create mode 100644 lf.cpp
i/lf    w/lf    attr/text=auto eol=lf 	.gitattributes
i/lf    w/crlf  attr/text=auto eol=lf 	crlf.cpp
i/lf    w/lf    attr/text=auto eol=lf 	lf.cpp
```

Dòng `* text=auto eol=lf` bảo Git: mọi file văn bản dùng LF, cả trong kho lẫn trên đĩa. Cột `attr/` bây giờ hiện `text=auto eol=lf`. File `crlf.cpp` trên đĩa vẫn đang là CRLF (`w/crlf`), nên Git còn một cảnh báo ngược lại: `CRLF will be replaced by LF`. Bước sau đồng nhất nó.

**Bước 3.** Tạo lại file `crlf.cpp` trên đĩa theo quy tắc mới: xóa nó rồi để Git khôi phục từ kho.

```bash
rm crlf.cpp
git restore crlf.cpp
git status --short
git ls-files --eol
```

Bạn sẽ thấy:

```text
i/lf    w/lf    attr/text=auto eol=lf 	.gitattributes
i/lf    w/lf    attr/text=auto eol=lf 	crlf.cpp
i/lf    w/lf    attr/text=auto eol=lf 	lf.cpp
```

`git restore` ghi lại file từ kho và áp dụng quy tắc `eol=lf`, nên bây giờ `crlf.cpp` là `w/lf`. `git status` không in gì: kho sạch và cả ba file đều dùng LF. Nếu kho của nhóm đã có nhiều file CRLF, lệnh `git add --renormalize .` áp dụng lại quy tắc cho cả những file đã được theo dõi.

**Khi `git status` báo chữ `M` ở cột thứ hai mà `git diff` không in gì.** Nếu bạn đổi một file đã commit từ LF sang CRLF (chữ không đổi) trong kho có quy tắc `eol=lf`, `git status --short` vẫn in một dòng có chữ `M` ở cột thứ hai và tên file, còn `git diff` không in dòng thay đổi nào (chỉ có cảnh báo). Mình đã thử các cách sau để tìm hiểu:

- `git ls-files --eol` cho `i/lf    w/crlf`: bản trong kho là LF, bản trên đĩa là CRLF.
- `git diff --exit-code` trả về 0 và `git diff --cached` rỗng, nghĩa là nội dung sau khi Git chuyển CRLF về LF **giống hệt** bản đã commit.
- Mã băm của file sau khi chuyển (`git hash-object --path=tên_file tên_file`) trùng với mã của bản trong kho (`git rev-parse :tên_file`).
- Chỉ chạm vào file (`touch`) mà không đổi kích thước thì `git status` không báo gì.
- `git add tên_file` làm dòng `M` đó biến mất và không tạo thay đổi nào cần commit (`git diff --cached` rỗng). `git restore tên_file` cũng làm nó biến mất vì ghi lại file theo `eol=lf`.

Điều này suy ra là `git status` nhận ra file "khác" nhờ thông tin ghi trong vùng chuẩn bị (kích thước và thời gian sửa của file lúc trước), và CRLF làm kích thước tăng, còn `git diff` và `git add` so sánh nội dung sau khi chuyển kiểu xuống dòng. Phần nguyên nhân này là suy luận từ các kết quả trên, mình chưa đọc mã nguồn Git để xác nhận. Cách xử lý thì đã thử: chạy `git add tên_file` (nếu sau đó `git status` không còn gì thì không có thay đổi thật) hoặc `git restore tên_file`.

**Tự kiểm tra.**

1. Cảnh báo `LF will be replaced by CRLF` có phải là lỗi không?

<details><summary>Xem đáp án</summary>

Không. Nó chỉ báo Git sẽ đổi kiểu xuống dòng trên đĩa khi bạn checkout lại, theo thiết lập `core.autocrlf` của máy bạn.

</details>

2. Vì sao nên có `.gitattributes` trong kho dự án?

<details><summary>Xem đáp án</summary>

Vì thiết lập `core.autocrlf` là riêng của từng máy và có thể khác nhau giữa các thành viên. `.gitattributes` nằm trong kho nên áp dụng cùng một quy tắc cho tất cả.

</details>

### Bài 35. Lỡ commit lên main thay vì nhánh riêng

**Mục tiêu:** Chuyển một commit vừa tạo nhầm trên `main` sang một nhánh riêng, trước khi đẩy lên.

**Thời gian:** khoảng 8 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai35
cd bai35
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai35/.git/
[main (root-commit) 345b7fe] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Giả sử bạn quên chuyển nhánh và commit thẳng trên `main`.

```bash
echo "// viec A" >> solver.cpp
git commit -am "Viec A (lo commit len main)"
git log --oneline --decorate
```

Bạn sẽ thấy:

```text
[main 49f88b2] Viec A (lo commit len main)
 1 file changed, 1 insertion(+)
49f88b2 (HEAD -> main) Viec A (lo commit len main)
345b7fe Khoi tao engine mau
```

Commit `Viec A` đang nằm trên `main`, nhưng đáng ra nó phải ở nhánh riêng.

**Bước 2.** Tạo nhánh mới tại đúng commit này (commit được giữ lại), rồi đưa `main` lùi về commit trước.

```bash
git switch -c phuc/viec-a
git branch -f main HEAD~1
git log --oneline --decorate
```

Bạn sẽ thấy:

```text
Switched to a new branch 'phuc/viec-a'
49f88b2 (HEAD -> phuc/viec-a) Viec A (lo commit len main)
345b7fe (main) Khoi tao engine mau
```

Lệnh đầu tạo nhánh `phuc/viec-a` và chuyển sang nó, mang theo commit. Lệnh `git branch -f main HEAD~1` **ép** nhánh `main` trỏ về commit trước đó. Kết quả: `phuc/viec-a` giữ commit `Viec A`, còn `main` về lại chỗ cũ.

**Bước 3.** Kiểm tra `main` đã sạch.

```bash
git switch main
tail -n 1 solver.cpp
```

Bạn sẽ thấy:

```text
Switched to branch 'main'
}
```

Dòng `// viec A` không còn trên `main`. Việc này chỉ an toàn khi commit **chưa được đẩy** lên kho chung.

**Tự kiểm tra.**

1. Vì sao cách này chỉ dùng khi chưa `push`?

<details><summary>Xem đáp án</summary>

Vì nó kéo `main` lùi lại. Nếu `main` đã được đẩy lên và người khác đã lấy về, lịch sử của bạn sẽ khác họ. Với commit đã đẩy, nên dùng `git revert` (Bài 9).

</details>

### Bài 36. Trạng thái detached HEAD

**Mục tiêu:** Hiểu thông báo `HEAD detached` và cách giữ công việc đã làm khi đang ở trạng thái đó.

**Thuật ngữ mới:** **Detached HEAD** là trạng thái bạn đứng ở một commit cụ thể chứ không đứng ở một nhánh; commit mới tạo ra lúc này không thuộc nhánh nào.

**Thời gian:** khoảng 10 phút.

**Chuẩn bị.** Mở Git Bash, rồi chạy lần lượt các lệnh sau. Các lệnh `cd` đưa bạn vào thư mục thực hành; `mkdir` tạo thư mục riêng cho bài này.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai36
cd bai36
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

Bạn sẽ thấy:

```text
Initialized empty Git repository in D:/Sudoku final project graph theory/thuc-hanh-git/bai36/.git/
[main (root-commit) 3d93eae] Khoi tao engine mau
 8 files changed, 60 insertions(+)
 create mode 100644 .gitattributes
 create mode 100644 CMakeLists.txt
 create mode 100644 README.md
 create mode 100644 bindings.cpp
 create mode 100644 bitops.cpp
 create mode 100644 bitops.h
 create mode 100644 solver.cpp
 create mode 100644 solver.h
```

**Bước 1.** Tạo thêm một commit, rồi chuyển về commit trước đó bằng `--detach`.

```bash
echo "// c1" >> solver.cpp
git commit -am "commit 1"
git switch --detach HEAD~1
git status
```

Bạn sẽ thấy:

```text
[main 2e1fc6e] commit 1
 1 file changed, 1 insertion(+)
HEAD is now at 3d93eae Khoi tao engine mau
HEAD detached at 3d93eae
nothing to commit, working tree clean
```

Git báo `HEAD detached at ...`. Bạn đang đứng ở một commit chứ không ở nhánh nào.

**Bước 2.** Commit một thay đổi ở trạng thái này.

```bash
echo "// thu nghiem" >> solver.cpp
git commit -am "Thu nghiem khi detached"
git log --oneline --all --decorate
```

Bạn sẽ thấy:

```text
[detached HEAD 4cd5c03] Thu nghiem khi detached
 1 file changed, 1 insertion(+)
4cd5c03 (HEAD) Thu nghiem khi detached
2e1fc6e (main) commit 1
3d93eae Khoi tao engine mau
```

Commit mới không thuộc nhánh nào; `git log --all` cho thấy nó nằm một mình bên cạnh `main`.

**Bước 3.** Quay về `main` mà chưa giữ lại gì.

```bash
git switch main
git log --oneline --all --decorate
```

Bạn sẽ thấy:

```text
Warning: you are leaving 1 commit behind, not connected to
any of your branches:

  4cd5c03 Thu nghiem khi detached

If you want to keep it by creating a new branch, this may be a good time
to do so with:

 git branch <new-branch-name> 4cd5c03

Switched to branch 'main'
2e1fc6e (HEAD -> main) commit 1
3d93eae Khoi tao engine mau
```

Git cảnh báo `you are leaving 1 commit behind, not connected to any of your branches`. Commit `Thu nghiem khi detached` không còn nhánh nào trỏ tới và không hiện trong `git log --all`.

**Bước 4.** Cứu commit đó bằng `reflog`: tạo một nhánh trỏ vào commit bị bỏ lại.

```bash
git reflog -4
git branch cuu-ho 'HEAD@{1}'
git log --oneline --all --decorate
```

Bạn sẽ thấy:

```text
2e1fc6e HEAD@{0}: checkout: moving from 4cd5c035a8d05c2c5093dafefef79998b6525f51 to main
4cd5c03 HEAD@{1}: commit: Thu nghiem khi detached
3d93eae HEAD@{2}: checkout: moving from main to HEAD~1
2e1fc6e HEAD@{3}: commit: commit 1
4cd5c03 (cuu-ho) Thu nghiem khi detached
2e1fc6e (HEAD -> main) commit 1
3d93eae Khoi tao engine mau
```

`HEAD@{1}` là vị trí trước khi bạn quay về `main`, chính là commit bị bỏ lại. Nhánh `cuu-ho` giữ lại nó. Đây là cách xử lý chung khi lỡ làm việc ở trạng thái detached.

**Tự kiểm tra.**

1. Khi thấy `HEAD detached`, bạn nên làm gì nếu đã commit ở đó?

<details><summary>Xem đáp án</summary>

Tạo một nhánh ngay tại commit đó (`git switch -c ten-nhanh`) trước khi chuyển đi nơi khác. Nếu lỡ chuyển rồi, dùng `git reflog` để tìm lại.

</details>

### Bài 37. Nhìn cùng một kho bằng VS Code

**Mục tiêu:** Thấy bảng Source Control của VS Code và Git Bash làm việc trên **cùng một kho**, và biết nút nào tương ứng với lệnh nào.

**Thuật ngữ mới:** **Source Control** là bảng bên trái của VS Code, hiển thị các thay đổi của kho Git và cho bạn thực hiện `add`, `commit` bằng nút bấm. Bảng này dùng đúng Git của Windows mà Git Bash dùng.

**Thời gian:** khoảng 15 phút.

**Lưu ý về độ tin cậy.** Phần lệnh Git trong bài này đã được chạy thật. Phần thao tác trong VS Code mình mô tả theo hiểu biết của mình về VS Code, **chưa chụp màn hình**, nên tên nút có thể khác đôi chút. Mình đã kiểm tra trên máy bạn: VS Code không có thiết lập `git.*` nào, và Git tìm thấy trên PATH là `C:\Program Files\Git\cmd\git.exe` (Git for Windows 2.51.0), nên bảng Source Control dùng đúng bản Git mà Git Bash dùng.

**Chuẩn bị.** Mở Git Bash và chạy các lệnh sau (kết quả giống phần chuẩn bị của Bài 2).

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai37
cd bai37
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

**Bước 1.** Sửa một file bằng Git Bash.

```bash
sed -i 's|int vi_tri_tot_nhat = 0;|int vi_tri_tot_nhat = -1;|' solver.cpp
git status --short
```

Bạn sẽ thấy dòng `M solver.cpp` với chữ `M` ở cột thứ hai (như Bài 2).

**Bước 2.** Mở đúng thư mục `bai37` bằng VS Code. Trong Git Bash gõ lệnh sau, hoặc dùng menu File, Open Folder trong VS Code và chọn `D:\Sudoku final project graph theory\thuc-hanh-git\bai37`.

```bash
code .
```

Một cửa sổ VS Code mới mở ra với thư mục này. Nếu VS Code hỏi bạn có tin tưởng tác giả của thư mục không (Workspace Trust), chọn tin tưởng. Hãy mở đúng thư mục `bai37`, không mở thư mục `thuc-hanh-git`, vì thư mục đó chứa nhiều kho và sẽ gây rối khi bạn học.

**Bước 3.** Mở bảng Source Control: bấm biểu tượng có hình các nút nối nhánh ở thanh dọc bên trái (hoặc bấm Ctrl+Shift+G). Bạn sẽ thấy mục `Changes` có file `solver.cpp` kèm chữ `M`, và một con số nhỏ trên biểu tượng cho biết số file đã thay đổi. Bấm vào tên `solver.cpp`: VS Code mở màn hình so sánh hai bên, bên trái là bản trong commit gần nhất và bên phải là bản hiện tại. Đây là cùng thông tin với `git diff`.

**Bước 4.** Chuẩn bị thay đổi bằng nút bấm. Rê chuột vào dòng `solver.cpp` trong `Changes` và bấm dấu `+` (Stage Changes). File chuyển xuống mục `Staged Changes`. Quay lại Git Bash và kiểm tra:

```bash
git status --short
```

Bạn sẽ thấy `M  solver.cpp` (chữ `M` ở cột thứ nhất). Nút `+` làm đúng việc của `git add`.

**Bước 5.** Commit bằng nút bấm. Gõ một dòng mô tả vào ô `Message` ở đầu bảng, ví dụ `Khoi tao bien = -1`, rồi bấm nút `Commit`. Quay lại Git Bash:

```bash
git log --oneline
git log -1 --format='%an <%ae>'
```

Lệnh đầu cho thấy hai commit, commit mới có dòng mô tả bạn vừa gõ. Lệnh thứ hai in tên và email của người tạo commit, và chúng **giống hệt** tên và email mà Git Bash dùng, vì VS Code và Git Bash cùng dùng Git của Windows với cùng một cấu hình.

**Bước 6.** Nhánh. Ở góc dưới bên trái của cửa sổ VS Code có tên nhánh hiện tại (`main`). Bấm vào nó, chọn `Create new branch...`, gõ `thu-vscode` rồi Enter. Quay lại Git Bash:

```bash
git branch
```

Bạn sẽ thấy `* thu-vscode` và `main`. Thao tác này làm đúng việc của `git switch -c`.

**Điều rút ra.** Chỉ có **một** kho (một thư mục `.git`) và một lịch sử. Bảng Source Control và Git Bash chỉ là hai cách điều khiển cùng một Git, nên bạn có thể dùng xen kẽ. Khi gặp lỗi hay khi cần thao tác hiếm, lệnh Git cho bạn thông báo lỗi rõ hơn; khi chỉ cần xem thay đổi, `add` và `commit`, bảng Source Control nhanh hơn.

**Tự kiểm tra.**

1. Nút `+` (Stage Changes) trong bảng Source Control tương ứng với lệnh nào?

<details><summary>Xem đáp án</summary>

`git add` cho file đó.

</details>

2. Vì sao tên tác giả của commit tạo từ VS Code giống với commit tạo từ Git Bash?

<details><summary>Xem đáp án</summary>

Vì cả hai dùng cùng một bản Git (Git for Windows) và cùng một cấu hình `user.name` và `user.email`.

</details>

**Nếu gặp lỗi.**

- Nếu bảng Source Control báo thư mục hiện tại chưa phải kho Git, bạn đã mở nhầm thư mục. Dùng File, Open Folder để mở đúng `bai37`.
- Nếu lệnh `code .` báo không tìm thấy lệnh, dùng menu File, Open Folder trong VS Code. Máy bạn đã có lệnh `code` tại `/d/Microsoft VS Code/bin/code`.

---

## Phần D: GitHub thật, làm trên Windows (Bài 38 đến 47)

**Phần này chưa được chạy thử.** Nó cần tài khoản GitHub của bạn, và mình không thao tác trên tài khoản của bạn. Các lệnh Git giống hệt những bài đã chạy ở Phần A đến C. Các thao tác trên trang web GitHub được mô tả theo hiểu biết của mình và tài liệu của GitHub; tên nút bằng tiếng Anh có thể thay đổi khi GitHub đổi giao diện, và nếu một chỗ khác với mô tả, hãy dừng lại và cho mình biết bạn thấy gì.

**Phần D làm theo thứ tự.** Bài 38 tạo một kho GitHub tên `thuc-hanh-git-bai38`, và các bài 39 đến 46 dùng lại kho đó. Hãy dùng kho **riêng tư** (private) để luyện tập, và đừng đưa vào đó thông tin cá nhân hay mã quan trọng.

### D.0. Dùng GitHub trên Windows là làm thế nào

**GitHub không phải một chương trình bạn cài trên máy.** GitHub là một dịch vụ trên Internet gồm hai phần. Phần thứ nhất là các máy chủ giữ kho Git của bạn, giống kho trung tâm `remote.git` ở Bài 21. Phần thứ hai là trang web `github.com`, nơi bạn tạo kho, mở pull request, theo dõi issue và xem kết quả kiểm tra tự động. Vì vậy, "dùng GitHub trên Windows" nghĩa là dùng bốn thứ sau, và máy bạn đã có ba thứ đầu:

| Thứ cần dùng | Việc của nó | Trạng thái trên máy bạn |
| --- | --- | --- |
| Trình duyệt | Mở `github.com` để tạo kho, pull request, issue, xem Actions | Bạn có sẵn |
| Git for Windows (qua Git Bash) | Chạy `git clone`, `git push`, `git pull` nói chuyện với máy chủ GitHub qua địa chỉ HTTPS | Đã có, phiên bản 2.51.0 |
| Git Credential Manager | Lo việc **đăng nhập**: lưu mã truy cập GitHub để bạn không phải nhập lại mỗi lần | Đã có, đã bật và đã lưu một tài khoản GitHub |
| `gh` (GitHub CLI), không bắt buộc | Làm bằng dòng lệnh những việc của trang web, như tạo pull request | Chưa có trên Windows; có thể cài bằng `winget` (Bài 47) |

VS Code (bảng Source Control) và GitHub Desktop (đã có trên máy bạn) là hai giao diện đồ họa khác cho cùng các thao tác Git.

**Git Credential Manager là gì.** Đây là một chương trình nhỏ đi kèm Git for Windows, có nhiệm vụ **lấy, lưu và đưa thông tin đăng nhập cho Git** mỗi khi Git cần chứng minh với máy chủ như GitHub rằng bạn là ai. Git tự nó không biết lưu hay hỏi thông tin đăng nhập, nên giao việc đó cho một chương trình phụ gọi là *credential helper*; trên máy bạn chương trình phụ đó là `manager`, tức Git Credential Manager (thiết lập nằm trong `C:/Program Files/Git/etc/gitconfig`, đã kiểm tra). Cách nó chạy: ở lần đầu, nó mở trình duyệt để bạn đăng nhập GitHub và cho phép, rồi nhận về một mã truy cập và lưu lại. Từ lần sau, mỗi khi Git cần đăng nhập, nó đưa ra mã đã lưu và bạn không phải nhập gì. Khi mã hết hạn, nó mở trình duyệt để bạn đăng nhập lại một lần. Đừng nhầm với *Windows* Credential Manager, là kho lưu mật khẩu có sẵn của Windows; theo hiểu biết của mình (chưa kiểm tra), Git Credential Manager trên Windows mặc định cất mã truy cập vào kho đó.

**Một lần `git push` đi qua những bước nào.** *Ví dụ này cho thấy các thành phần ở trên phối hợp ra sao.* Trước khi đẩy, commit mới chỉ nằm trên máy bạn. Khi bạn gõ `git push`, Git kết nối tới địa chỉ HTTPS của kho (dạng `https://github.com/<tên-tài-khoản>/<tên-kho>.git`). Máy chủ GitHub yêu cầu xác thực, nên Git hỏi chương trình đăng nhập mà nó được cấu hình (ở máy bạn là `manager`, tức Git Credential Manager). Git Credential Manager đưa mã truy cập đã lưu; nếu chưa có hoặc hết hạn, nó mở trình duyệt để bạn đăng nhập GitHub một lần rồi lưu lại. Sau khi được chấp nhận, Git gửi các commit mới lên. Cuối cùng nhánh trên GitHub trỏ tới commit mới, và bạn thấy nó trên trang web. Ví dụ cho thấy bạn không phải nhập mật khẩu trong lệnh Git; việc đăng nhập do Git Credential Manager làm.

**Kiểm tra máy bạn đã sẵn sàng.** Chạy ba lệnh sau trong Git Bash. Kết quả dưới đây là kết quả thật trên máy bạn, với tên tài khoản được thay bằng chữ mô tả:

```bash
git config --show-origin --get-all credential.helper
git credential-manager --version
git credential-manager github list
```

```text
file:C:/Program Files/Git/etc/gitconfig	manager
2.6.1+786ab0...
<tên tài khoản GitHub của bạn>
```

Dòng đầu cho biết Git được cấu hình dùng `manager`. Dòng thứ hai là phiên bản Git Credential Manager. Dòng thứ ba liệt kê các tài khoản GitHub mà nó đã lưu. Mình chỉ xem được tên tài khoản, không xem được mã truy cập, nên **chưa biết mã đã lưu còn hiệu lực hay chưa**. Bài 38 sẽ cho biết: nếu `git push` chạy thẳng thì mã còn hiệu lực, nếu trình duyệt mở ra để đăng nhập thì bạn đăng nhập lại một lần là xong. Hai lệnh dự phòng của Git Credential Manager: `git credential-manager github login` thêm một tài khoản, và `git credential-manager github logout <tên tài khoản>` xóa một tài khoản đã lưu.

**Có cần đăng nhập trước khi làm các bài không?** Không. Phần A, B và C không dùng mạng. Git không có tài khoản: tên và email trong `git config` chỉ là thông tin ghi vào commit và máy bạn đã khai báo. Việc đăng nhập GitHub xảy ra **tự động ở lần `git push` đầu tiên** (Bài 38) qua Git Credential Manager: nếu mã đã lưu còn hiệu lực thì lệnh chạy thẳng, nếu không thì trình duyệt mở ra để bạn đăng nhập một lần. Có hai việc đăng nhập riêng cần biết. Thứ nhất, để tạo kho và dùng pull request trên trang web, trình duyệt của bạn phải đăng nhập `github.com` (phiên đăng nhập web này tách khỏi Git). Thứ hai, nếu cài `gh` ở Bài 47 thì cần chạy `gh auth login` một lần.

**HTTPS hay SSH.** Có hai kiểu địa chỉ kho. Địa chỉ HTTPS (`https://github.com/...`) dùng Git Credential Manager như trên. Địa chỉ SSH (`git@github.com:...`) cần bạn tạo khóa SSH và đăng ký với GitHub. Các bài ở đây dùng HTTPS vì máy bạn đã sẵn sàng và nó ít bước hơn.

### Bài 38. Tạo kho trên GitHub và đẩy kho thực hành lên

**Mục tiêu:** Tạo một kho GitHub trống, nối kho trên máy với nó, và đẩy lần đầu.

**Thuật ngữ mới:** **`git remote add`** khai báo cho kho trên máy biết địa chỉ một kho từ xa. Đây là bước giống Bài 21, chỉ khác là kho từ xa nằm trên GitHub.

**Thời gian:** khoảng 15 phút.

**Chuẩn bị.** Tạo một kho trên máy có một commit.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai38
cd bai38
git init -b main
cp -r ../nguyen-lieu/. .
git add -A
git commit -m "Khoi tao engine mau"
```

**Bước 1: tạo kho trống trên GitHub.** Mở trình duyệt, vào `github.com` và đăng nhập. Bấm dấu `+` ở góc trên bên phải, chọn `New repository`. Điền `Repository name` là `thuc-hanh-git-bai38`. Chọn `Private`. **Đừng** tích các ô `Add a README file`, `Add .gitignore` hay `Choose a license`. Lý do: nếu GitHub tự tạo sẵn một commit, kho trên máy bạn sẽ có lịch sử khác và lần `git push` đầu tiên bị từ chối giống Bài 23. Bấm `Create repository`. Trang kế tiếp hiển thị địa chỉ kho dạng `https://github.com/<tên-tài-khoản>/thuc-hanh-git-bai38.git`.

**Bước 2: nối kho trên máy với GitHub.** Thay `<tên-tài-khoản>` bằng tên tài khoản GitHub của bạn.

```bash
git remote add origin https://github.com/<tên-tài-khoản>/thuc-hanh-git-bai38.git
git remote -v
```

Bạn sẽ thấy hai dòng `origin ... (fetch)` và `origin ... (push)` với địa chỉ vừa khai báo, giống Bài 21.

**Bước 3: đẩy lần đầu.**

```bash
git push -u origin main
```

Có hai khả năng. Nếu mã truy cập đã lưu còn hiệu lực, lệnh chạy thẳng. Nếu không, một cửa sổ trình duyệt mở ra để bạn đăng nhập GitHub và cho phép Git Credential Manager; sau khi đăng nhập xong, lệnh tiếp tục. Kết quả có dạng sau (các con số khác trên máy bạn, và mình không chạy được lệnh này nên đây là dạng kết quả thông thường của Git):

```text
Enumerating objects: 11, done.
Counting objects: 100% (11/11), done.
Writing objects: 100% (11/11), 1.61 KiB | 1.61 MiB/s, done.
To https://github.com/<tên-tài-khoản>/thuc-hanh-git-bai38.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

**Bước 4: xem kết quả trên web.** Tải lại trang kho trên GitHub. Bạn sẽ thấy các file mẫu và một dòng ghi số commit. Bấm vào số commit để xem lịch sử, mỗi dòng có dòng mô tả và tên người tạo commit giống như `git log`.

**Tự kiểm tra.**

1. Vì sao không tích `Add a README file` khi tạo kho trống?

<details><summary>Xem đáp án</summary>

Vì GitHub sẽ tạo sẵn một commit mà kho trên máy chưa có, nên lần đẩy đầu bị từ chối do lịch sử đã rẽ.

</details>

2. Ai lo việc đăng nhập khi `git push` nói chuyện với GitHub?

<details><summary>Xem đáp án</summary>

Git Credential Manager, chương trình đi kèm Git for Windows; nó lưu mã truy cập và mở trình duyệt để đăng nhập lần đầu.

</details>

**Nếu gặp lỗi.**

- `remote: Repository not found` hoặc `fatal: repository ... not found`: tên tài khoản hoặc tên kho trong địa chỉ sai. Kiểm tra lại bằng cách sao chép địa chỉ từ trang kho trên GitHub, rồi sửa bằng `git remote set-url origin <địa chỉ đúng>`.
- `Authentication failed` hoặc `Permission denied`: mã truy cập đã lưu không còn hiệu lực. Chạy `git credential-manager github logout <tên-tài-khoản>` rồi `git credential-manager github login`, hoặc xóa rồi chạy lại `git push` để trình duyệt mở ra.
- Lệnh `git remote add` báo `remote origin already exists`: kho này đã có `origin`. Dùng `git remote set-url origin <địa chỉ>` để đổi địa chỉ.

### Bài 39. Đóng vai người thứ hai bằng một bản clone khác

**Mục tiêu:** Lấy kho từ GitHub về một thư mục khác, sửa và đẩy từ đó, rồi lấy kết quả về thư mục đầu. Đây là bản mô phỏng của "hai người cùng làm" nhưng qua GitHub thật.

**Thời gian:** khoảng 15 phút.

**Bước 1: clone kho từ GitHub vào thư mục thứ hai.**

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git"
mkdir bai39
cd bai39
git clone https://github.com/<tên-tài-khoản>/thuc-hanh-git-bai38.git an
cd an
git config user.name "An"
git config user.email "an@example.com"
git log --oneline
```

Bạn sẽ thấy lịch sử có commit `Khoi tao engine mau`. Hai lệnh `git config` (không có `--global`) chỉ đặt tên `An` cho bản clone này, giống Bài 21.

**Bước 2: An sửa và đẩy.**

```bash
echo "Ghi chu cua An" >> README.md
git commit -am "README: ghi chu cua An"
git push
```

Lần này không cần `-u` vì nhánh `main` ở bản clone đã được gắn với `origin/main` khi clone.

**Bước 3: lấy về ở thư mục đầu.**

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git pull
git log --oneline
```

Bạn sẽ thấy `Fast-forward` và hai commit, commit mới có tên tác giả là `An`.

**Bước 4: xem trên web.** Tải lại trang lịch sử commit của kho trên GitHub. Bạn thấy hai commit; commit của An hiện tên `An`. Lưu ý GitHub lấy tên tác giả từ dữ liệu trong commit, còn người **đẩy** commit lên vẫn là tài khoản của bạn.

**Tự kiểm tra.** Vì sao commit do `An` tạo vẫn đẩy được lên bằng tài khoản của bạn?

<details><summary>Xem đáp án</summary>

Vì quyền đẩy thuộc về tài khoản đã đăng nhập (qua Git Credential Manager), còn `An` chỉ là tên ghi trong commit do cấu hình `user.name` của bản clone.

</details>

### Bài 40. Pull request đầu tiên

**Mục tiêu:** Đi hết một vòng pull request: nhánh, đẩy nhánh, mở pull request, xem thay đổi, gộp, dọn dẹp.

**Thuật ngữ mới:** **Pull request** (PR) là một yêu cầu trên GitHub để gộp một nhánh vào một nhánh khác, kèm một trang để xem thay đổi và thảo luận.

**Thời gian:** khoảng 20 phút.

**Bước 1: làm việc trên nhánh riêng và đẩy nhánh lên.**

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git switch -c phuc/them-ghi-chu
echo "Ghi chu moi" >> README.md
git commit -am "README: ghi chu moi"
git push -u origin phuc/them-ghi-chu
```

Git in `* [new branch] phuc/them-ghi-chu -> phuc/them-ghi-chu`. Phản hồi từ GitHub thường kèm một dòng `remote:` nhắc bạn mở pull request cho nhánh này.

**Bước 2: mở pull request trên web.** Tải lại trang kho. GitHub thường hiện một khung vàng nói nhánh vừa đẩy cùng nút `Compare & pull request`. Bấm nút đó. Nếu không thấy, vào thẻ `Pull requests`, bấm `New pull request`, chọn `base: main` và `compare: phuc/them-ghi-chu`. Điền tiêu đề (ví dụ `Them ghi chu vao README`) và phần mô tả (đã sửa gì, vì sao). Bấm `Create pull request`.

**Bước 3: xem trang pull request.** Trang có các thẻ `Conversation` (thảo luận), `Commits`, `Checks` và `Files changed`. Mở `Files changed`: bạn thấy dòng thêm vào màu xanh, giống `git diff`. Rê chuột vào số dòng và bấm dấu `+` để để lại một bình luận ngay tại dòng đó. Bấm `Review changes`: bạn có ba lựa chọn là bình luận, chấp thuận (`Approve`) hoặc yêu cầu sửa (`Request changes`). Theo hiểu biết của mình, GitHub không cho tác giả chấp thuận pull request của chính mình; với kho cá nhân, bạn có thể gộp mà không cần chấp thuận.

**Bước 4: gộp.** Quay lại thẻ `Conversation` và bấm `Merge pull request`, rồi `Confirm merge`. Bấm `Delete branch` khi GitHub đề nghị xóa nhánh đã gộp.

**Bước 5: đồng bộ về máy.**

```bash
git switch main
git pull
git log --oneline --graph
git branch -d phuc/them-ghi-chu
git fetch --prune
```

Lịch sử có một **commit gộp** với dòng mô tả dạng `Merge pull request #1 from <tên-tài-khoản>/phuc/them-ghi-chu`. Lệnh `git branch -d` xóa nhánh ở máy, và `git fetch --prune` xóa bản ghi nhớ của nhánh đã bị xóa trên GitHub (như Bài 27).

**Tự kiểm tra.**

1. Bước nào ở trên tương ứng với bước nào trong Bài 27?

<details><summary>Xem đáp án</summary>

Bước 1 tương ứng việc đẩy nhánh tính năng, bước 3 tương ứng việc An xem nhánh bằng `git diff main`, bước 4 tương ứng `git merge --no-ff` rồi `git push`, và bước 5 tương ứng việc dọn nhánh.

</details>

2. Sau khi gộp trên web, vì sao phải chạy `git pull` ở máy?

<details><summary>Xem đáp án</summary>

Vì commit gộp được tạo trên máy chủ GitHub, kho trên máy bạn chưa có nó.

</details>

### Bài 41. Ba kiểu gộp pull request

**Mục tiêu:** Tự tạo ba pull request và gộp mỗi cái bằng một kiểu khác nhau, rồi so sánh lịch sử.

**Thời gian:** khoảng 30 phút.

**Bước 1: tạo ba nhánh, mỗi nhánh ba commit, và đẩy cả ba lên.** Lệnh `for` lặp qua ba tên nhánh.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git switch main
for n in merge squash rebase; do
  git switch -c pr-$n main
  for i in 1 2 3; do
    echo "// $n $i" >> bitops.cpp
    git commit -qam "pr-$n: buoc $i"
  done
  git push -u origin pr-$n
done
git switch main
```

**Bước 2: mở ba pull request.** Với mỗi nhánh `pr-merge`, `pr-squash`, `pr-rebase`, mở một pull request như Bài 40 (base là `main`).

**Bước 3: gộp mỗi cái bằng một kiểu.** Trên trang mỗi pull request, mũi tên nhỏ bên cạnh nút gộp mở danh sách kiểu gộp. Chọn:

- Pull request `pr-merge`: `Create a merge commit`.
- Pull request `pr-squash`: `Squash and merge`.
- Pull request `pr-rebase`: `Rebase and merge`.

Sau mỗi lần, xác nhận gộp. Nếu một kiểu không có trong danh sách, kho đang tắt kiểu đó trong `Settings`, mục `General`, phần `Pull Requests`; bạn có thể bật lại ở đó.

**Bước 4: so sánh lịch sử.**

```bash
git pull
git log --oneline --graph
```

Bạn nên thấy ba hình dạng khác nhau, đã mô phỏng ở Bài 12, Bài 18 và mục 7.10 của walkthrough: pull request `pr-merge` để lại ba commit cộng một commit gộp, `pr-squash` để lại **một** commit duy nhất thay cho ba, còn `pr-rebase` để lại ba commit thẳng hàng nhưng với mã commit mới.

**Tự kiểm tra.** Kiểu gộp nào làm mất từng commit nhỏ của người làm, và kiểu nào làm đổi mã commit?

<details><summary>Xem đáp án</summary>

`Squash and merge` nén ba commit thành một nên mất từng commit nhỏ. `Rebase and merge` giữ ba commit nhưng phát lại chúng nên mã commit đổi.

</details>

### Bài 42. Issue và tự động đóng bằng pull request

**Mục tiêu:** Ghi một việc cần làm thành issue và để pull request tự đóng nó khi được gộp.

**Thuật ngữ mới:** **Issue** là một mục trong danh sách việc của kho, có số thứ tự (ví dụ `#1`), tiêu đề, mô tả và người được giao.

**Thời gian:** khoảng 15 phút.

**Bước 1: tạo issue.** Trên GitHub, mở thẻ `Issues`, bấm `New issue`, điền tiêu đề `Them ham dem ung vien` và một dòng mô tả, rồi bấm `Submit new issue`. Ghi lại số issue (giả sử là `#N`).

**Bước 2: làm việc trên nhánh và nhắc issue trong pull request.**

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git switch main
git pull
git switch -c phuc/xu-ly-issue
echo "// xu ly issue" >> solver.cpp
git commit -am "solver: xu ly issue"
git push -u origin phuc/xu-ly-issue
```

Mở pull request cho nhánh này. Trong phần mô tả, viết một dòng `Fixes #N` (thay `N` bằng số issue thật).

**Bước 3: gộp và kiểm tra.** Gộp pull request. Theo hiểu biết của mình về GitHub, khi pull request chứa `Fixes #N` được gộp vào nhánh mặc định, issue `#N` tự đóng. Mở thẻ `Issues` để kiểm tra trạng thái `Closed`. Nếu issue chưa đóng, kiểm tra xem bạn đã viết đúng số issue và đã gộp vào `main` chưa.

**Tự kiểm tra.** Lợi ích của việc nối issue với pull request là gì?

<details><summary>Xem đáp án</summary>

Mỗi thay đổi trong kho gắn với một việc cụ thể, và việc tự đóng khi code được gộp, nên danh sách việc luôn khớp với tình trạng thật của mã.

</details>

### Bài 43. Xung đột trong pull request

**Mục tiêu:** Gặp một pull request có xung đột trên GitHub và giải quyết nó ở máy.

**Thời gian:** khoảng 25 phút.

**Bước 1: tạo hai nhánh cùng sửa một dòng, rồi mở hai pull request.**

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git switch main
git pull
git switch -c nhanh-a
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|int so = dem_ung_vien(tap_ung_vien.at(i));|' solver.cpp
git commit -am "nhanh-a: dung at(i)"
git push -u origin nhanh-a
git switch main
git switch -c nhanh-b
sed -i 's|int so = dem_ung_vien(tap_ung_vien\[i\]);|const int so = dem_ung_vien(tap_ung_vien[i]);|' solver.cpp
git commit -am "nhanh-b: dung const"
git push -u origin nhanh-b
```

Mở pull request cho `nhanh-a` và cho `nhanh-b` (base `main`).

**Bước 2: gộp `nhanh-a` trước.** Pull request `nhanh-b` lúc này sẽ báo `This branch has conflicts that must be resolved` và nút gộp bị khóa.

**Bước 3: giải quyết ở máy, đúng như Bài 13.**

```bash
git switch nhanh-b
git fetch
git merge origin/main
```

Git báo xung đột trong `solver.cpp`. Mở file, giữ cả hai ý (dòng cuối là `        const int so = dem_ung_vien(tap_ung_vien.at(i));`), xóa ba dòng dấu hiệu, rồi:

```bash
git add solver.cpp
git commit -m "Giai quyet xung dot voi main"
git push
```

**Bước 4: quay lại trang pull request `nhanh-b`.** Trang tự cập nhật, báo hết xung đột và nút gộp mở lại. Gộp nó.

**Tự kiểm tra.** Vì sao sau khi `git push` nhánh, pull request tự cập nhật?

<details><summary>Xem đáp án</summary>

Vì pull request gắn với **nhánh**, không gắn với một commit cố định. Khi nhánh có commit mới, trang pull request hiển thị theo nhánh.

</details>

### Bài 44. GitHub Actions: kiểm tra tự động đầu tiên

**Mục tiêu:** Tạo một workflow chạy tự động khi có pull request, và xem kết quả đạt hoặc không đạt.

**Thuật ngữ mới:** **GitHub Actions** cho phép GitHub tự chạy các lệnh khi có sự kiện trên kho. Một **workflow** là một file YAML trong thư mục `.github/workflows/` mô tả sự kiện nào kích hoạt và các bước chạy.

**Thời gian:** khoảng 25 phút.

**Bước 1: tạo workflow.** Tạo một nhánh mới và file workflow. Lệnh `g++ -fsyntax-only` kiểm tra cú pháp mà không tạo file; mình đã chạy thử chính lệnh này với hai file `bitops.cpp` và `solver.cpp` của bài mẫu và nó chạy được trên máy bạn. Nội dung YAML dưới đây đã được kiểm tra là hợp lệ về cú pháp, nhưng **chưa được chạy trên GitHub**.

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git switch main
git pull
git switch -c phuc/them-actions
mkdir -p .github/workflows
cat > .github/workflows/kiem-tra.yml << 'EOF'
name: kiem-tra
on:
  push:
    branches: [main]
  pull_request:
jobs:
  bien-dich:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Kiem tra cu phap C++
        run: g++ -std=c++20 -fsyntax-only bitops.cpp solver.cpp
EOF
git add .github
git commit -m "Them workflow kiem tra cu phap"
git push -u origin phuc/them-actions
```

Phiên bản `actions/checkout@v4` là phiên bản mình nhớ; hãy kiểm tra phiên bản hiện hành trên trang của action đó trước khi dùng cho dự án thật.

**Bước 2: mở pull request và xem kết quả.** Mở pull request cho nhánh này. Trong vài chục giây, trang pull request hiển thị một mục kiểm tra đang chạy, rồi dấu tích xanh nếu đạt. Mở thẻ `Actions` của kho để xem từng bước chạy và nhật ký của nó.

**Bước 3: cho nó thất bại để thấy dấu hiệu.** Sửa `solver.cpp` thành mã sai cú pháp rồi đẩy lên cùng nhánh:

```bash
echo "dong sai cu phap" >> solver.cpp
git commit -am "Co y lam hong cu phap"
git push
```

Pull request lúc này hiện dấu `X` đỏ. Mở `Actions` và đọc nhật ký: bạn thấy đúng thông báo lỗi mà `g++` in ra ở máy bạn.

**Bước 4: sửa lại cho đạt.**

```bash
git revert --no-edit HEAD
git push
```

Dấu tích xanh quay lại. Gộp pull request.

**Về chi phí.** Theo tài liệu của GitHub, Actions miễn phí cho kho công khai khi dùng máy chạy tiêu chuẩn, còn kho riêng tư của gói Free có 2.000 phút mỗi tháng, và máy chạy Windows tiêu thụ phút gấp 2 lần máy Linux. Workflow ở đây chạy trên `ubuntu-latest` (Linux) nên tiêu thụ ít nhất.

**Tự kiểm tra.** Workflow này cho bạn biết điều gì mà Git một mình không cho biết (nhớ lại Bài 29)?

<details><summary>Xem đáp án</summary>

Nó tự build mã sau mỗi thay đổi và báo ngay nếu mã không còn biên dịch được, kể cả khi Git gộp sạch không xung đột.

</details>

### Bài 45. Bảo vệ nhánh main

**Mục tiêu:** Cấm đẩy thẳng lên `main`, bắt buộc đi qua pull request.

**Thời gian:** khoảng 15 phút.

**Có làm được không còn tùy gói của bạn.** Theo tài liệu của GitHub, tính năng bảo vệ nhánh có trên kho công khai ở gói Free, và có cả trên kho riêng tư ở các gói trả phí như Pro và Team. Sinh viên đã xác minh có thể dùng gói Pro miễn phí qua GitHub Student Developer Pack. Vì kho `thuc-hanh-git-bai38` là riêng tư, nếu mục cài đặt dưới đây không có hoặc yêu cầu nâng cấp gói, **bỏ qua bài này**; điều đó cho bạn biết kho riêng tư cần gói trả phí.

**Bước 1: bật bảo vệ.** Trong kho, vào `Settings`, mục `Branches` (hoặc `Rules`), thêm một quy tắc cho nhánh `main` và chọn `Require a pull request before merging`. Lưu lại.

**Bước 2: thử đẩy thẳng lên `main`.**

```bash
git switch main
git pull
echo "// day thang" >> bitops.cpp
git commit -am "Thu day thang len main"
git push
```

Nếu quy tắc có hiệu lực, GitHub từ chối lần đẩy này (thông báo nói nhánh được bảo vệ và cần đi qua pull request). Mình chưa chạy thử nên không biết nguyên văn thông báo.

**Bước 3: dọn commit thử.** Vì commit này mới chỉ nằm trên máy bạn, hủy nó bằng `git reset --hard origin/main` (xem Bài 8).

**Tự kiểm tra.** Quy tắc bảo vệ nhánh giải quyết vấn đề nào của làm việc nhóm?

<details><summary>Xem đáp án</summary>

Nó ngăn ai đó vô tình đẩy thẳng lên `main` bỏ qua bước xem xét, nên `main` luôn chỉ chứa những gì đã đi qua pull request (và kiểm tra tự động nếu bạn bật).

</details>

### Bài 46. Đẩy tag và tạo Release

**Mục tiêu:** Đánh dấu một phiên bản và đưa nó lên GitHub dưới dạng Release.

**Thuật ngữ mới:** **Release** là một trang trên GitHub gắn với một tag, thường kèm ghi chú và file đính kèm, dùng để công bố một phiên bản.

**Thời gian:** khoảng 15 phút.

**Bước 1: tạo tag và đẩy lên.** Mặc định `git push` không đẩy tag (nhắc ở Bài 16).

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git switch main
git pull
git tag -a v0.1 -m "Ban nop thu lan 1"
git push origin v0.1
git ls-remote --tags origin
```

Lệnh cuối liệt kê các tag trên GitHub. Với tag có chú thích như `v0.1`, bạn thấy **hai** dòng: `refs/tags/v0.1` (đối tượng tag) và `refs/tags/v0.1^{}` (dấu `^{}` trỏ tới commit mà tag đó gắn vào). Mình đã chạy lệnh này với một kho cục bộ thay cho GitHub và thấy đúng hai dòng như vậy.

**Bước 2: tạo Release trên web.** Trên trang kho, bấm `Releases` (cột bên phải), `Create a new release` (hoặc `Draft a new release`). Chọn tag `v0.1`, điền tiêu đề và ghi chú, rồi bấm `Publish release`. Bạn có thể kéo thả một file (ví dụ file báo cáo PDF) vào ô đính kèm.

**Tự kiểm tra.** Vì sao bản nộp bài nên là một tag thay vì chỉ là một nhánh?

<details><summary>Xem đáp án</summary>

Vì tag đứng yên ở commit đã gắn, còn nhánh tự dời theo commit mới. Tag đảm bảo bạn luôn lấy lại đúng phiên bản đã nộp.

</details>

### Bài 47. Cài `gh` trên Windows và làm pull request bằng dòng lệnh

**Mục tiêu:** Có công cụ `gh` trên Windows và làm lại vòng pull request của Bài 40 chỉ bằng dòng lệnh.

**Thuật ngữ mới:** **`gh`** là chương trình dòng lệnh của GitHub, làm những việc của trang web (tạo pull request, gộp, mở issue) mà không cần mở trình duyệt.

**Thời gian:** khoảng 20 phút. Bài này **tùy chọn**: mọi việc đều làm được bằng trình duyệt như các bài trên.

**Lưu ý.** WSL của bạn đã có `gh` (bản 2.46.0) đăng nhập sẵn, nhưng để mọi thứ ở cùng một môi trường với Git for Windows, nên cài `gh` cho Windows. Bản trên `winget` là 2.102.0.

**Bước 1: cài.** Trong PowerShell hoặc Git Bash:

```bash
winget install --id GitHub.cli
```

Sau khi cài xong, **đóng và mở lại Git Bash** để nó nhận lệnh mới, rồi kiểm tra:

```bash
gh --version
```

**Bước 2: đăng nhập.**

```bash
gh auth login
```

`gh` hỏi vài câu bằng cách chọn mũi tên: chọn `GitHub.com`, giao thức `HTTPS`, và đăng nhập bằng trình duyệt (`Login with a web browser`). Làm theo hướng dẫn trên màn hình. Kiểm tra bằng:

```bash
gh auth status
```

**Bước 3: làm lại vòng pull request bằng dòng lệnh.** Các cờ dưới đây mình đã kiểm tra tồn tại trong phần trợ giúp của `gh` (`gh pr create --help`, `gh pr merge --help`).

```bash
cd "/d/Sudoku final project graph theory/thuc-hanh-git/bai38"
git switch main
git pull
git switch -c phuc/bang-gh
echo "// bang gh" >> solver.cpp
git commit -am "solver: them bang gh"
git push -u origin phuc/bang-gh
gh pr create --fill --base main
gh pr view --web
gh pr merge --merge --delete-branch
git switch main
git pull
git log --oneline --graph
```

Lệnh `gh pr create --fill` tạo pull request và lấy tiêu đề, mô tả từ commit. `gh pr view --web` mở nó trong trình duyệt. `gh pr merge --merge --delete-branch` gộp bằng kiểu commit gộp và xóa nhánh. Thay `--merge` bằng `--squash` hoặc `--rebase` để dùng hai kiểu còn lại.

**Dọn dẹp sau khi luyện tập xong.** Khi không cần kho luyện tập nữa, xóa nó: trên GitHub vào `Settings` của kho, kéo xuống vùng `Danger Zone`, bấm `Delete this repository` và gõ lại tên kho để xác nhận. Việc này không thể hoàn tác. Thư mục `thuc-hanh-git` trên máy bạn xóa bằng cách thông thường.

---

## Phụ lục: bảng tra lệnh nhanh

| Lệnh | Việc làm | Bài |
| --- | --- | --- |
| `git init -b main` | Biến thư mục hiện tại thành kho, nhánh đầu tiên tên `main` | 1 |
| `git status, git status --short` | Xem trạng thái các file | 1, 2 |
| `git add <file>, git add -A` | Chọn thay đổi đưa vào commit kế tiếp | 1, 2 |
| `git commit -m "..."` | Lưu các thay đổi đã chọn, kèm dòng mô tả | 1 |
| `git commit -am "..."` | `add` các file đã theo dõi rồi `commit` | 3 |
| `git diff, git diff --cached` | Xem thay đổi chưa chuẩn bị, đã chuẩn bị | 2 |
| `git log, --oneline, --stat, --graph, --all` | Xem lịch sử theo nhiều cách | 3, 10 |
| `git show <commit>` | Xem một commit kèm nội dung thay đổi | 3 |
| `.gitignore, git check-ignore -v` | Loại file khỏi sự theo dõi, hỏi vì sao một file bị bỏ qua | 4 |
| `git restore <file>, git restore --staged <file>` | Bỏ thay đổi chưa lưu, bỏ file khỏi vùng chuẩn bị | 5 |
| `git commit --amend` | Sửa commit cuối | 6 |
| `git stash push / list / pop` | Cất tạm và lấy lại việc đang làm dở | 7 |
| `git reset --soft / --mixed / --hard` | Lùi nhánh về commit cũ, giữ ở các mức khác nhau | 8 |
| `git reflog` | Nhật ký các lần HEAD đổi chỗ, để cứu commit đã mất | 8, 36 |
| `git revert <commit>` | Tạo commit mới đảo ngược một commit cũ | 9 |
| `git branch, git switch, git switch -c` | Xem nhánh, chuyển nhánh, tạo nhánh mới | 10 |
| `git merge <nhánh>, --no-ff, --abort` | Gộp nhánh; luôn tạo commit gộp; hủy lần gộp dở | 11, 12, 13 |
| `git branch -d, git branch -f` | Xóa nhánh đã gộp; ép nhánh trỏ về commit khác | 11, 35 |
| `git merge-base` | Tìm commit gốc chung của hai nhánh | 14 |
| `git config merge.conflictStyle diff3` | Xung đột hiển thị thêm bản gốc | 14 |
| `git cherry-pick <commit>` | Chép một commit sang nhánh hiện tại | 15 |
| `git tag, git tag -a` | Đánh dấu một phiên bản | 16, 46 |
| `git bisect start / run / reset` | Tìm commit gây lỗi bằng tìm kiếm nhị phân | 17 |
| `git rebase <nhánh>` | Phát lại commit của bạn lên đầu nhánh khác | 18 |
| `git shortlog -sn, git blame, git log --author, -S` | Truy vết theo người, theo dòng, theo nội dung | 19 |
| `git cat-file -p, git ls-tree, git hash-object` | Nhìn vào bên trong kho | 20 |
| `git clone, git remote -v, git remote add` | Lấy kho về; xem và khai báo kho từ xa | 21, 38 |
| `git push, git push -u origin <nhánh>` | Đẩy lên kho từ xa; ghi nhớ nhánh theo dõi | 21 |
| `git fetch, git pull, git pull --rebase` | Tải về; tải về rồi gộp; tải về rồi rebase | 22, 26 |
| `git push --force-with-lease` | Đẩy ép an toàn sau khi viết lại lịch sử | 28 |
| `git fetch --prune, git push origin --delete <nhánh>` | Dọn nhánh theo dõi cũ; xóa nhánh trên kho từ xa | 27 |
| `git log origin/main..HEAD, git branch -vv` | Xem mình đi trước hay đứng sau kho từ xa | 30 |
| `git rm -r --cached <thư mục>` | Bỏ thư mục khỏi sự theo dõi, giữ trên đĩa | 31, 32 |
| `git ls-files --eol, .gitattributes` | Xem và đồng nhất kiểu xuống dòng | 34 |
| `git switch --detach, git branch <tên> <commit>` | Đứng ở một commit; giữ lại commit bị bỏ lại | 36 |
| `gh pr create / merge / view` | Pull request bằng dòng lệnh | 47 |
