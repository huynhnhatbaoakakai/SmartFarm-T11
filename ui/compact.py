"""Hai phiên độc lập. Chỉ phiên hiện trên màn hình được nhận thời gian và lệnh."""

import pygame as pg
from fusion import FARMS
from inspector import compact
from lab import ENTRIES, PRESETS
from world import NAMES
from ui.simulation_panel import SimulationPanel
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
    SIZE,
    WASH,
    WHITE,
    badge,
    card,
    dotted,
    flag,
    label,
    logo,
    face,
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
        super().__init__(size, collection=True)
        self.auto = SimulationPanel(1)
        self.in_auto = True
        self.player.name = "astar"
        self.lab_speed = 1
        self.canvas = pg.Surface(SIZE)
        self.hits = {}
        self.menu = ""
        self.fit()

    def fit(self):
        self.box = self.canvas.get_rect().fit(self.screen.get_rect())
        self.box.size = max(1, self.box.w), max(1, self.box.h)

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
        if self.menu != "help":
            super().tick(dt if self.in_auto else dt * self.lab_speed)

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
        if key in ("maps", "help", "events", "log", "methods"):
            self.toggle(key)
            return
        if key == "panel":
            return
        if key.startswith("toggle-") or key in dict(EVENTS):
            self.auto.action(key)
            if not key.startswith("toggle-"):
                self.menu = "log"
            return
        if not (key in ("space", "n", "x") and self.menu in ("log", "detail")):
            self.menu = ""
        if key in ("home", "lab"):
            self.held.clear()
            self.drag = False
            self.in_auto = key == "home"
        elif key == "close":
            return
        elif self.in_auto:
            self.auto.action(key)
            if key in ("1", "2", "3"):
                self.menu = "detail"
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
        if e.type == pg.KEYDOWN:
            if self.menu and e.key == pg.K_ESCAPE:
                self.toggle("")
                return
            key = pg.key.name(e.key)
            if key in ("h", "i", "f6", "space", "n", "x"):
                self.command(
                    {
                        "h": "help",
                        "i": "log",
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
        if e.type == pg.MOUSEWHEEL and self.menu:
            if self.menu == "log" and self.in_auto:
                self.auto.scroll = max(
                    0, min(len(self.auto.farm.logs) - 1, self.auto.scroll + e.y * 2)
                )
            return
        if e.type == pg.MOUSEMOTION and self.drag and not self.in_auto:
            self.mouse = e.pos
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

    def draw_farm(self):
        a = self.auto
        f = a.farm
        u = list(f.units.values())[a.active]
        frame = a.scene.draw(
            f.manager.now / 4 + f.elapsed, a.active, a.grid, a.coords, None
        )
        if u.current_path:
            dotted(frame, (u.position,) + u.current_path)
            flag(frame, u.current_path[-1])
        for c in f.crops.values():
            if c.pest_status:
                x, y = min(c.cells)
                pg.draw.circle(frame, "#962d22", (x * 64 + 17, y * 64 + 17), 15)
                label(frame, "!", x * 64 + 17, y * 64 + 17, 20, WHITE, True)
            if self.menu == "detail" and c is a.selected:
                for x, y in c.cells:
                    pg.draw.rect(frame, "#ffed86", (64 * x, 64 * y, 64, 64), 3)
        for x, y in list(f.routes.closed) + ([f.rival] if f.rival else []):
            r = pg.Rect(64 * x + 5, 64 * y + 5, 54, 54)
            card(frame, r, "#802f2a", "#ffcd75", 8, False)
            label(
                frame, "MIN" if (x, y) == f.rival else "×", *r.center, 20, WHITE, True
            )
        self.canvas.blit(frame, BOARD)
        for i, name in enumerate(NAMES_BOT):
            x = 20 + 165 * i
            r = self.hits[str(i + 1)] = pg.Rect(x, 865, 157, 65)
            fill, border, fg = ACCENTS[i]
            if i == a.active:
                card(self.canvas, r, fill, border)
            else:
                fg = INK
            a.scene.put(self.canvas, name, x + 34, 920, 47, 47)
            label(self.canvas, name, x + 68, 887, 19, fg)
            label(self.canvas, ROLES[i], x + 68, 908, 14, fg)
        label(self.canvas, f"Tick {f.manager.now}", 543, 888, 17)
        label(
            self.canvas,
            f.events.weather,
            543,
            910,
            15,
            MUTED,
        )
        self.button("events", (656, 874, 126, 49), "Sự kiện", "more")
        self.button("log", (794, 874, 126, 49), "Nhật ký")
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
        self.canvas.blit(
            pg.transform.scale(frame.subsurface(self.viewport()), BOARD.size), BOARD
        )
        name = self.w.bots[self.active].name
        self.scene.put(self.canvas, name, 54, 922, 52, 52)
        label(self.canvas, name, 90, 886, 20)
        label(self.canvas, str(self.w.bots[self.active].pos), 90, 910, 15, MUTED)
        self.button("methods", (188, 874, 192, 49), ENTRIES[p.name], dropdown=True)
        self.button("log", (794, 874, 126, 49), "Giải thích")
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
            373,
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
            374,
        )
        return not p.active or p.paused, self.lab_speed, p.active

    def draw(self):
        if self.farm is None and not self.in_auto:
            return super().draw()
        self.fit()
        self.hits.clear()
        s = self.canvas
        s.fill(PAPER)
        logo(s)
        card(s, pg.Rect(522, 16, 276, 49), WASH, LINE, 15, False)
        self.button(
            "home", (527, 21, 132, 38), "Nông trại", "home", self.in_auto, size=16
        )
        self.button(
            "lab", (663, 21, 130, 38), "Phòng AI", "lab", not self.in_auto, size=16
        )
        idx = self.auto.index if self.in_auto else self.farm
        caption = "SmartFarm   •   T11   /   " + FARMS[idx][1]
        if pg.display.get_caption()[0] != caption:
            pg.display.set_caption(caption)
        self.button(
            "maps", (1054, 19, 138, 43), FARMS[idx][1], "map", dropdown=True, size=16
        )
        self.button(
            "g",
            (1202, 19, 43, 43),
            icon="grid",
            on=self.auto.grid if self.in_auto else self.grid,
        )
        self.button("help", (1255, 19, 44, 43), icon="help")
        paused, speed, started = self.draw_farm() if self.in_auto else self.draw_lab()
        pg.draw.rect(s, "#365228", BOARD.inflate(6, 6), 4, 8)
        self.button("r", (960, 874, 50, 49), icon="reset")
        self.button("x", (1020, 874, 57, 49), str(speed) + "×")
        self.button("n", (1087, 874, 50, 49), icon="step")
        self.button(
            "space",
            (1147, 874, 152, 49),
            ("Tiếp tục" if started else "Bắt đầu") if paused else "Tạm dừng",
            "run" if paused else "pause",
            True,
            size=19,
        )
        if self.menu:
            self.popup()
        self.screen.fill("#dde5cf")
        self.screen.blit(pg.transform.smoothscale(s, self.box.size), self.box)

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
                    (1054, 78 + 54 * i, 218, 48),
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
            self.hits["panel"] = pg.Rect(550, 396, 520, 446)
            card(s, self.hits["panel"])
            label(s, "Sự kiện nông trại", 576, 434, 23)
            label(s, "Kích hoạt ngay", 576, 479, 16, MUTED)
            label(s, "Tự động theo chu kỳ", 803, 479, 16, MUTED)
            for i, (k, title) in enumerate(EVENTS):
                y = 501 + i * 54
                key = "dry" if k == "drought" else k
                self.button(k, (576, y, 200, 44), title)
                on = key in f.events.enabled
                self.button(
                    "toggle-" + key,
                    (803, y, 236, 44),
                    ("Bật" if on else "Tắt")
                    + "   ·   "
                    + ("Khô đất" if key == "dry" else title),
                    on=on,
                )
            self.button("close", (1007, 414, 42, 36), "×")
            return
        if menu == "help":
            title = "Hướng dẫn nhanh"
            rows = [
                "F6   Chuyển tab và giữ phiên đang xem.   •   F11   Toàn màn hình",
                "Space   Chạy hoặc dừng    •    N   Một nhịp    •    X   Tốc độ    •    R   Đặt lại",
                "F1 / F2 / F3   Đổi bản đồ và làm mới phiên hiện tại.   •   G   Lưới    •    C   Tọa độ",
                "Nông trại   /   Ba robot dùng chung đồng hồ",
                "Bấm robot để xem pin và công việc. Bấm luống để xem độ ẩm, phân, sâu.",
                "Sự kiện tạo mưa hoặc vật cản. Bấm I để xem nhật ký, cuộn để đọc lại.",
                "Phòng AI   /   Thử riêng một thuật toán",
                "Chọn BFS, A* hoặc UCS, bấm ô trống để đặt cờ rồi bấm Bắt đầu.",
                "4 / 5 / 6   Chạy mẫu tìm đường    •    J / K   Tự tưới    •    V   Đổi cách thử đích",
                "7   Hill Climbing    •    8   CSP    •    9   AND–OR    •    U   Minimax",
                "T   Đổi lần đo tới    •    L   Đổi điểm Minimax    •    I   Xem lời giải",
                "1 / 2 / 3   Chọn robot    •    WASD   Đi tay    •    Esc   Đóng bảng",
            ]
        elif menu == "detail":
            c = a.selected
            u = list(f.units.values())[a.active]
            if c:
                title = f"Luống {c.id}   /   {NAMES[c.crop_type]}"
                rows = [
                    f"Độ ẩm {c.moisture}%     •     Dinh dưỡng {c.nutrition}%     •     Sức khỏe {c.health}%",
                    f"Phân {c.fertilizer_type}     •     Lần đo {c.last_inspected or '—'}     •     "
                    + ("Có sâu" if c.pest_status else "Không sâu"),
                ]
                rows += [
                    j.label + "    /    " + (j.assigned_robot or "chờ")
                    for j in f.manager.live.values()
                    if j.target_crop == c.id
                ] or ["Chưa có việc đang chờ."]
            else:
                title = f"{u.id}    /    {ROLES[a.active]}"
                job = u.service or u.current_task
                stock = "    ".join(
                    f"{k} {v}/{u.capacity}" for k, v in u.inventory.items()
                )
                rows = [
                    f"Ô {u.position}    •    Pin {u.battery}/{u.battery_capacity}    {stock}",
                    f"{u.current_state}    /    {job.label if job else 'Rảnh'}    /    {u.algorithm}",
                    f"Đích {u.site or '—'}    •    Còn {len(u.current_path)} bước    •    Đã xong {u.completed_tasks} việc",
                    f"Đã đi {u.total_steps} bước    •    Phí {u.total_cost}    •    Chờ {u.waited} tick",
                ]
                if a.active == 1 and f.hill:
                    rows += [
                        "Hill    "
                        + "  →  ".join(
                            f"{''.join(o)} ({v})" for o, v in (f.hill[0], f.hill[-1])
                        )
                    ]
        elif self.in_auto:
            title = f"Nhật ký    /    Tick {f.manager.now}"
            live = list(f.manager.live.values())
            rows = [
                f"{len(live)} việc đang mở    •    Cuộn để xem trước đó",
                ",  ".join(j.label for j in live) or "Hàng chờ trống",
            ]
            end = len(f.logs) - a.scroll
            rows += f.logs[max(0, end - 10) : end]
        else:
            title = ENTRIES[p.name] + "    /    " + self.w.bots[self.active].name
            rows = [p.failure or p.outcome or "Chọn thuật toán và bấm Bắt đầu."]
            if p.irrigation:
                z = p.irrigation
                rows += [
                    f"Pin {z.battery}/{z.capacity}    •    Nước {z.water}    •    Đã tưới {z.plants} cây",
                    f"{z.steps} bước    •    Phí {z.spent}    •    Nạp {z.refills} lần    •    Sạc {z.charges} lần",
                ]
                rows += [f"{NAMES[k]}    {v}%" for k, v in z.moisture.items()]
                rows += [f"{k}    {values}" for k, values in p.irrigation_stats.items()]
            elif p.prices:
                rows += ["Cùng điểm đầu và đích    /    Bước, phí, số lần POP"]
                rows += [
                    f"{ENTRIES[k]}     " + "   /   ".join(map(str, vals))
                    for k, vals in p.prices.items()
                ]
                n = len(p.shown)
                if 0 < n <= len(p.result.frames):
                    fr = p.result.frames[n - 1]
                    score = {"bfs": f"Tầng {fr.g}", "ucs": f"g = {fr.g}"}.get(
                        p.name, f"g = {fr.g}     h = {fr.h}     f = {fr.g + fr.h}"
                    )
                    rows += [
                        f"POP {n}     {fr.cell}     {score}",
                        "Thêm     " + compact(fr.added),
                        "Q     " + compact(fr.frontier, 8),
                    ]
                rows += [p.result.note]
            else:
                if p.role:
                    rows += [p.role.summary()]
                rows += [p.result.note] + [
                    ("Xong   " if i < p.completed else "Chờ   ") + stop.action
                    for i, stop in enumerate(p.result.stops)
                ]
        lines = []
        for row in rows:
            line = ""
            for word in row.split():
                if face(18).size(line + " " + word)[0] > 674:
                    lines.append(line)
                    line = ""
                line = (line + " " + word).strip()
            if line:
                lines.append(line)
        if len(lines) > 18:
            lines = (
                lines[:2] + lines[-16:]
                if self.in_auto
                else lines[:17] + ["…   Xem thêm trong bản ghi CLI."]
            )
        r = pg.Rect(552, 0, 728, 100 + len(lines) * 31)
        r.bottom = 829
        self.hits["panel"] = r
        card(s, r)
        self.button("close", (r.right - 64, r.y + 16, 42, 36), "×")
        label(s, title, r.x + 25, r.y + 37, 24, GREEN)
        pg.draw.line(s, LINE, (r.x + 25, r.y + 64), (r.right - 25, r.y + 64), 2)
        for i, line in enumerate(lines):
            label(
                s,
                line,
                r.x + 25,
                r.y + 89 + i * 31,
                18,
                GREEN if i == 0 or "[CSP]" in line else INK,
                limit=680,
            )
