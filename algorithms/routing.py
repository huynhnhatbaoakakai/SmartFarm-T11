"""Tiện ích dùng chung. Không phụ thuộc World đang chạy hoặc pygame."""

from dataclasses import dataclass
from .api import Cell, Problem, Result


def valid_endpoints(p: Problem) -> bool:
    # Điểm đầu và đích đều phải hợp lệ, kể cả khi hai điểm trùng nhau.
    return p.goal is not None and p.walkable(p.start) and p.walkable(p.goal)


def reconstruct(parent: dict[Cell, Cell | None], end: Cell) -> tuple[Cell, ...]:
    # Truy G → cha → ... → S. Cần đảo lại đúng một lần.
    path = []
    cell = end
    while cell is not None:
        path.append(cell)
        cell = parent[cell]
    return tuple(reversed(path))


def failure(visited, frames):
    return Result(visited=tuple(visited), note="Không có đường tới đích.", frames=tuple(frames))


@dataclass(frozen=True, eq=False)
# Một nút biểu diễn một đường tới state. Cùng ô có thể có nhiều cha ứng viên.
class Node:
    state: Cell
    parent: "Node | None" = None
    path_cost: int = 0
    depth: int = 0


def child_node(problem, node, action):
    # Trên lưới, action chính là ô kế được phép đến.
    fee = problem.costs[problem.terrain[action]]
    # Tốn một bước nhưng có thể tốn ba pin nếu vào bùn.
    return Node(action, node, node.path_cost + fee, node.depth + 1)


def solution(node, frames, note):
    """Lab trả các action. Game cần cả ô đầu và các ô sau từng action."""
    cells = []
    # Lần từ đích về gốc. parent của gốc là None nên vòng lặp dừng.
    while node is not None:
        cells.append(node.state)
        node = node.parent
    return Result(tuple(reversed(cells)), tuple(f.cell for f in frames), note, tuple(frames))


class PriorityQueue:
    """Giống core.py của lab. Mỗi state chỉ có một node đang đợi."""

    def __init__(self, order_by):
        self.nodes = {}
        self.order_by = order_by

    def __len__(self):
        return len(self.nodes)

    def __contains__(self, state):
        return state in self.nodes

    def insert(self, node):
        self.nodes[node.state] = node

    def pop(self):
        # Tìm min tuyến tính. dict duy trì thứ tự chèn, nên nút đầu thắng khi hòa.
        node = min(self.nodes.values(), key=self.order_by)
        self.remove(node)
        return node

    def find(self, state):
        return self.nodes[state]

    def remove(self, node):
        del self.nodes[node.state]

    # Trả bản sao thứ tự ưu tiên để vẽ, không lấy nút khỏi hàng.
    def ordered(self):
        return tuple(n.state for n in sorted(self.nodes.values(), key=self.order_by))
