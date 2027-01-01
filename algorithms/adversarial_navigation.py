"""Minimax độ sâu hữu hạn trên những ô đi được của nông trại."""

from dataclasses import dataclass, replace
from .api import Cell
from .astar import manhattan


@dataclass(frozen=True)
class Position:
    """MAX điều khiển Scout, MIN điều khiển tác nhân cản đường."""

    scout: Cell
    rival: Cell
    goal: Cell
    maximizing: bool = True
    spent: int = 0


def actions(p, state):
    """Được đứng chờ. MIN không được chiếm ô vừa rời của Scout trong cùng tick."""
    origin = state.scout if state.maximizing else state.rival
    return [q for q in p.actions(origin) if q not in (state.scout, state.rival)] + [origin]


def result(p, state, cell):
    if state.maximizing:
        fee = p.costs[p.terrain[cell]] if cell != state.scout else 1
        return replace(state, scout=cell, maximizing=False, spent=state.spent + fee)
    return replace(state, rival=cell, maximizing=True)


def utility(state):
    """Thưởng về đích, phạt đường xa, phí cao và nguy cơ bị chặn sát bên."""
    gap = manhattan(state.scout, state.rival)
    distance = manhattan(state.scout, state.goal)
    return (100 if distance == 0 else 0) - 8 * distance - state.spent + min(gap, 3) * 2


def search(problem, root, depth=4):
    """Trả nước MAX, phản ứng MIN và bảng điểm hai tầng để trình bày."""
    if not root.maximizing or depth < 2:
        raise ValueError("Cần ít nhất một lượt MAX và MIN.")

    def value(state, left):
        # B1. Dừng khi đến đích hoặc hết độ sâu. Chờ cũng tiêu tốn một lượt.
        if not left or state.scout == state.goal:
            return utility(state)
        # B2. Với mỗi hành động, chuyển lượt rồi lấy giá trị tốt nhất cho bên đó.
        scores = [value(result(problem, state, q), left - 1) for q in actions(problem, state)]
        return max(scores) if state.maximizing else min(scores)

    # B3. Giữ cả điểm của các lựa chọn gốc để giải thích quyết định thật.
    scores, responses = {}, {}
    for move in actions(problem, root):
        child = result(problem, root, move)
        replies = {q: value(result(problem, child, q), depth - 2)
                   for q in actions(problem, child) if q != root.scout}
        responses[move] = replies
        scores[move] = min(replies.values())
    best = max(scores, key=scores.get)
    replies = responses[best]
    return best, min(replies, key=replies.get), scores, replies
