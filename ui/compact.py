"""Hai phiên độc lập. Chỉ phiên hiện trên màn hình được nhận thời gian và lệnh."""

import os

import pygame as pg
from fusion import FARMS
from inspector import compact
from lab import ENTRIES, PRESETS
from world import NAMES
from ui.simulation_panel import SimulationPanel
from ui.side_panel import SidePanel
from ui.timeline import Timeline, doing, job
from ui.farm_style import (
    ACCENTS,
    BOARD,
    GREEN,
    INK,
    LINE,
    MUTED,
    NAMES_BOT,
    PAPER,
    ROLES,
    SIDE,
    SIZE,
    WASH,
    WHITE,
    Canvas,
    badge,
    card,
    dotted,
    flag,
    label,
    logo,
    pen,
    picture,
)

EVENTS = (
    ("rain", "Mưa"),
    ("drought", "Hạn"),
    ("nutrition", "Thiếu phân"),
    ("pest", "Sâu bệnh"),
    ("obstacle", "Vật cản"),
    ("rival", "Đối thủ"),
)


class CompactUI:
    """Dùng lại App cho bàn phím, Player cho Lab và SimulationPanel cho đội robot."""

    def __init__(self, size=None):
        if size is None:
            # Báo Windows không tự phóng cửa sổ (125%, 150%), vì như vậy làm nhòe chữ.
            os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
            pg.display.init()
            w, h = pg.display.get_desktop_sizes()[0]
            # Màn hình đủ lớn thì dùng tỉ lệ 1, 1.25, 1.5... Nhỏ hơn thì thu vừa màn hình.
            k = min((w - 50) / SIZE[0], (h - 100) / SIZE[1])
            k = int(k * 4) / 4 if k >= 1 else k
            size = round(SIZE[0] * k), round(SIZE[1] * k)
        super().__init__(size, collection=True)
        self.auto = SimulationPanel(1)
        self.in_auto = True
        self.player.name = "astar"
        self.lab_speed = 1
        self.canvas = None
        self.hits = {}
        self.menu = ""
        self.side = SidePanel()
        self.timeline = Timeline()
        self.segment = False  # Dừng theo đoạn. Giữ nguyên khi đặt lại hoặc đổi map.
        self.halt = None
        self.seen = None
        self.fit()

    def fit(self):
        self.box = pg.Rect((0, 0), SIZE).fit(self.screen.get_rect())
        self.box.size = max(1, self.box.w), max(1, self.box.h)
        if self.canvas is None or self.canvas.get_size() != self.box.size:
            self.canvas = Canvas(self.box.size)
        pen.scale = self.canvas.k

    def logical(self, pos):
        return tuple(
            (pos[i] - self.box[i]) * SIZE[i] // self.box.size[i] for i in range(2)
        )

    def viewport(self):
        size = tuple(round(n / self.zoom) for n in BOARD.size)
        return (
            pg.Rect((0, 0), size)
            .move(*(round(c - n / 2) for c, n in zip(self.camera, size)))
            .clamp(pg.Rect((0, 0), BOARD.size))
        )

    def cell_at(self, pos):
        if BOARD.collidepoint(pos):
            view = pg.Rect((0, 0), BOARD.size) if self.in_auto else self.viewport()
            return tuple(
                (view[i] + (pos[i] - BOARD[i]) * view.size[i] // BOARD.size[i]) // 64
                for i in range(2)
            )

    def tick(self, dt):
        if self.menu == "help":
            return
        if not self.in_auto:
            super().tick(dt * self.lab_speed)
        elif self.segment and not self.auto.farm.paused:
            self.run_segment(dt)
        else:
            super().tick(dt)

    def run_segment(self, dt):
        """Chạy tới tick kế có việc mới rồi tự dừng. Không bỏ qua tick nào khi máy chậm."""
        f = self.auto.farm
        while dt > 0 and not f.paused:
            # Sau tick cần dừng, chờ robot trượt hết ô (progress = elapsed × 6).
            halting = self.halt == (f, f.manager.now)
            part = min(dt, max(0, (0.17 if halting else 0.25) - f.elapsed) / f.speed + 1e-6)
            now = f.manager.now
            f.update(part)
            dt -= part
            if halting and f.elapsed >= 0.17:
                f.paused, f.elapsed, self.halt = True, 0, None
            elif f.manager.now != now:
                self.timeline.update(f)
                if self.timeline.stop_at(f.manager.now):
                    self.halt = f, f.manager.now

    def toggle(self, menu):
        self.menu = "" if self.menu == menu else menu
        self.held.clear()
        self.drag = False
        self.auto.scroll = 0

    def board_click(self, cell):
        a = self.auto
        bots = a.farm.world.bots if self.in_auto else self.w.bots
        for i, b in enumerate(bots):
            if cell in (b.pos, tuple(round(q) for q in b.xy)) and (
                self.in_auto or not self.w.empty or self.active == i
            ):
                self.command(str(i + 1))
                return
        if self.in_auto:
            a.selected = next(
                (c for c in a.farm.crops.values() if cell in c.cells), None
            )
            if a.selected:
                self.menu = "detail"
        elif (
            self.player.irrigation
            and self.w.terrain[cell] in self.player.irrigation.moisture
        ):
            self.player.request_water(self.w.terrain[cell])
        elif self.w.walkable(cell):
            self.player.clear(self.scene)
            self.scene.goal = None if cell == self.scene.goal else cell
            self.until = 0
        else:
            self.notice = "Ô bị chặn. Chọn một ô trống bên cạnh."
            self.until = self.t + 1.5

    def command(self, key):
        """Chuột và phím tắt đi qua cùng một bộ xử lý."""
        if key in ("maps", "help", "events", "methods"):
            self.toggle(key)
            return
        if key in ("panel", "side"):
            return
        if key in ("raw", "log"):
            if self.in_auto:
                self.side.raw = not self.side.raw
                self.side.scroll = 0
            return
        if key.startswith("event-"):
            i = int(key[6:])
            self.side.opened = None if self.side.opened == i else i
            return
        if key == "who-0":
            self.side.who = None
            self.side.scroll = 0
            return
        if key == "segment":
            self.segment = not self.segment
            self.halt = None
            return
        if key.startswith("who-"):
            key = key[4:]
        if key.startswith("toggle-") or key in dict(EVENTS):
            self.auto.action(key)
            if not key.startswith("toggle-"):
                self.menu = ""  # Kết quả hiện ngay ở cột nhật ký, không cần hộp nổi.
            return
        if not (key in ("space", "n", "x") and self.menu == "detail"):
            self.menu = ""
        if key in ("home", "lab"):
            self.held.clear()
            self.drag = False
            self.in_auto = key == "home"
            self.side.reset()
        elif key == "close":
            return
        elif self.in_auto:
            self.auto.action(key)
            if key in ("1", "2", "3", "tab"):
                self.side.who = self.auto.active
                self.side.scroll = 0
        elif key.startswith("choose-"):
            name, robot = PRESETS[key[7:]]
            self.select(NAMES_BOT.index(robot))
            self.player.name = name
            if name not in ("bfs", "astar", "ucs"):
                self.scene.goal = None
        elif key in ("j", "k", "v", "t", "l"):
            self.ai_shortcut(key)
        elif key == "x":
            self.lab_speed = self.lab_speed * 2 if self.lab_speed < 4 else 1
        elif key in ("space", "n"):
            lab = self.player
            if not lab.active:
                self.until = 0
                lab.start(self, FARMS[self.farm][0])
            elif key == "space":
                lab.paused = not lab.paused
            if key == "n" and lab.active:
                lab.paused = True
                lab.tick(self, 0, True)
        else:
            super().handle(pg.event.Event(pg.KEYDOWN, key=pg.key.key_code(key)))

    def handle(self, e):
        if self.farm is None and not self.in_auto:
            return super().handle(e)
        if e.type == pg.MOUSEMOTION:
            self.mouse = e.pos
        if e.type == pg.KEYDOWN:
            if self.menu and e.key == pg.K_ESCAPE:
                self.toggle("")
                return
            key = pg.key.name(e.key)
            auto_only = ("d", "1", "2", "3", "tab")
            if key in ("h", "i", "f6", "space", "n", "x") or (self.in_auto and key in auto_only):
                self.command(
                    {
                        "h": "help",
                        "i": "log",
                        "d": "segment",
                        "f6": "lab" if self.in_auto else "home",
                    }.get(key, key)
                )
                return
            self.menu = ""
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            pos = self.logical(e.pos)
            for key, box in reversed(list(self.hits.items())):
                if box.collidepoint(pos):
                    self.command(key)
                    return
            if self.menu:
                self.toggle("")
            elif (cell := self.cell_at(pos)) is not None:
                self.board_click(cell)
            return
        if e.type == pg.MOUSEWHEEL and (
            self.in_auto or self.menu or SIDE.collidepoint(self.logical(self.mouse))
        ):
            if not self.menu or self.menu == "detail":
                self.side.wheel(e.y)
            return
        if e.type == pg.MOUSEMOTION and self.drag and not self.in_auto:
            self.focus = False
            for i in range(2):
                self.camera[i] -= e.rel[i] * SIZE[i] / self.box.size[i] / self.zoom
            return
        super().handle(e)
        if not self.in_auto and self.farm is not None and self.inspect_ai:
            self.inspect_ai = False
            self.layout()

    def button(self, key, xywh, title="", icon="", on=False, dropdown=False, size=17):
        s = self.canvas
        r = self.hits[key] = pg.Rect(xywh)
        bg, fg, edge = (GREEN, WHITE, "#164932") if on else (WHITE, INK, LINE)
        if not on and r.collidepoint(self.logical(self.mouse)):
            bg = WASH
        card(s, r, bg, edge, 11)
        x, y = r.center
        if icon:
            badge(s, (r.x + 25 if title else x, y), icon, fg)
        if title:
            label(s, title, x + 13 * bool(icon) - 11 * dropdown, y, size, fg, True)
        if dropdown:
            badge(s, (r.right - 20, y), "down", fg)

    def portrait(self, scene, name, x, y, size):
        n = self.canvas.k
        scene.put(self.canvas, name, *(round(v * n) for v in (x, y, size, size)))

    def draw_farm(self):
        a = self.auto
        f = a.farm
        frame = a.scene.draw(
            f.manager.now / 4 + f.elapsed, a.active, a.grid, a.coords, None
        )
        # Cả đội thì vẽ ba tuyến theo màu robot. Chọn một robot thì chỉ vẽ tuyến đó.
        for i, unit in enumerate(f.units.values()):
            if unit.current_path and self.side.who in (None, i):
                _, edge, dark = ACCENTS[i]
                dotted(frame, (unit.position,) + unit.current_path, dark, ACCENTS[i][0])
                flag(frame, unit.current_path[-1], edge)
        for c in f.crops.values():
            if c.pest_status:
                x, y = min(c.cells)
                pen.circle(frame, "#962d22", (x * 64 + 17, y * 64 + 17), 15)
                label(frame, "!", x * 64 + 17, y * 64 + 17, 20, WHITE, True)
            if self.menu == "detail" and c is a.selected:
                for x, y in c.cells:
                    pen.rect(frame, "#ffed86", (64 * x, 64 * y, 64, 64), 3)
        for x, y in list(f.routes.closed) + ([f.rival] if f.rival else []):
            r = pg.Rect(64 * x + 5, 64 * y + 5, 54, 54)
            card(frame, r, "#802f2a", "#ffcd75", 8, False)
            label(
                frame, "MIN" if (x, y) == f.rival else "×", *r.center, 20, WHITE, True
            )
        picture(self.canvas, frame, BOARD)
        for i, (name, unit) in enumerate(f.units.items()):
            r = self.hits[str(i + 1)] = pg.Rect(20 + 288 * i, 865, 280, 65)
            fill, border, fg = ACCENTS[i]
            card(self.canvas, r, fill if self.side.who == i else WHITE, border)
            self.portrait(a.scene, name, r.x + 34, 920, 47)
            stock = "".join(f"  ·  {k[0].upper() + k[1:]} {v}" for k, v in unit.inventory.items())
            label(self.canvas, name, r.x + 66, 885, 18, fg)
            label(
                self.canvas,
                f"Pin {unit.battery}{stock}",
                r.x + 126,
                886,
                15,
                MUTED,
                limit=148,
            )
            label(self.canvas, doing(unit), r.x + 66, 909, 16, INK, limit=206)
        label(self.canvas, f"Tick {f.manager.now}", 894, 888, 19)
        label(self.canvas, f.events.weather, 894, 911, 15, MUTED)
        self.button("events", (976, 874, 126, 49), "Sự kiện", "more")
        self.button(
            "segment",
            (1318, 874, 224, 49),
            "Theo đoạn: Bật" if self.segment else "Dừng theo đoạn",
            on=self.segment,
            size=17,
        )
        if self.seen != len(f.logs):  # Có dòng mới thì về đầu để thấy tick hiện tại.
            self.seen = len(f.logs)
            self.side.scroll = 0
        if self.timeline.logs is not f.logs:
            self.side.reset()
        self.side.draw_farm(self)
        return f.paused, f.speed, f.manager.now > 0

    def draw_lab(self):
        p = self.player
        frame = self.scene.draw(
            self.t,
            self.active,
            self.grid,
            self.coords,
            self.cell_at(self.logical(self.mouse)),
        )
        picture(self.canvas, frame.subsurface(self.viewport()), BOARD)
        name = self.w.bots[self.active].name
        self.portrait(self.scene, name, 54, 922, 52)
        label(self.canvas, name, 90, 886, 20)
        label(self.canvas, str(self.w.bots[self.active].pos), 90, 910, 15, MUTED)
        self.button("methods", (188, 874, 192, 49), ENTRIES[p.name], dropdown=True)
        msg = (
            p.failure
            or p.outcome
            or (
                "Bấm ô trống để đặt cờ"
                if not self.scene.goal
                else "Bấm Bắt đầu để tìm đường"
            )
        )
        label(
            self.canvas,
            self.notice if self.t < self.until else msg,
            405,
            886,
            16,
            INK,
            False,
            680,
        )
        detail = (
            f"Đã duyệt {len(p.shown)}   •   Phí {p.fee}"
            if p.prices
            else ROLES[self.active]
        )
        label(
            self.canvas,
            detail + ("   •   Cờ " + str(self.scene.goal) if self.scene.goal else ""),
            405,
            910,
            15,
            MUTED,
            False,
            680,
        )
        self.side.draw_lab(self, *self.lab_lines())
        return not p.active or p.paused, self.lab_speed, p.active

    def draw(self):
        if self.farm is None and not self.in_auto:
            return super().draw()
        self.fit()
        self.hits.clear()
        s = self.canvas
        s.fill(PAPER)
        logo(s)
        card(s, pg.Rect(702, 16, 276, 49), WASH, LINE, 15, False)
        self.button(
            "home", (707, 21, 132, 38), "Nông trại", "home", self.in_auto, size=16
        )
        self.button(
            "lab", (843, 21, 130, 38), "Phòng AI", "lab", not self.in_auto, size=16
        )
        idx = self.auto.index if self.in_auto else self.farm
        caption = "SmartFarm   •   T11   /   " + FARMS[idx][1]
        if pg.display.get_caption()[0] != caption:
            pg.display.set_caption(caption)
        self.button(
            "maps", (1534, 19, 138, 43), FARMS[idx][1], "map", dropdown=True, size=16
        )
        self.button(
            "g",
            (1682, 19, 43, 43),
            icon="grid",
            on=self.auto.grid if self.in_auto else self.grid,
        )
        self.button("help", (1735, 19, 44, 43), icon="help")
        paused, speed, started = self.draw_farm() if self.in_auto else self.draw_lab()
        pen.rect(s, "#365228", BOARD.inflate(6, 6), 4, 8)
        self.button("r", (1120, 874, 50, 49), icon="reset")
        self.button("x", (1180, 874, 57, 49), str(speed) + "×")
        self.button("n", (1247, 874, 50, 49), icon="step")
        self.button(
            "space",
            (1556, 874, 224, 49),
            (
                ("Đoạn tiếp" if self.in_auto and self.segment else "Tiếp tục")
                if started
                else "Bắt đầu"
            )
            if paused
            else "Tạm dừng",
            "run" if paused else "pause",
            True,
            size=19,
        )
        if self.menu and self.menu != "detail":
            self.popup()
        self.screen.fill("#dde5cf")
        self.screen.blit(s, self.box)

    def popup(self):
        s = self.canvas
        a = self.auto
        f = a.farm
        p = self.player
        menu = self.menu
        if menu == "maps":
            for i, (_, title) in enumerate(FARMS):
                self.button(
                    "f" + str(i + 1),
                    (1561, 78 + 54 * i, 218, 48),
                    f"F{i + 1}    {title}",
                    on=i == (a.index if self.in_auto else self.farm),
                )
            return
        if menu == "methods":
            card(s, pg.Rect(184, 340, 348, 510))
            self.hits["panel"] = pg.Rect(184, 340, 348, 510)
            label(s, "Chọn thuật toán", 204, 368, 20)
            for i, (k, (method, robot)) in enumerate(PRESETS.items()):
                self.button(
                    "choose-" + k,
                    (204, 392 + 48 * i, 308, 41),
                    f"{k.upper()}    {ENTRIES[method]}   /   {robot}",
                    on=method == p.name,
                )
            label(s, "Chạy ngay ca tự tưới", 204, 752, 18)
            for i, k in enumerate(("j", "k")):
                self.button(k, (204 + 156 * i, 780, 150, 46), ("J   BFS", "K   A*")[i])
            return
        if menu == "events":
            self.hits["panel"] = pg.Rect(770, 396, 520, 446)
            card(s, self.hits["panel"])
            label(s, "Sự kiện nông trại", 796, 434, 23)
            label(s, "Kích hoạt ngay", 796, 479, 16, MUTED)
            label(s, "Tự động theo chu kỳ", 1023, 479, 16, MUTED)
            for i, (k, title) in enumerate(EVENTS):
                y = 501 + i * 54
                key = "dry" if k == "drought" else k
                self.button(k, (796, y, 200, 44), title)
                on = key in f.events.enabled
                self.button(
                    "toggle-" + key,
                    (1023, y, 236, 44),
                    ("Bật" if on else "Tắt")
                    + "   ·   "
                    + ("Khô đất" if key == "dry" else title),
                    on=on,
                )
            self.button("close", (1227, 414, 42, 36), "×")
            return
        title = "Hướng dẫn nhanh"
        rows = [
            "F6   Chuyển tab và giữ phiên đang xem.   •   F11   Toàn màn hình",
            "Space   Chạy hoặc dừng    •    N   Một nhịp    •    X   Tốc độ    •    R   Đặt lại",
            "F1 / F2 / F3   Đổi bản đồ và làm mới phiên hiện tại.   •   G   Lưới    •    C   Tọa độ",
            "Nông trại   /   Ba robot dùng chung đồng hồ",
            "Bấm robot để lọc nhật ký    •    Bấm luống để xem số đo    •    Bấm một dòng để xem lý do",
            "D   Dừng theo đoạn, tự dừng khi có việc mới    •    I   Xem log gốc, cuộn để đọc lại",
            "Phòng AI   /   Thử riêng một thuật toán",
            "Chọn BFS, A* hoặc UCS, bấm ô trống để đặt cờ rồi bấm Bắt đầu.",
            "4 / 5 / 6   Chạy mẫu tìm đường    •    J / K   Tự tưới    •    V   Đổi cách thử đích",
            "7   Hill Climbing    •    8   CSP    •    9   AND–OR    •    U   Minimax",
            "T   Đổi lần đo tới    •    L   Đổi điểm Minimax    •    Lời giải hiện ở cột phải",
            "1 / 2 / 3   Chọn robot    •    WASD   Đi tay    •    Esc   Đóng bảng",
        ]
        r = pg.Rect(250, 0, 820, 100 + len(rows) * 31)
        r.bottom = 829
        self.hits["panel"] = r
        card(s, r)
        self.button("close", (r.right - 64, r.y + 16, 42, 36), "×")
        label(s, title, r.x + 25, r.y + 37, 24, GREEN)
        pen.line(s, LINE, (r.x + 25, r.y + 64), (r.right - 25, r.y + 64), 2)
        for i, line in enumerate(rows):
            label(s, line, r.x + 25, r.y + 89 + i * 31, 18, INK, limit=772)

    def waiting_text(self, tasks):
        """Các việc đã có yêu cầu nhưng chưa robot nào nhận."""
        names = [job(t.task_type, t.target_crop) for t in tasks]
        return "Đang chờ giao: " + (", ".join(names) or "không có")

    def crop_lines(self):
        """Số đo thật của luống đang chọn. Trả rỗng khi không chọn luống."""
        c = self.auto.selected
        if self.menu != "detail" or not c:
            return []
        jobs = [
            job(t.task_type, t.target_crop) + " (" + (t.assigned_robot or "chờ giao") + ")"
            for t in self.auto.farm.manager.live.values()
            if t.target_crop == c.id
        ]
        last = "chưa đo" if c.last_inspected is None else f"tick {c.last_inspected}"
        return [
            f"Luống {c.id}  ·  {NAMES[c.crop_type]}",
            f"Độ ẩm {c.moisture}%  ·  Dinh dưỡng {c.nutrition}%",
            f"Phân {c.fertilizer_type}  ·  " + ("Có sâu" if c.pest_status else "Không sâu")
            + f"  ·  Đo: {last}",
            "Việc: " + (", ".join(jobs) or "chưa có"),
        ]

    def lab_lines(self):
        """Lời giải của bài đang chạy trong Phòng AI, cho cột bên phải."""
        p = self.player
        title = ENTRIES[p.name] + "  ·  " + self.w.bots[self.active].name
        rows = [p.failure or p.outcome or "Chọn thuật toán và bấm Bắt đầu."]
        if p.irrigation:
            z = p.irrigation
            rows += [
                f"Pin {z.battery}/{z.capacity}    •    Nước {z.water}    •    Đã tưới {z.plants} cây",
                f"{z.steps} bước    •    Phí {z.spent}    •    Nạp {z.refills} lần    •    Sạc {z.charges} lần",
            ]
            rows += [f"{NAMES[k]}: ẩm {v}%" for k, v in z.moisture.items()]
            rows += [f"{ENTRIES[k]}: {values[0]} bước, phí {values[1]}, sạc {values[2]} lần" for k, values in p.irrigation_stats.items()]
        elif p.prices:
            rows += ["So cùng điểm đầu và đích. Ba số là bước, phí, số lần POP."]
            rows += [
                f"{ENTRIES[k]}: " + "   /   ".join(map(str, vals))
                for k, vals in p.prices.items()
            ]
            n = len(p.shown)
            if 0 < n <= len(p.result.frames):
                fr = p.result.frames[n - 1]
                score = {"bfs": f"Tầng {fr.g}", "ucs": f"g = {fr.g}"}.get(
                    p.name, f"g = {fr.g}, h = {fr.h}, f = {fr.g + fr.h}"
                )
                rows += [
                    f"POP {n}  ·  {fr.cell}  ·  {score}",
                    "Thêm: " + compact(fr.added),
                    "Q: " + compact(fr.frontier, 8),
                ]
            rows += [p.result.note]
        else:
            if p.role:
                rows += [p.role.summary()]
            rows += [p.result.note] + [
                ("Xong: " if i < p.completed else "Chờ: ") + stop.action
                for i, stop in enumerate(p.result.stops)
            ]
        return title, rows
