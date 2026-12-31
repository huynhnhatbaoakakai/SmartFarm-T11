"""Đối chiếu ảnh trên lớp bằng đúng bộ giải dùng cho Terra. Chạy python examples_class.py."""

from algorithms.backtracking import BACKTRACKING_SEARCH, CSP


def australia(record):
    # T là đảo, ưu tiên G theo notebook. Không thêm cạnh WA-Q.
    edges = "WA-NT WA-SA NT-SA NT-Q Q-SA Q-NSW NSW-SA NSW-V V-SA"
    order = "WA NT SA Q NSW V T".split()
    domains = {v: "GRB" if v == "T" else "RGB" for v in order}
    return CSP(domains, record, [pair.split("-") for pair in edges.split()])


def reduced(record):
    # Chỉ ba biến như đoạn cuối ảnh. Q thử Green trước Red.
    # Ảnh không ghi quy tắc hòa. Để tái hiện đúng 6 lần thử, ưu tiên
    # màu khác Q cho NT. Không xóa bất kỳ giá trị nào khỏi miền.
    class SmallMap(CSP):
        def order_values(self, var, assignment):
            if var == "NT":
                return sorted(self.domains[var], key=lambda v: v == assignment["Q"])
            return self.domains[var]

    return SmallMap({"WA": "RG", "Q": "GR", "NT": "RG"}, record, [("WA", "NT"), ("NT", "Q")])


# Gán đích sạch cho hai phòng. Vị trí robot có thể là A hoặc B.
def vacuum(record):
    return CSP(
        {"P": list("AB"), "S(A)": list("CD"), "S(B)": list("CD")},
        record,
        required={"S(A)": "C", "S(B)": "C"},
    )


# Biến Xi là ô thứ i của trạng thái đích. Số 0 là ô trống.
def puzzle(record):
    required = {f"X{i}": value for i, value in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 0], 1)}
    edges = [(a, b) for a in required for b in required if a < b]
    return CSP({var: list(range(9)) for var in required}, record, edges, required)


# record chỉ in sự kiện. Một lần bỏ gán không tính là lần thử mới.
def demo(title, factory):
    print("\n" + title)
    n = 0

    def record(var, value, assignment, result):
        nonlocal n
        if result == "Quay lui":
            print(f"    Bỏ {var}={value} | còn {dict(assignment)}")
            return
        n += 1
        reason = "OK"
        if result == "Vi phạm":
            conflicts = [b if a == var else a for a, b in csp.edges if var in (a, b)]
            other = next((v for v in conflicts if assignment.get(v) == value), None)
            reason = (
                f"fail, cần {var} != {other}" if other else f"fail, cần {var} = {csp.required[var]}"
            )
        print(f"{n:2}. {var} = {value} | {reason}")

    csp = factory(record)
    result = BACKTRACKING_SEARCH(csp)
    print("Nghiệm", result)
    return result


if __name__ == "__main__":
    demo("Tô màu Úc (R đỏ, G xanh lá, B xanh dương)", australia)
    demo("Thu hẹp miền, thử sai rồi quay lui", reduced)
    demo("Vacuum • gán trạng thái đích", vacuum)
    goal = demo("8-puzzle • gán 9 ô đích", puzzle)
    for i in (1, 4, 7):
        print(*(goal[f"X{j}"] for j in range(i, i + 3)))
