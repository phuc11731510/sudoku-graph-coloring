from dataclasses import dataclass
from enum import Enum

from sudoku_engine.basic_types import Color, Nanos


@dataclass(frozen=True, slots=True)
class SolveLimits:
  """Đối tượng biểu diễn tham số điều khiển của một lần giải\n
    Chỉ có giới số lượng node tối đa và giới hạn số lượng solution"""
  maxNodes: int = 0
  solutionLimit: int = 1

  def __post_init__(self) -> None:
    if self.maxNodes < 0:
      raise ValueError("Vi phạm L1: maxNodes phải >= 0 (0 là không giới hạn), nhận được " + str(self.maxNodes))
    if self.solutionLimit < 1:
      raise ValueError("Vi phạm L2: solutionLimit phải >= 1, nhận được " + str(self.solutionLimit))

  @staticmethod
  def defaults() -> 'SolveLimits':
    """Giới hạn mặc định: maxNodes = 0, solutionLimit = 1"""
    return SolveLimits()


class SolveStatus(Enum):
  """Đối tượng biểu diễn các cách mà một lần giải có thể kết thúc"""
  SOLVED = 0
  UNSOLVABLE = 1
  STUCK = 2
  LIMIT_REACHED = 3
  INVALID_PUZZLE = 4


@dataclass(slots=True)
class SearchStats:
  """Đối tượng chứa các con số đếm để so sánh thuật toán
  `nodes` là số lần `assign` do bộ giải thực hiện
  `backtracks` là số lần `unassign` do bộ giải thực hiện
  `choicePoints` biểu thị số lần chọn đỉnh mà đỉnh đó có từ hai màu khả thi trở lên (tức là đoán)
  `forcedMoves` biểu thị số lần chọn đỉnh mà đỉnh đó chỉ có một màu duy nhất khả thi (tức là bắt buộc)
  `deadEnds` là số lần chọn đỉnh nhưng không may đỉnh đó không có màu nào
  `maxDepth` là độ sâu lớn nhất của quá trình đệ quy tìm kiếm
  """
  nodes: int = 0
  backtracks: int = 0
  choicePoints: int = 0
  forcedMoves: int = 0
  deadEnds: int = 0
  maxDepth: int = 0

  def selections(self) -> int:
    """Trả về tổng số lần chọn đỉnh của bộ giải"""
    return self.choicePoints + self.forcedMoves + self.deadEnds

  def add(self, other: 'SearchStats') -> None:
    """Cộng dồn thống kê của các lần chạy khác, lấy maxDepth là lớn nhất của một trong hai lần chạy"""
    self.maxDepth = max(self.maxDepth, other.maxDepth)
    self.nodes += other.nodes
    self.backtracks += other.backtracks
    self.choicePoints += other.choicePoints
    self.forcedMoves += other.forcedMoves
    self.deadEnds += other.deadEnds

  def reset(self) -> None:
    """Đặt tất cả bộ đếm về 0"""
    self.nodes = 0
    self.backtracks = 0
    self.choicePoints = 0
    self.forcedMoves = 0
    self.deadEnds = 0
    self.maxDepth = 0


@dataclass(frozen=True, slots=True)
class SolveResult:
  """Kết quả của một lần giải: trạng thái, lời giải đầu tiên, số lời giải, thống kê, thời gian
  `firstSolution` là 81 màu theo chỉ số đỉnh, chỉ có khi `status` là SOLVED
  `exhausted` cho biết đã duyệt hết không gian tìm kiếm (cần để kết luận duy nhất hoặc vô nghiệm)
  `elapsedNanos` chỉ do `solve` điền, ở chế độ từng bước bằng 0
  """
  status: SolveStatus
  firstSolution: tuple[Color, ...] | None
  solutionCount: int
  exhausted: bool
  stats: SearchStats
  elapsedNanos: Nanos = 0

  def __post_init__(self) -> None:
    solved = self.status == SolveStatus.SOLVED
    if solved != (self.solutionCount >= 1):
      raise ValueError("Vi phạm R1: status là SOLVED khi và chỉ khi solutionCount >= 1")
    if solved != (self.firstSolution is not None):
      raise ValueError("Vi phạm R2: firstSolution có giá trị khi và chỉ khi status là SOLVED")
    if self.status == SolveStatus.UNSOLVABLE and not self.exhausted:
      raise ValueError("Vi phạm R4: status là UNSOLVABLE thì exhausted phải là True")
    if self.firstSolution is not None and len(self.firstSolution) != 81:
      raise ValueError("firstSolution phải có 81 màu, nhận được " + str(len(self.firstSolution)))

  def isSolved(self) -> bool:
    """Có lời giải hay không"""
    return self.status == SolveStatus.SOLVED

  def isUnique(self) -> bool:
    """Đề có lời giải duy nhất đã được chứng minh hay không
    (chỉ có ý nghĩa nếu lần chạy dùng solutionLimit >= 2)"""
    return self.status == SolveStatus.SOLVED and self.exhausted and self.solutionCount == 1


if __name__ == '__main__':
  def expect_error(f, *args, **kwargs):
    try:
      f(*args, **kwargs)
    except ValueError:
      return
    raise AssertionError("Không báo lỗi với: " + f.__name__ + str(args))

  SOLVED = ("534678912" "672195348" "198342567" "859761423" "426853791"
            "713924856" "961537284" "287419635" "345286179")
  SOL = tuple(int(ch) for ch in SOLVED)

  # SolveLimits: mặc định, bất biến L1 và L2, bất biến sau khi tạo
  assert SolveLimits.defaults() == SolveLimits(0, 1) == SolveLimits()
  assert SolveLimits(maxNodes=1_000_000, solutionLimit=2).solutionLimit == 2
  expect_error(SolveLimits, -1, 1)
  expect_error(SolveLimits, 0, 0)
  try:
    SolveLimits().maxNodes = 5
    raise AssertionError("SolveLimits phải bất biến")
  except AttributeError:
    pass

  # SolveStatus: đúng năm giá trị
  assert [s.name for s in SolveStatus] == ['SOLVED', 'UNSOLVABLE', 'STUCK', 'LIMIT_REACHED', 'INVALID_PUZZLE']

  # SearchStats: mặc định, selections, add, reset
  S = SearchStats()
  assert (S.nodes, S.backtracks, S.choicePoints, S.forcedMoves, S.deadEnds, S.maxDepth) == (0,) * 6
  A = SearchStats(nodes=10, backtracks=4, choicePoints=3, forcedMoves=5, deadEnds=2, maxDepth=7)
  B = SearchStats(nodes=1, backtracks=1, choicePoints=1, forcedMoves=1, deadEnds=1, maxDepth=9)
  assert A.selections() == 10
  A.add(B)
  assert (A.nodes, A.backtracks, A.choicePoints, A.forcedMoves, A.deadEnds, A.maxDepth) == (11, 5, 4, 6, 3, 9)
  assert B.nodes == 1                           # add không sửa đối số
  A.reset()
  assert A == SearchStats() and A.selections() == 0

  # SolveResult: lời giải duy nhất
  R = SolveResult(SolveStatus.SOLVED, SOL, 1, True, SearchStats(nodes=51))
  assert R.isSolved() and R.isUnique() and R.elapsedNanos == 0
  assert R.firstSolution[:9] == (5, 3, 4, 6, 7, 8, 9, 1, 2)
  # Dừng vì đủ lời giải: chưa chứng minh duy nhất
  assert not SolveResult(SolveStatus.SOLVED, SOL, 1, False, SearchStats()).isUnique()
  assert not SolveResult(SolveStatus.SOLVED, SOL, 2, True, SearchStats()).isUnique()
  # Các trạng thái không có lời giải
  U = SolveResult(SolveStatus.UNSOLVABLE, None, 0, True, SearchStats())
  assert not U.isSolved() and not U.isUnique()
  for st in (SolveStatus.STUCK, SolveStatus.LIMIT_REACHED, SolveStatus.INVALID_PUZZLE):
    assert not SolveResult(st, None, 0, False, SearchStats(), 123).isSolved()
  # Bất biến R1, R2, R4 và độ dài lời giải
  expect_error(SolveResult, SolveStatus.SOLVED, SOL, 0, True, SearchStats())
  expect_error(SolveResult, SolveStatus.STUCK, None, 1, False, SearchStats())
  expect_error(SolveResult, SolveStatus.SOLVED, None, 1, True, SearchStats())
  expect_error(SolveResult, SolveStatus.UNSOLVABLE, SOL, 0, True, SearchStats())
  expect_error(SolveResult, SolveStatus.UNSOLVABLE, None, 0, False, SearchStats())
  expect_error(SolveResult, SolveStatus.SOLVED, SOL[:80], 1, True, SearchStats())

  print("Tất cả phép thử của SolveLimits, SolveStatus, SearchStats và SolveResult đều qua")
