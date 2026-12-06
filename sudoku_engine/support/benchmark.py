from dataclasses import dataclass, field
from typing import Iterator

from ..basic_types import Nanos
from ..model.puzzle import Puzzle
from ..results.solve_result import SearchStats, SolveLimits, SolveStatus
from ..solvers.solver import Solver
from .verification import SolutionVerifier


@dataclass(slots=True)
class BenchmarkSummary:
    """Số liệu tổng hợp sau một lần chạy thực nghiệm để lập bảng so sánh."""
    puzzleCount: int = 0
    solvedCount: int = 0
    stuckCount: int = 0
    unsolvableCount: int = 0
    limitCount: int = 0
    invalidCount: int = 0
    totalStats: SearchStats = field(default_factory=SearchStats)
    totalNanos: Nanos = 0
    hardestIndex: int = -1
    hardestNodes: int = 0

    def puzzlesPerSecond(self) -> float:
        if self.totalNanos <= 0:
            return 0.0
        return self.puzzleCount / (self.totalNanos / 1_000_000_000)

    def meanNodes(self) -> float:
        if self.puzzleCount == 0:
            return 0.0
        return self.totalStats.nodes / self.puzzleCount

    def successRate(self) -> float:
        if self.puzzleCount == 0:
            return 0.0
        return self.solvedCount / self.puzzleCount


class BenchmarkRunner:
    """Chạy một bộ giải qua nhiều đề liên tiếp, kiểm chứng lời giải và gom thống kê."""

    @staticmethod
    def run(
        solver: Solver,
        puzzles: Iterator[Puzzle],
        limits: SolveLimits = SolveLimits.defaults(),
        maxPuzzles: int = 0,
    ) -> BenchmarkSummary:
        summary = BenchmarkSummary()

        for puzzle in puzzles:
            if maxPuzzles > 0 and summary.puzzleCount >= maxPuzzles:
                break

            result = solver.solve(puzzle, limits)

            # Bất biến N1: có lời giải là phải kiểm tra lại ngay, sai thì dừng hẳn
            if result.status == SolveStatus.SOLVED:
                if result.firstSolution is None:
                    raise RuntimeError(
                        f"Đề thứ {summary.puzzleCount}: báo SOLVED nhưng không có firstSolution."
                    )
                check = SolutionVerifier.verify(puzzle, result.firstSolution)
                if not check.ok:
                    raise RuntimeError(
                        f"Đề thứ {summary.puzzleCount} ra lời giải sai: {check.message()}"
                    )
                summary.solvedCount += 1
            elif result.status == SolveStatus.STUCK:
                summary.stuckCount += 1
            elif result.status == SolveStatus.UNSOLVABLE:
                summary.unsolvableCount += 1
            elif result.status == SolveStatus.LIMIT_REACHED:
                summary.limitCount += 1
            elif result.status == SolveStatus.INVALID_PUZZLE:
                summary.invalidCount += 1

            # Cập nhật đề khó nhất (tốn nhiều nodes nhất)
            if summary.hardestIndex == -1 or result.stats.nodes > summary.hardestNodes:
                summary.hardestIndex = summary.puzzleCount
                summary.hardestNodes = result.stats.nodes

            summary.totalStats.add(result.stats)
            summary.totalNanos += result.elapsedNanos
            summary.puzzleCount += 1

        return summary