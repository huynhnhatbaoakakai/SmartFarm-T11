"""Run group modules and validate their returned routes. This file has no pygame dependency."""

import argparse
import importlib
from algorithms.api import snapshot, validate, cost
from algorithms.demo import ROUTES
from world import World, ROOT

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


def run(name, problem):
    if name not in ENTRIES:
        raise ValueError("Tên mô-đun không hợp lệ.")
    if name in ("bfs", "astar", "ucs") and problem.goal is None:
        raise ValueError("Nhấp ô đích trước khi chạy.")
    if problem.goal is not None and not problem.walkable(problem.goal):
        raise ValueError("Ô đích đang bị chặn.")
    module = importlib.import_module("algorithms." + name)
    return validate(problem, module.solve(problem))


def cli():
    parser = argparse.ArgumentParser(description="SmartFarm T11")
    parser.add_argument("module", choices=MODULES, nargs="?", default="demo")
    parser.add_argument("--map", choices=ROUTES, default="sprout")
    parser.add_argument("--robot", choices=["Aqua", "Terra", "Scout"], default="Aqua")
    parser.add_argument("--goal", nargs=2, type=int, metavar=("X", "Y"))
    parser.add_argument("--practice", action="store_true")
    args = parser.parse_args()
    world = World(ROOT / "maps" / (args.map + ".json"))
    world.practice(args.practice)
    idx = next(i for i, b in enumerate(world.bots) if b.name == args.robot)
    goal = tuple(args.goal) if args.goal else None
    if args.module == "demo" and not goal:
        goal = ROUTES[args.map][-1]
    p = snapshot(world, args.map, idx, goal)
    try:
        out = run(args.module, p)
    except (NotImplementedError, TypeError, ValueError) as e:
        parser.error(str(e))
    print(args.module, args.map, p.robot, p.start, "->", p.goal)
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


if __name__ == "__main__":
    cli()
