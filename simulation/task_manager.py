"""Hàng đợi tập trung và sổ giao việc theo thời gian mô phỏng."""

from .state import Task


class TaskManager:
    """Chỉ mục live ngăn trùng việc. history lưu cả lần hoãn và hủy."""

    def __init__(self, log):
        self.log = log
        self.tasks = []
        self.live = {}
        self.history = []
        self.now = 0

    def request(self, kind, target, priority=1, resources=None, deadline=None):
        key = kind, target
        if key in self.live:
            return self.live[key]
        task = Task(len(self.tasks) + 1, kind, target, priority, resources or {}, self.now, deadline)
        self.tasks.append(task)
        self.live[key] = task
        self.change(task, "PENDING")
        return task

    def change(self, task, status, reason=""):
        """Ghi người nhận trước khi trả một việc bị chặn về hàng chờ."""
        task.status = status
        self.history.append((self.now, task.task_id, status, task.assigned_robot))
        self.log(f"[{task.assigned_robot or 'Điều phối'}] {task.label} {status} {reason}".strip())
        if status in ("COMPLETED", "CANCELLED"):
            self.live.pop((task.task_type, task.target_crop))
            task.completed_at = self.now
        elif status == "BLOCKED":
            task.assigned_robot = None

    def assign(self, task, unit):
        if task.assigned_robot or task.status not in ("PENDING", "BLOCKED"):
            raise ValueError("Việc đã có chủ hoặc đã đóng.")
        if task.task_type in ("CHARGE", "REFILL"):
            if unit.service:
                raise ValueError("Robot đang ghé trạm.")
            unit.service = task
        else:
            if unit.current_task:
                raise ValueError("Robot đang bận.")
            unit.current_task = task
        task.assigned_robot = unit.id
        self.change(task, "ASSIGNED")

    def release(self, unit, status, reason=""):
        """Đóng cả chặng phụ nếu việc chính bị hủy giữa đường."""
        if unit.service:
            self.change(unit.service, "CANCELLED", reason)
        self.change(unit.current_task, status, reason)
        unit.service = unit.current_task = None
        unit.current_path = ()
        unit.site = ""
        unit.waited = 0
        if status == "COMPLETED":
            unit.completed_tasks += 1
        else:
            unit.current_state = "BLOCKED" if status == "BLOCKED" else "IDLE"
