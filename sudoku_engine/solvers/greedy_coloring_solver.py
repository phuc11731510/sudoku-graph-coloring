from sudoku_engine.basic_types import Vertex, NO_VERTEX
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.results.solve_result import SolveLimits, SolveResult, SearchStats, SolveStatus
from sudoku_engine.results.step_event import StepEvent
from sudoku_engine.search.vertex_selector import VertexSelector
from sudoku_engine.solvers.solver import Solver
from sudoku_engine.model.board import Board
from sudoku_engine.model.color_set_ops import ColorSetOps
from copy import copy
import time


class GreedyColoringSolver(Solver):
  """Tô màu tham lam không quay lui: chọn đỉnh, tô màu nhỏ nhất còn dùng được,
  hết màu thì dừng thất bại với STUCK
  Với FirstUncoloredSelector là tham lam theo thứ tự cố định, với MaxSaturationSelector là DSATUR tham lam
  Bất biến:
  Y1. Không bao giờ gọi unassign: backtracks luôn bằng 0
  Y2. Số nút bằng số đỉnh đã tô thêm vào
  """

  # Ghi đè Solver.KIND_NAME: tên kiểu của bộ giải này
  KIND_NAME: str = "greedy"

  # Đỉnh vừa chọn ở bước trước, đưa cho bộ chọn làm gợi ý
  _previous: Vertex

  def __init__(self, selector: VertexSelector) -> None:
    """Tạo bộ giải tô màu tham lam dùng bộ chọn đỉnh đã cho, chưa có lần giải nào"""
    super().__init__(selector)
    self._previous = NO_VERTEX

  def begin(self, puzzle: Puzzle, limits: SolveLimits) -> None:
    """Dựng bảng, đặt previous = NO_VERTEX"""
    self._limits = limits
    self._stats = SearchStats()
    self._previous = NO_VERTEX
    self._board = Board.fromPuzzle(puzzle)
    self._finished = self._board is None
    
  def step(self) -> StepEvent:
    """Chọn đỉnh. Bảng đầy thì ghi lời giải và kết thúc SOLVED, hết màu thì kết thúc STUCK,
    ngược lại tô màu nhỏ nhất còn dùng được. Mỗi lần gọi tô đúng một đỉnh hoặc kết thúc"""
    if self._finished:
      self._lastEvent = StepEvent.finished()
      return self._lastEvent
    
    self._advance()
    return self._lastEvent

  def solve(self, puzzle: Puzzle, limits: SolveLimits) -> SolveResult:
    """Chạy trọn vẹn không sinh sự kiện, vòng lặp nội bộ gọi _advance (không ảo)"""
    start = time.perf_counter_ns()
    
    self.begin(puzzle, limits)
    
    while not self._finished:
      self._advance()
    
    elapsed = time.perf_counter_ns() - start
    result = self.result()
    
    result.elapsedNanos = elapsed
    return result

  def _advance(self) -> None:
    """Một nút của thuật toán tham lam: tô thêm đúng một đỉnh hoặc kết thúc (điều kiện: chưa kết thúc)
    Hàm nóng, không cấp phát"""
    v = self._selector.select(self._board, self._previous)
    
    if v == NO_VERTEX:
      self._finished = True
      self._lastEvent = StepEvent.solutionFound()
      return
    
    available = self._board.availableColors(v)
    n = ColorSetOps.size(available)
    
    if n==0:
      self._stats.deadEnds += 1
      self._finished = True
      self._lastEvent = StepEvent.finished()
      return
    
    if n == 1:
      self._stats.forcedMoves += 1
    else:
      self._stats.choicePoints += 1
      
    c = ColorSetOps.lowest(available)
    self._board.assign(v, c)
    self._stats.nodes += 1
    self._previous = v
    self._lastEvent = StepEvent.assign(v, c)
    

  def result(self) -> SolveResult:
    """SOLVED với lời giải, hoặc STUCK với số nút đã tô được"""
    if self._board is None:
      status = SolveStatus.INVALID_PUZZLE
    elif self._board.isComplete():
      status = SolveStatus.SOLVED
    else:
      status = SolveStatus.STUCK
      
    solved = status == SolveStatus.SOLVED
    
    return SolveResult(status,
                       tuple(self._board.colorArray()) if solved else None,
                       solutionCount=1 if solved else 0,
                       exhausted=False,
                       stats=copy(self._stats))


if __name__ == '__main__':
  from sudoku_engine.results.step_event import StepKind
  from sudoku_engine.search.first_uncolored_selector import FirstUncoloredSelector
  from sudoku_engine.search.max_saturation_selector import MaxSaturationSelector

  SAMPLE = ("53..7...." "6..195..." ".98....6." "8...6...3" "4..8.3..1"
            "7...2...6" ".6....28." "...419..5" "....8..79")
  SOLVED = ("534678912" "672195348" "198342567" "859761423" "426853791"
            "713924856" "961537284" "287419635" "345286179")
  CONFLICT = "55" + SAMPLE[2:]
  # Ô 0 thấy đủ 1..9 qua hàng, cột và khối nhưng không có ô cho sẵn nào trùng nhau
  UNSOLVABLE = "." + "12345678" + "9" + "." * 71
  FIRST, SAT = FirstUncoloredSelector(), MaxSaturationSelector()

  def checkT1(result):
    s = result.stats
    return s.choicePoints + s.forcedMoves + s.deadEnds == s.nodes + 1 - result.solutionCount

  def checkSolution(solution):
    assert solution is not None and len(solution) == 81
    b = Board.fromPuzzle(Puzzle.fromString("".join(str(c) for c in solution)))
    assert b is not None and b.isComplete() and b.checkInvariants()

  def stepThrough(solver, text, limits):
    solver.begin(Puzzle.fromString(text), limits)
    events = []
    while not solver.isFinished():
      before = list(solver.board().colors)
      events.append(solver.step())
      after = solver.board().colors
      assert sum(a != b for a, b in zip(before, after)) <= 1          # S2
    return solver, events

  # Tên gồm kiểu bộ giải và chiến lược chọn đỉnh
  assert GreedyColoringSolver.KIND_NAME == "greedy"
  assert GreedyColoringSolver(FIRST).name() == "greedy + first-uncolored"
  assert GreedyColoringSolver(SAT).name() == "greedy + max-saturation"

  # Đề mẫu, thứ tự cố định: dừng STUCK ở ô 8 sau 5 nút
  first = GreedyColoringSolver(FIRST).solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert first.status == SolveStatus.STUCK and first.elapsedNanos > 0
  assert (first.stats.nodes, first.stats.backtracks) == (5, 0)
  assert (first.stats.choicePoints, first.stats.forcedMoves, first.stats.deadEnds) == (4, 1, 1)
  assert first.solutionCount == 0 and first.firstSolution is None and not first.exhausted
  assert checkT1(first)

  # Đề mẫu, DSATUR tham lam: tô đủ 51 ô, không quay lui
  sat = GreedyColoringSolver(SAT).solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert sat.status == SolveStatus.SOLVED
  assert (sat.stats.nodes, sat.stats.backtracks) == (51, 0)
  assert (sat.stats.choicePoints, sat.stats.forcedMoves, sat.stats.deadEnds) == (0, 51, 0)
  assert sat.solutionCount == 1 and not sat.exhausted and not sat.isUnique()
  assert checkT1(sat)
  checkSolution(sat.firstSolution)

  # solve ghi đè phải cho cùng kết quả với solve mặc định của Solver
  fallback = Solver.solve(GreedyColoringSolver(SAT), Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert (fallback.status, fallback.firstSolution, fallback.solutionCount, fallback.exhausted) == \
         (sat.status, sat.firstSolution, sat.solutionCount, sat.exhausted)
  assert fallback.stats == sat.stats

  # solutionLimit không có tác dụng với tham lam: chỉ đi một đường
  ignoredLimit = GreedyColoringSolver(SAT).solve(Puzzle.fromString(SAMPLE), SolveLimits(0, 2))
  assert ignoredLimit.status == SolveStatus.SOLVED and ignoredLimit.solutionCount == 1
  assert not ignoredLimit.exhausted and not ignoredLimit.isUnique()
  assert ignoredLimit.stats == sat.stats

  # Chế độ từng bước, first-uncolored: 5 ASSIGN rồi FINISHED
  steppedFirst, firstEvents = stepThrough(GreedyColoringSolver(FIRST), SAMPLE, SolveLimits.defaults())
  steppedFirstResult = steppedFirst.result()
  assert steppedFirstResult.elapsedNanos == 0
  assert (steppedFirstResult.status, steppedFirstResult.firstSolution, steppedFirstResult.solutionCount,
          steppedFirstResult.exhausted) == \
         (first.status, first.firstSolution, first.solutionCount, first.exhausted)
  assert steppedFirstResult.stats == first.stats
  assert firstEvents[0] == StepEvent.assign(2, 1)
  assert firstEvents[-1].kind == StepKind.FINISHED
  assert len(firstEvents) == first.stats.nodes + first.stats.backtracks + 1

  # Chế độ từng bước, DSATUR: 51 ASSIGN, 1 SOLUTION_FOUND, 1 FINISHED
  steppedSat, satEvents = stepThrough(GreedyColoringSolver(SAT), SAMPLE, SolveLimits.defaults())
  steppedSatResult = steppedSat.result()
  assert steppedSatResult.elapsedNanos == 0
  assert (steppedSatResult.status, steppedSatResult.firstSolution, steppedSatResult.solutionCount,
          steppedSatResult.exhausted) == \
         (sat.status, sat.firstSolution, sat.solutionCount, sat.exhausted)
  assert steppedSatResult.stats == sat.stats
  assert satEvents[0] == StepEvent.assign(40, 5)
  assert satEvents[-1].kind == StepKind.SOLUTION_FOUND
  assert len(satEvents) == sat.stats.nodes + sat.stats.backtracks + sat.solutionCount

  # S3: sau khi kết thúc, step thêm không đổi bảng hay thống kê
  frozenBoard = list(steppedSat.board().colors)
  frozenStats = copy(steppedSat.stats())
  assert steppedSat.step() == StepEvent.finished()
  assert list(steppedSat.board().colors) == frozenBoard
  assert steppedSat.stats() == frozenStats

  # Đề vô nghiệm ngay tại gốc: chọn ô 0, hết màu, STUCK với 0 nút
  rootStuck = GreedyColoringSolver(FIRST).solve(Puzzle.fromString(UNSOLVABLE), SolveLimits.defaults())
  assert rootStuck.status == SolveStatus.STUCK
  assert rootStuck.stats.nodes == 0 and rootStuck.stats.deadEnds == 1
  assert rootStuck.solutionCount == 0 and checkT1(rootStuck)

  # Đề có ô cho sẵn xung đột: INVALID_PUZZLE, không có nút nào
  invalid = GreedyColoringSolver(FIRST).solve(Puzzle.fromString(CONFLICT), SolveLimits.defaults())
  assert invalid.status == SolveStatus.INVALID_PUZZLE
  assert invalid.firstSolution is None and invalid.solutionCount == 0
  assert invalid.stats.nodes == 0 and not invalid.exhausted

  # Đề đã giải sẵn: SOLVED với 0 nút, lời giải đúng bằng đề
  given = GreedyColoringSolver(FIRST).solve(Puzzle.fromString(SOLVED), SolveLimits.defaults())
  assert given.status == SolveStatus.SOLVED and given.stats.nodes == 0
  assert given.solutionCount == 1 and given.firstSolution == tuple(int(ch) for ch in SOLVED)
  assert checkT1(given)

  # begin dùng lại bộ giải: đặt lại thống kê và trạng thái
  reuse = GreedyColoringSolver(FIRST)
  reuse.solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  reuse.begin(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert not reuse.isFinished() and reuse.stats() == SearchStats()
  assert reuse.board().uncoloredCount == 51
  reuse.begin(Puzzle.fromString(CONFLICT), SolveLimits.defaults())
  assert reuse.isFinished() and reuse.board() is None

  print("Tất cả phép thử của GreedyColoringSolver đều qua")