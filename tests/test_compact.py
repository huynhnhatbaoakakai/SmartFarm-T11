"""Bấm vào màn hình đã co giãn, kiểm tra tác động trên dữ liệu thật."""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from main import SmartFarm, pg
from ui.farm_style import BOARD, SIZE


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
        self.assertEqual(self.app.menu, "log")
        self.app.draw()

    def test_flag_real_bfs(self):
        self.click("lab")
        self.click("methods")
        self.click("choose-4")
        self.click((BOARD.x + 4 * 64 + 32, BOARD.y + 5 * 64 + 32))
        a = self.app
        self.assertEqual(a.scene.goal, (4, 5))
        self.click("n")
        self.assertEqual(a.player.shown, [(2, 5)])
        self.click("log")
        self.click("n")
        self.assertEqual(len(a.player.shown), 2)
        self.assertEqual(a.menu, "log")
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
            self.click("log")
            self.click("n")
            a.draw()
        for k in ("7", "8", "9", "u", "j", "k"):
            self.key(ord(k))
            self.assertTrue(a.player.active)
            self.click("log")
            a.draw()
