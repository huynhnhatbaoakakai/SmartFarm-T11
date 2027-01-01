"""Chạy lại một ca bằng python -m simulation.scenarios S04 --trace."""

import argparse
from collections import Counter
from algorithms.api import snapshot
from lab import compare
from .engine import Simulation

CASES = ("S01", "S02", "S03", "S04", "S05", "S06")


def run(case, seed=7):
    """Trả số liệu đo và nhật ký thật. Mọi ca dùng cùng engine với cửa sổ."""
    if case not in CASES:
        raise ValueError(case)
    farm = Simulation("cider" if case == "S02" else "sprout", seed)
    if case == "S02":
        p = snapshot(farm.world, "cider", 0, (8, 5))
        return compare(p), []
    if case == "S03":
        farm.units["Aqua"].battery = 6
        farm.units["Aqua"].inventory = {"nước": 0}
        farm.units["Terra"].inventory = {"K": 0}
    if case == "S04":
        # A kiểm tra thường, B cần Scout xác minh, C cần Aqua. Cả ba phải
        # khởi hành cùng đợt. Thử giao A cho Scout làm B mất người duy nhất.
        for job in list(farm.manager.live.values())[1:]:
            farm.cancel(job, "thay bộ yêu cầu đầu ca")
        farm.manager.request("REINSPECT", "B", deadline=24)
        farm.manager.tasks[0].deadline = 24
        farm.manager.request("WATER", "C", resources=farm.crops["C"].demand("WATER"), deadline=24)
        farm.units["Aqua"].inventory = {"nước": 2}
    if case == "S06":
        farm.events.trigger(farm, "rival")
    for _ in range({"S01": 120, "S03": 150, "S04": 1, "S05": 30, "S06": 16}[case]):
        farm.step()
        if case == "S05" and farm.units["Aqua"].site in farm.crops and (
                farm.units["Aqua"].current_task.task_type == "WATER"):
            farm.events.trigger(farm, "rain")
    done = Counter(j.task_type for j in farm.manager.tasks if j.status == "COMPLETED")
    summary = dict(tick=farm.manager.now, done=dict(done),
                   steps=sum(u.total_steps for u in farm.units.values()),
                   cost=sum(u.total_cost for u in farm.units.values()))
    if case == "S03":
        summary["supply"] = [j.label for j in farm.manager.tasks if
                             j.task_type in ("CHARGE", "REFILL") and j.status == "COMPLETED"]
    if case == "S04":
        summary["undo"] = sum("Quay lui" in line for line in farm.logs)
        summary["assignment"] = {j.label: j.assigned_robot for j in farm.manager.live.values()}
    if case == "S05":
        summary["cancelled"] = [j.label for j in farm.manager.tasks if j.status == "CANCELLED"]
        summary["water"] = farm.units["Aqua"].inventory["nước"]
    if case == "S06":
        summary["decisions"] = sum("[MAX" in s for s in farm.logs)
        summary["last"] = farm.minimax
    return summary, farm.logs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*CASES, "all"), default="all", nargs="?")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--trace", action="store_true")
    options = parser.parse_args()
    for key in CASES if options.case == "all" else (options.case,):
        result, lines = run(key, options.seed)
        if options.trace:
            print(*lines, sep="\n")
        print(key, result)
