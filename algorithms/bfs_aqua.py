"""TV1 • BFS. Đọc cùng trang 7–8, 16 và 27 trong sổ Aqua."""

from collections import deque

from .api import Frame, Problem, Result
from .routing import failure, reconstruct, valid_endpoints


def solve(problem: Problem) -> Result:
    if not valid_endpoints(problem):
        return Result(note="Cần chọn một ô đích hợp lệ.")
    start = problem.start
    queue = deque([start])
    parent = {start: None}  # Đồng thời là tập reached.
    depth = {start: 0}  # Khóa của BFS là tầng, kể cả khi có bùn.
    visited, frames = [], []

    while queue:
        u = queue.popleft()  # FIFO. Lấy trước, thử đích sau (sổ Aqua).
        visited.append(u)
        added = []
        if u != problem.goal:
            for v, _ in problem.neighbors(u):
                if v in parent:
                    continue
                parent[v] = u  # Đánh dấu lúc đưa vào Q, tránh thêm trùng.
                depth[v] = depth[u] + 1
                queue.append(v)
                added.append(v)
        frames.append(Frame(u, depth[u], 0, tuple(added), tuple(queue)))
        # Ghi nhận đích như một POP. Khác cách dừng lúc sinh con ở bản lab.
        if u == problem.goal:
            return Result(
                reconstruct(parent, u),
                tuple(visited),
                "FIFO theo tầng. Tối thiểu số bước, bỏ qua phí địa hình.",
                tuple(frames),
            )
    return failure(visited, frames)
