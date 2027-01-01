"""Vòng lặp logic độc lập FPS, dùng chung cho giao diện và sáu ca terminal."""

from collections import deque
from world import ROOT, World
from .state import beds, fleet
from .environment import Environment, observe, policy
from .routing import Routes
from .task_manager import TaskManager
from .scheduler import dispatch
from .traffic import clear_lane, propose, resolve


class Simulation:
    """Một phiên chứa thế giới, bộ điều phối, lịch sử và đồng hồ riêng."""

    def __init__(self, map_id="sprout", seed=7):
        self.map_id, self.seed = map_id, seed
        self.world = World(ROOT / "maps" / (map_id + ".json"))
        self.units = fleet(self.world)
        self.crops = beds(self.world)
        self.routes = Routes(self.world, map_id)
        self.events = Environment(seed)
        self.manager = TaskManager(self.log)
        self.policy = policy()
        self.follow_up = {}
        self.yielding = deque()
        self.rival = self.reply = self.minimax = None
        self.hill = ()
        self.logs = []
        self.paused = True
        self.elapsed = 0.0
        self.speed = 1
        for key in self.crops:
            self.manager.request("INSPECT", key)

    def reset(self):
        self.__init__(self.map_id, self.seed)

    def log(self, line):
        self.logs.append(f"{self.manager.now:04} {line}")

    def inspect(self, key):
        if ("INSPECT", key) not in self.manager.live:
            self.manager.request("REINSPECT", key, 2)

    def cancel(self, task, reason):
        if task.assigned_robot:
            self.manager.release(self.units[task.assigned_robot], "CANCELLED", reason)
        else:
            self.manager.change(task, "CANCELLED", reason)

    def update(self, seconds):
        """Tích thời gian dư để FPS thay đổi vẫn cho cùng số tick."""
        if self.paused:
            return
        self.elapsed += seconds * self.speed
        while self.elapsed >= 0.25:
            self.elapsed -= 0.25
            self.step()
        for bot in self.world.bots:
            if bot.progress < 1:
                bot.progress = min(1, self.elapsed * 6)

    def step(self):
        """Tiến đúng một tick, kể cả khi người dùng bấm N trong lúc tạm dừng."""
        self.world.tick(1)
        m = self.manager
        m.now += 1
        self.events.tick(self)
        for key, due in list(self.follow_up.items()):
            if due <= m.now:
                self.inspect(key)
                del self.follow_up[key]
        for crop in self.crops.values():
            if crop.last_inspected is not None and m.now - crop.last_inspected >= 36:
                self.inspect(crop.id)
        for task in list(m.live.values()):
            if task.task_type in ("CHARGE", "REFILL"):
                continue
            if task.deadline is not None and m.now > task.deadline:
                self.cancel(task, "quá hạn")
            elif task.required_resources and not self.crops[task.target_crop].demand(task.task_type):
                self.cancel(task, "đã đủ")
        for u in self.units.values():
            if not u.current_task:
                u.current_state = "IDLE"
                u.algorithm = ""
        if self.routes.closed or self.rival:
            self.yielding.clear()
        if self.yielding:
            for u in self.units.values():
                u.current_state = "WAITING"
            name, cell = self.yielding.popleft()
            unit = self.units[name]
            unit.site = ""
            unit.current_path = ()
            resolve(self, {name: cell})
            if self.paused:
                self.world.tick(1)
            return
        dispatch(self)
        proposals = {}
        for unit in self.units.values():
            if not unit.current_task:
                continue
            if not unit.site and not self.prepare(unit):
                continue
            if unit.current_path:
                proposals[unit.id] = propose(self, unit)
            else:
                self.perform(unit)
        resolve(self, proposals)
        clear_lane(self)
        if self.paused:
            self.world.tick(1)

    def prepare(self, unit):
        """Chọn chặng đầu. Sau mỗi lần nạp phải tính lại từ tài nguyên mới."""
        task = unit.current_task
        legs, reason = self.routes.plan(unit, [task])
        if reason:
            self.manager.release(unit, "BLOCKED", reason)
            return False
        leg = legs[0]
        if unit.service and leg.site != ("S" if unit.service.task_type == "CHARGE"
                                         else "T" if unit.role == "WATER" else "K"):
            self.manager.change(unit.service, "CANCELLED", "đổi tuyến sau khi nhường đường")
            unit.service = None
        if task.status == "ASSIGNED":
            self.manager.change(task, "IN_PROGRESS")
        if leg.site in ("S", "T", "K") and not unit.service:
            kind = "CHARGE" if leg.site == "S" else "REFILL"
            service = self.manager.request(kind, unit.id, resources=task.required_resources
                                           if kind == "REFILL" else None)
            self.manager.assign(service, unit)
            self.manager.change(service, "IN_PROGRESS")
        unit.site = leg.site
        unit.algorithm = leg.method
        unit.current_path = leg.path[1:]
        self.log(f"[{leg.method}] {unit.id} → {leg.site} {len(leg.path)-1} bước, "
                 f"phí {leg.fee}, pin {unit.battery}, dự phòng {self.routes.reserve(leg.path[-1])}")
        return True

    def perform(self, unit):
        """Xác minh ô kề, nhu cầu, đúng loại và đủ lượng trước khi ghi kết quả."""
        site, task, m = unit.site, unit.current_task, self.manager
        if unit.position not in self.routes.cells[site]:
            m.release(unit, "BLOCKED", "sai ô phục vụ")
            return
        if unit.service:
            if site == "S":
                unit.battery = unit.battery_capacity
                unit.current_state = "CHARGING"
            else:
                item = next(iter(task.required_resources))
                unit.inventory = {item: unit.capacity}
                unit.current_state = "REFILLING"
            m.change(unit.service, "COMPLETED", str(unit.inventory) if site != "S" else "")
            unit.service = None
            unit.site = ""
            return
        crop = self.crops[task.target_crop]
        if task.task_type in ("INSPECT", "REINSPECT"):
            unit.current_state = "SCANNING"
            observe(self, unit, crop)
        else:
            demand = crop.demand(task.task_type)
            if not demand:
                self.cancel(task, "đã đủ")
                return
            item, amount = next(iter(demand.items()))
            if demand != task.required_resources or unit.inventory.get(item, 0) < amount:
                m.release(unit, "BLOCKED", "kiểm tra lại vật tư")
                return
            unit.inventory[item] -= amount
            if task.task_type == "WATER":
                unit.current_state = "WATERING"
                crop.moisture, crop.last_watered = 90, m.now
            else:
                unit.current_state = "FERTILIZING"
                crop.nutrition, crop.last_fertilized = 90, m.now
            self.log(f"[{unit.id}] {crop.id} dùng {amount} {item}")
        m.release(unit, "COMPLETED")
