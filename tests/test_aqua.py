"""Đối chiếu trang 18 và 29, sau đó thử hết đích trên cả ba map."""

import unittest
from dataclasses import replace

from algorithms.api import snapshot, cost, validate, Frame, Stop, Result
from algorithms.astar import solve as astar
from lab import run, compare, NAVIGATION
from world import ROOT, World


def case(key, goal, robot=0):
    return snapshot(World(ROOT / "maps" / (key + ".json")), key, robot, goal)


def distances(p, weighted):
    """Mốc độc lập: nới lỏng toàn bộ cạnh nhiều vòng, không dùng heap."""
    d = {p.start: 0}
    while True:
        before = dict(d)
        for u, g in before.items():
            for v, fee in p.neighbors(u):
                candidate = g + (fee if weighted else 1)
                if candidate < d.get(v, float("inf")):
                    d[v] = candidate
        if d == before:
            return d


class Aqua(unittest.TestCase):
    def test_handbook_table(self):
        for m, goal, bfs, astar in [
            ("sprout", (4, 5), (2, 2, 6), (2, 2, 3)),
            ("sprout", (6, 5), (4, 4, 24), (4, 4, 5)),
            ("lotus", (12, 6), (9, 9, 58), (9, 9, 10)),
            ("cider", (8, 5), (4, 10, 18), (6, 6, 14)),
        ]:
            with self.subTest(m=m, goal=goal):
                rows = compare(replace(case(m, goal), profile="aqua"))
                self.assertEqual(rows["bfs"], bfs)
                self.assertEqual(rows["astar"], astar)
                self.assertEqual(rows["ucs"][1], astar[1])

    def test_all_reachable_aqua_goals(self):
        for key in ("sprout", "lotus", "cider"):
            p = case(key, None)
            steps = distances(p, False)
            fees = distances(p, True)
            self.assertEqual(set(steps), {v for v in p.terrain if p.walkable(v)})
            for target in steps:
                q = replace(p, goal=target)
                with self.subTest(key=key, goal=target):
                    self.assertEqual(len(run("bfs", q).path) - 1, steps[target])
                    for name in ("astar", "ucs"):
                        path = run(name, q).path
                        self.assertEqual(cost(q, path), fees[target])
                        self.assertEqual(path[-1], target)

    def test_at_goal(self):
        for name in NAVIGATION:
            r = run(name, case("sprout", (2, 5)))
            self.assertEqual(r.path, ((2, 5),))
            self.assertEqual(() if name == "bfs" else r.path, r.visited)

    def test_no_route(self):
        p = case("sprout", (8, 5))
        ring = frozenset(v for v, _ in p.neighbors(p.goal))
        for name in NAVIGATION:
            result = run(name, replace(p, blocked=p.blocked | ring))
            self.assertFalse(result.path)
            self.assertTrue(result.note)

    def test_bfs_queue_and_pop_goal(self):
        r = run("bfs", replace(case("sprout", (4, 5)), profile="aqua"))
        self.assertEqual(r.frames[0].frontier, ((3, 5), (2, 6), (1, 5), (2, 4)))
        self.assertIn((4, 5), r.frames[1].added)
        self.assertEqual(r.frames[5].cell, (4, 5))
        self.assertEqual(r.frames[-1].added, ())

    def test_tie_insertion_order(self):
        r = run("astar", case("cider", (8, 5)))
        self.assertEqual(r.path[1:-1], tuple((x, 6) for x in range(4, 9)))
        self.assertTrue(all(f.g + f.h >= 4 for f in r.frames))

    def test_zero_fee_and_negative(self):
        p = case("sprout", (6, 5))
        q = replace(p, costs={"road": 1, "grass": 0})
        self.assertEqual(run("astar", q).visited, run("ucs", q).visited)
        with self.assertRaises(ValueError):
            astar(replace(p, costs={"road": -1, "grass": 1}))

    def test_invalid_trace_and_stops(self):
        p = case("sprout", (2, 5))
        with self.assertRaises(ValueError):
            validate(p, Result((p.start,), stops=(Stop(1, "quá cuối"),)))
        with self.assertRaises(ValueError):
            validate(p, Result((p.start,), frames=(Frame(p.start, 0, 0, (), ()),)))

    def test_direct_bad_goal(self):
        from algorithms import bfs, ucs, astar

        for module in (bfs, ucs, astar):
            for target in (None, (4, 4), (17, 6), (-1, 1)):
                r = module.solve(case("sprout", target))
                self.assertFalse(r.path)
                self.assertTrue(r.note)
