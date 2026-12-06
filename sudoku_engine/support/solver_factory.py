from enum import Enum
from typing import List

from ..search.first_uncolored_selector import FirstUncoloredSelector
from ..search.max_saturation_selector import MaxSaturationSelector, TieBreak
from ..solvers.backtracking_solver import BacktrackingSolver
from ..solvers.greedy_coloring_solver import GreedyColoringSolver
from ..solvers.solver import Solver


class SolverKind(Enum):
    """4 thuật toán chính dùng để so sánh trong đồ án."""
    PLAIN_BACKTRACKING = 0
    DSATUR_BACKTRACKING = 1
    GREEDY_FIXED_ORDER = 2
    GREEDY_DSATUR = 3


class SolverFactory:
    """Nơi lắp ráp sẵn Solver và Selector tương ứng theo SolverKind."""

    @staticmethod
    def create(
        kind: SolverKind,
        tieBreak: TieBreak = TieBreak.LOWEST_INDEX,
    ) -> Solver:
        # Mỗi lần gọi trả về một instance mới hoàn toàn để tránh dính state cũ
        if kind == SolverKind.PLAIN_BACKTRACKING:
            return BacktrackingSolver(FirstUncoloredSelector())
        if kind == SolverKind.DSATUR_BACKTRACKING:
            return BacktrackingSolver(MaxSaturationSelector(tieBreak))
        if kind == SolverKind.GREEDY_FIXED_ORDER:
            return GreedyColoringSolver(FirstUncoloredSelector())
        if kind == SolverKind.GREEDY_DSATUR:
            return GreedyColoringSolver(MaxSaturationSelector(tieBreak))
        raise ValueError(f"Chưa hỗ trợ loại bộ giải: {kind}")

    @staticmethod
    def allKinds() -> List[SolverKind]:
        return [
            SolverKind.PLAIN_BACKTRACKING,
            SolverKind.DSATUR_BACKTRACKING,
            SolverKind.GREEDY_FIXED_ORDER,
            SolverKind.GREEDY_DSATUR,
        ]

    @staticmethod
    def displayName(kind: SolverKind) -> str:
        names = {
            SolverKind.PLAIN_BACKTRACKING: "Quay lui thường",
            SolverKind.DSATUR_BACKTRACKING: "Quay lui DSATUR",
            SolverKind.GREEDY_FIXED_ORDER: "Tham lam thứ tự cố định",
            SolverKind.GREEDY_DSATUR: "Tham lam DSATUR",
        }
        return names[kind]

    @staticmethod
    def description(kind: SolverKind) -> str:
        descriptions = {
            SolverKind.PLAIN_BACKTRACKING: (
                "Quay lui duyệt từ trên xuống dưới, trái sang phải."
            ),
            SolverKind.DSATUR_BACKTRACKING: (
                "Quay lui kết hợp DSATUR, ưu tiên điền ô còn ít lựa chọn nhất."
            ),
            SolverKind.GREEDY_FIXED_ORDER: (
                "Tham lam không quay lui theo thứ tự cố định, hết màu là dừng."
            ),
            SolverKind.GREEDY_DSATUR: (
                "Tham lam chọn ô bão hòa cao nhất, không quay lui."
            ),
        }
        return descriptions[kind]