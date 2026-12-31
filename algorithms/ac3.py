"""Bài phụ trang 23. Chạy 'python -m algorithms.ac3' để xem từng hàng Q."""

from collections import deque
from operator import lt, ne


def REVISE(values, rules, x, y):
    """Xóa giá trị của X khi không còn giá trị nào ở Y hỗ trợ nó."""
    # Với từng a thuộc D(X), chỉ cần có một b thuộc D(Y) thỏa luật để giữ a.
    removed = {a for a in values[x] if not any(rules[x, y](a, b) for b in values[y])}
    values[x] -= removed
    return removed


def ac3(domains, constraints):
    """constraints[(X,Y)](x,y) cho biết cặp giá trị có hợp lệ hay không.

    Chỉ khai báo một chiều cho mỗi cặp. Khi xếp cung đảo, đảo đối số
    chứ không đổi nghĩa ràng buộc. Sao chép miền để không sửa đề gốc.
    """
    values = {x: set(domain) for x, domain in domains.items()}
    rules = {}
    for (x, y), test in constraints.items():
        if x == y or (x, y) in rules:
            raise ValueError("Cần một ràng buộc gộp cho mỗi cặp biến khác nhau.")
        rules[x, y] = test
        # Giữ hàm gốc trong tham số mặc định để tránh lấy nhầm luật cuối.
        rules[y, x] = lambda b, a, relation=test: relation(a, b)
    # Mỗi điều kiện sinh hai cung có thứ tự.
    q = deque(rules)
    log = []
    if not all(values.values()):
        return False, values, log
    while q:
        # Chỉ miền của biến đứng trước có thể bị sửa.
        x, y = q.popleft()
        removed = REVISE(values, rules, x, y)
        if removed:
            if values[x]:
                for z in values:
                    # D(X) vừa hẹp đi, cần xét lại các cung đi vào X từ láng giềng khác.
                    if z != y and (z, x) in rules and (z, x) not in q:
                        q.append((z, x))
        log.append(((x, y), removed, tuple(q)))
        # Miền rỗng nghĩa là không thể gán đủ biến.
        if not values[x]:
            return False, values, log
    return True, values, log  # Nhất quán cung chưa đủ chứng minh có nghiệm.


def classroom():
    return ac3(
        {"A": {1, 2, 3}, "B": {1, 2, 3}, "K": {2, 3}},
        {("A", "B"): lt, ("B", "K"): lt, ("A", "K"): ne},
    )


if __name__ == "__main__":
    ok, domains, trace = classroom()
    print("AC-3   /   A < B, B < K, A != K")
    for i, ((x, y), removed, q) in enumerate(trace, 1):
        print(i, x + y, "xóa", sorted(removed), "Q =", ["".join(arc) for arc in q])
    print("Nhất quán cung =", ok, domains)
