"""Thử riêng mô hình tài nguyên, sau đó chạy cùng bàn phím và va chạm thật."""

import os
import unittest
from contextlib import redirect_stdout
from dataclasses import replace
from io import StringIO

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
from algorithms.api import snapshot
from lab import run
from main import App, pg
from role_state import RoleState
from world import ROOT, World


def prepared(module, robot, **overrides):
    w = World(ROOT / "maps/sprout.json")
    p = replace(snapshot(w, "sprout", robot, None), **overrides)
    return RoleState(p, run(module, p), module)


def finish(state):
    for stop in state.result.stops:
        state.apply(stop.index, state.result.path[stop.index])
    return state


class RoleTests(unittest.TestCase):
    def test_load_switch_then_use(self):
        s = prepared("backtracking", 1)
        actual = []
        for stop in s.result.stops:
            s.apply(stop.index, s.result.path[stop.index])
            actual.append((s.inventory.copy(), s.depot["N"]))
        self.assertEqual(actual, [({"K": 0}, 1), ({"N": 1}, 0), ({"N": 0}, 0)])
        self.assertEqual(s.supplied, {"D": ("K", 1), "B": ("N", 1)})

    def test_no_arrival_no_supplies(self):
        s = prepared("hill_climbing", 1)
        with self.assertRaises(ValueError):
            s.apply(0, s.result.path[0])
        self.assertEqual(s.inventory, {"N": 3})
        finish(s)
        self.assertEqual(list(s.supplied), list("BAC"))
        self.assertEqual(s.inventory["N"], 0)
        with self.assertRaises(ValueError):
            s.apply(13, s.result.path[-1])

    def test_csp_water_and_flag(self):
        s = finish(prepared("backtracking", 0, goal=(2, 5)))
        self.assertEqual(s.inventory, {"nước": 2})
        self.assertEqual(list(s.supplied), ["A", "C"])
        self.assertEqual(s.completed, 4)

    def test_all_sensor_branches(self):
        for choice, water, signals in [
            ("dry", 2, ["dry", "dry"]),
            ("wet", 1, ["wet"]),
            ("rain", 4, ["dry", "wet"]),
        ]:
            s = finish(prepared("and_or", 2, reading=choice))
            self.assertEqual(s.observations, signals)
            self.assertEqual(s.inventory["nước"], water)
            self.assertEqual("C" in s.supplied, choice == "dry")

    def test_bad_load_rejected(self):
        s = prepared("backtracking", 1)
        one, two, _ = s.result.stops
        s.apply(one.index, s.result.path[one.index])
        s.depot["N"] = 0
        with self.assertRaises(ValueError):
            s.apply(two.index, s.result.path[two.index])
        self.assertEqual(s.completed, 1)
        self.assertEqual(s.inventory, {"K": 0})

    def test_minimax_two_games(self):
        for risk, site, score in [("safe", "A", 7), ("base", "B", 5)]:
            s = prepared("minimax", 2, risk=risk)
            self.assertIsNone(s.score)
            finish(s)
            self.assertEqual((s.result.stops[0].site, s.score), (site, score))

    def test_unknown_reading(self):
        with self.assertRaises(ValueError):
            prepared("and_or", 2, reading="unknown")


class RoleGame(unittest.TestCase):
    def test_switch_inputs_before_new_run(self):
        a = App((1200, 780), collection=True)

        def key(k):
            with redirect_stdout(StringIO()):
                a.handle(pg.event.Event(pg.KEYDOWN, key=ord(k)))
                a.handle(pg.event.Event(pg.KEYUP, key=ord(k)))

        for i in range(3):
            a.open_farm(i)
            for _ in range(3):
                key("9")
                original = a.player.reading
                key("t")
                for _ in range(280):
                    a.tick(0.1)
                a.draw()
                self.assertFalse(a.player.active)
                self.assertFalse(a.player.failure)
                self.assertEqual(
                    a.player.role.inventory["nước"], {"wet": 1, "dry": 2, "rain": 4}[original]
                )
            for score in (5, 7):
                key("u")
                key("l")
                for _ in range(230):
                    a.tick(0.1)
                self.assertEqual(a.player.role.score, score)
                self.assertIs(a.scene.role, a.player.role)
            key("r")
            self.assertIsNone(a.scene.role)
            self.assertIsNone(a.player.role)
