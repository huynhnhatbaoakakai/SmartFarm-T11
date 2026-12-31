"""TV2 • BACKTRACK đúng thứ tự trên ảnh và notebook CSP_Backtracking.

X là các khóa của domains. D là các giá trị tương ứng. C nằm trong consistent.
Không lọc miền hoặc đổi thứ tự biến trong vòng thử. record chỉ ghi chú.
"""

from dataclasses import dataclass
from .api import Effect, Problem, Result
from .missions import Planner


class CSP:
    def __init__(self, domains, record, edges=(), required=None):
        # Khóa là biến X, danh sách giá trị là miền D. Hàm consistent biểu diễn C.
        self.domains = domains
        self.record = record
        self.edges = edges
        self.required = required or {}

    def order_values(self, var, assignment):
        return self.domains[var]

    def consistent(self, var, value, assignment):
        # Ràng buộc một biến trong ví dụ robot hút bụi và 8-puzzle.
        if var in self.required and self.required[var] != value:
            return False
        # Xét cả hai chiều của cạnh khác màu, chỉ so với biến đã gán.
        for a, b in self.edges:
            if var == a and assignment.get(b) == value:
                return False
            if var == b and assignment.get(a) == value:
                return False
        return True


def SELECT_UNASSIGNED_VARIABLE(csp, assignment):
    # Giữ thứ tự biến trong đề, không tự động đổi sang MRV.
    return next(var for var in csp.domains if var not in assignment)


def ORDER_DOMAIN_VALUES(var, assignment, csp):
    return csp.order_values(var, assignment)


failure = None


def BACKTRACKING_SEARCH(csp):
    # Bắt đầu với phép gán rỗng, failure là None.
    return BACKTRACK({}, csp)


def BACKTRACK(assignment, csp):
    # B1. Đã đủ số biến và các lần thêm trước đều hợp lệ.
    if len(assignment) == len(csp.domains):
        return assignment
    # B2. Chọn biến đầu chưa gán. Không thay đổi miền ở đây.
    var = SELECT_UNASSIGNED_VARIABLE(csp, assignment)
    # B3. Duyệt miền theo thứ tự đề cho.
    for value in ORDER_DOMAIN_VALUES(var, assignment, csp):
        # B4. Sai ngay thì bỏ giá trị. Chưa gán nên không cần xóa.
        if csp.consistent(var, value, assignment):
            # B5. Gán tạm. record ghi bảng độc lập với lựa chọn của thuật toán.
            assignment[var] = value
            csp.record(var, value, assignment, "Đi tiếp")
            # B6. Gọi mức sâu hơn với chính dict đang dùng.
            result = BACKTRACK(assignment, csp)
            # B7. Nếu có nghiệm, trả ngay, không xóa phép gán thuộc nghiệm.
            if result is not failure:
                return result
            # Nhánh sâu hơn thất bại. Phải bỏ đúng phép gán vừa thêm.
            del assignment[var]
            csp.record(var, value, assignment, "Quay lui")
        else:
            csp.record(var, value, assignment, "Vi phạm")
    # B8. Biến hiện tại không còn lựa chọn. Trả quyền thử tiếp cho mức cha.
    return failure


@dataclass(frozen=True)
class Job:
    name: str
    kind: str
    amount: int
    trips: tuple[int, ...]


def allocate(jobs, capacity, log=None):
    """Một chuyến chở một loại, tổng lượng mọi việc không vượt sức chứa."""
    jobs = tuple(jobs)
    if len({j.name for j in jobs}) != len(jobs) or any(j.amount <= 0 for j in jobs):
        raise ValueError("Mã việc phải khác nhau và lượng yêu cầu phải dương.")
    by_name = {j.name: j for j in jobs}

    class TripCSP(CSP):
        def consistent(self, var, value, assignment):
            job = by_name[var]
            # So loại và cộng toàn bộ lượng đã xếp lên đúng chuyến này.
            same_trip = [j for j in jobs if assignment.get(j.name) == value]
            return (
                all(j.kind == job.kind for j in same_trip)
                and job.amount + sum(j.amount for j in same_trip) <= capacity
            )

    def record(var, value, assignment, result):
        if log is None:
            return
        if result == "Quay lui":
            log.append(f"Bỏ {var}={value}")
        else:
            log.append(f"{var}={value} " + ("nhận" if result == "Đi tiếp" else "loại"))

    # Đổi bài toán bằng dữ liệu và hàm kiểm tra, dùng lại khung đệ quy.
    csp = TripCSP({j.name: j.trips for j in jobs}, record)
    return BACKTRACKING_SEARCH(csp)


def solve(problem: Problem) -> Result:
    # Hai ca khác nhau: bài nước của Aqua tr. 22 và bài phân của Terra.
    water = problem.robot == "Aqua"
    if water:
        jobs = (Job("A", "nước", 3, (1,)), Job("C", "nước", 2, (1, 2)))
        rule = "Bình 4. A cần 3 ở chuyến 1. C cần 2."
    else:
        jobs = (Job("D", "K", 1, (1,)), Job("B", "N", 1, (1, 2)))
        rule = "D gấp. Không chở chung phân N và K."
    log = []
    schedule = allocate(jobs, 4, log)
    if schedule is None:
        return Result(note="Không có lịch thỏa ràng buộc.")
    tasks = []
    last = None
    # Biến là tên luống, giá trị là chuyến. Sắp theo nghiệm để tạo tuyến.
    for job in sorted(jobs, key=lambda j: schedule[j.name]):
        trip = schedule[job.name]
        if last is not None and trip != last:
            tasks.append(
                ("T", "Nạp đầy bình 4", Effect("fill", "nước", 4))
                if water
                else ("K", "Đổi phân ở kho", Effect("load", job.kind, job.amount))
            )
        tasks.append(
            (
                job.name,
                f"Chuyến {trip} · {job.name} dùng {job.amount} {job.kind}",
                Effect("water" if water else "feed", job.kind, job.amount),
            )
        )
        last = trip
    return Planner(problem).build(tasks, rule + "\n" + " → ".join(log))
