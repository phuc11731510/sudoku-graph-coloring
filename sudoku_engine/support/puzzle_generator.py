import random
from collections.abc import Sequence
from enum import Enum

from sudoku_engine.basic_types import Color
from sudoku_engine.model.puzzle import Puzzle
from sudoku_engine.support.puzzle_bank import PuzzleBank


class Difficulty(Enum):
  """Bốn cấp độ khó, từ dễ đến khó"""
  EASY = 0
  MEDIUM = 1
  HARD = 2
  EXPERT = 3


class PuzzleGenerator:
  """Sinh đề Sudoku theo cấp độ khó bằng cách lấy ngẫu nhiên một đề từ ngân hàng
  rồi biến đổi ngẫu nhiên bằng phép đối xứng của Sudoku (hoán vị hàng, hoán vị cột,
  đổi nhãn chữ số, chuyển vị), nên một đề gốc cho rất nhiều đề khác nhau
  Bất biến:
  G1. Mọi đề trả về có đúng một lời giải (đề gốc có, phép biến đổi giữ nguyên)
  G2. Cùng seed và cùng thứ tự gọi thì cho cùng dãy đề
  G3. Cấp độ khó của đề trả về bằng cấp độ khó của đề gốc (phép biến đổi giữ nguyên số ô cho sẵn)"""

  # Khoảng layer (từ, đến) của từng cấp độ trong ngân hàng
  LAYERS: dict[Difficulty, tuple[int, int]] = {
    Difficulty.EASY: (1, 5),
    Difficulty.MEDIUM: (6, 12),
    Difficulty.HARD: (13, 25),
    Difficulty.EXPERT: (26, 33),
  }

  # Bộ sinh số ngẫu nhiên riêng, tạo từ seed
  _rng: random.Random
  # Các đề gốc của từng cấp độ, gom sẵn một lần
  _pools: dict[Difficulty, tuple[Puzzle, ...]]

  def __init__(self, bank: PuzzleBank, seed: int | None = None) -> None:
    """Tạo bộ sinh đề từ ngân hàng, cấp độ nào không có đề nào thì báo ValueError"""
    self._rng = random.Random(seed)
    self._pools = {}
    for d, (low, high) in self.LAYERS.items():
      pool = bank.inLayers(low, high)
      if not pool: raise ValueError("Ngân hàng không có đề nào cho cấp độ " + d.name)
      self._pools[d] = pool

  def generate(self, difficulty: Difficulty) -> Puzzle:
    """Lấy ngẫu nhiên một đề gốc của cấp độ rồi biến đổi ngẫu nhiên"""
    source = self._rng.choice(self._pools[difficulty])
    return Puzzle(self._transform(source.givens))

  def _shuffledLines(self) -> list[int]:
    """Thứ tự mới của 9 hàng (hoặc 9 cột): đổi thứ tự 3 dải, rồi đổi thứ tự 3 hàng trong mỗi dải"""
    bands = [0, 1, 2]
    self._rng.shuffle(bands)
    order = []
    for b in bands:
      inner = [0, 1, 2]
      self._rng.shuffle(inner)
      order.extend(3 * b + i for i in inner)
    return order

  def _transform(self, cells: Sequence[Color]) -> tuple[Color, ...]:
    """Biến đổi ngẫu nhiên 81 giá trị bằng phép đối xứng của Sudoku: hoán vị hàng, hoán vị cột,
    đổi nhãn chữ số (ô trống giữ nguyên là 0), có thể chuyển vị
    Đề hợp lệ và có đúng một lời giải thì sau biến đổi vẫn vậy"""
    rows = self._shuffledLines()
    cols = self._shuffledLines()
    digits = list(range(1, 10))
    self._rng.shuffle(digits)
    relabel = [0] + digits
    transpose = self._rng.random() < 0.5
    out = []
    for r in rows:
      for c in cols:
        out.append(relabel[cells[9 * c + r] if transpose else cells[9 * r + c]])
    return tuple(out)


if __name__ == '__main__':
  import time

  from sudoku_engine.model.board import Board
  from sudoku_engine.results.solve_result import SolveLimits
  from sudoku_engine.search.max_saturation_selector import MaxSaturationSelector
  from sudoku_engine.solvers.backtracking_solver import BacktrackingSolver

  BANK = PuzzleBank.fromFile("data/puzzle_bank.txt")
  CHECKER = BacktrackingSolver(MaxSaturationSelector())

  def isUniqueSolution(p: Puzzle) -> bool:
    return CHECKER.solve(p, SolveLimits(0, 2)).isUnique()

  def expect_error(f, *args):
    try:
      f(*args)
    except ValueError:
      return
    raise AssertionError("Không báo lỗi với: " + f.__name__ + str(args))

  # Ngân hàng có đề ở mọi layer của bốn cấp độ
  assert BANK.size() > 0 and BANK.layers()[0] == 1 and BANK.layers()[-1] == 33

  # G1: mỗi cấp độ cho đề hợp lệ, có đúng một lời giải
  G = PuzzleGenerator(BANK, seed=1)
  for d in Difficulty:
    for _ in range(5):
      p = G.generate(d)
      assert Board.fromPuzzle(p) is not None and isUniqueSolution(p), d

  # Số ô cho sẵn trung bình giảm dần theo cấp độ
  GM = PuzzleGenerator(BANK, seed=2)
  mean = [sum(GM.generate(d).givenCount() for _ in range(200)) / 200 for d in Difficulty]
  assert mean[0] > mean[1] > mean[2] > mean[3], mean

  # G2: cùng seed cho cùng đề; khác seed cho đề khác
  a = PuzzleGenerator(BANK, seed=5).generate(Difficulty.MEDIUM)
  b = PuzzleGenerator(BANK, seed=5).generate(Difficulty.MEDIUM)
  c = PuzzleGenerator(BANK, seed=6).generate(Difficulty.MEDIUM)
  assert a == b and a != c

  # Hai lần sinh liên tiếp khác nhau
  assert G.generate(Difficulty.EXPERT) != G.generate(Difficulty.EXPERT)

  # Phép biến đổi giữ số ô cho sẵn và nhãn chữ số vẫn nằm trong 0..9
  src = BANK.inLayers(33, 33)[0]
  t = G._transform(src.givens)
  assert sum(1 for x in t if x != 0) == src.givenCount() and set(t) <= set(range(10))

  # Ngân hàng thiếu một cấp độ thì báo lỗi
  expect_error(PuzzleGenerator, PuzzleBank({1: (src,)}))

  # Thời gian sinh (chỉ để theo dõi, không kiểm tra cứng)
  G = PuzzleGenerator(BANK, seed=9)
  for d in Difficulty:
    t0 = time.perf_counter()
    for _ in range(1000): G.generate(d)
    print(d.name, "%.1f micro giây/đề" % ((time.perf_counter() - t0) / 1000 * 1e6))

  print("Tất cả phép thử của PuzzleGenerator đều qua")
