from abc import ABC, abstractmethod

from sudoku_engine.model.board import Board
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.results.solve_result import SearchStats, SolveLimits, SolveResult
from sudoku_engine.results.step_event import StepEvent
from sudoku_engine.search.vertex_selector import VertexSelector
import time


class Solver(ABC):
  """Vòng đời chạy từng bước được, giao diện chung của mọi thuật toán giải
  (Strategy + Template Method: VertexSelector là Strategy, khung begin/step/solve là Template Method)
  Bất biến:
  S1. Sau begin, isFinished() chỉ đúng khi đề không hợp lệ
  S2. Mỗi lần step làm đổi board() không quá một đỉnh
  S3. Sau khi isFinished() đúng, board() và stats() không đổi nữa;
      gọi step thêm trả về FINISHED mà không làm gì
  S4. KIND_NAME của mọi lớp con cụ thể là chuỗi không rỗng
  """

  # Tên kiểu bộ giải, mỗi lớp con cụ thể ghi đè bằng một chuỗi không rỗng (S4)
  # Ví dụ: "backtracking" ở BacktrackingSolver, "greedy" ở GreedyColoringSolver
  KIND_NAME: str = ""

  # Chiến lược chọn đỉnh được tiêm vào khi tạo bộ giải, giữ suốt đời bộ giải
  _selector: VertexSelector
  # Bảng làm việc của lần giải hiện tại, tạo ở begin (None khi chưa begin)
  _board: Board | None
  # Giới hạn của lần giải hiện tại, nhận ở begin
  _limits: SolveLimits
  # Bộ đếm của lần giải hiện tại, đặt về 0 ở begin
  _stats: SearchStats
  # Sự kiện của lần thay đổi bảng gần nhất, step() trả về nó
  _lastEvent: StepEvent
  # Cờ kết thúc, isFinished() trả về nó
  _finished: bool

  def __init__(self, selector: VertexSelector) -> None:
    """Tạo bộ giải dùng chiến lược chọn đỉnh đã cho (chỉ lớp con gọi)
    Sau đó bộ giải chưa chạy: isFinished() chưa có nghĩa cho tới khi gọi begin"""
    self._selector = selector
    self._board = None
    self._limits = SolveLimits.defaults()
    self._stats = SearchStats()
    self._lastEvent = StepEvent.finished()
    self._finished = False

  @abstractmethod
  def begin(self, puzzle: Puzzle, limits: SolveLimits) -> None:
    """Chuẩn bị một lần giải mới: dựng bảng từ đề, đặt lại thống kê
    Nếu các ô cho sẵn xung đột thì kết thúc ngay với INVALID_PUZZLE
    Có thể gọi lại begin để dùng lại bộ giải cho đề khác"""

  @abstractmethod
  def step(self) -> StepEvent:
    """Thực hiện đúng một thay đổi bảng (hoặc kết thúc) và trả về sự kiện mô tả
    Điều kiện: đã gọi begin. Gọi sau khi đã kết thúc thì trả về FINISHED"""

  @abstractmethod
  def result(self) -> SolveResult:
    """Kết quả của lần giải đã kết thúc (điều kiện: isFinished() đúng)"""

  def isFinished(self) -> bool:
    """Lần giải đã kết thúc chưa (trả về cờ finished)"""
    return self._finished

  def solve(self, puzzle: Puzzle, limits: SolveLimits) -> SolveResult:
    """Chạy trọn vẹn từ begin đến hết và trả về kết quả, đường nhanh cho thực nghiệm
    Mặc định là vòng lặp gọi step; lớp con nên ghi đè bằng đường chạy riêng không tạo sự kiện
    Đồng hồ chỉ bao quanh vòng lặp này, elapsedNanos chỉ có ý nghĩa ở đây"""
    start = time.perf_counter_ns()
    self.begin(puzzle, limits)
    while not self.isFinished():
      self.step()
    elapsed = time.perf_counter_ns() - start
    result = self.result()
    result.elapsedNanos = elapsed
    return result

  def board(self) -> Board:
    """Bảng làm việc hiện tại, chỉ đọc (cho giao diện), điều kiện: đã gọi begin"""
    return self._board

  def stats(self) -> SearchStats:
    """Bộ đếm thống kê hiện tại (cho giao diện hiện số liệu trực tiếp), điều kiện: đã gọi begin"""
    return self._stats

  def name(self) -> str:
    """Tên hiển thị gồm kiểu bộ giải và tên chiến lược: KIND_NAME, rồi ' + ', rồi selector.name()
    Ví dụ 'backtracking + max-saturation', 'greedy + first-uncolored'"""
    return self.KIND_NAME + " + " + self._selector.name()


if __name__ == '__main__':
  from sudoku_engine.basic_types import NO_VERTEX
  from sudoku_engine.model.color_set_ops import ColorSetOps
  from sudoku_engine.results.solve_result import SolveStatus
  from sudoku_engine.results.step_event import StepKind
  from sudoku_engine.search.first_uncolored_selector import FirstUncoloredSelector
  from sudoku_engine.search.max_saturation_selector import MaxSaturationSelector

  SAMPLE = ("53..7...." "6..195..." ".98....6." "8...6...3" "4..8.3..1"
            "7...2...6" ".6....28." "...419..5" "....8..79")
  CONFLICT = "55" + SAMPLE[2:]

  def expect_type_error(f, *args):
    try:
      f(*args)
    except TypeError:
      return
    raise AssertionError("Không báo lỗi với: " + f.__name__ + str(args))

  # Bộ giải tham lam tối giản chỉ để thử Solver: chọn đỉnh, tô màu nhỏ nhất còn dùng được
  class Tiny(Solver):
    KIND_NAME = "tiny"

    def begin(self, puzzle, limits):
      self._limits = limits
      self._stats = SearchStats()
      self._previous = NO_VERTEX
      self._board = Board.fromPuzzle(puzzle)
      self._finished = self._board is None
      self._status = SolveStatus.INVALID_PUZZLE

    def step(self):
      if self._finished: return StepEvent.finished()
      v = self._selector.select(self._board, self._previous)
      if v == NO_VERTEX:
        self._finished, self._status = True, SolveStatus.SOLVED
        return StepEvent.solutionFound()
      available = self._board.availableColors(v)
      if available == 0:
        self._finished, self._status = True, SolveStatus.STUCK
        return StepEvent.finished()
      c = ColorSetOps.lowest(available)
      self._board.assign(v, c)
      self._stats.nodes += 1
      self._previous = v
      return StepEvent.assign(v, c)

    def result(self):
      if self._status == SolveStatus.SOLVED:
        return SolveResult(self._status, tuple(self._board.colorArray()), 1, False, self._stats)
      return SolveResult(self._status, None, 0, False, self._stats)

  FIRST, SAT = FirstUncoloredSelector(), MaxSaturationSelector()

  # Solver là lớp trừu tượng: không tạo trực tiếp, lớp con thiếu hàm trừu tượng cũng không tạo được
  expect_type_error(Solver, FIRST)
  class OnlyBegin(Solver):
    def begin(self, puzzle, limits): pass
  expect_type_error(OnlyBegin, FIRST)
  assert sorted(Solver.__abstractmethods__) == ['begin', 'result', 'step']

  # S4 và name(): KIND_NAME ghép với tên chiến lược; lớp cơ sở để rỗng
  assert Solver.KIND_NAME == ""
  assert Tiny(FIRST).name() == "tiny + first-uncolored"
  assert Tiny(SAT).name() == "tiny + max-saturation"

  # Trước begin: các giá trị khởi đầu rõ ràng, không báo lỗi thuộc tính
  T = Tiny(FIRST)
  assert not T.isFinished() and T.board() is None
  assert T.stats() == SearchStats()

  # Hai bộ chọn dùng chung một bộ giải khác nhau theo bộ chọn (số liệu trên thẻ UML của đề mẫu)
  # Thứ tự cố định: dừng STUCK ở ô 8 sau 5 nút; DSATUR: tô đủ 51 ô
  stuck = Tiny(FIRST).solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert stuck.status == SolveStatus.STUCK and stuck.stats.nodes == 5 and not stuck.isSolved()
  solved = Tiny(SAT).solve(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert solved.isSolved() and solved.stats.nodes == 51 and len(solved.firstSolution) == 81
  assert solved.stats.backtracks == 0

  # solve mặc định có đo thời gian; chế độ từng bước không điền thời gian
  assert solved.elapsedNanos > 0 and stuck.elapsedNanos > 0

  # Chạy từng bước phải cho cùng kết quả với solve (trừ elapsedNanos)
  S = Tiny(SAT)
  S.begin(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert not S.isFinished()
  events = []
  while not S.isFinished():
    before = list(S.board().colors)
    ev = S.step()
    events.append(ev)
    after = S.board().colors
    assert sum(a != b for a, b in zip(before, after)) <= 1       # S2
  assert events[0] == StepEvent.assign(40, 5)                      # bước đầu của DSATUR trên đề mẫu
  assert events[-1].kind == StepKind.SOLUTION_FOUND and len(events) == 52
  stepped = S.result()
  assert stepped.elapsedNanos == 0
  assert (stepped.status, stepped.firstSolution, stepped.solutionCount, stepped.stats) == \
         (solved.status, solved.firstSolution, solved.solutionCount, solved.stats)

  # S3: sau khi kết thúc, step trả về FINISHED và không đổi bảng hay thống kê
  frozenBoard, frozenStats = list(S.board().colors), S.stats().nodes
  assert S.step() == StepEvent.finished() and S.step().kind == StepKind.FINISHED
  assert list(S.board().colors) == frozenBoard and S.stats().nodes == frozenStats

  # Dùng lại bộ giải cho đề khác: begin đặt lại thống kê
  S.begin(Puzzle.fromString(SAMPLE), SolveLimits.defaults())
  assert not S.isFinished() and S.stats() == SearchStats()
  assert S.board().uncoloredCount == 51

  # S1: đề xung đột thì kết thúc ngay sau begin, solve không gọi step lần nào
  bad = Tiny(FIRST)
  bad.begin(Puzzle.fromString(CONFLICT), SolveLimits.defaults())
  assert bad.isFinished()
  r = Tiny(FIRST).solve(Puzzle.fromString(CONFLICT), SolveLimits.defaults())
  assert r.status == SolveStatus.INVALID_PUZZLE and r.stats.nodes == 0 and r.firstSolution is None

  # SolveResult không còn frozen: gán elapsedNanos được
  r.elapsedNanos = 7
  assert r.elapsedNanos == 7

  print("Tất cả phép thử của Solver đều qua")