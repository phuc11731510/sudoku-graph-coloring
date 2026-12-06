from dataclasses import dataclass
from enum import Enum
from typing import Sequence

from ..basic_types import Color, NO_VERTEX, Vertex
from ..model.puzzle import Puzzle
from ..model.sudoku_graph import SudokuGraph


class VerificationError(Enum):
    """Mã lỗi khi kiểm tra lại một bảng lời giải."""
    NONE = 0
    COLOR_OUT_OF_RANGE = 1   # màu ngoài 0..9
    UNCOLORED_VERTEX = 2     # còn ô trống (màu 0)
    GIVEN_CHANGED = 3        # sửa mất số đề cho sẵn
    ADJACENT_SAME_COLOR = 4  # hai ô kề nhau trùng màu


@dataclass(frozen=True, slots=True)
class VerificationResult:
    """Kết quả kiểm tra lời giải, kèm tọa độ đỉnh lỗi để UI tô sáng."""
    ok: bool
    error: VerificationError = VerificationError.NONE
    vertexA: Vertex = NO_VERTEX
    vertexB: Vertex = NO_VERTEX

    def message(self) -> str:
        if self.ok:
            return "Lời giải hợp lệ."
        if self.error == VerificationError.COLOR_OUT_OF_RANGE:
            return f"Ô {self.vertexA} có màu nằm ngoài khoảng 0..9."
        if self.error == VerificationError.UNCOLORED_VERTEX:
            return f"Ô {self.vertexA} chưa được điền số."
        if self.error == VerificationError.GIVEN_CHANGED:
            return f"Ô cho sẵn {self.vertexA} bị thay đổi."
        if self.error == VerificationError.ADJACENT_SAME_COLOR:
            return f"Ô {self.vertexA} và ô {self.vertexB} kề nhau nhưng trùng màu."
        return "Lời giải không hợp lệ."


class SolutionVerifier:
    """Kiểm tra lại lời giải từ đầu theo đúng luật đồ thị, không phụ thuộc vào Board."""

    @staticmethod
    def verify(puzzle: Puzzle, colors: Sequence[Color]) -> VerificationResult:
        # Kiểm tra từng ô: màu hợp lệ, không để trống, không sửa ô đề cho sẵn
        for v in range(81):
            c = colors[v]
            if c < 0 or c > 9:
                return VerificationResult(
                    False,
                    VerificationError.COLOR_OUT_OF_RANGE,
                    vertexA=v,
                )
            if c == 0:
                return VerificationResult(
                    False,
                    VerificationError.UNCOLORED_VERTEX,
                    vertexA=v,
                )

            given = puzzle.color(v)
            if given != 0 and c != given:
                return VerificationResult(
                    False,
                    VerificationError.GIVEN_CHANGED,
                    vertexA=v,
                )

        # Quét hết 810 cạnh của đồ thị Sudoku: hai ô kề nhau không được trùng màu
        for u, v in SudokuGraph.edges():
            if colors[u] == colors[v]:
                return VerificationResult(
                    False,
                    VerificationError.ADJACENT_SAME_COLOR,
                    vertexA=u,
                    vertexB=v,
                )

        return VerificationResult(True, VerificationError.NONE)