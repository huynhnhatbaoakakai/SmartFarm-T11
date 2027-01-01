"""Bảng bên phải bản đồ. Nông trại hiện dòng thời gian, Phòng AI hiện lời giải."""

import pygame as pg
from ui.farm_style import (
    ACCENTS, GREEN, INK, LINE, MUTED, NAMES_BOT, SIDE, WASH, WHITE, card, label, wrap,
)

RED = "#a83226"
DOT = {"hủy": RED, "hoãn": RED, "biến cố": "#3b6fb5"}
INNER = SIDE.w - 28


class SidePanel:
    """Giữ bộ lọc, vị trí cuộn và sự kiện đang mở. Không giữ dữ liệu mô phỏng."""

    def __init__(self):
        self.who = None  # None là cả đội, 0–2 là một robot.
        self.raw = False
        self.scroll = 0
        self.limit = 0
        self.opened = None

    def reset(self):
        self.scroll = 0
        self.opened = None

    def wheel(self, y):
        self.scroll = max(0, min(self.limit, self.scroll - y * 40))

    def rows(self, s, top, rows, hits):
        """Vẽ danh sách dòng cuộn được. Mỗi dòng gồm chiều cao, hàm vẽ và mã nhấp."""
        area = pg.Rect(SIDE.x + 4, top, SIDE.w - 8, SIDE.bottom - 8 - top)
        total = sum(row[0] for row in rows)
        self.limit = max(0, total - area.h)
        self.scroll = min(self.scroll, self.limit)
        old = s.get_clip()
        s.set_clip(area)
        y = top - self.scroll
        for height, paint, key in rows:
            box = pg.Rect(area.x, y, area.w, height)
            if box.colliderect(area):
                paint(box)
                if key:
                    hits[key] = box.clip(area)
            y += height
        s.set_clip(old)
        if self.limit:
            size = max(36, area.h * area.h // total)
            at = area.y + (area.h - size) * self.scroll // self.limit
            pg.draw.rect(s, LINE, (SIDE.right - 9, at, 5, size), border_radius=3)

    def draw_farm(self, ui):
        s, f, hits = ui.canvas, ui.auto.farm, ui.hits
        events = ui.timeline.update(f)
        card(s, SIDE)
        hits["side"] = SIDE
        label(s, "Nhật ký", SIDE.x + 14, SIDE.y + 27, 22, GREEN)
        ui.button("raw", (SIDE.right - 108, SIDE.y + 10, 96, 34), "Log gốc", on=self.raw, size=15)
        wide = (SIDE.w - 24) // 4
        for i, name in enumerate(("Cả đội",) + NAMES_BOT):
            r = pg.Rect(SIDE.x + 12 + i * wide, SIDE.y + 52, wide - 5, 33)
            on = self.who == (i - 1 if i else None)
            fill, edge, fg = ACCENTS[i - 1] if i else (WASH, GREEN, GREEN)
            card(s, r, fill if on else WHITE, edge if on else LINE, 9, False)
            label(s, name, *r.center, 15, fg if on else MUTED, True)
            hits["who-" + str(i)] = r
        waiting = [j for j in f.manager.live.values() if not j.assigned_robot]
        top = SIDE.y + 98
        note = ui.waiting_text(waiting)
        for line in wrap(note, 14, INNER)[:2]:
            label(s, line, SIDE.x + 14, top + 6, 14, MUTED)
            top += 19
        top = self.detail(ui, top + 2)
        pg.draw.line(s, LINE, (SIDE.x + 14, top), (SIDE.right - 14, top), 2)
        rows = self.raw_rows(s, f) if self.raw else self.event_rows(s, f, events)
        self.rows(s, top + 4, rows, hits)

    def detail(self, ui, top):
        """Chi tiết luống đang chọn. Thay cho hộp nổi từng che bản đồ."""
        lines = ui.crop_lines()
        if not lines:
            return top + 6
        s = ui.canvas
        body = [t for line in lines[1:] for t in wrap(line, 15, INNER - 20)]
        r = pg.Rect(SIDE.x + 12, top + 4, SIDE.w - 24, 40 + 21 * len(body))
        card(s, r, "#fff7d6", "#d8b04a", 10, False)
        label(s, lines[0], r.x + 12, r.y + 19, 17, INK)
        for i, line in enumerate(body):
            label(s, line, r.x + 12, r.y + 43 + 21 * i, 15, INK)
        ui.button("close", (r.right - 36, r.y + 5, 30, 27), "×", size=15)
        return r.bottom + 10

    def event_rows(self, s, f, events):
        """Tick mới nhất ở trên. Trong một tick, đọc từ trên xuống theo thứ tự xảy ra."""
        name = None if self.who is None else NAMES_BOT[self.who]
        # Việc chung như mưa vẫn hiện khi lọc, vì nó ảnh hưởng tới mọi robot.
        shown = [
            (i, e) for i, e in enumerate(events)
            if name is None or e.who == name or (not e.who and e.kind == "biến cố")
        ]
        rows = []
        for tick in sorted({e.tick for _, e in shown}, reverse=True):
            now = tick == f.manager.now

            def head(box, tick=tick, now=now):
                r = pg.Rect(box.x + 8, box.y + 7, box.w - 16, 24)
                pg.draw.rect(s, GREEN if now else WASH, r, border_radius=7)
                label(s, f"Tick {tick}" + ("  ·  vừa xảy ra" if now else ""),
                      r.x + 10, r.centery, 14, WHITE if now else MUTED)

            rows.append((36, head, None))
            rows += [self.event_row(s, i, e) for i, e in shown if e.tick == tick]
        if not rows:
            rows.append((40, lambda box: label(s, "Chưa có sự kiện nào.", box.x + 12, box.centery, 15, MUTED), None))
        return rows

    def event_row(self, s, i, e):
        color = ACCENTS[NAMES_BOT.index(e.who)][2] if e.who in NAMES_BOT else MUTED
        fg = DOT.get(e.kind, color)
        title = wrap(e.title, 16, INNER - 24)
        opened = self.opened == i
        why = [t for w in e.why for t in wrap(w, 14, INNER - 34)] if opened else []
        height = 8 + 21 * len(title) + (19 * len(why) + 10 if why else 0)

        def paint(box):
            pg.draw.circle(s, fg, (box.x + 17, box.y + 15), 6)
            if e.who and e.kind in DOT:
                pg.draw.circle(s, color, (box.x + 17, box.y + 15), 6, 2)
            for k, line in enumerate(title):
                label(s, line, box.x + 31, box.y + 15 + 21 * k, 16, fg)
            if why:
                y = box.y + 8 + 21 * len(title)
                r = pg.Rect(box.x + 28, y, box.w - 42, 19 * len(why) + 6)
                pg.draw.rect(s, WASH, r, border_radius=7)
                for k, line in enumerate(why):
                    label(s, line, r.x + 7, r.y + 12 + 19 * k, 14, INK)

        return height, paint, f"event-{i}" if e.why else None

    def raw_rows(self, s, f):
        """Nguyên văn log để đối chiếu thuật toán. Tick mới ở trên, trong tick giữ đúng thứ tự."""
        name = None if self.who is None else NAMES_BOT[self.who]
        groups = {}
        for entry in f.logs[-600:]:
            if not name or name in entry:
                groups.setdefault(entry[:4], []).append(entry)
        rows = []
        for tick in reversed(groups):
            for entry in groups[tick]:
                lines = wrap(entry, 13, INNER)
                color = GREEN if "[CSP]" in entry else INK

                def paint(box, lines=lines, color=color):
                    for k, line in enumerate(lines):
                        label(s, line, box.x + 10, box.y + 10 + 17 * k, 13, color)

                rows.append((17 * len(lines) + 5, paint, None))

            def gap(box):
                pg.draw.line(s, LINE, (box.x + 10, box.centery), (box.right - 14, box.centery), 2)

            rows.append((12, gap, None))
        return rows

    def draw_lab(self, ui, title, lines):
        s = ui.canvas
        card(s, SIDE)
        ui.hits["side"] = SIDE
        label(s, "Giải thích", SIDE.x + 14, SIDE.y + 27, 22, GREEN)
        label(s, title, SIDE.x + 14, SIDE.y + 54, 16, MUTED, limit=INNER)
        pg.draw.line(s, LINE, (SIDE.x + 14, SIDE.y + 72), (SIDE.right - 14, SIDE.y + 72), 2)
        rows = []
        for i, line in enumerate(lines):
            parts = wrap(line, 16, INNER)

            def paint(box, parts=parts, color=GREEN if not i else INK):
                for k, part in enumerate(parts):
                    label(s, part, box.x + 10, box.y + 14 + 22 * k, 16, color)

            rows.append((22 * len(parts) + 10, paint, None))
        self.rows(s, SIDE.y + 78, rows, ui.hits)
