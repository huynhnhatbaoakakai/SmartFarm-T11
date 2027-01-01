"""Đặt chỗ theo tick. Mọi đề xuất cùng nhìn vị trí đầu tick."""

from collections import deque
from dataclasses import replace
from algorithms.adversarial_navigation import Position, search


def propose(farm, unit):
    """Thử đi vòng khi bị chặn. Chờ nếu đường vòng làm mất pin dự phòng."""
    if not unit.current_path:
        return None
    routes = farm.routes
    start = unit.position
    blocked = {u.position for u in farm.units.values() if u is not unit}
    if farm.rival:
        blocked.add(farm.rival)
    target = unit.current_path[0]
    if target in blocked or routes.closed.intersection(unit.current_path):
        unit.current_state = "REPLANNING"
        leg = routes.leg(start, unit.site, avoid=blocked)
        farm.log(f"[{unit.id}] Lập lại đường tới {unit.site}")
        if not leg or leg.fee + routes.reserve(leg.path[-1]) > unit.battery:
            return None
        unit.current_path = leg.path[1:]
        unit.algorithm = "A*"
        if not unit.current_path:
            return None
        target = unit.current_path[0]
    if farm.rival and unit.id == "Scout":
        p = replace(routes.problem, blocked=routes.closed | (blocked - {farm.rival}))
        root = Position(start, farm.rival, unit.current_path[-1])
        move, reply, scores, replies = search(p, root, depth=4)
        farm.minimax = scores, replies, move, reply
        farm.log(f"[MAX d=4] {scores} → {move}")
        farm.log(f"[MIN] {replies} → {reply}")
        farm.reply = reply
        unit.algorithm = "Minimax"
        return move if move != start else None
    return target


def clear_lane(farm):
    """Khi gặp nhau trên cầu, tìm dãy bước lùi cho những robot chắn lối.

    BFS trên vị trí hai robot còn lại. Mỗi cạnh chỉ dời một robot nên cả
    hai có thể lần lượt lùi về chỗ tránh mà không phải đổi chỗ trực tiếp.
    """
    units = list(farm.units.values())
    waiting = [u for u in units if u.current_path and u.waited >= 2]
    if not waiting or farm.rival or farm.routes.closed:
        return
    # Ưu tiên robot ít pin tự do nhất vì nó có thể không lùi được nữa.
    waiting.sort(key=lambda u: (u.battery - farm.routes.reserve(u.position), -u.waited))
    for main in waiting:
        lane = set(main.current_path)
        others = [u for u in units if u is not main]
        start = tuple(u.position for u in others)
        if lane.isdisjoint(start):
            continue
        queue = deque([(start, tuple(u.battery for u in others), [])])
        seen = {start}
        while queue and len(seen) < 1200:
            cells, power, moves = queue.popleft()
            if lane.isdisjoint(cells):
                farm.yielding.extend(moves)
                farm.log(f"[Ưu tiên] Nhường {main.id}, {len(moves)} bước tránh")
                return
            for i, cell in enumerate(cells):
                for q, fee in farm.world.neighbors(cell):
                    if q in cells or q == main.position:
                        continue
                    state = (q, cells[1]) if i == 0 else (cells[0], q)
                    if state in seen or power[i] < fee + farm.routes.reserve(q):
                        continue
                    seen.add(state)
                    left = list(power)
                    left[i] -= fee
                    queue.append((state, left, moves + [(others[i].id, q)]))


def resolve(farm, proposals):
    """Giữ cả ô nguồn và ô đích nên không có đổi chỗ hoặc đuổi xuyên nhau."""
    units = list(farm.units.values())
    occupied = {u.position for u in units}
    reserved = occupied | farm.routes.closed | {farm.rival, farm.reply}
    # Ai chờ lâu hơn đi trước. Khi bằng nhau, xoay thứ tự ưu tiên.
    order = sorted(range(len(units)), key=lambda i: (-units[i].waited, (i - farm.manager.now) % 3))
    for i in order:
        unit = units[i]
        if unit.id not in proposals:
            continue
        target = proposals[unit.id]
        pos = unit.position
        if target not in reserved and farm.world.walkable(target):
            fee = farm.world.cost[farm.world.terrain[target]]
            # Đặc biệt quan trọng khi Minimax hoặc tránh robot làm lệch tuyến.
            if fee + farm.routes.reserve(target) <= unit.battery:
                delta = target[0] - pos[0], target[1] - pos[1]
                if farm.world.step(i, delta) is None:
                    reserved.add(target)
                    unit.total_cost += fee
                    unit.battery -= fee
                    unit.waited = 0
                    unit.current_state = "MOVING"
                    if unit.current_path[:1] == (target,):
                        unit.current_path = unit.current_path[1:]
                    else:
                        unit.current_path = ()
                        unit.site = ""
                    continue
        unit.waited += 1
        unit.current_state = "WAITING"
        if unit.waited >= 6 and unit.current_task:
            # Nhả lịch cũ để CSP xét lại thay vì chờ vô hạn tại nút hẹp.
            farm.manager.release(unit, "BLOCKED", "chờ quá 6 tick")
    if farm.reply is not None and farm.reply not in occupied:
        farm.rival = farm.reply
    farm.reply = None
