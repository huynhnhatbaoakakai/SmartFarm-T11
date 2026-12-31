"""Kiểm tra bộ giải thuần và kiểm tra đường thực thi độc lập nhau."""

import unittest
from dataclasses import replace

from algorithms.and_or import plan, sensor_policy
from algorithms.api import cost, snapshot
from algorithms.backtracking import Job, allocate
from algorithms.hill_climbing import improve
from algorithms.minimax import minimax
from algorithms.missions import Planner
from lab import run, PRESETS
from world import World, ROOT


def sample(name, robot=1, goal=None):
    return snapshot(World(ROOT / "maps" / (name + ".json")), name, robot, goal)


class DecisionTests(unittest.TestCase):
    def test_swap_with_deadline(self):
        # Trang 20. Lịch ACB có phí 9 nhưng trễ hạn B, không được chọn.
        fees = {"ABC": 14, "BAC": 11, "ACB": 9, "CBA": 13, "BCA": 12, "CAB": 15}

        def evaluate(order):
            return None if order[-1] == "B" else fees["".join(order)]

        self.assertEqual(improve("ABC", evaluate), ((tuple("ABC"), 14), (tuple("BAC"), 11)))

    def test_multiple_iterations_and_plateau(self):
        self.assertEqual(len(improve("ABC", lambda p: 1)), 1)
        self.assertEqual(improve("ABC", lambda p: None), ())
        history = improve("ABCD", lambda p: sum(p[i] != ch for i, ch in enumerate("BADC")))
        self.assertEqual(history[-1][1], 0)
        self.assertEqual(len(history), 3)

    def test_two_fertilizers(self):
        b = Job("B", "N", 1, (1, 2))
        d = Job("D", "K", 1, (1,))
        self.assertEqual(allocate([b, d], 4), {"D": 1, "B": 2})
        self.assertIsNone(allocate([replace(b, trips=(1,)), d], 4))

    def test_capacity_checks_entire_trip(self):
        jobs = [Job(i, "water", 2, (1,)) for i in "ABC"]
        self.assertIsNone(allocate(jobs, 4))
        self.assertEqual(allocate(jobs, 6), dict.fromkeys("ABC", 1))

    def test_backtrack(self):
        jobs = [Job(n, "water", q, (1, 2)) for n, q in zip("ABCD", (1, 1, 3, 3))]
        trace = []
        sol = allocate(jobs, 4, trace)
        self.assertNotEqual(sol["A"], sol["B"])
        self.assertTrue(any(s.startswith("Bỏ") for s in trace))

    def test_policy_both_observations(self):
        tree = sensor_policy(True)
        self.assertEqual(tree.branches["wet"].action, "Xong")
        second = tree.branches["dry"].branches["ok"]
        self.assertEqual(second.branches["wet"].action, "Xong")
        self.assertEqual(second.branches["dry"].action, "Tưới 2 đơn vị")
        self.assertIsNone(sensor_policy(False))

    def test_or_tries_another_action_and_avoids_cycle(self):
        choices = {"s": [("bad", {"a": "goal", "b": "s"}), ("ok", {"c": "goal"})]}
        self.assertEqual(plan("s", choices.get, lambda s: s == "goal").action, "ok")
        self.assertIsNone(plan("s", lambda s: [("loop", {"x": s})], lambda s: False))

    def test_minimax_reacts_to_different_scores(self):
        self.assertEqual(minimax(((8, 2), (6, 5))), (5, 1))
        self.assertEqual(minimax(((8, 7), (6, 5))), (7, 0))
        self.assertEqual(minimax(((2, 9), (2, 6))), (2, 0))
        self.assertEqual(minimax((((1, 5), (0, 2)), ((4, 3), (5, 6)))), (4, 1))

    def test_real_sprout_routes(self):
        p = sample("sprout")
        self.assertEqual(cost(p, run("hill_climbing", p).path), 13)
        self.assertEqual(
            [s.action for s in run("backtracking", p).stops],
            ["Chuyến 1 · D dùng 1 K", "Đổi phân ở kho", "Chuyến 2 · B dùng 1 N"],
        )
        aqua = run("backtracking", sample("sprout", 0))
        self.assertIn("C=1 loại", aqua.note)
        self.assertEqual(aqua.stops[1].action, "Nạp đầy bình 4")

    def test_station_isolated_even_when_wet(self):
        p = sample("lotus", 2)
        wet = replace(p, reading="wet")
        self.assertEqual(len(run("and_or", wet).stops), 1)
        self.assertEqual(len(run("and_or", p).stops), 4)
        isolated = replace(wet, blocked=p.blocked | Planner(p).cells["T"])
        self.assertFalse(run("and_or", isolated).path)

    def test_all_presets_with_custom_end(self):
        for key in ("sprout", "lotus", "cider"):
            for name, robot in PRESETS.values():
                idx = ["Aqua", "Terra", "Scout"].index(robot)
                p = sample(key, idx)
                p = replace(p, goal=p.start)
                r = run(name, p)
                self.assertEqual(r.path[-1], p.goal)
                for u, v in zip(r.path, r.path[1:]):
                    self.assertIn(v, dict(p.neighbors(u)))

    def test_no_crops_on_practice(self):
        w = World(ROOT / "maps/sprout.json")
        w.practice(True)
        for name in ("and_or", "minimax", "backtracking", "hill_climbing"):
            r = run(name, snapshot(w, "sprout", 1, None))
            self.assertFalse(r.path)
            self.assertTrue(r.note)


class AC3Practice(unittest.TestCase):
    def test_classroom(self):
        from algorithms.ac3 import classroom

        ok, domains, log = classroom()
        self.assertTrue(ok)
        self.assertEqual(domains, {"A": {1}, "B": {2}, "K": {3}})
        self.assertEqual(["".join(row[0]) for row in log], "AB BA BK KB AK KA AB KA".split())
        self.assertEqual(log[-2][2], (("K", "A"),))
        self.assertEqual(log[-1][2], ())

    def test_ac3_failure_and_same_input(self):
        from algorithms.ac3 import ac3
        from operator import lt

        original = {"X": {2}, "Y": {1}}
        ok, _, _ = ac3(original, {("X", "Y"): lt})
        self.assertFalse(ok)
        self.assertEqual(original["X"], {2})

    def test_arc_consistency_is_not_a_solution(self):
        from algorithms.ac3 import ac3
        from operator import ne

        ok, d, _ = ac3({s: {1, 2} for s in "ABC"}, {("A", "B"): ne, ("B", "C"): ne, ("A", "C"): ne})
        self.assertTrue(ok)
        self.assertEqual(d["B"], {1, 2})
