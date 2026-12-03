from typing import Generator

from sudoku_engine.basic_types import NO_VERTEX, Color, Vertex
from sudoku_engine.model.board import Board
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.results.solve_result import SearchStats, SolveLimits, SolveResult, SolveStatus
from sudoku_engine.results.step_event import StepEvent
from sudoku_engine.search.vertex_selector import VertexSelector
from sudoku_engine.solvers.solver import Solver
from sudoku_engine.model.color_set_ops import ColorSetOps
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
    ...

  def solve(self, puzzle: Puzzle, limits: SolveLimits) -> SolveResult:
    """Đo thời gian quanh begin và vòng lặp chạy hết generator _search, bỏ qua các sự kiện"""
    ...

  def _search(self, depth: int, previous: Vertex) -> Generator[StepEvent, None, None]:
    """Hàm đệ quy, mỗi lời gọi làm theo thứ tự:
    (1) v = selector.select(board, previous)
    (2) v là NO_VERTEX thì bảng đã đầy: tăng solutionCount, lưu bản sao lời giải đầu,
        dừng cả cây khi solutionCount chạm solutionLimit, rồi trả về
    (3) remaining = availableColors(v), theo số màu tăng deadEnds (0 màu, trả về ngay),
        forcedMoves (1 màu) hoặc choicePoints (từ 2 màu)
    (4) với mỗi màu c nhỏ nhất còn lại: assign(v, c), tăng nodes, cập nhật maxDepth,
        dừng nếu chạm maxNodes, yield ASSIGN, yield from _search(depth + 1, v),
        nếu cây chưa bị dừng thì unassign(v), tăng backtracks, yield UNASSIGN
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
  