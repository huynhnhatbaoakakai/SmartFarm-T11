"""Grid coordinates (x,y), origin at the top left. Independent of pygame."""

import json
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))
CROPS = ("cabbage", "tomato", "corn", "carrot")
NAMES = {
    "scare": "Bù nhìn",
    "mail": "Hộp thư",
    "house": "Nhà gỗ",
    "cherry": "Anh đào",
    "bush": "Bụi hoa",
    "hive": "Tổ ong",
    "hay": "Kiện rơm",
    "grass": "Cỏ",
    "accent": "Cảnh quan",
    "road": "Đường đất",
    "stone": "Sân đá",
    "mud": "Bùn",
    "bridge": "Cầu gỗ",
    "water": "Nước",
    "fence": "Hàng rào",
    "border": "Rừng",
    "oak": "Cây sồi",
    "apple": "Táo",
    "pine": "Thông",
    "rock": "Đá",
    "tower": "Trạm nước",
    "barn": "Kho phân",
    "glass": "Nhà kính",
    "charger": "Trạm sạc",
    "box": "Thùng",
    "cabbage": "Bắp cải",
    "tomato": "Cà chua",
    "corn": "Ngô",
    "carrot": "Cà rốt",
}


@dataclass
class Robot:
    name: str
    pos: tuple
    prev: tuple
    progress: float = 1
    steps: int = 0
    facing: int = -1

    @property
    def xy(self):
        # Render between cells. The destination is reserved as soon as a step starts.
        return tuple(a + (b - a) * self.progress for a, b in zip(self.prev, self.pos))


class World:
    def __init__(self, path=ROOT / "maps/farm_01.json"):
        data = json.loads(path.read_text(encoding="utf8"))
        self.theme = data.get("theme", "classic")
        self.w, self.h, self.tile = data["width"], data["height"], data["tile"]
        self.cost = data["cost"]
        self.objects = data["objects"]
        self.terrain = {
            (x, y): "grass" if 0 < x < self.w - 1 and 0 < y < self.h - 1 else "border"
            for y in range(self.h)
            for x in range(self.w)
        }
        for kind, x, y, w, h in data["terrain"] + self.objects:
            for v in range(y, y + h):
                for u in range(x, x + w):
                    assert (u, v) in self.terrain
                    self.terrain[u, v] = kind
        self.empty = False
        self.farm = self.terrain
        self.spawns = data["robots"]
        self.reset()

    def reset(self):
        self.bots = [Robot(name, (x, y), (x, y)) for name, x, y in self.spawns]

    def practice(self, empty):
        if self.theme != "sprout":
            return
        self.empty = empty
        self.terrain = dict.fromkeys(self.farm, "grass") if empty else self.farm
        self.reset()

    def walkable(self, cell):
        return self.terrain.get(cell) in self.cost

    def neighbors(self, cell):
        """Static map. Returns (cell, entry cost) pairs, for future exercises."""
        x, y = cell
        for dx, dy in DIRS:
            q = x + dx, y + dy
            if self.walkable(q):
                yield q, self.cost[self.terrain[q]]

    def step(self, index, direction):
        b = self.bots[index]
        if direction not in DIRS or b.progress < 1:
            return "busy"
        dx, dy = direction
        q = b.pos[0] + dx, b.pos[1] + dy
        if not self.walkable(q):
            return self.terrain.get(q, "Mép bản đồ")
        for other in [] if self.empty else self.bots:
            if other.pos == q or (other.progress < 1 and other.prev == q):
                return other.name
        b.prev, b.pos = b.pos, q
        b.facing = dx or b.facing
        b.progress = 0
        b.steps += 1
        return None

    def tick(self, seconds):
        for b in self.bots:
            b.progress = min(1, b.progress + seconds * 6)
