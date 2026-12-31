"""Đối chiếu số đo độc lập với World và các phiên phát pygame."""

import os
import unittest
from dataclasses import replace

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from algorithms.api import snapshot
from algorithms.irrigation import BEDS, DRY, TANK, Irrigation, simulate
from main import App, pg
from world import ROOT, World


def case(name="sprout"):
    return snapshot(World(ROOT / "maps" / (name + ".json")), name, 0, None)


CASES = {
    "sprout": {"bfs": (51, 51, 1), "astar": (51, 51, 1)},
    "lotus": {"bfs": (64, 64, 1), "astar": (64, 64, 1)},
    "cider": {"bfs": (45, 51, 1), "astar": (39, 39, 0)},
}


class IrrigationLogic(unittest.TestCase):
    def test_six_routes_energy_and_reserves(self):
        for key, methods in CASES.items():
            for method, expected in methods.items():
                with self.subTest(map=key, method=method):
                    p = case(key)
                    s = simulate(p, method)
                    self.assertEqual((s.steps, s.spent, s.charges), expected)
                    self.assertEqual((s.water, s.used, s.refills), (0, 8, 1))
                    self.assertEqual(s.plants, 22 if key == "cider" else 24)
                    self.assertEqual(
                        [leg.site for leg, _, _ in s.log if leg.site in BEDS],
                        ["tomato", "corn", "cabbage", "carrot"],
                    )
                    self.assertEqual(set(s.moisture.values()), {90})
                    cursor, b, w = p.start, s.capacity, TANK
                    for leg, battery, water in s.log:
                        self.assertEqual(cursor, leg.result.path[0])
                        charge = 0
                        for dest in leg.result.path[1:]:
                            charge += dict(p.neighbors(cursor))[dest]
                            cursor = dest
                        self.assertEqual(charge, leg.fee)
                        self.assertGreaterEqual(b, charge + leg.reserve)
                        self.assertIn(
                            leg.site,
                            {
                                p.terrain.get((cursor[0] + x, cursor[1] + y))
                                for x, y in [(0, 1), (0, -1), (1, 0), (-1, 0)]
                            },
                        )
                        b = s.capacity if leg.site == "charger" else b - charge
                        if leg.site == "tower":
                            w = TANK
                        if leg.site in BEDS:
                            w -= BEDS[leg.site][2]
                        self.assertEqual((battery, water), (b, w))
                        self.assertGreaterEqual(w, 0)

    def test_first_leg_cost_differs_on_mud(self):
        for method, fee in [("bfs", 16), ("astar", 10)]:
            leg = Irrigation(case("cider"), method).decide()
            self.assertEqual(
                (len(leg.result.path) - 1, leg.fee, leg.result.path[-1]), (10, fee, (12, 3))
            )

    def test_finish_requires_arrival_and_cannot_repeat(self):
        s = Irrigation(case(), "astar")
        leg = s.decide()
        with self.assertRaises(ValueError):
            s.finish()
        with self.assertRaises(ValueError):
            s.advance((0, 0))
        for cell in leg.result.path[1:]:
            s.advance(cell)
        self.assertEqual(s.water, 4)
        self.assertEqual(s.moisture["tomato"], 10)
        s.finish()
        with self.assertRaises(ValueError):
            s.finish()
        self.assertEqual((s.water, s.used), (2, 2))

    def test_threshold_and_new_driest(self):
        wet = dict.fromkeys(BEDS, DRY)
        self.assertFalse(simulate(case(), "astar", moisture=wet).steps)
        wet["carrot"] = DRY - 1
        s = simulate(case(), "bfs", moisture=wet, water=1)
        self.assertEqual([leg.site for leg, _, _ in s.log], ["carrot"])
        self.assertEqual(s.used, 1)

    def test_no_water_and_missing_station(self):
        session = Irrigation(case(), "bfs", water=0)
        self.assertEqual(session.decide().site, "tower")
        p = session.problem
        for target in ["tower", "charger", "tomato"]:
            q = replace(p, blocked=p.blocked | session.targets[target])
            with self.assertRaises(ValueError):
                simulate(q, "bfs", water=0 if target == "tower" else 4)

    def test_low_battery_no_loop(self):
        for cap in (1, 10):
            with self.assertRaisesRegex(ValueError, "pin|Pin"):
                simulate(case(), "astar", capacity=cap)

    def test_profile_changes_pop_only(self):
        p = case()
        a = Irrigation(p, "bfs").decide()
        b = Irrigation(replace(p, profile="aqua"), "bfs").decide()
        self.assertEqual(a.result.path, b.result.path)
        self.assertLess(len(a.result.visited), len(b.result.visited))


class WaterWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = App((1200, 760), collection=True)

    def setUp(self):
        self.app.open_farm(0)
        self.app.inspect_ai = True
        self.app.layout()
        self.app.draw()

    def key(self, k):
        for event in (pg.KEYDOWN, pg.KEYUP):
            self.app.handle(pg.event.Event(event, key=ord(k) if isinstance(k, str) else k))

    def click(self, pos):
        self.app.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=pos))

    def complete(self):
        a = self.app
        for _ in range(700):
            a.tick(0.08)
            s = a.player.irrigation
            self.assertEqual(
                (s.steps, s.spent, s.pos), (a.w.bots[0].steps, a.spent[0], a.w.bots[0].pos)
            )
            if not a.player.active:
                break
        self.assertFalse(a.player.active)
        self.assertFalse(a.player.failure)
        self.assertEqual(s.pending, [])
        a.draw()
        return s

    def test_j_k_on_three_maps(self):
        a = self.app
        for i, (key, methods) in enumerate(CASES.items()):
            a.open_farm(i)
            for button, m in [("j", "bfs"), ("k", "astar")]:
                self.key(button)
                self.assertEqual(a.player.irrigation.method, m)
                s = self.complete()
                self.assertEqual((s.steps, s.spent, s.charges), methods[m])
                self.assertEqual(a.player.irrigation_stats, methods)

    def test_pause_advance_cancel(self):
        a = self.app
        self.click(a.inspector.buttons["k"].center)
        self.key(pg.K_SPACE)
        for _ in range(15):
            a.tick(0.1)
        self.assertEqual(a.player.irrigation.steps, 0)
        self.key("n")
        self.assertEqual(a.player.irrigation.steps, 1)
        a.tick(0.4)
        self.assertEqual(a.player.irrigation.steps, 1)
        self.key(pg.K_BACKSPACE)
        self.assertIsNone(a.scene.irrigation)
        self.assertIsNone(a.player.irrigation)
        self.assertFalse(a.player.active)
        self.assertFalse(a.scene.route)

    def test_click_additional_request(self):
        a = self.app
        self.key("k")
        s = self.complete()
        previous = s.battery, s.water
        r = a.worldrect
        self.click((r.x + int(13.5 * r.w / 20), r.y + int(3.5 * r.h / 12)))
        self.assertEqual(s.pending, ["tomato"])
        self.assertEqual((s.battery, s.water), previous)
        self.assertTrue(a.player.active)
        self.complete()
        self.assertEqual((s.plants, s.used, s.refills), (30, 10, 2))
        self.assertFalse(a.player.irrigation_stats)

    def test_real_step_denied_no_extra_charge(self):
        a = self.app
        self.key("j")
        s = a.player.irrigation
        other = a.w.bots[1]
        other.pos = other.prev = s.leg.result.path[1]
        a.tick(0.55)
        self.assertTrue(a.player.failure)
        self.assertFalse(a.player.active)
        self.assertEqual((s.steps, s.battery, s.water), (0, 50, 4))

    def test_midflight_and_reset(self):
        a = self.app
        self.key("j")
        s = a.player.irrigation
        for _ in range(180):
            a.tick(0.08)
            if s.pos == s.leg.result.path[-1]:
                break
        self.assertLess(a.w.bots[0].progress, 1)
        self.assertEqual(s.used, 0)
        a.tick(0.3)
        a.draw()
        self.assertEqual(s.used, 2)
        self.key(pg.K_F2)
        self.assertIsNone(a.player.irrigation)
        self.assertIsNone(a.scene.irrigation)
        self.assertEqual(a.w.bots[0].steps, 0)
