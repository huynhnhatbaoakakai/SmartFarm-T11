"""Đổi nhật ký gốc thành sự kiện dễ đọc theo tick. Chỉ đọc log, không sửa mô phỏng."""

import re
from dataclasses import dataclass, field

from algorithms.irrigation import BEDS
from world import NAMES

TEAM = ("Aqua", "Terra", "Scout")
VERBS = {"INSPECT": "đo", "REINSPECT": "đo lại", "WATER": "tưới", "FERTILIZE": "bón"}
SITES = {"S": "trạm sạc", "T": "tháp nước", "K": "kho phân"}
CROP_ID = {NAMES[kind]: row[0] for kind, row in BEDS.items()}
ENTRY = re.compile(r"(\d+) \[([^\]]+)\] (.*)")
STATUS = re.compile(r"([A-Z]+)_(\w+) ([A-Z_]+) ?(.*)")
ROUTE = re.compile(r"(\w+) → (\w+) (\d+) bước, phí (\d+), pin (\d+), dự phòng (\w+)")
# Chỉ các loại này mới kết thúc một đoạn. Đất khô dần hay đi tiếp thì không.
STOPS = {"nhận", "đo", "xong", "hủy", "hoãn", "biến cố"}


@dataclass
class Event:
    tick: int
    who: str  # Tên robot, hoặc rỗng khi là việc chung của cả đội.
    kind: str
    title: str
    why: list = field(default_factory=list)


def job(kind, target):
    """INSPECT, A → đo A. Nạp và sạc ghi theo nơi cần ghé."""
    if kind == "CHARGE":
        return "sạc pin"
    if kind == "REFILL":
        return "nạp nước" if target == "Aqua" else "đổi phân"
    return f"{VERBS[kind]} {target}"


def doing(unit):
    """Một câu ngắn cho biết robot đang làm gì, lấy từ trạng thái thật."""
    main, extra = unit.current_task, unit.service
    left = len(unit.current_path)
    if not main:
        last = {"SCANNING": "Vừa đo xong", "WATERING": "Vừa tưới xong", "FERTILIZING": "Vừa bón xong"}
        return last.get(unit.current_state, "Rảnh, chờ việc")
    goal = job(main.task_type, main.target_crop)
    if extra:
        goal = f"{job(extra.task_type, extra.target_crop)}, rồi {goal}"
    if unit.current_state == "WAITING":
        return "Đang nhường đường · " + goal
    return f"Đi {goal} · còn {left} bước" if left else "Tới nơi, sắp " + goal


class Timeline:
    """Ghép các dòng log cùng tick. Chỉ đọc lại tick cuối khi có dòng mới."""

    def __init__(self):
        self.logs = None
        self.events = []
        self.size = self.start = 0

    def update(self, farm):
        if farm.logs is not self.logs:  # Ca mới sau khi đặt lại hoặc đổi bản đồ.
            self.logs, self.events = farm.logs, []
            self.size = self.start = 0
        if len(farm.logs) == self.size:
            return self.events
        if self.events and self.start < self.size:
            tick = int(farm.logs[self.start][:4])
            self.events = [e for e in self.events if e.tick != tick]
        groups = []
        for i in range(self.start, len(farm.logs)):
            tick = int(farm.logs[i].split(" ", 1)[0])
            if not groups or groups[-1][0] != tick:
                groups.append((tick, i, []))
            groups[-1][2].append(farm.logs[i])
        for tick, i, lines in groups:
            self.events += parse(tick, lines, farm.manager.tasks)
            self.start = i
        self.size = len(farm.logs)
        return self.events

    def stop_at(self, tick):
        """Đúng khi tick này có việc mới, số đo mới, hoàn tất, hủy hoặc biến cố."""
        return any(e.kind in STOPS for e in reversed(self.events) if e.tick == tick)


def csp_notes(lines, tasks):
    """Lý do CSP loại từng robot, gom theo nhãn việc."""
    rejected, tried, undone = {}, 0, 0
    for line in lines:
        m = re.search(r"\[CSP\] (Thử|Vi phạm|Quay lui) #(\d+) (\w+) ?(.*)", line)
        if not m:
            continue
        what, number, robot, reason = m.groups()
        tried += what == "Thử"
        undone += what == "Quay lui"
        if what == "Vi phạm":
            row = rejected.setdefault(tasks[int(number) - 1].label, [])
            if (robot, reason) not in row:
                row.append((robot, reason))
    return rejected, tried, undone


def parse(tick, lines, tasks):
    """Đọc lần lượt các dòng của một tick rồi trả danh sách Event."""
    events = []
    rejected, tried, undone = csp_notes(lines, tasks)
    asked, measure = {}, None

    def add(who, kind, title, *why):
        events.append(Event(tick, who, kind, title, [w for w in why if w]))
        return events[-1]

    for line in lines:
        m = ENTRY.match(line)
        if not m:
            continue
        source, text = m.group(2), m.group(3)
        if source == "CSP":
            continue
        status = STATUS.match(text)
        if status and status.group(1) in (*VERBS, "CHARGE", "REFILL"):
            kind, target, state, reason = status.groups()
            who = source if source in TEAM else ""
            name = job(kind, target)
            if state == "PENDING" and kind in VERBS:
                if measure:
                    measure.why.append(f"Dưới 50% nên thêm việc {name}, chờ giao.")
                elif kind in asked:
                    asked[kind].title += ", " + target
                else:
                    asked[kind] = add("", "chờ", f"Vào hàng chờ: {name}",
                                      "Mới là yêu cầu, chưa giao cho robot nào.")
            elif state == "ASSIGNED" and kind in VERBS:
                no = [f"{r} ({why})" for r, why in rejected.get(f"{kind}_{target}", []) if r != who]
                add(who, "nhận", f"{who} nhận việc {name}",
                    f"CSP đã thử {tried} phương án, quay lui {undone} lần trong tick này.",
                    "Loại " + ", ".join(no) + "." if no else "")
            elif state == "ASSIGNED":
                why = ("Pin không đủ cho chặng tới và đường về trạm, nên sạc trước."
                       if kind == "CHARGE" else "Nước trong bình không đủ cho luống này."
                       if who == "Aqua" else "Phân đang mang không đủ hoặc khác loại.")
                add(who, "nhận", f"{who} ghé {name} trước", why)
            elif state == "COMPLETED":
                if kind in ("CHARGE", "REFILL"):
                    add(who, "nạp xong", f"{who} {name} xong",
                        "Chặng kế được tính lại từ pin và vật tư mới.")
                measure = None
            elif state == "CANCELLED":
                add(who, "hủy", f"Hủy việc {name}" + ("" if who else " (đang chờ)"),
                    f"Lý do: {reason}." if reason else "",
                    "Phí đã đi không được hoàn lại." if who else "")
            elif state == "BLOCKED":
                add(who, "hoãn", f"Tạm hoãn {name}", f"Lý do: {reason}." if reason else "",
                    "Việc quay về hàng chờ để xét lại.")
            continue
        route = ROUTE.match(text)
        if route:
            who, site, steps, fee, power, reserve = route.groups()
            note = (f"{source}: {steps} bước, phí {fee}. Pin {power}, "
                    f"giữ {reserve} để về trạm.")
            last = next((e for e in reversed(events) if e.who == who and e.kind == "nhận"), None)
            place = SITES.get(site, "luống " + site)
            if last and not any(" bước, phí " in w for w in last.why):
                last.why.append(note)
            else:
                add(who, "đi", f"{who} đi tiếp tới {place}", note)
        elif source in TEAM:
            seen = re.match(r"(.+) ẩm (\d+)% dinh dưỡng (\d+)% (.*)", text)
            used = re.match(r"(\w) dùng (\d+) (.+)", text)
            if seen:
                crop, wet, food, state = seen.groups()
                measure = add(source, "đo", f"{source} đo {CROP_ID.get(crop, crop)}: "
                              f"ẩm {wet}%, dinh dưỡng {food}%",
                              "Phát hiện sâu bệnh." if state == "có sâu" else "")
            elif used:
                crop, n, item = used.groups()
                verb = "tưới" if item == "nước" else "bón"
                add(source, "xong", f"{source} {verb} xong {crop}, dùng {n} {item}",
                    f"{'Độ ẩm' if verb == 'tưới' else 'Dinh dưỡng'} của {crop} lên 90%.")
            elif text.startswith("Lập lại đường"):
                add(source, "đi", f"{source} tìm đường khác", "Ô phía trước bị chặn nên chạy lại A*.")
            elif text.startswith("Cảnh báo sâu") and measure:
                measure.why.append("Hẹn đo lại sau 24 tick.")
        elif source == "AND–OR":
            if measure:
                measure.why.append("AND–OR: " + text + ".")
            else:
                last = events[-1] if events and events[-1].kind == "biến cố" else None
                if last:
                    last.why.append("AND–OR: " + text + ".")
        elif source == "Hill":
            add("Terra", "lịch", "Xếp lại thứ tự bón",
                f"Hill Climbing: {text}. Số trong ngoặc là tổng phí.")
        elif source == "Mưa":
            add("", "biến cố", "Trời mưa: " + text)
        elif source == "Sâu":
            add("", "biến cố", "Sâu bệnh: " + text)
        elif source == "Môi trường":
            what = "Vật cản" if text.startswith("obstacle") else "Đối thủ"
            add("", "biến cố", f"{what} xuất hiện ở {text.split(' ', 1)[1]}")
        elif source == "Đất":
            drought = "55%" in text
            add("", "biến cố" if drought else "đất",
                ("Hạn hán: " if drought else "Đất: ") + text.replace("Độ ẩm", "độ ẩm"))
        elif source == "Ưu tiên":
            add("", "đi", text)
        elif source.startswith("MAX"):
            add("Scout", "đi", "Scout tránh đối thủ, chọn ô " + text.rsplit("→", 1)[1].strip(),
                "Minimax sâu 4: chọn ô có điểm bảo đảm cao nhất. Xem điểm trong Log gốc.")
        elif source == "MIN" and events and events[-1].who == "Scout":
            events[-1].why.append("Đối thủ đáp: " + text.rsplit("→", 1)[1].strip() + ".")
    return events
