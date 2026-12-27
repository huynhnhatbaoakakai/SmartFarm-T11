"""Small, pygame-free contract shared between game, CLI and team submissions."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping
from world import DIRS

Cell = tuple[int, int]


@dataclass(frozen=True)
class Problem:
    map_id: str
    width: int
    height: int
    robot: str
    start: Cell
    goal: Cell | None
    terrain: Mapping[Cell, str]
    costs: Mapping[str, int]
    blocked: frozenset[Cell]
    practice: bool

    def walkable(self, p: Cell) -> bool:
        return self.terrain.get(p) in self.costs and p not in self.blocked

    def neighbors(self, p: Cell):
        """Yield ((x, y), entry_cost) in the same order as world.neighbors."""
        for dx, dy in DIRS:
            q = p[0] + dx, p[1] + dy
            if self.walkable(q):
                yield q, self.costs[self.terrain[q]]


@dataclass(frozen=True)
class Result:
    path: tuple[Cell, ...] = ()
    visited: tuple[Cell, ...] = ()
    note: str = ""


def snapshot(world, map_id, active, goal):
    bot = world.bots[active]
    others = [] if world.empty else world.bots
    if bot.progress < 1 or any(r.progress < 1 for r in others):
        raise ValueError("Đợi robot dừng rồi chạy lại.")
    return Problem(
        map_id,
        world.w,
        world.h,
        bot.name,
        bot.pos,
        goal,
        MappingProxyType(dict(world.terrain)),
        MappingProxyType(dict(world.cost)),
        frozenset(r.pos for r in others if r is not bot),
        world.empty,
    )


def validate(p, result):
    if not isinstance(result, Result):
        raise TypeError("solve() cần trả về Result.")
    if not isinstance(result.note, str):
        raise TypeError("note phải là chuỗi.")
    path, vis = tuple(result.path), tuple(result.visited)
    if not path and not result.note.strip():
        raise ValueError("Đường rỗng cần kèm lý do trong note.")
    for q in path + vis:
        if (
            not isinstance(q, tuple)
            or len(q) != 2
            or not all(type(x) is int for x in q)
        ):
            raise TypeError("Mỗi ô phải là tuple (x, y) gồm hai số nguyên.")
        if not p.walkable(q):
            raise ValueError(f"Ô bị chặn hoặc nằm ngoài map: {q}")
    if path and (path[0] != p.start or (p.goal is not None and path[-1] != p.goal)):
        raise ValueError("Sai ô xuất phát hoặc ô đích.")
    for a, b in zip(path, path[1:]):
        if (b[0] - a[0], b[1] - a[1]) not in DIRS:
            raise ValueError(f"Bước không hợp lệ: {a} → {b}")
    return Result(path, vis, result.note)


def cost(p, path):
    return sum(p.costs[p.terrain[q]] for q in path[1:])
