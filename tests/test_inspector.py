"""Kiểm tra cả tuyến qua bàn phím / chuột → bộ giải → phát lại → World.step."""

import os
import unittest
from contextlib import redirect_stdout
from io import StringIO

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from main import App, pg
from lab import PRESETS


class InspectorFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = App((1200, 760), collection=True)

    def setUp(self):
        self.app.open_farm(0)
        self.app.inspect_ai = True
        self.app.player.name = "demo"
        self.app.player.reading = "dry"
        self.app.player.profile = "class"
        self.app.layout()

    def key(self, value):
        k = ord(value) if isinstance(value, str) else value
        for e in (pg.KEYDOWN, pg.KEYUP):
            with redirect_stdout(StringIO()):
                self.app.handle(pg.event.Event(e, key=k))

    def click(self, pos):
        with redirect_stdout(StringIO()):
            self.app.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))

    def test_replay_all_seven_on_three_maps(self):
        a = self.app
        for i in range(3):
            a.open_farm(i)
            for key, (name, robot) in PRESETS.items():
                with self.subTest(map=i, name=name):
                    self.key(key)
                    bot = a.w.bots[a.active]
                    self.assertEqual((a.player.name, bot.name), (name, robot))
                    self.assertTrue(a.player.result.path)
                    for _ in range(600):
                        a.tick(0.1)
                        if not a.player.active:
                            break
                    self.assertFalse(a.player.active)
                    r = a.player.result
                    self.assertEqual(a.player.completed, len(r.stops))
                    self.assertEqual(bot.pos, r.path[-1])
                    self.assertEqual(bot.steps, len(r.path) - 1)
                    self.assertEqual(a.spent[a.active], a.player.fee)
                    self.assertEqual(a.scene.trace, r.visited)
                    a.draw()

    def test_click_pause_step_and_clear(self):
        a = self.app
        a.draw()
        self.click(a.inspector.buttons["4"].center)
        self.key(pg.K_SPACE)
        a.tick(0.25)
        self.assertFalse(a.player.shown)
        self.key("n")
        self.assertEqual(a.scene.trace, ((2, 5),))
        self.assertEqual(a.player.prices["astar"], (4, 4, 5))
        self.key(pg.K_BACKSPACE)
        self.assertFalse(a.player.result.path)
        self.assertFalse(a.scene.checkpoints)
        self.assertFalse(a.player.prices)

    def test_inspector_keeps_map_click_coordinates(self):
        a = self.app
        for _ in range(2):
            self.key("i")
            a.draw()
            pos = (
                a.worldrect.left + int(6.5 * a.worldrect.w / 20),
                a.worldrect.top + int(5.5 * a.worldrect.h / 12),
            )
            self.click(pos)
            self.assertEqual(a.scene.goal, (6, 5))
            self.click(pos)
            self.assertIsNone(a.scene.goal)

    def test_change_branch(self):
        self.key("9")
        self.assertEqual(len(self.app.player.result.stops), 4)
        self.key("t")
        self.key("9")
        self.assertEqual(len(self.app.player.result.stops), 1)
        self.assertIn("đủ ẩm", self.app.player.result.note)

    def test_keyboard_custom_goal_and_interruption(self):
        a = self.app
        a.scene.goal = (4, 5)
        self.key("p")
        self.key(pg.K_RETURN)
        self.assertEqual(len(a.player.result.visited), 2)
        self.key("d")
        self.assertFalse(a.player.active)
        self.assertEqual(a.w.bots[0].pos, (3, 5))

    def test_lab_aqua_button(self):
        a = self.app
        a.draw()
        self.key("4")
        r = a.player.result
        self.click(a.inspector.buttons["v"].center)
        self.assertEqual(a.player.profile, "aqua")
        self.key("4")
        self.assertEqual(r.path, a.player.result.path)
        self.assertLess(len(r.visited), len(a.player.result.visited))
        self.assertEqual(len(a.player.result.visited), 24)

    def test_tiny_window(self):
        a = self.app
        try:
            a.screen = pg.display.set_mode((720, 460))
            self.key("8")
            a.tick(0.04)
            a.draw()
            self.assertTrue(a.area.right <= a.inspector.rect.left)
            self.assertTrue(a.inspector.rect.contains(a.inspector.buttons["8"]))
        finally:
            a.screen = pg.display.set_mode((1200, 760))
            a.layout()
