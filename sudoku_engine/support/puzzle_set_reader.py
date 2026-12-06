from typing import Iterator, Optional, TextIO

from ..model.puzzle import Puzzle


class PuzzleSetReader:
    """Đọc tập đề Sudoku từng dòng một từ file text để tránh tốn RAM."""

    def __init__(self, path: str) -> None:
        self._path: str = path
        self._lineNumber: int = 0
        self._file: Optional[TextIO] = open(path, "r", encoding="utf-8")

    @classmethod
    def open(cls, path: str) -> "PuzzleSetReader":
        return cls(path)

    @property
    def path(self) -> str:
        return self._path

    @property
    def lineNumber(self) -> int:
        return self._lineNumber

    def next(self) -> Optional[Puzzle]:
        if self._file is None:
            return None

        for raw_line in self._file:
            self._lineNumber += 1
            line = raw_line.strip()
            # Bỏ qua dòng trống và dòng comment bắt đầu bằng '#'
            if not line or line.startswith("#"):
                continue
            return Puzzle.fromString(line)

        return None

    def close(self) -> None:
        if self._file is not None:
            self._file.close()
            self._file = None

    # Cho phép dùng trực tiếp trong vòng lặp `for puzzle in reader:`
    def __iter__(self) -> Iterator[Puzzle]:
        return self

    def __next__(self) -> Puzzle:
        puzzle = self.next()
        if puzzle is None:
            raise StopIteration
        return puzzle

    # Hỗ trợ dùng với `with PuzzleSetReader.open(...) as reader:` để tự đóng file
    def __enter__(self) -> "PuzzleSetReader":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()