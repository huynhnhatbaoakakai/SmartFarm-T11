"""TV2 • Hill Climbing, đổi thứ tự ghé các luống dùng chung loại phân."""

from dataclasses import replace
from itertools import combinations

from .api import Effect, Problem, Result, cost
from .missions import Planner


def HILL_CLIMBING(initial, evaluate):
    """Lấy điểm = -phí để vẫn chọn max như lab. Trả lịch sử để vẽ."""
    # Trạng thái là thứ tự ghé A, B, C. Mỗi hoán vị là một lịch khác.
    current = tuple(initial)
    price = evaluate(current)
    if price is None:
        return ()
    history = [(current, price)]

    # Chi phí càng thấp càng tốt. Đổi dấu để dùng max như bài lab.
    def value(item):
        return -item[1]

    while price != 0:  # Phí không âm nên 0 đã tối ưu.
        neighbors = []
        # Chọn hai vị trí khác nhau, ví dụ đổi A và B thành BAC.
        for i, j in combinations(range(len(current)), 2):
            # Sao chép lịch để mỗi láng giềng đều sinh từ cùng một current.
            swap = list(current)
            swap[i], swap[j] = swap[j], swap[i]
            candidate = tuple(swap)
            fee = evaluate(candidate)
            # Bỏ lịch không thể đi hết hoặc vi phạm ràng buộc.
            if fee is not None:
                neighbors.append((candidate, fee))
        if not neighbors:
            break
        # Đánh giá hết các lịch kề rồi mới chọn một lịch.
        neighbor = max(neighbors, key=value)
        # Dừng cả khi hòa. Giúp tránh đi vòng giữa hai lịch cùng phí.
        if value(neighbor) <= value(history[-1]):
            break
        # Chỉ cập nhật sau khi chắc chắn có cải thiện nghiêm ngặt.
        current, price = neighbor
        history.append(neighbor)
    return tuple(history)


improve = HILL_CLIMBING


def solve(problem: Problem) -> Result:
    planner = Planner(problem)

    def itinerary(order):
        return planner.build(
            (site, f"Bón phân tại {site}", Effect("feed", "N", 1)) for site in order
        )

    def evaluate(order):
        # Tìm chi phí thật bằng A* trên từng chặng, không dùng bảng điểm cố định.
        result = itinerary(order)
        return cost(problem, result.path) if result.path else None

    history = HILL_CLIMBING("ABC", evaluate)
    if not history:
        return Result(note="Không thể ghé đủ A, B, C. Kiểm tra các luống và đường nối.")
    summary = " → ".join(f"{''.join(order)} ({score})" for order, score in history)
    return replace(
        itinerary(history[-1][0]),
        note=(
            f"{summary}. Phí chặng tính bằng A* trên map.\n"
            "Cùng loại phân. Không còn đổi cặp nào rẻ hơn, có thể chỉ tối ưu cục bộ."
        ),
    )
