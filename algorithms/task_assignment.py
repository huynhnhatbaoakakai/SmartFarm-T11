"""CSP cho một đợt xuất phát đồng thời. Không phụ thuộc giao diện hay World."""

from dataclasses import dataclass
from .backtracking import BACKTRACKING_SEARCH, CSP


@dataclass(frozen=True)
class Slot:
    """Khoảng [start, end) tính cả di chuyển, nạp, sạc và thao tác tại đích."""

    robot: str
    start: int
    end: int
    violation: str = ""


class Assignment(CSP):
    """Mỗi khóa là mã việc, mỗi giá trị là một robot và khoảng phục vụ."""

    def __init__(self, domains, deadlines, log):
        super().__init__(domains, self.trace)
        self.deadlines = deadlines
        self.log = log
        self.reason = ""

    def consistent(self, var, value, assignment):
        # B1. Kiểm tra điều kiện riêng do bộ lập tuyến tính từ trạng thái thật.
        self.log(f"[CSP] Thử #{var} {value.robot} [{value.start},{value.end})")
        self.reason = value.violation
        deadline = self.deadlines.get(var)
        if not self.reason and deadline is not None and value.end > deadline:
            self.reason = "quá hạn"
        # B2. Giá trị đúng riêng lẻ vẫn có thể chiếm lịch của việc khác.
        for other in assignment.values():
            if (not self.reason and value.robot == other.robot
                    and value.start < other.end and other.start < value.end):
                self.reason = "trùng lịch"
        return not self.reason

    def trace(self, var, value, assignment, result):
        # Chỉ BACKTRACK mới biết khi nào một phép gán thực sự bị hoàn tác.
        note = self.reason if result == "Vi phạm" else ""
        self.log(f"[CSP] {result} #{var} {value.robot} {note}".strip())


def solve(domains, deadlines, log):
    """Trả nghiệm đủ biến hoặc None. Tái dùng vòng đệ quy đúng thứ tự Lab."""
    return BACKTRACKING_SEARCH(Assignment(domains, deadlines, log))
