"""Bảng Auto vẽ trên khung chuẩn 1366 × 768. Tọa độ chuột đổi ngược cùng tỉ lệ."""

import pygame as pg

from fusion import FARMS, Fusion
from scenery import COLORS, font, text
from simulation.engine import Simulation
from world import NAMES

BG, CARD, LINE = "#102628", "#1c3939", "#355650"
MINT, GOLD, MUTED = "#86e6c1", "#ffda7d", "#bed6cb"
LAB = pg.Rect(12, 8, 140, 32)
AUTO = pg.Rect(158, 8, 176, 32)
MAP = pg.Rect(12, 64, 1000, 600)
SIZE = 1366, 768
EVENTS = {"dry": "Khô dần", "nutrition": "Thiếu phân", "pest": "Sâu bệnh",
          "rain": "Mưa", "obstacle": "Chặn lối", "rival": "Đối thủ"}


def button(s, box, label, active=False, color=MINT):
    pg.draw.rect(s, "#24564d" if active else CARD, box, border_radius=6)
    pg.draw.rect(s, color if active else LINE, box, 1, 6)
    text(s, label, *box.center, 13, color if active else MUTED, True, True)


def tabs(s, auto):
    """Hai nút chung cho Lab và Auto."""
    button(s, LAB, "Algorithm Lab", not auto)
    button(s, AUTO, "SmartFarm Auto   F6", auto)


def fit(s, line, x, y, color=MUTED, width=295, size=13, bold=False):
    """Cắt theo chiều rộng phông thực để giữ chữ trong bảng."""
    face = font(size, bold)
    if face.size(line)[0] > width:
        while line and face.size(line + "…")[0] > width:
            line = line[:-1]
        line += "…"
    text(s, line, x, y, size, color, bold)


class SimulationPanel:
    """Cửa sổ Auto sở hữu một phiên riêng để có thể trở lại Lab giữa ca."""

    def __init__(self, index=0):
        self.canvas = pg.Surface(SIZE)
        self.box = self.canvas.get_rect()
        self.controls = {}
        self.load(index)

    def load(self, index):
        self.index = index % len(FARMS)
        self.farm = Simulation(FARMS[self.index][0])
        self.scene = Fusion(self.farm.world, self.index)
        self.active = 0
        self.selected = None
        self.grid = self.coords = self.decisions = False
        self.scroll = 0

    def select(self, i):
        self.active = i % 3
        self.selected = None
        self.decisions = False

    def action(self, key):
        """Các nút và phím tắt gọi chung một nơi. Đổi robot chỉ đổi góc nhìn."""
        f = self.farm
        if key == "space":
            f.paused = not f.paused
        elif key == "n":
            f.paused = True
            f.elapsed = 0
            f.step()
        elif key == "r":
            self.load(self.index)
        elif key == "x":
            f.speed = f.speed * 2 if f.speed < 4 else 1
        elif key == "i":
            self.decisions = not self.decisions
            self.scroll = 0
        elif key == "g":
            self.grid = not self.grid
        elif key == "c":
            self.coords = not self.coords
        elif key in ("m", "f1", "f2", "f3"):
            self.load(self.index + 1 if key == "m" else int(key[1]) - 1)
        elif key in ("1", "2", "3", "tab"):
            self.select(self.active + 1 if key == "tab" else int(key) - 1)
        elif key.startswith("toggle-"):
            f.events.enabled.symmetric_difference_update({key[7:]})
        elif key in ("rain", "drought", "obstacle", "rival", "pest", "nutrition"):
            f.events.trigger(f, key, 55 if key == "nutrition" else None)

    def handle(self, e):
        """Trả True khi người dùng muốn trở lại Lab."""
        if e.type == pg.KEYDOWN:
            if e.key == pg.K_ESCAPE:
                return True
            self.action(pg.key.name(e.key))
        if e.type == pg.MOUSEWHEEL:
            self.scroll = min(len(self.farm.logs) - 1, max(0, self.scroll + e.y * 2))
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            p = tuple((e.pos[i] - self.box[i]) * SIZE[i] // self.box.size[i] for i in range(2))
            if LAB.collidepoint(p):
                return True
            for k, box in self.controls.items():
                if box.collidepoint(p):
                    self.action(k)
                    return False
            if MAP.collidepoint(p):
                cell = ((p[0] - MAP.x) // 50, (p[1] - MAP.y) // 50)
                for i, bot in enumerate(self.farm.world.bots):
                    if cell in (bot.pos, tuple(round(x) for x in bot.xy)):
                        self.select(i)
                        return False
                self.selected = next((c for c in self.farm.crops.values() if cell in c.cells), None)
                if self.selected:
                    self.decisions = False
        return False

    def control(self, key, label, x, y, width, active=False, height=35):
        box = pg.Rect(x, y, width, height)
        self.controls[key] = box
        button(self.canvas, box, label, active)

    def draw(self, screen):
        s, f = self.canvas, self.farm
        s.fill(BG)
        tabs(s, True)
        text(s, "SMARTFARM   /   T11    •    NHÓM 7", 14, 43, 11, GOLD, True)
        self.control("m", FARMS[self.index][1] + "    M  ›", 360, 12, 152)
        text(s, f"Tick {f.manager.now:04}    •    {f.events.weather}    •    Seed {f.seed}",
             539, 19, 15, GOLD, True)
        text(s, "Nhấp robot hoặc luống cây để xem chi tiết", 1029, 20, 13, MUTED)
        status = "Tạm dừng" if f.paused else "Đang chạy"
        text(s, status, 908, 20, 14, MINT, True)
        self.draw_map()
        self.sidebar()
        start = "Start Simulation" if not f.manager.now else "Resume"
        self.control("space", start if f.paused else "Pause", 12, 676, 155, True)
        self.control("n", "Next Step", 174, 676, 103)
        self.control("r", "Reset", 284, 676, 77)
        self.control("x", f"Speed ×{f.speed}", 368, 676, 105)
        for i, (key, label) in enumerate((("rain", "Trigger Rain"), ("drought", "Trigger Drought"),
                                          ("obstacle", "Trigger Obstacle"), ("rival", "Đối thủ"))):
            self.control(key, label, 480 + 139 * i, 676, 133 if i < 3 else 115, key == "rival" and bool(f.rival))
        text(s, "Tự động", 13, 732, 13, GOLD, True)
        for i, (key, label) in enumerate(EVENTS.items()):
            self.control("toggle-" + key, label, 92 + 114 * i, 723, 107, key in f.events.enabled, 31)
        self.control("pest", "+ Sâu bệnh", 788, 723, 105, height=31)
        self.control("nutrition", "− Dinh dưỡng", 899, 723, 113, height=31)
        self.control("i", "Show AI Decisions    I", 1030, 676, 320, self.decisions)
        text(s, "Space  Chạy/dừng     N  Bước     R  Đặt lại", 1034, 730, 13, MUTED)
        self.box = s.get_rect().fit(screen.get_rect())
        screen.fill(BG)
        screen.blit(pg.transform.smoothscale(s, self.box.size), self.box)

    def draw_map(self):
        f = self.farm
        unit = list(f.units.values())[self.active]
        self.scene.route = (unit.position,) + unit.current_path
        original = self.scene.draw(f.manager.now / 4 + f.elapsed, self.active, self.grid, self.coords, None)
        # Vẽ nhãn sau khi co nền để các nét chữ nhỏ không bị mất khi lấy mẫu.
        frame = pg.transform.scale(original, MAP.size)
        for crop in f.crops.values():
            x, y = min(crop.cells)
            col = GOLD if crop.health < 100 else MINT
            if self.selected == crop:
                for q, r in crop.cells:
                    pg.draw.rect(frame, GOLD, (q * 50, r * 50, 50, 50), 2)
            box = pg.Rect(x * 50 + 2, y * 50, 84, 21)
            pg.draw.rect(frame, BG, box, border_radius=5)
            text(frame, f"{crop.id}  {crop.moisture}%" + (" !" if crop.pest_status else ""),
                 *box.center, 13, col, True, True)
        for q in list(f.routes.closed) + ([f.rival] if f.rival else []):
            box = pg.Rect(q[0] * 50 + 3, q[1] * 50 + 3, 44, 44)
            pg.draw.rect(frame, "#7d302c", box, border_radius=5)
            pg.draw.rect(frame, GOLD, box, 3, 5)
            text(frame, "MIN" if q == f.rival else "×", *box.center, 16, GOLD, True, True)
        self.canvas.blit(frame, MAP)

    def sidebar(self):
        """Vẽ thẻ robot, chi tiết mục tiêu, hàng chờ và nhật ký cuộn được."""
        s, f = self.canvas, self.farm
        units = list(f.units.values())
        for i, u in enumerate(units):
            y = 64 + 79 * i
            box = pg.Rect(1030, y, 320, 72)
            self.controls[str(i + 1)] = box
            pg.draw.rect(s, CARD, box, border_radius=7)
            pg.draw.rect(s, COLORS[i] if i == self.active else LINE, box, 2, 7)
            self.scene.put(s, u.id, 1063, y + 58, 48, 48)
            text(s, u.id, 1096, y + 7, 15, COLORS[i], True)
            text(s, u.current_state, 1184, y + 9, 12, MUTED, True)
            pg.draw.rect(s, BG, (1096, y + 33, 98, 7))
            pg.draw.rect(s, MINT if u.battery > 10 else GOLD,
                         (1096, y + 33, int(98 * u.battery / u.battery_capacity), 7))
            stock = " ".join(f"{k} {v}/{u.capacity}" for k, v in u.inventory.items())
            text(s, f"{u.battery}/{u.battery_capacity}   {stock}", 1201, y + 27, 13)
            task = u.service or u.current_task
            text(s, (task.label if task else "Rảnh") + "    " + u.algorithm, 1096, y + 48, 13, GOLD)
        live = list(f.manager.live.values())
        u = units[self.active]
        c = self.selected
        if c:
            jobs = [j for j in live if j.target_crop == c.id]
            rows = [f"{c.id}  {NAMES[c.crop_type]}    •    Sức khỏe {c.health}%",
                    f"Ẩm {c.moisture}%   Dinh dưỡng {c.nutrition}%   Phân {c.fertilizer_type}",
                    f"Đo lần cuối {c.last_inspected or '—'}   " + ("Có sâu" if c.pest_status else "Không sâu"),
                    "  ".join(f"{j.task_type} {j.assigned_robot or 'chờ'}" for j in jobs) or
                    ("Đủ ẩm và phân" if c.moisture >= 50 and c.nutrition >= 50 else "Chờ phát hiện")]
        else:
            rows = [f"{u.id}   {u.position}    •    {u.completed_tasks} việc xong",
                    f"{u.total_steps} bước    •    Phí {u.total_cost}    •    Đợi {u.waited} tick",
                    f"Còn {len(u.current_path)} bước tới {u.site or '—'}",
                    "Hill   " + (" → ".join(f"{''.join(o)} ({v})" for o, v in
                                            (f.hill[0], f.hill[-1])) if f.hill else "chờ lịch bón")]
        for i, row in enumerate(rows):
            fit(s, row, 1038, 304 + i * 21, GOLD if not i else MUTED, 310, 14, not i)
        pending = [j.label for j in live if not j.assigned_robot]
        done = [j for j in f.manager.tasks if j.status == "COMPLETED"]
        done.sort(key=lambda j: j.completed_at)
        text(s, f"Chờ {len(pending)}     /     Hoàn tất {len(done)}", 1038, 398, 14, MINT, True)
        fit(s, "Chờ   " + ("  ".join(pending) or "—"), 1038, 422)
        fit(s, "Xong   " + ("  ".join(j.label for j in done[-2:]) or "—"), 1038, 444)
        pg.draw.line(s, LINE, (1030, 474), (1350, 474))
        text(s, "Quyết định AI    •    Cuộn để xem", 1038, 486, 14, MINT, True)
        if self.decisions:
            self.log_view(300)
        else:
            self.log_view(513)

    def log_view(self, top):
        """Ngắt dòng theo độ rộng chữ. Bảng mở rộng chỉ thay phần chi tiết bên phải."""
        s, f = self.canvas, self.farm
        if self.decisions:
            pg.draw.rect(s, BG, (1028, top, 334, 366))
            text(s, "Quyết định AI    •    Cuộn để xem", 1038, top + 6, 14, MINT, True)
            top += 34
        lines = []
        for entry in f.logs[max(0, len(f.logs) - self.scroll - 24):len(f.logs) - self.scroll]:
            row = ""
            for word in entry.split():
                if font(13).size(row + word)[0] > 303:
                    lines.append(row)
                    row = "    "
                row += word + " "
            lines.append(row)
        for i, line in enumerate(lines[-((664 - top) // 19):]):
            text(s, line, 1038, top + i * 19, 13, GOLD if "[CSP]" in line else MUTED)
