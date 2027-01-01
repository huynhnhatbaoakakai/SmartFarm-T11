"""Nhấn phím và chuột qua chính App, cả hai kích thước trình chiếu."""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from main import App, pg
from ui.simulation_panel import AUTO, MAP, SIZE


class AutoUI(unittest.TestCase):
    def test_two_resolutions(self):
        for size in ((1366, 768), (1920, 1080)):
            with self.subTest(size=size):
                app = App(size, collection=True)

                def key(code):
                    app.handle(pg.event.Event(pg.KEYDOWN, key=code))

                def click(pos):
                    if app.in_auto:
                        box = app.auto.box
                        pos = tuple(box[i] + round(pos[i] * box.size[i] / SIZE[i]) for i in range(2))
                    app.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))

                app.scene.goal = (6, 5)
                app.draw()
                click(AUTO.center)
                app.draw()
                panel = app.auto
                f = panel.farm
                for area in panel.controls.values():
                    self.assertFalse(area.colliderect(MAP))
                    self.assertTrue(panel.canvas.get_rect().contains(area))
                click(panel.controls["space"].center)
                app.tick(3.75)
                key(pg.K_SPACE)
                app.tick(5)
                self.assertEqual(f.manager.now, 15)
                before = f.units["Aqua"].battery
                key(pg.K_3)
                self.assertEqual(panel.active, 2)
                click((MAP.x + 225, MAP.y + 175))
                self.assertEqual(panel.selected.id, "A")
                key(pg.K_F6)
                self.assertFalse(app.in_auto)
                self.assertEqual(app.scene.goal, (6, 5))
                app.tick(.5)
                key(pg.K_F6)
                self.assertIs(panel.farm, f)
                self.assertEqual(f.units["Aqua"].battery, before)
                key(pg.K_n)
                self.assertEqual(f.manager.now, 16)
                click(panel.controls["rain"].center)
                self.assertEqual(f.events.weather, "Mưa")
                click(panel.controls["i"].center)
                self.assertTrue(panel.decisions)
                app.draw()
                click(panel.controls["2"].center)
                self.assertFalse(panel.decisions)
                self.assertEqual(panel.active, 1)
                click(panel.controls["i"].center)
                click((MAP.x + 225, MAP.y + 175))
                self.assertFalse(panel.decisions)
                self.assertEqual(panel.selected.id, "A")
                key(pg.K_r)
                self.assertEqual(panel.farm.manager.now, 0)
                for code in (pg.K_F2, pg.K_F3):
                    key(code)
                    key(pg.K_n)
                    app.draw()
                    self.assertEqual(panel.farm.manager.now, 1)
                key(pg.K_ESCAPE)
                self.assertFalse(app.in_auto)
                app.draw()
