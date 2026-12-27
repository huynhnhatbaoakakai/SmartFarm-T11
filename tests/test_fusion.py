"""Game entry, art, terrain and fixed movement checks. No route planner."""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from main import App, pg
from fusion import FARMS, Fusion
from world import World, ROOT, CROPS, DIRS


class V5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a = App((1280, 870), collection=True)

    def setUp(self):
        self.a.open_farm(0)

    def press(self, key):
        for typ in [pg.KEYDOWN, pg.KEYUP]:
            self.a.handle(pg.event.Event(typ, key=key))
        self.a.tick(0.2)

    def click(self, pt):
        self.a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pt))

    def test_menu(self):
        a = self.a
        a.draw()
        self.click(a.map_button.center)
        self.assertEqual(a.farm, 1)
        for key, idx in [
            (pg.K_m, 2),
            (pg.K_m, 0),
            (pg.K_LEFTBRACKET, 2),
            (pg.K_F2, 1),
            (pg.K_F3, 2),
            (pg.K_F1, 0),
        ]:
            self.press(key)
            self.assertEqual(a.farm, idx)
            self.assertIsInstance(a.scene, Fusion)
            self.assertEqual(a.scene.asset_source, "fusion")
            a.draw()
        self.press(pg.K_F4)
        self.assertEqual(a.w.theme, "classic")
        self.press(pg.K_F1)
        self.assertEqual(a.farm, 0)

    def test_access_to_every_plant_and_station(self):
        for i, (map_id, _) in enumerate(FARMS):
            w = World(ROOT / "maps" / (map_id + ".json"))
            cells = {p for p in w.terrain if w.walkable(p)}
            self.assertEqual(len(cells), [200, 131, 148][i])
            for bot in w.bots:
                free = cells - {r.pos for r in w.bots if bot != r}
                reach = {bot.pos}
                while True:
                    new = reach.union(
                        q for p in reach for q, c in w.neighbors(p) if q in free
                    )
                    if new == reach:
                        break
                    reach = new
                self.assertEqual(free, reach, (map_id, bot))
                for p, k in w.terrain.items():
                    if k in CROPS:
                        self.assertTrue(
                            any(q in reach for q, c in w.neighbors(p)), (map_id, p, bot)
                        )
                for k, *_ in w.objects:
                    self.assertTrue(
                        any(
                            q in reach
                            for p, key in w.terrain.items()
                            if key == k
                            for q, c in w.neighbors(p)
                        ),
                        (map_id, k, bot),
                    )

    def test_practice_coordinates(self):
        a = self.a
        for n in range(3):
            a.open_farm(n)
            for empty in [False, True, False]:
                if empty != a.w.empty:
                    self.press(pg.K_b)
                self.assertEqual(a.w.empty, empty)
                self.assertEqual(
                    sum(a.w.walkable(p) for p in a.w.terrain),
                    240 if empty else [200, 131, 148][n],
                )
                for x, y in a.w.terrain:
                    a.mouse = (x * 64 + 32, y * 64 + 94)
                    self.assertEqual(a.pick(), (x, y))
                a.grid = a.coords = True
                a.draw()
                self.assertEqual(a.scene.base.get_size(), (640, 384))
                self.assertEqual(a.worldrect, pg.Rect(0, 62, 1280, 768))

    def test_bridge_and_water(self):
        a = self.a
        self.press(pg.K_F2)
        self.click((8 * 64 + 32, 5 * 64 + 94))
        self.assertIsNone(a.scene.goal)
        self.click((9 * 64 + 32, 6 * 64 + 94))
        self.assertEqual(a.scene.goal, (9, 6))
        for _ in range(5):
            self.press(pg.K_d)
        self.assertEqual(a.w.bots[0].pos, (8, 6))
        self.press(pg.K_w)
        self.assertEqual(a.w.bots[0].pos, (8, 6))
        for _ in range(4):
            self.press(pg.K_d)
        self.assertEqual((a.w.bots[0].pos, a.spent[0]), ((12, 6), 9))

    def test_fences_and_blocked_cells(self):
        for key, _ in FARMS:
            w = World(ROOT / "maps" / (key + ".json"))
            for p, k in w.terrain.items():
                if not w.walkable(p):
                    continue
                for dx, dy in DIRS:
                    if w.walkable((p[0] + dx, p[1] + dy)):
                        continue
                    w.bots[0].pos = p
                    self.assertIsNotNone(w.step(0, (dx, dy)))
                    self.assertEqual(w.bots[0].pos, p)

    def test_two_orchard_routes(self):
        a = self.a
        self.press(pg.K_F3)
        for moves, cost in [("dddd", 10), ("wdddds", 6)]:
            self.press(pg.K_r)
            for k in moves:
                self.press(ord(k))
            self.assertEqual(a.w.bots[0].pos, (8, 5))
            self.assertEqual(a.w.bots[0].steps, len(moves))
            self.assertEqual(a.spent, [cost, 0, 0])
        self.press(pg.K_F1)
        self.assertEqual(a.spent, [0, 0, 0])

    def test_movement_zoom_and_flags(self):
        a = self.a
        for n in range(3):
            a.open_farm(n)
            self.press(pg.K_3)
            self.press(pg.K_EQUALS)
            # Near the map edge the camera stops before the robot reaches screen centre.
            x, y = a.w.bots[2].pos
            self.assertEqual(a.zoom, 1.25)
            a.mouse = (a.worldrect.left + 80 * x + 40, a.worldrect.top + 80 * y + 40)
            self.assertTrue(a.area.collidepoint(a.mouse))
            self.assertEqual(a.pick(), a.w.bots[2].pos)
            self.click(a.mouse)
            self.assertEqual(a.scene.goal, a.pick())
            self.press(pg.K_r)
            self.assertIsNone(a.scene.goal)
            self.assertEqual(a.zoom, 1)
            a.draw()
