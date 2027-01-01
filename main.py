"""SmartFarm • T11 | Sự kiện và vẽ. Thuật toán nằm trong algorithms/."""

import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
from math import ceil

import pygame as pg
from pygame.draw import rect

from pixel import MAPS, TITLES
from scenery import COLORS, Scene, text
from claude_sprout import Sprout
from world import NAMES, ROOT, World
from fusion import Fusion, FARMS
from playback import Player
from lab import ENTRIES, PRESETS
from inspector import Inspector
from ui.simulation_panel import AUTO, SimulationPanel, tabs
from ui.compact import CompactUI

NAVY = "#142f30"
PALE = "#b8cfbe"
GOLD = "#ffda7d"
KEYS = {
    pg.K_w: (0, -1),
    pg.K_s: (0, 1),
    pg.K_a: (-1, 0),
    pg.K_d: (1, 0),
    pg.K_UP: (0, -1),
    pg.K_DOWN: (0, 1),
    pg.K_LEFT: (-1, 0),
    pg.K_RIGHT: (1, 0),
}
STATES = ["Tưới nước", "Bón phân", "Giám sát"]
HELP = [
    ("1   2   3   /   Tab", "Chọn robot hoặc nhấn vào thẻ phía trên"),
    ("W A S D   /   ↑ ↓ ← →", "Nhấn để đi một ô, giữ để đi liên tục"),
    ("Cuộn chuột   /   + −", "Phóng to và thu nhỏ bản đồ"),
    ("Giữ chuột phải và kéo", "Di chuyển camera khi đã phóng to"),
    ("F   /   0", "Theo robot / xem toàn bộ bản đồ"),
    ("G   /   C", "Hiện lưới ô cấm / tọa độ (x, y)"),
    ("Rê chuột", "Xem địa hình và chi phí vào ô ở thanh dưới"),
    ("M   /   R   /   F11", "Đổi map / đặt lại / toàn màn hình"),
    ("H   /   Esc", "Đóng hướng dẫn / thoát khi đang chơi"),
]


class App:
    def __init__(self, size=None, *, collection=False):
        pg.display.init()
        pg.font.init()
        pg.display.set_caption("SmartFarm   /   T11    •    Nông trại số")
        w, h = pg.display.get_desktop_sizes()[0]
        self.window = size or (min(1280, w - 50), min(870, h - 90))
        self.screen = pg.display.set_mode(self.window, pg.RESIZABLE)
        self.full = False
        self.index = 0
        # Player điều khiển việc đang chạy. Inspector chỉ trình bày dữ liệu.
        self.player = Player()
        self.auto = None
        self.in_auto = False
        self.inspector = Inspector()
        self.inspect_ai = False
        self.farm = None
        self.map_button = pg.Rect(0, 0, 0, 0)
        self.w = World()
        self.scene = Sprout(self.w) if self.w.theme == "sprout" else Scene(self.w)
        pg.display.set_icon(self.scene.art.sprite("Aqua", 40, 40))
        self.running = True
        self.reset()
        self.mouse = (-1, -1)
        self.buttons = []
        self.layout()
        if collection:
            self.open_farm(0)

    # F1–F3 đọc file JSON tương ứng. Thứ tự FARMS trùng với các phím chức năng.
    def open_farm(self, index):
        self.farm = index % len(FARMS)
        key, title = FARMS[self.farm]
        self.w = World(ROOT / "maps" / (key + ".json"))
        self.scene = Fusion(self.w, self.farm)
        self.reset()
        self.layout()
        pg.display.set_caption("SmartFarm   •   T11   /   " + title)

    # M luân phiên ba nông trại hoặc bộ bản đồ cũ tùy chế độ hiện tại.
    def advance(self, delta=1):
        if self.farm is None:
            self.switch(delta)
        else:
            self.open_farm(self.farm + delta)

    # F4 đưa về bộ nền cũ để so sánh và kiểm thử tương thích.
    def switch(self, delta=1):
        self.farm = None
        pg.display.set_caption("SmartFarm   •   T11   /   Thư viện")
        self.index = (self.index + delta) % len(MAPS)
        self.w = World(ROOT / "maps" / (MAPS[self.index] + ".json"))
        self.scene = Sprout(self.w) if self.w.theme == "sprout" else Scene(self.w)
        self.reset()
        self.notice = TITLES[self.index]
        self.until = 1
        self.layout()

    # Xóa ca, bộ đếm và trạng thái camera. Lựa chọn T, L, V vẫn do Player giữ.
    def reset(self):
        self.player.clear(self.scene if self.farm is not None else None)
        self.w.reset()
        self.active = 0
        self.spent = [0] * len(self.w.bots)
        self.grid = self.coords = self.help = self.drag = False
        self.zoom = 1
        self.focus = True
        self.t = 0
        self.held = []
        if self.w.theme == "sprout":
            self.scene.goal = None
            if hasattr(self.scene, "reset_pose"):
                self.scene.reset_pose()
        self.notice = ""
        self.until = 0

    # Trừ chỗ cho bảng bên phải rồi tính tỉ lệ để không kéo méo bản đồ.
    def layout(self):
        a, b = self.screen.get_size()
        height = max(1, b - 102)
        reserve = self.inspector.reserve(a, height, self.farm is not None and self.inspect_ai)
        self.area = pg.Rect(0, 62, max(1, a - reserve), height)
        self.factor = min(self.area.w / 1280, self.area.h / 768) * self.zoom
        if self.focus:
            x, y = self.w.bots[self.active].xy
            self.camera = [(x + 0.5) * self.w.tile, (y + 0.5) * self.w.tile]
        self.worldrect = pg.Rect(0, 0, round(1280 * self.factor), round(768 * self.factor))
        for i, span in enumerate((1280, 768)):
            half = self.area.size[i] / (2 * self.factor)
            self.camera[i] = (
                span / 2 if half * 2 >= span else min(span - half, max(half, self.camera[i]))
            )
        self.worldrect.topleft = [
            round(self.area.center[i] - self.camera[i] * self.factor) for i in range(2)
        ]

    # Chuyển pixel màn hình về ô bằng phép chia nguyên sau khi trừ vị trí camera.
    def pick(self):
        if self.area.collidepoint(self.mouse) and self.worldrect.collidepoint(self.mouse):
            return tuple(
                (self.mouse[i] - self.worldrect[i]) * n // self.worldrect.size[i]
                for i, n in enumerate((self.w.w, self.w.h))
            )

    # Chọn robot khác sẽ ngắt ca cũ để không dùng nhầm tuyến.
    def select(self, n):
        if self.farm is not None:
            self.player.clear(self.scene)
        self.active = n
        self.focus = True
        self.held.clear()
        self.until = 0

    def walk(self, direction):
        # Chỉ World quyết định bước có hợp lệ hay không.
        why = self.w.step(self.active, direction)
        if why and why != "busy":
            self.notice = "Bị chặn  ·  " + NAMES.get(why, why)
            self.until = self.t + 0.65
        elif not why:
            # Đếm phí đúng một lần khi đặt chỗ ô đích thành công.
            self.spent[self.active] += self.w.cost[self.w.terrain[self.w.bots[self.active].pos]]
            self.until = 0
            self.focus = True

    # Khi bảng trợ giúp mở, vòng tick phải tạm dừng.
    def toggle_help(self):
        self.held.clear()
        self.drag = False
        self.help = not self.help

    # Giới hạn mức thu phóng từ 1x tới 4x.
    def scale(self, d):
        self.zoom = max(1, min(4, self.zoom + d * 0.25))
        if self.zoom == 1:
            self.focus = True

    # Nút chuột và bàn phím đi qua cùng hàm, tránh hai cách xử lý khác nhau.
    def ai_shortcut(self, key):
        if key == "i":
            self.inspect_ai = not self.inspect_ai
            self.layout()
        elif key in ("j", "k"):
            self.player.irrigate(self, FARMS[self.farm][0], "bfs" if key == "j" else "astar")
        elif key == "v":
            self.player.clear(self.scene)
            self.player.profile = "aqua" if self.player.profile == "class" else "class"
            self.notice = (
                "BFS thử đích khi "
                + ("sinh con" if self.player.profile == "class" else "POP")
                + ". Bấm 4 để chạy."
            )
            self.until = self.t + 2
        elif key == "t":
            # Chỉ thay dữ liệu của lần chạy sau. Cây đã phát giữ kết quả cũ.
            self.player.reading = {"dry": "wet", "wet": "rain", "rain": "dry"}[self.player.reading]
            signal = {"dry": "khô", "wet": "đủ ẩm", "rain": "khô rồi mưa"}[self.player.reading]
            self.notice = "Lần đo tới: " + signal + " · 9"
            self.until = self.t + 1.2
        # L thay bảng lợi ích của lần U tới. Không tự động đổi nhánh đang chạy.
        elif key == "l":
            self.player.risk = "safe" if self.player.risk == "base" else "base"
            self.notice = "Bấm U · trái " + ("8, 7" if self.player.risk == "safe" else "8, 2")
            self.until = self.t + 1.5
        elif key in PRESETS:
            self.player.preset(self, FARMS[self.farm][0], key)
        else:
            return False
        return True

    # Tách sự kiện nhấn một lần khỏi trạng thái giữ phím di chuyển.
    def handle(self, e):
        if e.type == pg.QUIT:
            self.running = False
        if e.type == pg.WINDOWFOCUSLOST:
            self.held.clear()
            self.drag = False
        if e.type == pg.KEYUP and e.key in self.held:
            self.held.remove(e.key)
        # Giữ nguyên cả hai phiên khi chuyển tab. F11 vẫn dùng chung cửa sổ.
        if not self.help and (
            (e.type == pg.KEYDOWN and e.key == pg.K_F6)
            or (not self.in_auto and self.screen.get_width() >= 1120
                and e.type == pg.MOUSEBUTTONDOWN and e.button == 1 and AUTO.collidepoint(e.pos))
        ):
            self.held.clear()
            self.drag = False
            if self.auto is None:
                self.auto = SimulationPanel(self.farm or 0)
            self.in_auto = not self.in_auto
            return
        if self.in_auto and not (e.type == pg.KEYDOWN and e.key == pg.K_F11):
            if self.auto.handle(e):
                self.in_auto = False
            return
        if self.help:
            if (
                e.type == pg.KEYDOWN and e.key in (pg.K_ESCAPE, pg.K_h)
            ) or e.type == pg.MOUSEBUTTONDOWN:
                self.toggle_help()
            return
        if e.type == pg.KEYDOWN:
            k = e.key
            if self.farm is not None:
                lab = self.player
                if self.ai_shortcut(pg.key.name(k)):
                    return
                # Mẫu cố định giúp kiểm tra giao diện khi chưa dùng bộ giải.
                if k == pg.K_F5:
                    self.open_farm(self.farm)
                    lab.name = "demo"
                    lab.start(self, FARMS[self.farm][0])
                    return
                if k == pg.K_p:
                    lab.cycle(self.scene)
                    self.notice = "P  •  " + ENTRIES[lab.name] + "   /   Enter"
                    self.until = self.t + 1.3
                    return
                if k in (pg.K_RETURN, pg.K_KP_ENTER):
                    self.until = 0
                    self.inspect_ai = True
                    self.layout()
                    lab.start(self, FARMS[self.farm][0])
                    return
                if k == pg.K_SPACE and lab.active:
                    lab.paused = not lab.paused
                    return
                # Một lần N chỉ phát một nhịp, sau đó vẫn tạm dừng.
                if k == pg.K_n and lab.active:
                    lab.paused = True
                    lab.tick(self, 0, True)
                    return
                if k == pg.K_BACKSPACE or k in KEYS:
                    lab.clear(self.scene)
                    self.until = 0
            if k == pg.K_ESCAPE:
                self.running = False
            elif k in KEYS and k not in self.held:
                self.held.append(k)
                self.walk(KEYS[k])
            elif k == pg.K_TAB:
                self.select((self.active + 1) % 3)
            elif k in (pg.K_1, pg.K_2, pg.K_3):
                self.select(k - pg.K_1)
            elif k == pg.K_b and self.w.theme == "sprout":
                self.w.practice(not self.w.empty)
                self.scene = Sprout(self.w) if self.farm is None else Fusion(self.w, self.farm)
                self.reset()
                self.grid = self.w.empty
            elif k in (pg.K_F1, pg.K_F2, pg.K_F3):
                self.open_farm(k - pg.K_F1)
            elif k == pg.K_F4:
                self.index = 0
                self.switch(0)
            elif k == pg.K_g:
                self.grid = not self.grid
            elif k == pg.K_c:
                self.coords = not self.coords
            elif k in (pg.K_m, pg.K_RIGHTBRACKET, pg.K_LEFTBRACKET):
                self.advance(-1 if k == pg.K_LEFTBRACKET else 1)
            elif k == pg.K_r:
                self.reset()
                self.layout()
            elif k == pg.K_h:
                self.toggle_help()
            elif k == pg.K_f:
                self.focus = True
            elif k == pg.K_0:
                self.zoom = 1
                self.focus = True
            elif k in (pg.K_EQUALS, pg.K_PLUS, pg.K_KP_PLUS):
                self.scale(1)
            elif k in (pg.K_MINUS, pg.K_KP_MINUS):
                self.scale(-1)
            elif k == pg.K_F11:
                if not self.full:
                    self.window = self.screen.get_size()
                self.full = not self.full
                self.screen = pg.display.set_mode(
                    (0, 0) if self.full else self.window,
                    pg.FULLSCREEN if self.full else pg.RESIZABLE,
                )
        if e.type == pg.MOUSEWHEEL:
            self.scale(e.y)
        if e.type == pg.MOUSEBUTTONDOWN:
            self.mouse = e.pos
            if e.button == 3 and self.area.collidepoint(e.pos):
                self.drag = True
            if e.button == 1:
                if self.farm is not None and self.inspector.rect.collidepoint(e.pos):
                    self.ai_shortcut(self.inspector.hit(e.pos))
                    return
                if self.map_button.collidepoint(e.pos):
                    self.advance()
                    return
                for i, button in enumerate(self.buttons):
                    if button.collidepoint(e.pos):
                        if i == 3:
                            self.toggle_help()
                        else:
                            self.select(i)
                        return
                # Click vào luống trong ca tưới tạo việc mới. Click đất đặt cờ và ngắt ca.
                if self.w.theme == "sprout" and self.pick():
                    cell = self.pick()
                    if (
                        self.player.irrigation
                        and self.w.terrain[cell] in self.player.irrigation.moisture
                    ):
                        self.player.request_water(self.w.terrain[cell])
                        return
                    if self.w.walkable(cell):
                        if self.farm is not None:
                            self.player.clear(self.scene)
                        self.scene.goal = None if cell == self.scene.goal else cell
                    else:
                        self.notice = "Ô cấm • Chọn ô bên cạnh"
                        self.until = self.t + 0.75
                    return
                for i, b in enumerate(self.w.bots):
                    if b.pos == self.pick():
                        self.select(i)
        if e.type == pg.MOUSEBUTTONUP and e.button == 3:
            self.drag = False
        if e.type == pg.MOUSEMOTION:
            self.mouse = e.pos
            if self.drag:
                self.focus = False
                for i in range(2):
                    self.camera[i] -= e.rel[i] / self.factor

    # Cập nhật thời gian, chuyển động, bộ phát rồi camera. dt có đơn vị giây.
    def tick(self, dt):
        if self.in_auto:
            self.auto.farm.update(dt)
            return
        if not self.help:
            self.w.tick(dt)
            self.t += dt
            if self.farm is not None:
                self.player.tick(self, dt)
            if self.held:
                self.walk(KEYS[self.held[-1]])
        self.layout()

    # Vẽ một khung hình từ trạng thái đã có. Không gọi solve ở đây.
    def draw(self):
        s = self.screen
        if self.in_auto:
            self.auto.draw(s)
            return
        a, b = s.get_size()
        s.fill("#0b2122")
        cell = self.pick()
        frame = self.scene.draw(self.t, self.active, self.grid, self.coords, cell)
        # Only resample the visible area, even at maximum zoom.
        cut = self.area.clip(self.worldrect)
        if cut.w and cut.h:
            src = pg.Rect(
                int((cut.x - self.worldrect.x) / self.factor),
                int((cut.y - self.worldrect.y) / self.factor),
                ceil(cut.w / self.factor),
                ceil(cut.h / self.factor),
            ).clip(frame.get_rect())
            s.blit(pg.transform.scale(frame.subsurface(src), cut.size), cut)
        self.inspector.draw(self)
        rect(s, NAVY, (0, 0, a, 62))
        rect(s, NAVY, (0, b - 40, a, 40))
        rect(s, "#dda459", (0, 60, a, 2))
        rect(s, "#dda459", (0, b - 40, a, 2))
        wide = a >= 1000
        if a >= 1120:
            tabs(s, False)
            title = FARMS[self.farm][1] if self.farm is not None else TITLES[self.index]
            text(s, "SMARTFARM    /    " + ("Sân trống" if self.w.empty else title),
                 14, 43, 11, GOLD, True)
        elif a >= 720:
            self.scene.art.put(s, "cabbage", 32, 51, 40, 40)
            text(s, "SmartFarm", 60, 9, 20, "#f4f1d2", True)
            text(
                s,
                (
                    (
                        "B   /   SÂN TRỐNG"
                        if self.w.empty
                        else (
                            "F" + str(self.farm + 1) + "   /   " + FARMS[self.farm][1].upper()
                            if self.farm is not None
                            else "B   /   SPROUT"
                        )
                    )
                    if self.w.theme == "sprout"
                    else "M   /   " + TITLES[self.index].upper()
                ),
                61,
                37,
                11,
                "#a9da97",
                True,
            )
        self.buttons = []
        bw = min(146, max(60, (a - (330 if a >= 720 else 78)) // 3))
        start = max(0, (a - 3 * bw) // 2)
        for i, r in enumerate(self.w.bots):
            x = start + bw * i
            on = i == self.active
            box = pg.Rect(x, 8, bw - 6, 46)
            self.buttons.append(box)
            rect(s, "#10232b", box.move(0, 2), border_radius=5)
            rect(
                s,
                ("#235462", "#58402a", "#493754")[i] if on else "#1e4040",
                box,
                border_radius=5,
            )
            rect(s, "#3b5854", box, width=1, border_radius=5)
            if on:
                rect(s, COLORS[i], box, 2, 5)
            if bw >= 107:
                self.scene.art.put(s, r.name, x + 24, 48, 34, 34)
            xx = x + (46 if bw >= 107 else 7)
            text(s, f"{i + 1}  {r.name}", xx, 12, 14, COLORS[i], True)
            text(s, "Ẩn" if self.w.empty and not on else STATES[i], xx, 32, 11, PALE)
        btn = pg.Rect(a - 55, 12, 40, 38)
        self.buttons.append(btn)
        rect(s, "#36534b", btn, border_radius=6)
        text(s, "?", a - 35, 31, 20, GOLD, True, True)
        self.map_button = pg.Rect(0, 0, 0, 0)
        if wide:
            self.map_button = pg.Rect(a - 229, 12, 162, 38)
            rect(s, "#28493e", self.map_button, border_radius=6)
            rect(s, "#607961", self.map_button, 1, 6)
            tag = f"  {self.farm + 1}/3" if self.farm is not None else ""
            text(s, "M   Đổi map" + tag + "  ›", a - 148, 31, 14, GOLD, True, True)
        r = self.w.bots[self.active]
        text(
            s,
            f"{r.name}  ({r.pos[0]}, {r.pos[1]})  •  {r.steps} bước  •  phí {self.spent[self.active]}",
            14,
            b - 29,
            14,
            COLORS[self.active],
            True,
        )
        if cell and a >= 840:
            k = self.w.terrain[cell]
            fee = self.w.cost.get(k)
            detail = ("phí " + str(fee)) if fee else "ô cấm"
            text(s, f"{cell}   {NAMES[k]}   ·   {detail}", 312, b - 29, 13, "#f3edd0")
        if a >= 720:
            tip = (
                "WASD  Di chuyển     G  Lưới     C  Tọa độ     H  Hướng dẫn"
                if wide
                else "H  Hướng dẫn"
            )
            if self.w.theme == "sprout" and wide:
                tip = "F1–F3   Map     B   Sân     G   Lưới     C   Tọa độ     H   Phím"
            if self.farm is not None and wide:
                lab = self.player
                tip = f"I  Bảng AI    P  {ENTRIES[lab.name]}    Enter  Chạy    H  Phím"
                if lab.active:
                    tip = (
                        "Tạm dừng" if lab.paused else "Đang chạy"
                    ) + "   •   Space   /   N  Từng bước"
                elif lab.outcome:
                    tip = (
                        "I  Bảng AI   ·   " + ENTRIES[lab.name]
                        if lab.result.path
                        else lab.outcome[:38]
                    )
            if self.player.irrigation and wide:
                tip = "Backspace  Thoát ca     Space  Dừng    N  Bước"
            if cell and a < 1110:
                tip = "H   Phím"
            text(s, tip, a - (465 if wide and len(tip) > 20 else 193), b - 29, 13, PALE)
            text(s, f"{self.zoom:.2f}×", a - 72, b - 29, 14, GOLD, True)
        if self.until > self.t:
            rect(s, NAVY, (a // 2 - 136, 75, 272, 38), border_radius=8)
            text(s, self.notice, a // 2, 94, 16, GOLD, True, True)
        if self.help:
            shade = pg.Surface((a, b), pg.SRCALPHA)
            shade.fill((9, 23, 28, 158))
            s.blit(shade, (0, 0))
            panel = pg.Surface((648, 524))
            panel.fill(NAVY)
            text(panel, "Điều khiển nông trại", 28, 24, 24, GOLD, True)
            for i, (key, desc) in enumerate(HELP):
                text(panel, key, 28, 85 + i * 38, 14, "#9ae0b2", True)
                text(panel, desc, 244, 85 + i * 38, 15)
            if self.w.theme == "sprout":
                text(
                    panel,
                    "B   Đổi sân     •     Nhấp ô đặt cờ     •     F1–F3   Map     •     F4   Kho cũ",
                    28,
                    419,
                    14,
                    GOLD,
                )
            if self.farm is not None:
                text(
                    panel,
                    "J / K  Tự tưới     I  Bảng AI     4–9 / U  Ca nhanh     P / Enter  Chạy",
                    28,
                    452,
                    14,
                    GOLD,
                )
                text(
                    panel,
                    "Space  Tạm dừng / tiếp tục     N  Từng bước     Backspace  Xóa đường",
                    28,
                    482,
                    14,
                    GOLD,
                )
            rect(panel, "#668a72", panel.get_rect(), 2)
            if a < 670 or b < 540:
                panel = pg.transform.smoothscale_by(panel, min(a / 670, b / 540))
            s.blit(panel, panel.get_rect(center=s.get_rect().center))

    # Vòng chính giới hạn tốc độ khung hình. Đọc sự kiện trước khi cập nhật.
    def run(self):
        clock = pg.time.Clock()
        while self.running:
            dt = clock.tick(60) / 1000
            for event in pg.event.get():
                self.handle(event)
            self.tick(dt if self.in_auto else min(dt, 0.08))
            self.draw()
            pg.display.flip()
        pg.quit()


class SmartFarm(CompactUI, App):
    """Giao diện mặc định, dùng lại bộ điều khiển App."""


if __name__ == "__main__":
    import sys

    if "--classic" in sys.argv:
        game = App(collection=True)
        game.inspect_ai = True
        game.layout()
    else:
        game = SmartFarm()
    game.run()
