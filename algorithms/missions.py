"""Cầu nối giữa quyết định trừu tượng và lộ trình trên farm thật.

Mỗi luống là một vùng bị chặn. Robot làm việc ở ô KỀ CẠNH đi được.
Mỗi lượt solve có cache riêng nên luôn tôn trọng vị trí robot khác.
"""

from dataclasses import replace

from world import CROPS, DIRS
from .api import Cell, Problem, Result, Stop, cost
from .astar import solve as astar

# A bắp cải, B cà chua, C ngô, D cà rốt. T và K là hai trạm.
SITES = dict(zip("ABCD", CROPS), T="tower", K="barn")


class Planner:
    def __init__(self, problem: Problem):
        self.p = problem
        # Cache thuộc về một snapshot nên không bị lẫn vị trí robot từ lần trước.
        self.cache = {}
        self.cells = {site: self.adjacent(kind) for site, kind in SITES.items()}

    # Lấy hợp các ô kề rồi loại trùng. Một luống có thể chiếm nhiều ô.
    def adjacent(self, kind):
        return {
            (x + dx, y + dy)
            for (x, y), terrain in self.p.terrain.items()
            if terrain == kind
            for dx, dy in DIRS
            if self.p.walkable((x + dx, y + dy))
        }

    def leg(self, start: Cell, site: str):
        """Chọn ô phục vụ rẻ nhất từ điểm hiện tại. Không đi xuyên cây."""
        key = start, site
        if key not in self.cache:
            # Cờ cá nhân cần tới đúng ô. Các luống chỉ cần đứng cạnh.
            targets = self.cells[site] if site != "flag" else {self.p.goal}
            choices = []
            for target in targets:
                # Tạo bài con với đầu và đích mới, giữ nguyên robot khác và bảng phí.
                pair = replace(self.p, start=start, goal=target)
                route = astar(pair, record=False).path
                if route:
                    # Thứ tự so sánh là tổng phí, độ dài, rồi tọa độ ô đích.
                    choices.append((cost(pair, route), len(route), target, route))
            self.cache[key] = min(choices)[-1] if choices else ()
        return self.cache[key]

    def build(self, tasks, note=""):
        """Mỗi việc gồm mã điểm, nhãn và Effect tùy chọn. Ghé cờ sau việc cuối."""
        tasks = list(tasks)
        # Nối cờ sau nhiệm vụ để không làm mất lần phục vụ cuối.
        if self.p.goal is not None:
            tasks.append(("flag", "Về cờ đích"))
        route = [self.p.start]
        stops = []
        # Một nhiệm vụ gồm vị trí, lời hiển thị và tác động lên trạng thái.
        for site, action, *effects in tasks:
            leg = self.leg(route[-1], site)
            if not leg:
                return Result(
                    note=f"Không tới được điểm {site}. Kiểm tra lối đi hoặc tắt sân trống."
                )
            route.extend(leg[1:])  # Không đếm ô nối hai đoạn hai lần.
            # Chỉ số cuối trong path chính là lúc cần thực hiện hành động.
            stops.append(Stop(len(route) - 1, action, site, *effects))
        return Result(tuple(route), note=note, stops=tuple(stops))
