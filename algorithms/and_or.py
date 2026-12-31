"""TV3 • Lập kế hoạch cho tất cả kết quả đo, sau đó chọn một nhánh để phát."""

from dataclasses import dataclass
from .api import Effect, Problem, Result
from .missions import Planner


@dataclass(frozen=True)
class Plan:
    action: str
    branches: dict


def AND_OR_SEARCH(state, actions, goal, path=(), max_depth=20, max_nodes=50000):
    """Theo notebook AND_OR_Search. Mỗi kết quả ở đây có nhãn tín hiệu."""
    # Giới hạn áp dụng chung cho các lần tăng độ sâu.
    total = 0

    class SearchLimit(Exception):
        pass

    def OR_SEARCH(state, path, limit):
        nonlocal total
        if total >= max_nodes:
            raise SearchLimit()
        total += 1
        # OR bước 1. Đã xong thì thành công kể cả khi vừa hết giới hạn.
        if goal(state):
            return Plan("Xong", {})
        # Chỉ cấm lặp trên nhánh hiện tại. Nhánh khác vẫn có thể dùng state đó.
        if state in path or limit == 0:
            return None
        # OR bước 2. Một hành động thành công là đủ để trả kế hoạch.
        for action, states in actions(state):
            # Ghép tuple mới để các nhánh không sửa path của nhau.
            branches = AND_SEARCH(states, path + (state,), limit - 1)
            if branches is not None:
                return Plan(action, branches)
        return None

    def AND_SEARCH(states, path, limit):
        branches = {}
        # AND phải kiểm tra từng kết quả có thể xảy ra.
        for signal, state in states.items():
            subplan = OR_SEARCH(state, path, limit)
            # Chỉ một nhánh hỏng là phải loại toàn bộ hành động hiện tại.
            if subplan is None:
                return None
            branches[signal] = subplan
        return branches or None

    try:
        # Thử giới hạn 0, 1, 2... Hết ngân sách chưa chứng minh bài vô nghiệm.
        for depth in range(max_depth + 1):
            result = OR_SEARCH(state, tuple(path), depth)
            if result is not None:
                return result
    except SearchLimit:
        return None
    return None


plan = AND_OR_SEARCH


def sensor_policy(can_refill: bool):
    # Sổ tr. 21. Ban đầu chỉ còn 1 nước, luống C có thể cần tới 2.
    def actions(state):
        # Khi lập cây chưa biết tín hiệu, phải tạo cả hai khả năng.
        if state == "đo":
            yield "Đo C", {"wet": "xong", "dry": "thiếu"}
        elif state == "thiếu" and can_refill:
            yield "Nạp nước", {"ok": "đo lại"}
        elif state == "đo lại":
            yield "Kiểm tra lại C", {"wet": "xong", "dry": "tưới"}
        elif state == "tưới":
            yield "Tưới 2 đơn vị", {"ok": "xong"}

    return AND_OR_SEARCH("đo", actions, lambda s: s == "xong")


def solve(problem: Problem) -> Result:
    planner = Planner(problem)
    # Tìm đường thật trước khi cam kết nhánh khô có thể hoàn thành.
    check = planner.build([("C", "Đo")])
    if not check.path:
        return check
    refill = planner.build([("C", "Đo"), ("T", "Nạp"), ("C", "Đo lại")])
    tree = sensor_policy(bool(refill.path))
    if tree is None:
        return Result(note="Không bảo đảm nhánh khô vì không thể tới trạm và quay lại C.")
    # Duyệt đúng nhánh sau khi đã chứng minh mọi kết quả đều xử lý được.
    # rain nghĩa là lần đầu khô, sau khi nạp nước thì trời đã mưa.
    readings = {"dry": ("dry", "dry"), "wet": ("wet",), "rain": ("dry", "wet")}
    if problem.reading not in readings:
        raise ValueError("Chọn dry, wet hoặc rain.")
    # Chỉ khi đã có cây mới phát chuỗi tín hiệu minh họa.
    signals = iter(readings[problem.reading])
    events = []
    node = tree
    while node.branches:
        if "ok" in node.branches:
            signal = "ok"
            if node.action == "Nạp nước":
                events.append(("T", node.action, Effect("fill", "nước", 4)))
            else:
                events.append(("C", node.action, Effect("water", "nước", 2)))
        else:
            signal = next(signals)
            events.append(("C", node.action, Effect("sense", signal)))
        # Đi theo nhánh tương ứng. Nhãn ok là thao tác chắc chắn.
        node = node.branches[signal]
    branch = {"dry": "khô cả hai lần", "wet": "đủ ẩm", "rain": "khô rồi đủ ẩm"}[problem.reading]
    return planner.build(
        events, f"Đang phát nhánh {branch}.\nKhô thì nạp, đo lại. Chỉ tưới khi còn khô."
    )
