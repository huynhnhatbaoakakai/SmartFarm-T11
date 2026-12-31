"""Cổng duy nhất cho CLI, kiểm thử và pygame. Không import thư viện đồ họa."""

import argparse
import importlib
from dataclasses import replace
from algorithms.api import snapshot, validate, cost
from algorithms.demo import ROUTES
from world import World, ROOT
from role_state import RoleState

ENTRIES = {
    "demo": "Mẫu",
    "bfs": "BFS",
    "astar": "A*",
    "hill_climbing": "Hill Climbing",
    "backtracking": "CSP",
    "and_or": "AND–OR",
    "minimax": "Minimax",
    "ucs": "UCS",
}
MODULES = tuple(ENTRIES)
NAVIGATION = ("bfs", "astar", "ucs")
# Phím → (tên mô-đun, robot của nhóm). Không phụ thuộc thứ tự file trên đĩa.
PRESETS = {
    "4": ("bfs", "Aqua"),
    "5": ("astar", "Aqua"),
    "6": ("ucs", "Aqua"),
    "7": ("hill_climbing", "Terra"),
    "8": ("backtracking", "Terra"),
    "9": ("and_or", "Scout"),
    "u": ("minimax", "Scout"),
}


# Điểm vào cho các thuật toán. Chỉ chấp nhận tên nằm trong bảng ENTRIES.
def run(name, problem):
    if name not in ENTRIES:
        raise ValueError("Tên mô-đun không hợp lệ.")
    if name in NAVIGATION and problem.goal is None:
        raise ValueError("Nhấp ô đích trước khi chạy.")
    if problem.goal is not None and not problem.walkable(problem.goal):
        raise ValueError("Ô đích đang bị chặn.")
    # Nạp đúng mô-đun khi cần để các thành viên sửa thuật toán độc lập.
    module = importlib.import_module("algorithms." + name)
    return validate(problem, module.solve(problem))


def compare(problem, chosen=None, result=None):
    """Cùng một snapshot. Dùng lại kết quả vừa tính, không chạy lại robot."""
    rows = {}
    for name in NAVIGATION:
        # Tái sử dụng kết quả cũ cho thuật toán đang được xem.
        sample = result if name == chosen and result is not None else run(name, problem)
        if sample.path:
            rows[name] = (len(sample.path) - 1, cost(problem, sample.path), len(sample.visited))
    return rows


# Dùng terminal để loại yếu tố đồ họa khi gỡ lỗi.
def cli():
    parser = argparse.ArgumentParser(description="SmartFarm T11")
    parser.add_argument("module", choices=MODULES, nargs="?", default="demo")
    parser.add_argument("--map", choices=ROUTES, default="sprout")
    parser.add_argument("--robot", choices=["Aqua", "Terra", "Scout"])
    parser.add_argument("--goal", nargs=2, type=int, metavar=("X", "Y"))
    parser.add_argument("--practice", action="store_true")
    parser.add_argument("--reading", choices=("dry", "wet", "rain"), default="dry")
    parser.add_argument("--risk", choices=("base", "safe"), default="base")
    parser.add_argument(
        "--profile", choices=("class", "aqua"), default="class", help="Quy ước thử đích BFS"
    )
    parser.add_argument("--trace", action="store_true", help="In từng POP và frontier")
    parser.add_argument("--compare", action="store_true", help="So sánh BFS, A*, UCS")
    args = parser.parse_args()
    world = World(ROOT / "maps" / (args.map + ".json"))
    world.practice(args.practice)
    robot = args.robot or dict(PRESETS.values()).get(args.module, "Aqua")
    # Tìm chỉ số robot theo tên trong bản đồ đã nạp.
    idx = next(i for i, b in enumerate(world.bots) if b.name == robot)
    goal = tuple(args.goal) if args.goal else None
    if not goal and (args.module == "demo" or args.module in NAVIGATION):
        goal = ROUTES[args.map][-1]
    p = replace(
        snapshot(world, args.map, idx, goal),
        reading=args.reading,
        profile=args.profile,
        risk=args.risk,
    )
    if args.compare and args.module not in NAVIGATION:
        parser.error("Dùng --compare với bfs, astar hoặc ucs.")
    try:
        out = run(args.module, p)
    except (TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(args.module, args.map, p.robot, p.start, "->", out.path[-1] if out.path else p.goal)
    if out.path:
        print(
            "steps =",
            len(out.path) - 1,
            " cost =",
            cost(p, out.path),
            " visited =",
            len(out.visited),
        )
        print("path =", out.path)
    print(out.note)
    # Dòng lệnh thực hiện các mốc theo đúng thứ tự của bộ phát.
    state = RoleState(p, out, args.module) if out.stops else None
    for stop in out.stops:
        print(f"  Bước {stop.index} tại {out.path[stop.index]} · {stop.action}")
        state.apply(stop.index, out.path[stop.index])
        # Giúp kiểm tra vật tư sau mỗi điểm dừng.
        if args.trace:
            print("    ", state.summary())
    if state:
        print("Kết thúc ·", state.summary())
    if args.compare:
        print("BFS:", p.profile)
        print("Tên  /  bước  /  phí  /  lượt POP")
        for name, row in compare(p, args.module, out).items():
            print(name, *row)
    if args.trace:
        # Với BFS cột g của Frame ghi tầng. A* và UCS ghi phí.
        for i, f in enumerate(out.frames, 1):
            key = f"tầng={f.g}" if args.module == "bfs" else f"g={f.g} h={f.h} f={f.g + f.h}"
            print(f"{i:3} POP {f.cell} {key}  thêm={f.added}  Q={f.frontier}")


if __name__ == "__main__":
    cli()
