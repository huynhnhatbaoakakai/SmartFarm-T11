"""Chọn đợt việc có thể khởi hành ngay. Xét lại sau khi có robot rảnh."""

from itertools import combinations
from algorithms.hill_climbing import HILL_CLIMBING
from algorithms.task_assignment import Slot, solve


def optimize(terra, jobs, routes):
    """Mỗi hoán vị được tính lại cả chặng đổi phân và chặng sạc."""
    by_crop = {job.target_crop: job for job in jobs}

    def evaluate(order):
        legs, reason = routes.plan(terra, [by_crop[key] for key in order])
        return None if reason else sum(leg.fee for leg in legs)

    return HILL_CLIMBING(tuple(by_crop), evaluate)


def dispatch(farm):
    """Ưu tiên việc gấp, tăng điểm theo tuổi và thử các nhóm nhỏ hơn khi vô nghiệm."""
    manager, routes = farm.manager, farm.routes
    free = [u for u in farm.units.values() if not u.current_task]
    queue = [j for j in manager.live.values() if not j.assigned_robot]
    if not queue or not free:
        return
    now = manager.now
    queue.sort(key=lambda j: (j.deadline is None, j.deadline or 0,
                              -j.priority - (now - j.created_at) // 20, j.task_id))
    terra = farm.units["Terra"]
    feed = [j for j in queue if j.task_type == "FERTILIZE" and j.deadline is None]
    if terra in free and len(feed) > 1:
        history = optimize(terra, feed, routes)
        if history:
            farm.hill = history
            farm.log("[Hill] " + " → ".join(f"{''.join(order)} ({fee})"
                                             for order, fee in (history[0], history[-1])))
            order = iter(history[-1][0])
            by_crop = {j.target_crop: j for j in feed}
            queue = [by_crop[next(order)] if j in feed else j for j in queue]

    # B1. Một robot chỉ khởi hành một lần trong đợt này. Các việc cùng
    # chuyên môn còn lại được xét lại với vị trí và tài nguyên sau giao dịch.
    domains, deadlines = {}, {}
    chosen = set()
    for job in queue:
        kind = job.task_type
        if kind != "INSPECT" and (kind in chosen or all(u.role != kind for u in free)):
            continue
        if job.status == "BLOCKED" and now % 8:
            continue
        slots = []
        expected = farm.crops[job.target_crop].demand(kind)
        for unit in free:
            legs, reason = routes.plan(unit, [job])
            if expected != job.required_resources:
                reason = "vật tư không khớp nhu cầu cây"
            # len(path) = số bước + một tick làm việc tại đích.
            end = now + sum(len(leg.path) for leg in legs)
            slots.append(Slot(unit.id, now, max(now + 1, end), reason))
        # Ưu tiên người giám sát cho kiểm tra thường, vẫn cho phép hai robot hỗ trợ.
        if kind == "INSPECT":
            slots.sort(key=lambda slot: slot.robot != "Scout")
        domains[job.task_id] = slots
        deadlines[job.task_id] = job.deadline + 1 if job.deadline is not None else None
        # Một việc chắc chắn quá hạn không được giữ chỗ của việc khác cùng loại.
        limit = deadlines[job.task_id]
        if any(not s.violation and (limit is None or s.end <= limit) for s in slots):
            chosen.add(kind)

    # B2. Tìm nhóm lớn nhất trước, giữ thứ tự ưu tiên khi hòa.
    for size in range(min(len(domains), len(free)), 0, -1):
        for group in combinations(domains, size):
            answer = solve({k: domains[k] for k in group}, deadlines, farm.log)
            if answer is not None:
                for key, slot in answer.items():
                    unit = farm.units[slot.robot]
                    manager.assign(manager.tasks[key - 1], unit)
                    unit.current_state = "PLANNING"
                return
    for key in domains:
        task = manager.tasks[key - 1]
        if task.status != "BLOCKED":
            manager.change(task, "BLOCKED", "chờ điều kiện mới")
