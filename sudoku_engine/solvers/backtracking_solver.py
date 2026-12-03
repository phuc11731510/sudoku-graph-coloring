from typing import Generator

from sudoku_engine.basic_types import NO_VERTEX, Color, Vertex
from sudoku_engine.model.board import Board
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.results.solve_result import SearchStats, SolveLimits, SolveResult, SolveStatus
from sudoku_engine.results.step_event import StepEvent
from sudoku_engine.search.vertex_selector import VertexSelector
from sudoku_engine.solvers.solver import Solver
from sudoku_engine.model.color_set_ops import ColorSetOps
import time
from copy import copy


class BacktrackingSolver(Solver):
  """Quay lui chính xác bằng đệ quy: thử từng màu còn dùng được,
  gặp ngõ cụt thì trả về để lời gọi cha thử màu khác
  Với FirstUncoloredSelector là quay lui thường, với MaxSaturationSelector là quay lui DSATUR
  Hàm đệ quy _search là generator (yield mỗi lần tô hoặc gỡ), các lời gọi lồng nhau nối bằng yield from
  Bất biến:
  B1. Các đỉnh đang tô trên đường đệ quy đều khác nhau và là đỉnh chưa tô lúc đầu,
      độ sâu đệ quy bằng số đỉnh đó
  B2. remaining chỉ chứa các màu chưa thử ở đỉnh của lời gọi đó và nằm trong tập ứng viên lúc chọn
  B3. Khi một lời gọi bắt đầu chọn đỉnh, bảng chứa đúng các ô cho sẵn và các ô đang tô trên đường đệ quy
  """

  # Ghi đè Solver.KIND_NAME: tên kiểu của bộ giải này
  KIND_NAME: str = "backtracking"

  # Generator của lần giải hiện tại, tạo ở begin từ _search(0, NO_VERTEX)
  # Hết generator nghĩa là lần giải đã kết thúc
  _events: Generator[StepEvent, None, None] | None
  # Số lời giải đã tìm thấy
  _solutionCount: int
  # Lời giải đầu tiên (bản sao), nếu có
  _firstSolution: tuple[Color, ...] | None
  # Đã duyệt hết không gian tìm kiếm chưa (lùi về gốc)
  _exhausted: bool

  def __init__(self, selector: VertexSelector) -> None:
    """Tạo bộ giải quay lui dùng bộ chọn đỉnh đã cho, chưa có lần giải nào và chưa có generator"""
    super().__init__(selector)
    self._events = None
    self._solutionCount = 0
    self._firstSolution = None
    self._exhausted = False

  def begin(self, puzzle: Puzzle, limits: SolveLimits) -> None:
    """Dựng bảng, tạo generator _search(0, NO_VERTEX), xóa thống kê"""
    self._limits = limits
    self._stats = SearchStats()
    self._solutionCount = 0
    self._firstSolution = None
    self._exhausted = False
    self._board = Board.fromPuzzle(puzzle)
    if self._board is None: self._finished = True
    else: self._finished = False
    
    self._events = None
    if self._board is not None:
      self._events = self._search(0, NO_VERTEX)
      

  def step(self) -> StepEvent:
    """Chạy generator đến sự kiện kế tiếp (next(events)) và trả về sự kiện đó
    Hết generator thì đánh dấu kết thúc"""
    if self._finished:
      self._lastEvent = StepEvent.finished()
      return self._lastEvent
    
    try:
      self._lastEvent = next(self._events)
    except StopIteration:
      self._finished = True
      self._lastEvent = StepEvent.finished()
      
    return self._lastEvent

  def solve(self, puzzle: Puzzle, limits: SolveLimits) -> SolveResult:
    """Đo thời gian quanh begin và vòng lặp chạy hết generator _search, bỏ qua các sự kiện"""
    start = time.perf_counter_ns()
    self.begin(puzzle, limits)
    
    if self._events is not None:
      for _ in self._events: pass
      self._finished = True
      
    elapsed = time.perf_counter_ns() - start
    result = self.result()
    result.elapsedNanos = elapsed
    return result

  def _search(self, depth: int, previous: Vertex) -> Generator[StepEvent, None, None]:
    """Hàm đệ quy, mỗi lời gọi làm theo thứ tự:
    (1) v = selector.select(board, previous)
    (2) v là NO_VERTEX thì bảng đã đầy: tăng solutionCount, lưu bản sao lời giải đầu,
        dừng cả cây khi solutionCount chạm solutionLimit, rồi trả về
    (3) remaining = availableColors(v), theo số màu tăng deadEnds (0 màu, trả về ngay),
        forcedMoves (1 màu) hoặc choicePoints (từ 2 màu)
    (4) lặp khi remaining khác rỗng: nếu chạm maxNodes thì dừng trước khi tô
        (lần chọn đỉnh của lời gọi này đã được đếm, nên T1 vẫn đúng); ngược lại
        assign(v, c), tăng nodes, cập nhật maxDepth, yield ASSIGN,
        yield from _search(depth + 1, v), nếu cây chưa bị dừng thì unassign(v),
        tăng backtracks, yield UNASSIGN
    (5) hết màu thì trả về cho lời gọi cha thử màu khác
    Hàm nóng nhất của engine"""
    v = self._selector.select(self._board, previous)
    
    if v == NO_VERTEX:
      self._solutionCount += 1
      
      if self._firstSolution is None:
        self._firstSolution = tuple(self._board.colorArray())
        
      yield StepEvent.solutionFound()
      
    else:
      remaining = self._board.availableColors(v)
      n = ColorSetOps.size(remaining)
      
      if n == 0:
        self._stats.deadEnds += 1
      else:
        if n == 1:
          self._stats.forcedMoves += 1
        else:
          self._stats.choicePoints += 1
        
        while remaining != 0:
          if (self._limits.maxNodes > 0 and self._stats.nodes >= self._limits.maxNodes):
            return
          
          c = ColorSetOps.lowest(remaining)
          remaining = ColorSetOps.remove(remaining, c)
          self._board.assign(v, c)
          self._stats.nodes += 1
          
          if depth + 1 > self._stats.maxDepth:
            self._stats.maxDepth = depth + 1
          yield StepEvent.assign(v, c)
          
          yield from self._search(depth + 1, v)
          
          if (self._solutionCount >= self._limits.solutionLimit or
              (self._limits.maxNodes > 0 and 
               self._stats.nodes >= self._limits.maxNodes)):
            return
          
          old = self._board.unassign(v)
          self._stats.backtracks += 1
          yield StepEvent.unassign(v, old)
    
    hitSolutionLimit = self._solutionCount >= self._limits.solutionLimit
    hitNodeLimit = self._limits.maxNodes > 0 and self._stats.nodes >= self._limits.maxNodes

    if depth == 0 and not hitSolutionLimit and not hitNodeLimit:
      self._exhausted = True
            
  def result(self) -> SolveResult:
    """Ghép trạng thái, lời giải đầu, số lời giải, cờ exhausted và thống kê"""
    if self._board is None:
      status = SolveStatus.INVALID_PUZZLE
    elif self._solutionCount >= 1:
      status = SolveStatus.SOLVED
    elif self._exhausted:
      status = SolveStatus.UNSOLVABLE
    else:
      status = SolveStatus.LIMIT_REACHED
    
    return SolveResult(status, self._firstSolution, self._solutionCount, self._exhausted,
                       copy(self._stats))


if __name__ == '__main__':
  from sudoku_engine.results.step_event import StepKind
  from sudoku_engine.search.first_uncolored_selector import FirstUncoloredSelector
  from sudoku_engine.search.max_saturation_selector import MaxSaturationSelector

  SAMPLE = ("53..7...." "6..195..." ".98....6." "8...6...3" "4..8.3..1"
            "7...2...6" ".6....28." "...419..5" "....8..79")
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

  # Tên gồm kiểu bộ giải và chiến lược chọn đỉnh
  assert BacktrackingSolver.KIND_NAME == "backtracking"
  assert BacktrackingSolver(FIRST).name() == "backtracking + first-uncolored"
  assert BacktrackingSolver(SAT).name() == "backtracking + max-saturation"

  # Đề mẫu, quay lui thường: số liệu trên thẻ UML
  first = BacktrackingSolver(FIRST).solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert first.status == SolveStatus.SOLVED and first.elapsedNanos > 0
  assert (first.stats.nodes, first.stats.backtracks) == (4208, 4157)
  assert first.stats.maxDepth == 51
  assert first.solutionCount == 1 and not first.exhausted and not first.isUnique()
  assert checkT1(first)
  checkSolution(first.firstSolution)

  # Đề mẫu, DSATUR: mọi nước đi đều bắt buộc, không quay lui
  sat = BacktrackingSolver(SAT).solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert sat.status == SolveStatus.SOLVED
  assert (sat.stats.nodes, sat.stats.backtracks) == (51, 0)
  assert (sat.stats.choicePoints, sat.stats.forcedMoves, sat.stats.deadEnds) == (0, 51, 0)
  assert sat.stats.maxDepth == 51
  assert checkT1(sat)
  checkSolution(sat.firstSolution)

  # solve ghi đè phải cho cùng kết quả với solve mặc định của Solver
  fallback = Solver.solve(BacktrackingSolver(SAT), Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert (fallback.status, fallback.firstSolution, fallback.solutionCount, fallback.exhausted) == \
         (sat.status, sat.firstSolution, sat.solutionCount, sat.exhausted)
  assert fallback.stats == sat.stats

  # DSATUR, solutionLimit = 2: chứng minh đề có đúng một lời giải
  unique = BacktrackingSolver(SAT).solve(Puzzle.fromString(SAMPLE), SolveLimits(0, 2))
  assert unique.isUnique() and unique.exhausted and unique.solutionCount == 1
  assert unique.stats.backtracks == 51
  assert checkT1(unique)

  # Chế độ từng bước: mỗi bước đổi không quá một đỉnh, kết quả khớp solve
  stepping = BacktrackingSolver(SAT)
  stepping.begin(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  events = []
  while not stepping.isFinished():
    before = list(stepping.board().colors)
    events.append(stepping.step())
    after = stepping.board().colors
    assert sum(a != b for a, b in zip(before, after)) <= 1          # S2
  stepped = stepping.result()
  assert stepped.elapsedNanos == 0
  assert (stepped.status, stepped.firstSolution, stepped.solutionCount, stepped.exhausted) == \
         (sat.status, sat.firstSolution, sat.solutionCount, sat.exhausted)
  assert stepped.stats == sat.stats
  assert events[0] == StepEvent.assign(40, 5)
  assert events[-1].kind == StepKind.FINISHED
  assert len(events) == stepped.stats.nodes + stepped.stats.backtracks + stepped.solutionCount + 1

  # S3: sau khi kết thúc, step thêm không đổi bảng hay thống kê
  frozenBoard = list(stepping.board().colors)
  frozenStats = copy(stepping.stats())
  assert stepping.step() == StepEvent.finished()
  assert list(stepping.board().colors) == frozenBoard
  assert stepping.stats() == frozenStats

  # maxNodes: dừng đúng ở giới hạn, không vượt, T1 vẫn đúng
  limited = BacktrackingSolver(FIRST).solve(Puzzle.fromString(SAMPLE), SolveLimits(50, 1))
  assert limited.status == SolveStatus.LIMIT_REACHED
  assert limited.stats.nodes == 50 and limited.solutionCount == 0 and not limited.exhausted
  assert limited.firstSolution is None and checkT1(limited)

  # Đề vô nghiệm nhưng không xung đột: duyệt hết cây ngay tại gốc
  unsolvable = BacktrackingSolver(FIRST).solve(Puzzle.fromString(UNSOLVABLE), SolveLimits.defaults())
  assert unsolvable.status == SolveStatus.UNSOLVABLE
  assert unsolvable.exhausted and unsolvable.stats.nodes == 0
  assert unsolvable.stats.deadEnds == 1 and checkT1(unsolvable)

  # Đề có ô cho sẵn xung đột: kết thúc ngay, không tạo generator
  invalid = BacktrackingSolver(FIRST).solve(Puzzle.fromString(CONFLICT), SolveLimits.defaults())
  assert invalid.status == SolveStatus.INVALID_PUZZLE
  assert invalid.firstSolution is None and invalid.stats.nodes == 0 and not invalid.exhausted

  # Bảng trống, solutionLimit = 2: dừng sau đúng hai lời giải, chưa duyệt hết cây
  multi = BacktrackingSolver(SAT).solve(Puzzle.empty(), SolveLimits(0, 2))
  assert multi.status == SolveStatus.SOLVED and multi.solutionCount == 2
  assert not multi.exhausted and not multi.isUnique()
  assert checkT1(multi)

  # begin dùng lại bộ giải: đặt lại thống kê và trạng thái
  reuse = BacktrackingSolver(FIRST)
  reuse.solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  reuse.begin(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert not reuse.isFinished() and reuse.stats() == SearchStats()
  assert reuse.board().uncoloredCount == 51
  reuse.begin(Puzzle.fromString(CONFLICT), SolveLimits.defaults())
  assert reuse.isFinished() and reuse.board() is None

  print("Tất cả phép thử của BacktrackingSolver đều qua")
  