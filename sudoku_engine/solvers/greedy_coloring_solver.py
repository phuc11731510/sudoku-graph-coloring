from sudoku_engine.basic_types import Vertex
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.results.solve_result import SolveLimits, SolveResult
from sudoku_engine.results.step_event import StepEvent
from sudoku_engine.search.vertex_selector import VertexSelector
from sudoku_engine.solvers.solver import Solver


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
    ...

  def begin(self, puzzle: Puzzle, limits: SolveLimits) -> None:
    """Dựng bảng, đặt previous = NO_VERTEX"""
    ...

  def step(self) -> StepEvent:
    """Chọn đỉnh. Bảng đầy thì ghi lời giải và kết thúc SOLVED, hết màu thì kết thúc STUCK,
    ngược lại tô màu nhỏ nhất còn dùng được. Mỗi lần gọi tô đúng một đỉnh hoặc kết thúc"""
    ...

  def solve(self, puzzle: Puzzle, limits: SolveLimits) -> SolveResult:
    """Chạy trọn vẹn không sinh sự kiện, vòng lặp nội bộ gọi _advance (không ảo)"""
    ...

  def _advance(self) -> None:
    """Một nút của thuật toán tham lam: tô thêm đúng một đỉnh hoặc kết thúc (điều kiện: chưa kết thúc)
    Hàm nóng, không cấp phát"""
    ...

  def result(self) -> SolveResult:
    """SOLVED với lời giải, hoặc STUCK với số nút đã tô được"""
    ...
