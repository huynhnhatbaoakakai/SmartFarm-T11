"""Dữ liệu của một ca. Vị trí duy nhất của mỗi robot thuộc World."""

from dataclasses import dataclass
from algorithms.api import Cell
from algorithms.irrigation import BATTERY, BEDS, DRY, TANK
from world import Robot


@dataclass
class Crop:
    """Một luống có thể chiếm nhiều ô, nhưng chỉ cần một lần chăm sóc."""

    id: str
    crop_type: str
    cells: tuple[Cell, ...]
    moisture: int
    required_water: int
    fertilizer_type: str
    required_fertilizer: int
    nutrition: int = 25
    pest_status: bool = False
    last_inspected: int | None = None
    last_watered: int | None = None
    last_fertilized: int | None = None

    @property
    def health(self):
        return max(0, 100 - 25 * (self.moisture < DRY)
                   - 20 * (self.nutrition < 50) - 30 * self.pest_status)

    def demand(self, kind):
        """Tính lại lượng cần dùng ngay trước giao dịch, kể cả sau mưa."""
        if kind == "WATER" and self.moisture < DRY:
            return {"nước": self.required_water}
        if kind == "FERTILIZE" and self.nutrition < 50:
            return {self.fertilizer_type: self.required_fertilizer}
        return {}


def beds(world):
    """Ghép thông số tưới của Lab với nhu cầu phân theo giống cây."""
    feed = {"cabbage": ("N", 2), "tomato": ("K", 2), "corn": ("N", 2), "carrot": ("K", 1)}
    return {
        key: Crop(key, kind, tuple(p for p, k in world.terrain.items() if k == kind),
                  moisture, water, *feed[kind])
        for kind, (key, moisture, water) in BEDS.items()
    }


@dataclass
class Task:
    """Việc giữ nguyên mã qua các lần thử lại, kể cả khi cần ghé trạm."""

    task_id: int
    task_type: str
    target_crop: str
    priority: int
    required_resources: dict
    created_at: int
    deadline: int | None = None
    assigned_robot: str | None = None
    status: str = "PENDING"
    completed_at: int | None = None

    def __post_init__(self):
        if self.task_type in ("WATER", "FERTILIZE"):
            if len(self.required_resources) != 1 or min(self.required_resources.values()) <= 0:
                raise ValueError("Cần đúng một vật tư với lượng dương.")

    @property
    def label(self):
        return f"{self.task_type}_{self.target_crop}"


@dataclass
class Unit:
    """Bộ điều khiển giữ pin và vật tư qua nhiều nhiệm vụ."""

    bot: Robot
    role: str
    inventory: dict
    capacity: int = TANK
    battery_capacity: int = BATTERY
    battery: int = BATTERY
    current_task: Task | None = None
    service: Task | None = None
    current_path: tuple = ()
    current_state: str = "IDLE"
    completed_tasks: int = 0
    total_cost: int = 0
    waited: int = 0
    site: str = ""
    algorithm: str = ""

    @property
    def id(self):
        return self.bot.name

    @property
    def position(self):
        return self.bot.pos

    @property
    def total_steps(self):
        return self.bot.steps


def fleet(world):
    """Khởi tạo đúng một lần khi bắt đầu hoặc đặt lại ca."""
    roles = {"Aqua": ("WATER", {"nước": TANK}), "Terra": ("FERTILIZE", {"N": 4}),
             "Scout": ("REINSPECT", {})}
    return {b.name: Unit(b, *roles[b.name]) for b in world.bots}
