"""Exercise the team interface without implementing a search algorithm."""
import os
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from main import App, pg
from world import World, ROOT
from algorithms.api import snapshot, validate, Result, cost
from algorithms.demo import ROUTES
from astra_robots import robot_views
from lab import run


class TeamContract(unittest.TestCase):
    def setUp(self):
        self.world = World(ROOT / "maps/sprout.json")
        self.p = snapshot(self.world, "sprout", 0, (6, 5))

    def test_snapshot_isolated(self):
        with self.assertRaises(TypeError):
            self.p.terrain[0, 0] = "grass"
        self.assertFalse(self.p.walkable(self.world.bots[1].pos))
        self.world.practice(True)
        self.assertTrue(snapshot(self.world, "sprout", 0, None).walkable((17, 6)))
        self.assertFalse(self.p.walkable((17, 6)))
        self.assertFalse(self.p.walkable((-1, 0)))

    def test_wait_for_motion(self):
        self.world.step(0, (1, 0))
        with self.assertRaises(ValueError):
            snapshot(self.world, "sprout", 1, None)

    def test_invalid_paths(self):
        for path in ((), ((2, 5), (6, 5)), ((2, 5), (3, 5)), ((6, 5),),
                     ((2, 5), (3, 4), (4, 4), (5, 4), (6, 4), (6, 5))):
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate(self.p, Result(path=path))
        with self.assertRaises(ValueError):
            validate(self.p, Result(visited=((17, 6),), note="blocked"))
        with self.assertRaises(TypeError):
            validate(self.p, Result(visited=((1.2, 2),), note="bad cell"))
        self.assertFalse(validate(self.p, Result(note="No route")).path)

    def test_steps_and_entry_cost(self):
        w = World(ROOT / "maps/cider.json")
        p = snapshot(w, "cider", 0, (8, 5))
        direct = tuple((x, 5) for x in range(4, 9))
        self.assertEqual(cost(p, validate(p, Result(path=direct)).path), 10)
        self.assertEqual(cost(p, run("demo", p).path), 6)
        self.assertEqual(cost(p, direct[1:2]), 0)

    def test_missing_goal(self):
        for name in ("bfs", "astar", "ucs"):
            with self.assertRaises(ValueError):
                run(name, snapshot(self.world, "sprout", 0, None))


class TeamWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = App((1280, 870), collection=True)

    def setUp(self):
        self.app.open_farm(0)
        self.app.player.name = "demo"

    def key(self, key):
        for event in (pg.KEYDOWN, pg.KEYUP):
            self.app.handle(pg.event.Event(event, key=key))

    def test_robots(self):
        views = robot_views()
        self.assertEqual(len(views), 12)
        for name in ("Aqua", "Terra", "Scout"):
            for direction in ("down", "up", "left", "right"):
                rect = views[name, direction].get_bounding_rect()
                self.assertTrue(20 < rect.width <= 64 and 20 < rect.height <= 64)

    def test_full_replays(self):
        a = self.app
        for i, (name, steps) in enumerate(zip(("sprout", "lotus", "cider"), (4, 9, 6))):
            a.open_farm(i)
            self.key(pg.K_3)
            self.key(pg.K_F5)
            for _ in range(80):
                a.tick(.1)
            a.draw()
            self.assertFalse(a.player.active)
            self.assertEqual(a.active, 0)
            self.assertEqual(a.w.bots[0].pos, ROUTES[name][-1])
            self.assertEqual((a.w.bots[0].steps, a.spent[0]), (steps, steps))

    def test_pause_step_cancel(self):
        a = self.app
        self.key(pg.K_F5)
        self.key(pg.K_SPACE)
        a.tick(.5)
        self.assertEqual(a.w.bots[0].steps, 0)
        self.key(pg.K_n)
        a.tick(.5)
        self.assertEqual(a.w.bots[0].steps, 1)
        self.key(pg.K_BACKSPACE)
        self.assertFalse(a.player.active)
        self.assertFalse(a.scene.route)

    def test_visit_before_motion(self):
        a = self.app
        self.key(pg.K_p)
        self.assertEqual(a.player.name, "bfs")
        a.scene.goal = (6, 5)
        result = Result(path=ROUTES["sprout"], visited=((2, 5), (3, 5)))
        with patch("algorithms.bfs.solve", return_value=result):
            self.key(pg.K_RETURN)
        self.key(pg.K_n)
        self.assertEqual(a.scene.trace, ((2, 5),))
        self.assertEqual(a.w.bots[0].steps, 0)
        a.draw()
        self.key(pg.K_r)
        self.assertFalse(a.scene.trace)
        self.assertFalse(a.player.active)
