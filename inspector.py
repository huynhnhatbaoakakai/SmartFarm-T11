"""Bảng ghi chú của người học. Chỉ đọc kết quả, không tự tìm đường."""

import pygame as pg
from lab import ENTRIES, PRESETS
from scenery import text, font
from algorithms.irrigation import BEDS, DRY, TANK
from world import NAMES

BG, CARD, LINE = "#102628", "#1c3939", "#355650"
FG, MUTED, GOLD, MINT = "#fffae6", "#bed6cb", "#ffda7d", "#86e6c1"
W, H = 332, 680


# Chỉ rút gọn Q trên màn hình. Xem đầy đủ trong lab.py --trace.
def compact(cells, limit=4):
    labels = [f"({x},{y})" for x, y in cells[:limit]]
    if len(cells) > limit:
        labels.append(f"+{len(cells) - limit}")
    return "  ".join(labels) or "—"


# Đo chiều rộng bằng font thật để ngắt dòng tiếng Việt.
def wrap(surface, message, y, *, size=13, color=FG):
    for paragraph in message.splitlines():
        row = ""
        for word in paragraph.split():
            candidate = (row + " " + word).strip()
            if row and font(size).size(candidate)[0] > W - 44:
                text(surface, row, 20, y, size, color)
                row = word
                y += 18
            else:
                row = candidate
        text(surface, row, 20, y, size, color)
        y += 18
    return y


class Inspector:
    def __init__(self):
        # Lưu vùng nhấp. Mỗi nút dùng cùng phím với đường xử lý trong main.
        self.buttons = {}
        self.rect = pg.Rect(0, 0, 0, 0)

    # Đảm bảo bảng và bản đồ không dùng chung vùng nhận click.
    def reserve(self, a, height, visible):
        # Co đồng đều bảng bên phải để bản đồ và phép đổi tọa độ chuột khớp nhau.
        scale = min(1, height / H, a * 0.41 / W)
        width = max(1, round(scale * W)) if visible else 0
        self.rect = pg.Rect(a - width, 62, width, height)
        return width

    # Trả phím tương ứng nút ở tọa độ chuột.
    def hit(self, pos):
        if self.rect.collidepoint(pos):
            return next((k for k, r in self.buttons.items() if r.collidepoint(pos)), None)

    # Dựng bảng ở độ phân giải cố định rồi co theo kích thước cửa sổ.
    def draw(self, app):
        if not self.rect.width:
            return
        surface = pg.Surface((W, H))
        surface.fill(BG)
        lab = app.player
        result = lab.result
        text(surface, "Phòng AI", 18, 12, 21, FG, True)
        text(surface, "I   Ẩn bảng", 233, 19, 12, MUTED, True)

        local = {"i": pg.Rect(226, 7, 102, 38)}
        local["v"] = pg.Rect(121, 7, 103, 38)
        text(
            surface,
            "V   " + ("Lab" if lab.profile == "class" else "Sổ Aqua"),
            132,
            19,
            12,
            MINT,
            True,
        )
        if lab.irrigation:
            self.water_view(surface, lab)
        else:
            self.lab_view(surface, lab, result, app, local)

        for i, key in enumerate(("j", "k")):
            r = pg.Rect(16 + 153 * i, 588, 147, 34)
            local[key] = r
            active = lab.irrigation and lab.name == ("bfs", "astar")[i]
            pg.draw.rect(surface, "#255466" if active else "#163d4c", r, 0, 6)
            pg.draw.rect(surface, "#96e5ff" if active else "#3d839e", r, 1, 6)
            text(surface, key.upper(), r.x + 9, r.y + 9, 12, GOLD, True)
            text(surface, ("Tự tưới BFS", "Tự tưới A*")[i], r.x + 29, r.y + 8, 13, "#b6eeff", True)
        pg.draw.line(surface, LINE, (16, 635), (316, 635))
        state = (
            "Đã dừng"
            if lab.failure
            else "Tạm dừng"
            if lab.paused
            else "Đang chạy"
            if lab.active
            else "Đã xong"
            if result.path
            else "Sẵn sàng"
        )
        text(surface, state, 18, 649, 13, GOLD, True)
        text(surface, "Space  Dừng   ·   N  Tiếp 1", 139, 650, 12, MUTED)
        pg.draw.rect(app.screen, BG, self.rect)
        width = self.rect.width
        height = max(1, round(width * H / W))
        top = self.rect.top + max(0, (self.rect.height - height) // 2)
        app.screen.blit(pg.transform.smoothscale(surface, (width, height)), (self.rect.x, top))
        self.buttons = {
            k: pg.Rect(
                self.rect.x + round(r.x * width / W),
                top + round(r.y * height / H),
                round(r.w * width / W),
                round(r.h * height / H),
            )
            for k, r in local.items()
        }

    # Màu hàng biểu thị mốc đã xong, mốc tiếp theo và các việc còn chờ.
    def lab_view(self, surface, lab, result, app, local):
        text(
            surface,
            "CHẠY TỪ ĐẦU    /    " + ("L  Trái (8, 7)" if lab.risk == "safe" else "L  Trái (8, 2)"),
            18,
            48,
            11,
            GOLD,
            True,
        )
        local["l"] = pg.Rect(145, 42, 165, 25)
        for i, (key, (name, _)) in enumerate(PRESETS.items()):
            r = pg.Rect(16 + (i % 2) * 153, 70 + (i // 2) * 36, 147, 30)
            local[key] = r
            selected = lab.name == name
            hover = self.buttons.get(key, pg.Rect(0, 0, 0, 0)).collidepoint(app.mouse)
            pg.draw.rect(surface, "#32594c" if selected or hover else CARD, r, 0, 5)
            pg.draw.rect(surface, MINT if selected else LINE, r, 1, 5)
            text(surface, key.upper(), r.x + 9, r.y + 7, 12, GOLD, True)
            text(surface, ENTRIES[name], r.x + 30, r.y + 7, 13, FG, True)
        r = pg.Rect(169, 178, 147, 30)
        local["t"] = r
        pg.draw.rect(surface, CARD, r, 0, 5)
        text(
            surface,
            "T   " + {"dry": "Khô", "wet": "Đủ ẩm", "rain": "Khô rồi mưa"}[lab.reading],
            178,
            185,
            13,
            MINT,
            True,
        )

        pg.draw.line(surface, LINE, (16, 222), (316, 222))
        text(
            surface,
            app.w.bots[app.active].name + "  /  " + ENTRIES[lab.name],
            18,
            234,
            17,
            FG,
            True,
        )
        if result.path:
            for i, (label, v) in enumerate(
                [
                    ("BƯỚC", len(result.path) - 1),
                    ("PHÍ", lab.fee),
                    ("POP", len(result.visited) if lab.prices else "—"),
                ]
            ):
                px = 17 + i * 102
                pg.draw.rect(surface, CARD, (px, 264, 95, 51), 0, 5)
                text(surface, label, px + 10, 269, 10, MUTED, True)
                text(surface, v, px + 10, 284, 18, GOLD, True)

        if lab.prices and result.frames:
            self.search(surface, lab)
        elif result.stops:
            text(surface, "CÁC ĐIỂM GHÉ", 19, 333, 11, MINT, True)
            for i, stop in enumerate(result.stops):
                x, y = result.path[stop.index]
                color = MINT if i < lab.completed else GOLD if i == lab.completed else MUTED
                text(surface, f"{i + 1}   {stop.action}  ({x},{y})", 20, 357 + i * 22, 13, color)
            # Tách kế hoạch khỏi số liệu đã thực hiện. Xanh là mốc đã xác nhận.
            pg.draw.rect(surface, CARD, (16, 469, 300, 43), 0, 5)
            wrap(surface, lab.failure or lab.role.summary(), 473, size=12, color=GOLD)
            wrap(surface, result.note, 517, size=12, color=MUTED)
        elif lab.outcome:
            wrap(surface, result.note or lab.outcome, 332 if result.path else 273)
        else:
            wrap(
                surface,
                "4 / 5 / 6   Aqua tìm đường\n7 / 8   Terra sắp lịch bón phân\n9 / U   Scout đo ẩm và chọn lối",
                278,
            )
            text(surface, "THỬ TRÊN Ô BẠN CHỌN", 18, 368, 11, MINT, True)
            wrap(
                surface,
                "Chọn robot 1–3, nhấp ô đi được. Nhấn P chọn thuật toán, Enter chạy.\n\nL rồi U đổi điểm Minimax. T rồi 9 đổi kết quả đo. J / K tự tưới cả bốn luống.",
                394,
            )

    # Lấy độ ẩm, chi phí đã trừ và nước còn lại trực tiếp từ phiên.
    def water_view(self, s, lab):
        session = lab.irrigation
        leg = session.leg
        sky = "#87dbff"
        text(s, "AQUA    /    TỰ TƯỚI    •    " + ENTRIES[session.method], 18, 52, 12, sky, True)
        text(s, lab.outcome if not lab.failure else "Đã dừng", 18, 76, 20, FG, True)
        if lab.failure:
            wrap(s, lab.failure, 105, size=12, color=GOLD)
        elif leg:
            text(
                s,
                f"Đích {leg.result.path[-1]}    •    {session.index}/{len(leg.result.path) - 1} bước    •    phí {leg.fee}",
                18,
                107,
                13,
                MUTED,
            )
            detail = (
                "Pin thấp, về trạm sạc"
                if leg.site == "charger"
                else f"Giữ {leg.reserve} pin cho đường về trạm sạc"
            )
            text(s, detail, 18, 129, 12, GOLD)
        else:
            text(
                s,
                "Nhấp vào luống đã tưới để báo khô lại."
                if not lab.active
                else "Đang kiểm tra các yêu cầu tiếp theo…",
                18,
                112,
                12,
                MUTED,
            )

        for i, (label, v, total, col) in enumerate(
            [
                ("PIN", session.battery, session.capacity, MINT if session.battery > 12 else GOLD),
                ("NƯỚC", session.water, TANK, sky),
            ]
        ):
            x = 16 + i * 154
            pg.draw.rect(s, CARD, (x, 160, 146, 60), 0, 6)
            text(s, label, x + 10, 172, 11, MUTED, True)
            text(s, f"{v} / {total}", x + 75, 169, 14, FG, True)
            pg.draw.rect(s, BG, (x + 10, 198, 126, 9), 0, 3)
            if v:
                pg.draw.rect(s, col, (x + 10, 198, round(126 * v / total), 9), 0, 3)

        text(s, "ĐỘ ẨM TỪNG LUỐNG", 18, 239, 11, MINT, True)
        text(s, f"{4 - len(session.pending)} / 4 đủ ẩm", 222, 238, 12, FG, True)
        for i, (kind, (letter, _, units)) in enumerate(BEDS.items()):
            y = 265 + 33 * i
            v = session.moisture[kind]
            col = GOLD if v < DRY else MINT
            if leg and leg.site == kind:
                pg.draw.rect(s, CARD, (15, y - 5, 301, 28), 0, 4)
            text(s, letter, 20, y, 13, col, True)
            text(s, NAMES[kind], 41, y, 13, FG)
            pg.draw.rect(s, LINE, (121, y + 5, 66, 7), 0, 2)
            pg.draw.rect(s, col, (121, y + 5, max(1, round(66 * v / 100)), 7), 0, 2)
            text(s, f"{v}%", 197, y, 12, col, True)
            text(s, f"Cần {units}" if v < DRY else "Đã tưới", 253, y, 12, MUTED)
        pg.draw.line(s, LINE, (16, 402), (316, 402))
        for i, (label, val) in enumerate(
            [
                ("BƯỚC", session.steps),
                ("TỔNG PHÍ", session.spent),
                ("ĐÃ DÙNG", str(session.used) + " nước"),
            ]
        ):
            x = 18 + i * 103
            text(s, label, x, 417, 10, MUTED, True)
            text(s, val, x, 433, 17, FG, True)
        text(
            s,
            f"{session.plants} cây đã tưới  •  Nạp {session.refills} lần  •  Sạc {session.charges} lần",
            18,
            464,
            13,
            sky,
        )
        if lab.irrigation_stats:
            text(s, "CẢ CA", 18, 496, 11, MINT, True)
            for i, header in enumerate(("Bước", "Phí", "Lần sạc")):
                text(s, header, 125 + i * 64, 496, 11, MUTED, True)
            for i, method in enumerate(("bfs", "astar")):
                col = GOLD if method == session.method else FG
                y = 517 + i * 21
                text(s, ENTRIES[method], 18, y, 13, col, True)
                for j, v in enumerate(lab.irrigation_stats[method]):
                    text(s, v, 133 + j * 64, y, 13, col, True)
            text(s, "J / K  Chạy lại từ đầu    ·    Backspace  Thoát", 18, 566, 11, GOLD)
            return
        text(s, "CHẶNG VỪA XONG", 18, 496, 11, MINT, True)
        if not session.log:
            text(s, "Ưu tiên luống khô nhất dưới 50%.", 18, 520, 13, MUTED)
        for i, (done, _, _) in enumerate(session.log[-2:]):
            text(s, done.label, 18, 518 + 22 * i, 13, FG)
            text(
                s,
                f"{len(done.result.path) - 1} bước   •   phí {done.fee}",
                177,
                518 + 22 * i,
                12,
                MUTED,
            )
        text(s, "J / K  Chạy lại từ đầu    ·    Backspace  Thoát", 18, 566, 11, GOLD)

    # Đọc đúng Frame của lượt vừa phát để bảng không lộ trước bước sau.
    def search(self, s, lab):
        text(s, "CÙNG ĐẦU VÀ ĐÍCH", 19, 328, 11, MINT, True)
        for i, title in enumerate(("Bước", "Phí", "POP")):
            text(s, title, 164 + i * 54, 328, 11, MUTED, True)
        for i, (key, values) in enumerate(lab.prices.items()):
            color = GOLD if key == lab.name else FG
            text(s, ENTRIES[key], 19, 349 + 20 * i, 13, color, True)
            for j, value in enumerate(values):
                text(s, value, 169 + j * 54, 349 + 20 * i, 13, color, True)
        frames = lab.result.frames
        if lab.shown:
            n = len(lab.shown)
            f = frames[n - 1]
            score = f"Tầng {f.g}" if lab.name == "bfs" else f"g {f.g}   h {f.h}   f {f.g + f.h}"
            text(s, f"POP {n}   {f.cell}     {score}", 19, 419, 13, MINT, True)
            text(s, "Thêm   " + compact(f.added), 19, 442, 12, FG)
            text(s, "Q   " + compact(f.frontier), 19, 464, 12, FG)
        else:
            text(s, "Chờ lượt POP đầu tiên", 19, 419, 13, MINT, True)
        wrap(s, lab.result.note, 495, color=MUTED)
        text(s, "Chấm xanh   Duyệt     /     Vàng   Đường đi", 19, 558, 12, GOLD)
