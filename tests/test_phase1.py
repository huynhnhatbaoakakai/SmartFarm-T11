import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest

from main import App, pg
from world import CROPS, DIRS, World


class MapTests(unittest.TestCase):
    def setUp(self):
        self.w = World()

    def test_spawn(self):
        self.assertEqual(len(self.w.terrain), 240 if self.w.theme == "sprout" else 960)
        self.assertEqual(len({b.pos for b in self.w.bots}), 3)
        for b in self.w.bots:
            self.assertTrue(self.w.walkable(b.pos))

    def test_connectivity(self):
        # Test only, no pathfinding code in the game.
        w = self.w
        cells = {p for p in w.terrain if w.walkable(p)}
        seen = {w.bots[0].pos}
        while True:
            new = seen.union(q for p in seen for q, c in w.neighbors(p))
            if new == seen:
                break
            seen = new
        self.assertEqual(len(cells - seen), 0, sorted(cells - seen))
        for kind in (*CROPS, "barn", "tower", "glass", "charger"):
            self.assertTrue(
                any(
                    q in seen
                    for p, k in w.terrain.items()
                    if k == kind
                    for q, c in w.neighbors(p)
                )
            )

    def test_blocking_and_cost(self):
        w = self.w
        if w.theme != "sprout":
            self.assertEqual(w.cost["mud"], 3)
        for p in w.terrain:
            if not w.walkable(p):
                continue
            for dx, dy in DIRS:
                q = (p[0] + dx, p[1] + dy)
                if w.walkable(q):
                    continue
                w.bots[0].pos = p
                self.assertIsNotNone(w.step(0, (dx, dy)))
                self.assertEqual(w.bots[0].pos, p)
        self.assertFalse(w.walkable((-1, 2)))

    def test_cross_bridge_and_reset(self):
        w = self.w
        for _ in range(11):
            self.assertIsNone(w.step(0, (-1, 0)))
            w.tick(0.2)
        self.assertEqual(w.bots[0].pos, (3, 11))
        w.reset()
        self.assertEqual(w.bots[0].pos, (14, 11))
        self.assertEqual(w.bots[0].steps, 0)

    def test_robots(self):
        w = self.w
        w.bots[1].pos = (15, 11)
        self.assertEqual(w.step(0, (1, 0)), "Terra")
        self.assertIsNone(w.step(1, (1, 0)))
        self.assertEqual(w.step(0, (1, 0)), "Terra")
        self.assertEqual(w.step(1, (1, 0)), "busy")
        w.tick(0.2)
        self.assertIsNone(w.step(0, (1, 0)))
        self.assertTrue(w.step(1, (-1, 0)))


class GameTests(unittest.TestCase):
    def test_controls_and_camera(self):
        a = App((1100, 680))

        def press(k):
            for typ in (pg.KEYDOWN, pg.KEYUP):
                a.handle(pg.event.Event(typ, key=k))
            a.tick(0.18)
            a.draw()

        a.draw()
        for i in range(3):
            press(pg.K_1 + i)
            press(pg.K_LEFT)
            self.assertEqual(a.w.bots[i].steps, 1)
        press(pg.K_g)
        press(pg.K_c)
        self.assertTrue(a.grid and a.coords)
        press(pg.K_h)
        press(pg.K_TAB)
        self.assertEqual(a.active, 2)
        press(pg.K_ESCAPE)
        self.assertTrue(a.running)
        press(pg.K_TAB)
        self.assertEqual(a.active, 0)
        a.handle(pg.event.Event(pg.MOUSEWHEEL, y=9))
        a.tick(0)
        a.mouse = a.area.center
        self.assertEqual(a.pick(), a.w.bots[0].pos)
        a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=3, pos=a.mouse))
        a.handle(pg.event.Event(pg.MOUSEMOTION, pos=(100, 100), rel=(9000, 9000)))
        a.tick(0.1)
        a.draw()
        self.assertFalse(a.focus)
        self.assertEqual(a.worldrect.topleft, a.area.topleft)
        press(pg.K_f)
        self.assertTrue(a.focus)
        press(pg.K_r)
        self.assertEqual(a.zoom, 1)
        self.assertEqual(a.w.bots[0].steps, 0)
        a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=a.buttons[1].center))
        self.assertEqual(a.active, 1)
        press(pg.K_ESCAPE)
        self.assertFalse(a.running)

    def test_animation(self):
        a = App((1280, 870))
        a.draw()
        first = pg.image.tobytes(a.screen, "RGB")
        a.tick(0.4)
        a.draw()
        self.assertNotEqual(first, pg.image.tobytes(a.screen, "RGB"))


class ThemeTests(unittest.TestCase):
    def test_all_maps(self):
        from pixel import MAPS
        from world import ROOT

        for name in MAPS:
            with self.subTest(name=name):
                checks = MapTests()
                checks.w = World(ROOT / "maps" / (name + ".json"))
                checks.test_spawn()
                checks.test_connectivity()
                checks.test_blocking_and_cost()

    def test_switches(self):
        a = App((1280, 870))
        for name in ("sakura", "neon", "maple", "honey", "sprout", "classic"):
            a.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_m))
            a.tick(0.3)
            a.draw()
            self.assertEqual(a.w.theme, name)
            self.assertEqual(a.scene.world, a.w)
            self.assertEqual(a.active, 0)
            for i in range(3):
                a.select(i)
                p = a.w.bots[i].pos
                q = next(a.w.neighbors(p))[0]
                a.walk((q[0] - p[0], q[1] - p[1]))
                a.tick(0.2)
                self.assertEqual(a.w.bots[i].pos, q)
            a.reset()
            self.assertEqual(a.w.theme, name)
            self.assertFalse(any(b.steps for b in a.w.bots))


class SproutTests(unittest.TestCase):
    def test_every_cell_by_real_steps(self):
        from world import ROOT

        w = World(ROOT / "maps/sprout.json")
        for empty in [False, True]:
            w.practice(empty)
            cells = {p for p in w.terrain if w.walkable(p)}
            self.assertEqual(len(cells), 240 if empty else 200)
            self.assertEqual(set(w.cost.values()), {1})
            for index in range(3):
                w.reset()
                blocked = (
                    set()
                    if empty
                    else {b.pos for i, b in enumerate(w.bots) if i != index}
                )
                bot = w.bots[index]
                seen = set()

                def visit(bot=bot, blocked=blocked, seen=seen, index=index):
                    start = bot.pos
                    seen.add(start)
                    for (x, y), _ in w.neighbors(start):
                        if (x, y) in seen or (x, y) in blocked:
                            continue
                        dx, dy = x - start[0], y - start[1]
                        self.assertIsNone(w.step(index, (dx, dy)))
                        w.tick(0.2)
                        self.assertEqual(bot.pos, (x, y))
                        visit()
                        self.assertIsNone(w.step(index, (-dx, -dy)))
                        w.tick(0.2)
                        self.assertEqual(bot.pos, start)

                visit()
                self.assertEqual(cells - blocked, seen)

    def test_practice_mode(self):
        a = App((1280, 870))
        a.switch(-1)

        def key(k):
            a.handle(pg.event.Event(pg.KEYDOWN, key=k))
            a.tick(0.2)
            a.draw()

        def click():
            a.handle(
                pg.event.Event(
                    pg.MOUSEBUTTONDOWN, button=1, pos=(5 * 64 + 32, 62 + 3 * 64 + 32)
                )
            )

        click()
        self.assertIsNone(a.scene.goal)
        key(pg.K_b)
        self.assertTrue(a.w.empty)
        click()
        self.assertEqual(a.scene.goal, (5, 3))
        click()
        self.assertIsNone(a.scene.goal)
        key(pg.K_2)
        key(pg.K_b)
        self.assertFalse(a.w.empty)
        self.assertFalse(a.w.walkable((5, 3)))
        key(pg.K_EQUALS)
        key(pg.K_EQUALS)
        key(pg.K_EQUALS)
        key(pg.K_EQUALS)
        a.mouse = a.area.center
        self.assertEqual(a.pick(), (5, 5))
        key(pg.K_m)
        self.assertEqual(a.w.theme, "classic")
