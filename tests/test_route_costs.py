"""Regression checks on fixed walks. These tests never compute a route."""

import unittest

from world import ROOT, World

MOVES = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}


class RouteCosts(unittest.TestCase):
    def walk(self, name, robot, start, keys, end, steps, cost, mud):
        world = World(ROOT / "maps" / f"{name}.json")
        bot = world.bots[robot]
        self.assertTrue(world.walkable(start))
        self.assertNotIn(start, [other.pos for other in world.bots if other is not bot])
        bot.pos = bot.prev = start
        total = 0
        muddy_cells = []
        for key in keys:
            dx, dy = MOVES[key]
            target = (bot.pos[0] + dx, bot.pos[1] + dy)
            fee = world.cost[world.terrain[target]]
            self.assertEqual(dict(world.neighbors(bot.pos))[target], fee)
            self.assertIsNone(world.step(robot, (dx, dy)), target)
            world.tick(0.2)
            self.assertEqual(bot.pos, target)
            total += fee
            if world.terrain[target] == "mud":
                muddy_cells.append(target)
        self.assertEqual((bot.pos, bot.steps, total), (end, steps, cost))
        self.assertEqual(muddy_cells, mud)

    def test_classic_direct(self):
        self.walk(
            "farm_01",
            0,
            (18, 15),
            "DDDD",
            (18, 19),
            4,
            10,
            [(18, 16), (18, 17), (18, 18)],
        )

    def test_classic_dry_detour(self):
        self.walk("farm_01", 0, (18, 15), "RDDDDL", (18, 19), 6, 6, [])

    def test_maple_direct(self):
        self.walk(
            "maple",
            2,
            (27, 12),
            "LLLLL",
            (22, 12),
            5,
            13,
            [(26, 12), (25, 12), (24, 12), (23, 12)],
        )

    def test_maple_detour(self):
        self.walk("maple", 2, (27, 12), "ULLLLDL", (22, 12), 7, 9, [(23, 12)])

    def test_maple_barn_blocks_the_claimed_dry_exit(self):
        w = World(ROOT / "maps/maple.json")
        self.assertEqual(w.terrain[22, 11], "barn")
        self.assertFalse(w.walkable((22, 11)))
        w.bots[2].pos = w.bots[2].prev = (23, 11)
        self.assertEqual(w.step(2, MOVES["L"]), "barn")
        self.assertEqual((w.bots[2].pos, w.bots[2].steps), ((23, 11), 0))

    def test_sprout_service_and_unit_costs(self):
        w = World(ROOT / "maps/sprout.json")
        self.assertEqual((w.w, w.h), (20, 12))
        self.assertEqual(w.bots[0].pos, (2, 5))
        self.assertEqual({w.cost[k] for k in w.terrain.values() if k in w.cost}, {1})
        service = {
            q
            for p, kind in w.terrain.items()
            if kind == "cabbage"
            for q, _ in w.neighbors(p)
        }
        distance = {q: abs(q[0] - 2) + abs(q[1] - 5) for q in service}
        self.assertEqual(min(distance.values()), 2)
        self.assertEqual({q for q, n in distance.items() if n == 2}, {(3, 4), (4, 5)})
        for moves, goal in [("RU", (3, 4)), ("RR", (4, 5))]:
            with self.subTest(goal=goal):
                self.walk("sprout", 0, (2, 5), moves, goal, 2, 2, [])
