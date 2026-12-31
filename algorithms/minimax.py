"""TV3 • Điểm kịch bản do đề cho, độc lập với chi phí đi trên lưới."""

from .api import Effect, Problem, Result
from .missions import Planner

# Sổ Aqua tr. 24. Hai điểm ứng với hai phản ứng của đối thủ trên mỗi lối.
PAYOFFS = ((8, 2), (6, 5))
CASES = {"base": PAYOFFS, "safe": ((8, 7), (6, 5))}


# Lượt Scout. Chọn hành động có giá trị bảo đảm lớn nhất.
def MAX_VALUE(tree):
    # Nút lá chứa lợi ích nhìn từ phía MAX, không phải phí di chuyển.
    if isinstance(tree, (int, float)):
        return tree, None
    if not tree:
        raise ValueError("Nút lá cần có điểm.")
    value, move = -float("inf"), None
    for action, child in enumerate(tree):
        # Đặt mình vào lượt của đối thủ trước khi chọn lối đi.
        score, _ = MIN_VALUE(child)
        # Dùng dấu lớn hơn nghiêm ngặt để giữ hành động đầu khi hòa.
        if score > value:
            value, move = score, action
    return value, move


# Đối thủ chọn giá trị nhỏ nhất trong các phản ứng được phép.
def MIN_VALUE(tree):
    if isinstance(tree, (int, float)):
        return tree, None
    if not tree:
        raise ValueError("Nút lá cần có điểm.")
    value, move = float("inf"), None
    for action, child in enumerate(tree):
        # Luân phiên vai ở mỗi tầng cho tới khi gặp lá.
        score, _ = MAX_VALUE(child)
        # Cập nhật điểm và chỉ số phản ứng cùng lúc.
        if score < value:
            value, move = score, action
    return value, move


def MINIMAX_SEARCH(tree):
    # Giữ cả điểm kèm nước đi để người học kiểm chứng.
    return MAX_VALUE(tree)


minimax = MINIMAX_SEARCH


def solve(problem: Problem) -> Result:
    planner = Planner(problem)
    # Minh họa hai lối bằng điểm kiểm tra ở nửa trái (A) và nửa phải (B).
    choices = []
    for site, label, scores in zip("AB", ("Trái", "Phải"), CASES[problem.risk]):
        # MIN phản ứng sau khi Scout chọn lối. Ghi điểm ngay khi Scout tới nơi.
        worst, response = MIN_VALUE(scores)
        result = planner.build(
            [(site, f"Kiểm tra lối {label} · {site}", Effect("score", str(response + 1), worst))]
        )
        # Loại lối không thể tới trước khi cho MAX so sánh.
        if result.path:
            choices.append((label, scores, result))
    if not choices:
        return Result(note="Không tiếp cận được cả hai lối kiểm tra.")
    # Chỉ số trong choices chọn cả nhãn và tuyến A* tương ứng.
    value, index = MINIMAX_SEARCH([item[1] for item in choices])
    label, _, route = choices[index]
    details = ", ".join(f"{s} min{v} = {min(v)}" for s, v, _ in choices)
    note = f"{details}.\nMAX chọn {label}, bảo đảm {value} điểm."
    return Result(route.path, note=note, stops=route.stops)
