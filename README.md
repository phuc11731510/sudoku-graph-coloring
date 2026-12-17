# Giải Sudoku bằng thuật toán tô màu đồ thị

## Chạy chương trình chính

Chương trình chính là giao diện PySide6 trong `gui/`. Cần Python 3.13 và PySide6 6.9.2. Mở PowerShell tại thư mục gốc dự án:

```powershell
py -m pip install PySide6==6.9.2
py -m gui.main
```

Không chạy `py gui\main.py` trực tiếp; hãy chạy `py -m gui.main` từ thư mục gốc để import được cả `gui` và `sudoku_engine`.

Hướng dẫn chi tiết, kịch bản demo và các lỗi thường gặp: `Walkthrough/walkthrough-dong-bo-gui.md`.
