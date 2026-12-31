"""Bộ điều phối Aqua. Chính sách chọn việc độc lập với BFS/A* tìm đường.

Một phiên có hai giai đoạn lặp lại. decide() chọn đúng một chặng.
advance() trừ pin sau bước thành công. finish() chỉ đổi tài nguyên tại nơi đến.
"""

from dataclasses import dataclass, replace

from world import DIRS, NAMES

from . import astar, bfs
from .api import Cell, Problem, Result, cost, validate

# Mỗi loại cây trên ba bản đồ chiếm một luống. Cột 2 là độ ẩm ban đầu,
# cột 3 là lượng nước cần để tưới trọn luống trong một lần.
BEDS = {
    "cabbage": ("A", 20, 3),
    "tomato": ("B", 10, 2),
    "corn": ("C", 15, 2),
    "carrot": ("D", 25, 1),
}
DRY = 50
TANK = 4
BATTERY = 50
SOLVERS = {"bfs": bfs.solve, "astar": astar.solve}


@dataclass(frozen=True)
class Leg:
    site: str
    result: Result
    fee: int
    reserve: int = 0

    @property
    def label(self):
        if self.site == "charger":
            return "Sạc pin"
        if self.site == "tower":
            return "Nạp nước"
        return "Tưới " + NAMES[self.site].lower()


class Irrigation:
    def __init__(
        self, problem: Problem, method: str, *, capacity=BATTERY, water=TANK, moisture=None
    ):
        if method not in SOLVERS or problem.robot != "Aqua" or problem.practice:
            raise ValueError("Cần Aqua trên nông trại, dùng BFS hoặc A*.")
        if not 0 <= water <= TANK or capacity <= 0:
            raise ValueError("Kiểm tra sức chứa và lượng nước.")
        # Một phiên mới có pin, nước, danh sách việc và bộ nhớ đường riêng.
        self.problem = problem
        self.method = method
        self.pos = problem.start
        self.capacity = self.battery = capacity
        self.water = water
        # Chép giá trị ban đầu. Khi chạy lại, dữ liệu BEDS không bị thay đổi.
        self.moisture = {k: v[1] for k, v in BEDS.items()}
        if moisture is not None:
            if any(k not in BEDS or not 0 <= v <= 100 for k, v in moisture.items()):
                raise ValueError("Độ ẩm không hợp lệ.")
            self.moisture.update(moisture)
        self.steps = self.spent = self.refills = self.charges = self.used = 0
        self.log = []
        self.leg = None
        self.index = 0
        self.cache = {}
        self.targets = {}
        self.markers = {}
        self.counts = {}
        self.plants = 0
        for kind in (*BEDS, "tower", "charger"):
            cells = [xy for xy, k in problem.terrain.items() if k == kind]
            self.counts[kind] = len(cells)
            if cells:
                self.markers[kind] = tuple(sum(values) / len(cells) for values in zip(*cells))
            # Mỗi điểm phục vụ là ô trống cùng cạnh, không đứng đè lên cây.
            self.targets[kind] = {
                (x + dx, y + dy)
                for x, y in cells
                for dx, dy in DIRS
                if problem.walkable((x + dx, y + dy))
            }

    @property
    def pending(self):
        # Chỉ nhận luống dưới ngưỡng. Khi hòa, giữ thứ tự khai báo BEDS.
        return sorted((k for k, v in self.moisture.items() if v < DRY), key=self.moisture.get)

    def route(self, start: Cell, site: str):
        """Chạy lại hàm solve từ lab cho từng ô phục vụ. Hòa thì so tọa độ."""
        key = (start, site)
        # Chỉ dùng lại tuyến trong cùng phiên khi điểm đầu và nơi phục vụ giống nhau.
        if key not in self.cache:
            choices = []
            for goal in sorted(self.targets[site]):
                p = replace(self.problem, start=start, goal=goal)
                # Chính BFS hoặc A* của lab tính tuyến cho từng ô ứng viên.
                result = validate(p, SOLVERS[self.method](p))
                if result.path:
                    fee = cost(p, result.path)
                    # BFS so số bước. A* so tiền phải trả trên tuyến. Không dùng h làm phí.
                    rank = len(result.path) - 1 if self.method == "bfs" else fee
                    choices.append((rank, goal, Leg(site, result, fee)))
            if not choices:
                raise ValueError("Không có lối tới " + NAMES[site].lower() + ".")
            self.cache[key] = min(choices)[2]
        return self.cache[key]

    def decide(self):
        # Đã có một chặng thì tiếp tục, không lập lại mỗi khung hình.
        if self.leg:
            return self.leg
        if not self.pending:
            return None
        # Khô nhất trước. Thiếu nước thì ghé tháp, không tưới dở dang.
        crop = self.pending[0]
        site = "tower" if self.water < BEDS[crop][2] else crop
        leg = self.route(self.pos, site)
        # Không đi nếu sau đó không còn đủ pin để đến trạm sạc.
        home = self.route(leg.result.path[-1], "charger")
        # Nếu bằng đúng tổng này, robot vẫn đủ pin. Sạc trước khi bị kẹt.
        if leg.fee + home.fee > self.battery:
            leg = self.route(self.pos, "charger")
            if leg.fee > self.battery:
                raise ValueError("Không đủ pin đến trạm sạc.")
            # Tránh vòng lặp sạc mãi khi cả bình pin đầy cũng không đủ.
            if self.pos == leg.result.path[-1] and self.battery == self.capacity:
                raise ValueError("Pin đầy vẫn không đủ đi và về an toàn.")
        else:
            leg = replace(leg, reserve=home.fee)
        self.index = 0
        self.leg = leg
        return leg

    def advance(self, cell):
        leg = self.leg
        if not leg or leg.result.path[self.index + 1 : self.index + 2] != (cell,):
            raise ValueError("Bước đi không khớp tuyến.")
        # Bộ phát đã xác nhận World.step thành công trước khi gọi advance.
        amount = self.problem.costs[self.problem.terrain[cell]]
        if amount > self.battery:
            raise ValueError("Không đủ pin đi vào ô này.")
        self.pos = cell
        self.index += 1
        self.steps += 1
        self.battery -= amount
        # Tổng phí tích lũy không đặt về 0 khi ghé trạm sạc.
        self.spent += amount

    def finish(self):
        leg = self.leg
        if (
            not leg
            or self.index != len(leg.result.path) - 1
            or self.pos not in self.targets[leg.site]
        ):
            raise ValueError("Aqua chưa tới ô phục vụ.")
        # Chỉ cập nhật sau khi kiểm tra đích đến và ô kề ở trên.
        if leg.site == "charger":
            self.battery = self.capacity
            self.charges += 1
        elif leg.site == "tower":
            self.water = TANK
            self.refills += 1
        else:
            units = BEDS[leg.site][2]
            if self.water < units:
                raise ValueError("Không đủ nước.")
            self.plants += self.counts[leg.site]  # Một ô trồng tương ứng một cây.
            self.water -= units
            self.used += units
            self.moisture[leg.site] = 90
        # Chụp pin và nước sau hành động để so sánh với bảng chạy tay.
        self.log.append((leg, self.battery, self.water))
        self.leg = None


def simulate(problem, method, **options):
    """Bản chạy nhanh cho terminal. Cùng các quyết định và giao dịch với pygame."""
    session = Irrigation(problem, method, **options)
    while leg := session.decide():
        for cell in leg.result.path[1:]:
            session.advance(cell)
        session.finish()
    return session
