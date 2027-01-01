"""Dự toán các chặng bằng đường thật. Không trừ pin khi chỉ đang thử lịch."""

from dataclasses import dataclass, replace
from math import inf

from algorithms import astar, bfs
from algorithms.api import cost, snapshot
from algorithms.missions import Planner


@dataclass(frozen=True)
class Leg:
    """Một chặng kết thúc bằng đúng một thao tác."""

    site: str
    path: tuple
    fee: int
    method: str


class Routes:
    """Bộ nhớ tuyến chỉ dùng cho cùng địa hình và cùng tập ô cấm."""

    def __init__(self, world, map_id):
        # Robot động được xử lý ở bước đặt chỗ. Chướng ngại tĩnh đưa vào bài tìm đường.
        self.problem = replace(snapshot(world, map_id, 0, None), blocked=frozenset())
        planner = Planner(self.problem)
        self.cells = planner.cells
        self.cells["S"] = planner.adjacent("charger")
        self.cache = {}
        self.closed = frozenset()

    def leg(self, start, site, method="A*", avoid=frozenset()):
        """Tìm ô kề tốt nhất. Cận Manhattan giúp bỏ đích chắc chắn không rẻ hơn."""
        blocked = self.closed | frozenset(avoid)
        key = start, site, method, blocked
        if key in self.cache:
            return self.cache[key]
        best = None
        goals = sorted((astar.manhattan(start, q), q) for q in self.cells[site] - blocked)
        for distance, goal in goals:
            if best and distance * min(self.problem.costs.values()) > best[0]:
                break
            p = replace(self.problem, start=start, goal=goal, blocked=blocked)
            path = (bfs.solve(p) if method == "BFS" else astar.solve(p, record=False)).path
            if path:
                fee = cost(p, path)
                rank = len(path) - 1 if method == "BFS" else fee
                choice = rank, len(path), goal, Leg(site, path, fee, method)
                if best is None or choice[:3] < best[:3]:
                    best = choice
        result = best[-1] if best else None
        if not avoid:
            self.cache[key] = result
        return result

    def reserve(self, cell):
        """Giữ đủ pin tới trạm kể cả sau khi rời kho hoặc đi vòng."""
        home = self.leg(cell, "S")
        return home.fee if home else inf

    def plan(self, unit, jobs):
        """Mô phỏng trên bản sao để kiểm CSP và chấm lịch Hill. Trả chặng và lý do lỗi."""
        pos, power, stock = unit.position, unit.battery, unit.inventory.copy()
        legs = []
        for job in jobs:
            if job.task_type not in ("INSPECT", unit.role):
                return (), "sai chuyên môn"
            item, amount = next(iter(job.required_resources.items()), ("", 0))
            if amount > unit.capacity or amount < 0:
                return (), "vượt sức chứa"
            sites = []
            if stock.get(item, 0) < amount:
                # Trả phần phân thừa tại kho rồi nhận một loại duy nhất.
                sites.append("T" if item == "nước" else "K")
                stock = {item: unit.capacity}
            sites.append(job.target_crop)
            for site in sites:
                method = "BFS" if job.task_type == "INSPECT" else "A*"
                leg = self.leg(pos, site, method)
                if not leg:
                    return (), "không có lối"
                if leg.fee + self.reserve(leg.path[-1]) > power:
                    charge = self.leg(pos, "S")
                    if not charge or charge.fee > power:
                        return (), "không tới được trạm sạc"
                    legs.append(charge)
                    power, pos = unit.battery_capacity, charge.path[-1]
                    leg = self.leg(pos, site, method)
                    # Chỉ thử sạc một lần cho mỗi đích để tránh lặp khi pin đầy vẫn thiếu.
                    if not leg or leg.fee + self.reserve(leg.path[-1]) > power:
                        return (), "thiếu pin dự phòng"
                legs.append(leg)
                pos, power = leg.path[-1], power - leg.fee
            if amount:
                stock[item] -= amount
        return legs, ""
