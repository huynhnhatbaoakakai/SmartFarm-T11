"""Small, pygame-free contract shared between game, CLI and team submissions."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping
from world import DIRS

Cell = tuple[int, int]


@dataclass(frozen=True)
# Đầu vào tĩnh của một lần solve, không giữ tham chiếu đến robot động.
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
    reading: str = "dry"  # Nhánh minh họa sau lần đo đầu của Scout.

    profile: str = "class"  # BFS mặc định theo lab. "aqua" để đối chiếu sổ trang 18.

    risk: str = "base"  # Đổi bảng điểm trước khi chạy U.

    @property
    def initial_state(self):
        return self.start

    def is_goal(self, state):
        return state == self.goal

    # Với lưới, mỗi hành động được mã hóa bằng tọa độ ô sẽ tới.
    def actions(self, state):
        return (q for q, _ in self.neighbors(state))

    def walkable(self, p: Cell) -> bool:
        # Hai lý do chặn độc lập là loại địa hình và vị trí robot khác.
        return self.terrain.get(p) in self.costs and p not in self.blocked

    def neighbors(self, p: Cell):
        """Yield ((x, y), entry_cost) in the same order as world.neighbors."""
        for dx, dy in DIRS:
            q = p[0] + dx, p[1] + dy
            if self.walkable(q):
                # Tính phí ở ô đến. yield cho phép duyệt từng hàng xóm theo thứ tự.
                yield q, self.costs[self.terrain[q]]


@dataclass(frozen=True)
class Frame:
    """Một lượt POP hợp lệ. Hàng chờ sau khi thêm con, đã sắp theo ưu tiên."""

    cell: Cell
    g: int
    h: int
    added: tuple[Cell, ...]
    frontier: tuple[Cell, ...]


@dataclass(frozen=True)
class Effect:
    """Dữ liệu máy đọc. Đổi câu chữ trên giao diện không thay đổi hành vi."""

    verb: str
    item: str = ""
    amount: int = 0


@dataclass(frozen=True)
class Stop:
    """Sự kiện khi robot tới path[index]. Ô xuất phát có index = 0."""

    index: int
    action: str
    site: str = ""
    effect: Effect | None = None


@dataclass(frozen=True)
# Đường và thứ tự duyệt tách biệt. Một ô đã duyệt có thể không thuộc đường.
class Result:
    path: tuple[Cell, ...] = ()
    visited: tuple[Cell, ...] = ()
    note: str = ""
    frames: tuple[Frame, ...] = ()
    stops: tuple[Stop, ...] = ()


def snapshot(world, map_id, active, goal):
    bot = world.bots[active]
    others = [] if world.empty else world.bots
    # Không chụp trạng thái khi còn robot ở giữa hai ô.
    if bot.progress < 1 or any(r.progress < 1 for r in others):
        raise ValueError("Đợi robot dừng rồi chạy lại.")
    return Problem(
        map_id,
        world.w,
        world.h,
        bot.name,
        bot.pos,
        goal,
        # Sao chép rồi khóa để thuật toán không thể thay địa hình thật.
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
    # Mọi ô đi qua hoặc dùng để minh họa đều phải nằm trong lưới và hợp lệ.
    for q in path + vis:
        if not isinstance(q, tuple) or len(q) != 2 or not all(type(x) is int for x in q):
            raise TypeError("Mỗi ô phải là tuple (x, y) gồm hai số nguyên.")
        if not p.walkable(q):
            raise ValueError(f"Ô bị chặn hoặc nằm ngoài map: {q}")
    if path and (path[0] != p.start or (p.goal is not None and path[-1] != p.goal)):
        raise ValueError("Sai ô xuất phát hoặc ô đích.")
    # Ghép hai phần tử liên tiếp để phát hiện bước nhảy hoặc chéo.
    for a, b in zip(path, path[1:]):
        if (b[0] - a[0], b[1] - a[1]) not in DIRS:
            raise ValueError(f"Bước không hợp lệ: {a} → {b}")
    frames, stops = tuple(result.frames), tuple(result.stops)
    # Nếu có bảng POP, mỗi hàng phải khớp một phần tử visited.
    if frames and tuple(f.cell for f in frames) != vis:
        raise ValueError("Nhật ký phải khớp thứ tự visited.")
    # Cho phép hai hành động có cùng chỉ số, như đo rồi tưới tại C.
    previous = 0
    for stop in stops:
        if not previous <= stop.index < len(path) or not stop.action.strip():
            raise ValueError("Mốc hành động không khớp đường đi.")
        previous = stop.index
    return Result(path, vis, result.note, frames, stops)


def cost(p, path):
    # Bỏ qua gốc. Mỗi lần quay lại một ô vẫn phải trả phí vào ô đó.
    return sum(p.costs[p.terrain[q]] for q in path[1:])
