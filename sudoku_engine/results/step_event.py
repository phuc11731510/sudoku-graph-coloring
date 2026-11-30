from enum import IntEnum
from typing import NamedTuple

from sudoku_engine.basic_types import NO_VERTEX, Color, Vertex


class StepKind(IntEnum):
  """Loại của một sự kiện từng bước"""
  ASSIGN = 0
  UNASSIGN = 1
  SOLUTION_FOUND = 2
  FINISHED = 3


class StepEvent(NamedTuple):
  """Một sự kiện của chế độ từng bước: tô, bỏ, tìm thấy lời giải, kết thúc"""
  kind: StepKind
  vertex: Vertex = NO_VERTEX
  color: Color = 0

  @staticmethod
  def assign(v: Vertex, c: Color) -> 'StepEvent':
    """Tạo sự kiện ASSIGN: đỉnh v vừa được tô màu c"""
    return StepEvent(StepKind.ASSIGN, v, c)

  @staticmethod
  def unassign(v: Vertex, c: Color) -> 'StepEvent':
    """Tạo sự kiện UNASSIGN: đỉnh v vừa bị bỏ màu c"""
    return StepEvent(StepKind.UNASSIGN, v, c)

  @staticmethod
  def solutionFound() -> 'StepEvent':
    """Tạo sự kiện SOLUTION_FOUND: bảng vừa đầy và hợp lệ"""
    return StepEvent(StepKind.SOLUTION_FOUND, NO_VERTEX, 0)

  @staticmethod
  def finished() -> 'StepEvent':
    """Tạo sự kiện FINISHED: lần giải đã kết thúc"""
    return StepEvent(StepKind.FINISHED, NO_VERTEX, 0)


if __name__ == '__main__':
  # StepKind: đúng bốn giá trị 0..3
  assert [(k.name, int(k)) for k in StepKind] == [
    ('ASSIGN', 0), ('UNASSIGN', 1), ('SOLUTION_FOUND', 2), ('FINISHED', 3)]

  # Ví dụ trên thẻ UML: bước đầu của DSATUR trên đề mẫu là ASSIGN đỉnh 40 màu 5
  e = StepEvent.assign(40, 5)
  assert e == (StepKind.ASSIGN, 40, 5)
  assert (e.kind, e.vertex, e.color) == (StepKind.ASSIGN, 40, 5)
  assert StepEvent.unassign(40, 5) == (StepKind.UNASSIGN, 40, 5)

  # E2: hai sự kiện không đổi đỉnh nào
  for ev, kind in ((StepEvent.solutionFound(), StepKind.SOLUTION_FOUND),
                   (StepEvent.finished(), StepKind.FINISHED)):
    assert ev.kind == kind and ev.vertex == NO_VERTEX == -1 and ev.color == 0

  # Bất biến sau khi tạo, so sánh theo giá trị
  try:
    e.vertex = 3
    raise AssertionError("StepEvent phải bất biến")
  except AttributeError:
    pass
  assert StepEvent.assign(1, 2) == StepEvent.assign(1, 2) != StepEvent.assign(1, 3)

  print("Tất cả phép thử của StepKind và StepEvent đều qua")
