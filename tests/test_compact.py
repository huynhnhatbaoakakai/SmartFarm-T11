"""Bấm vào màn hình đã co giãn, kiểm tra tác động trên dữ liệu thật."""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from main import SmartFarm, pg
from ui.farm_style import BOARD, SIZE, label, pen, render, width


class CompactTests(unittest.TestCase):
    def setUp(self):
        self.app = SmartFarm((1366, 768))

    def click(self, key):
        a = self.app
        a.draw()
        x, y = a.hits[key].center if isinstance(key, str) else key
        pos = tuple(
            a.box[i] + round(t * a.box.size[i] / SIZE[i]) for i, t in enumerate((x, y))
        )
        a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))

    def key(self, k):
        self.app.handle(pg.event.Event(pg.KEYDOWN, key=k))

    def test_tabs_preserve_time_and_resources(self):
        a = self.app
        self.assertTrue(a.in_auto)
        self.assertEqual(a.auto.index, 1)
        f = a.auto.farm
        self.click("space")
        a.tick(3.75)
        self.assertEqual(f.manager.now, 15)
        self.click("3")
        self.assertEqual(a.auto.active, 2)
        before = [(u.battery, u.position, u.inventory.copy()) for u in f.units.values()]
        self.click("lab")
        a.tick(1)
        self.key(pg.K_F6)
        self.assertIs(f, a.auto.farm)
        self.assertEqual(f.manager.now, 15)
        self.assertEqual(
            before, [(u.battery, u.position, u.inventory) for u in f.units.values()]
        )

    def test_weather_and_grid(self):
        self.click("maps")
        self.click("f1")
        self.click("g")
        a = self.app.auto
        self.assertTrue(a.grid)
        self.assertEqual(a.index, 0)
        for _ in range(13):
            self.key(pg.K_n)
        self.assertIn(("WATER", "A"), a.farm.manager.live)
        self.click("events")
        self.click("toggle-rain")
        self.assertIn("rain", a.farm.events.enabled)
        self.click("rain")
        self.assertNotIn(("WATER", "A"), a.farm.manager.live)
        self.assertEqual(a.farm.events.weather, "Mưa")
        # Kết quả hiện ở cột nhật ký, không mở hộp nổi che bản đồ.
        self.assertEqual(self.app.menu, "")
        self.app.draw()
        titles = [e.title for e in self.app.timeline.events if e.tick == 13]
        self.assertIn("Hủy việc tưới A", titles)

    def test_flag_real_bfs(self):
        self.click("lab")
        self.click("methods")
        self.click("choose-4")
        self.click((BOARD.x + 4 * 64 + 32, BOARD.y + 5 * 64 + 32))
        a = self.app
        self.assertEqual(a.scene.goal, (4, 5))
        self.click("n")
        self.assertEqual(a.player.shown, [(2, 5)])
        self.click("n")
        self.assertEqual(len(a.player.shown), 2)
        self.assertTrue(any("POP 2" in row for row in a.lab_lines()[1]))
        self.click("space")
        for _ in range(60):
            a.tick(0.08)
        self.assertEqual(a.w.bots[0].pos, (4, 5))

    def test_help_speed_crop(self):
        a = self.app
        self.click("x")
        self.click("space")
        self.click("help")
        a.tick(0.5)
        self.assertEqual(a.auto.farm.manager.now, 0)
        self.click("close")
        a.tick(0.5)
        self.assertEqual(a.auto.farm.manager.now, 4)
        c = next(iter(a.auto.farm.crops.values()))
        x, y = min(c.cells)
        self.click((BOARD.x + 64 * x + 32, BOARD.y + 64 * y + 32))
        self.assertIs(a.auto.selected, c)
        self.click("r")
        self.assertIsNone(a.auto.selected)

    def test_keyboard_and_full_size(self):
        a = SmartFarm((1920, 1080))
        self.app = a
        self.key(pg.K_F6)
        self.key(pg.K_F3)
        for k, fee in [(pg.K_4, 10), (pg.K_5, 6), (pg.K_6, 6)]:
            self.key(k)
            self.assertEqual(a.player.fee, fee)
            self.click("n")
            a.draw()
        for k in ("7", "8", "9", "u", "j", "k"):
            self.key(ord(k))
            self.assertTrue(a.player.active)
            a.draw()

    def test_segment_stops_at_new_work(self):
        """Bật Dừng theo đoạn. Tick dừng và trạng thái phải trùng lần chạy từng nhịp."""
        from simulation.engine import Simulation

        a = self.app
        self.key(pg.K_F1)
        self.click("segment")
        ticks = []
        for speed in (1, 1, 2, 4, 4):
            a.auto.farm.speed = speed
            self.click("space")
            for _ in range(900):
                if a.auto.farm.paused:
                    break
                a.tick(1 / 60)
            self.assertTrue(a.auto.farm.paused)
            self.assertTrue(all(b.progress == 1 for b in a.auto.farm.world.bots))
            ticks.append(a.auto.farm.manager.now)
        self.assertEqual(ticks, [1, 8, 9, 12, 13])
        plain = Simulation("sprout")
        for _ in range(13):
            plain.step()
        self.assertEqual(plain.logs, a.auto.farm.logs)
        self.assertEqual(
            [u.battery for u in plain.units.values()],
            [u.battery for u in a.auto.farm.units.values()],
        )

    def test_segment_survives_slow_frame(self):
        a = self.app
        self.key(pg.K_F1)
        self.key(pg.K_d)
        self.click("space")
        a.tick(5)
        self.assertEqual((a.auto.farm.manager.now, a.auto.farm.paused), (1, True))

    def test_filter_and_reason(self):
        a = self.app
        self.key(pg.K_F1)
        for _ in range(13):
            self.click("n")
        self.click("1")
        self.assertEqual(a.side.who, 0)
        a.draw()
        names = [a.timeline.events[int(k[6:])].who for k in a.hits if k.startswith("event-")]
        self.assertEqual(set(names), {"Aqua"})
        key = next(k for k in a.hits if k.startswith("event-"))
        self.click(key)
        self.assertEqual(a.side.opened, int(key[6:]))
        self.assertTrue(a.timeline.events[a.side.opened].why)
        self.click("who-0")
        self.assertIsNone(a.side.who)
        self.click("raw")
        a.draw()
        self.click("lab")
        self.click("home")
        self.click("r")
        a.draw()
        self.assertIsNone(a.side.opened)

    def test_window_is_drawn_at_native_resolution(self):
        """Khung vẽ trùng cỡ vùng hiện nên không còn bước co giãn cả ảnh."""
        for size in ((1800, 944), (1366, 768), (1920, 1080), (700, 500)):
            a = SmartFarm(size)
            a.draw()
            self.assertEqual(a.canvas.get_size(), a.box.size)
            shown = a.screen.subsurface(a.box)
            self.assertEqual(pg.image.tobytes(shown, "RGB"), pg.image.tobytes(a.canvas, "RGB"))

    def test_text_is_rendered_at_window_scale(self):
        a = SmartFarm((1274, 668))
        a.draw()
        a.canvas.fill("white")
        label(a.canvas, "Nhật ký", 100, 100, 24, "black")
        drawn = pg.mask.from_threshold(a.canvas, "white", (1, 1, 1))
        drawn.invert()
        glyph = render("Nhật ký", round(24 * a.canvas.k), "black")
        self.assertLessEqual(drawn.get_bounding_rects()[0].h, glyph.get_height())
        self.assertAlmostEqual(width("Nhật ký", 24) * pen.scale, glyph.get_width(), delta=1)
