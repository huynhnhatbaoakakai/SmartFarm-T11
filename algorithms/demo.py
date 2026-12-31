"""Fixed input sequences for smoke testing. No pathfinding."""

from algorithms.api import Result

# Chuỗi mẫu cố định cho F5. Không dùng làm số liệu so sánh tìm kiếm.
ROUTES = {
    "sprout": ((2, 5), (3, 5), (4, 5), (5, 5), (6, 5)),
    "lotus": tuple((x, 6) for x in range(3, 13)),
    "cider": ((4, 5), (4, 4), (5, 4), (6, 4), (7, 4), (8, 4), (8, 5)),
}


def solve(problem):
    path = ROUTES[problem.map_id]
    if (
        problem.robot != "Aqua"
        or problem.practice
        or problem.start != path[0]
        or problem.goal not in (None, path[-1])
    ):
        return Result(note="Nhấn F5 để chạy mẫu từ đầu.")
    return Result(path=path, note="Đường mẫu cố định")
