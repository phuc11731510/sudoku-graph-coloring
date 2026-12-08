from sudoku_engine.model.puzzle import Puzzle


class PuzzleBank:
  """Ngân hàng đề: các đề đã có đúng một lời giải, gom theo layer (layer càng cao càng khó)
  Tệp ngân hàng là văn bản, mỗi dòng gồm số layer, một dấu cách, rồi 81 ký tự của đề ('.' là ô trống)
  Bất biến:
  B1. Mọi đề trong ngân hàng thuộc đúng một layer
  B2. Ngân hàng không đổi sau khi tạo"""

  # layer -> các đề của layer đó
  _byLayer: dict[int, tuple[Puzzle, ...]]

  def __init__(self, byLayer: dict[int, tuple[Puzzle, ...]]) -> None:
    """Tạo ngân hàng từ từ điển layer -> các đề"""
    self._byLayer = dict(byLayer)

  @staticmethod
  def fromFile(path: str) -> 'PuzzleBank':
    """Đọc ngân hàng từ tệp văn bản, dòng sai định dạng thì báo ValueError kèm số dòng"""
    groups: dict[int, list[Puzzle]] = {}
    with open(path, encoding='utf-8') as f:
      for n, line in enumerate(f, 1):
        line = line.strip()
        if not line: continue
        parts = line.split()
        if len(parts) != 2 or not parts[0].isdigit():
          raise ValueError("Dòng " + str(n) + " sai định dạng: cần 'layer đề'")
        groups.setdefault(int(parts[0]), []).append(Puzzle.fromString(parts[1]))
    return PuzzleBank({layer: tuple(ps) for layer, ps in groups.items()})

  def layers(self) -> list[int]:
    """Các layer có đề, xếp tăng dần"""
    return sorted(self._byLayer)

  def inLayers(self, low: int, high: int) -> tuple[Puzzle, ...]:
    """Mọi đề có layer từ low đến high (gồm cả hai đầu)"""
    result: list[Puzzle] = []
    for layer in self.layers():
      if low <= layer <= high: result.extend(self._byLayer[layer])
    return tuple(result)

  def size(self) -> int:
    """Tổng số đề trong ngân hàng"""
    return sum(len(ps) for ps in self._byLayer.values())
