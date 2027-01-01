"""Đối chiếu ràng buộc và kết quả từng thuật toán trong Auto."""

import unittest
from algorithms.adversarial_navigation import Position, search
from algorithms.task_assignment import Slot, solve
from simulation.engine import Simulation
from simulation.scenarios import run
from simulation.scheduler import dispatch


class Decisions(unittest.TestCase):
    def setUp(self):
        self.f = Simulation()

    def test_backtrack_real_farm(self):
        result, lines = run("S04")
        self.assertGreaterEqual(result["undo"], 1)
        self.assertTrue(any("Quay lui #1 Scout" in line for line in lines))
        self.assertEqual(result["assignment"], {
            "INSPECT_A": "Terra", "REINSPECT_B": "Scout", "WATER_C": "Aqua"})

    def test_overlap_and_deadline(self):
        domain = {1: [Slot("Aqua", 1, 4)], 2: [Slot("Aqua", 3, 6)]}
        self.assertIsNone(solve(domain, {}, self.f.log))
        domain[2].append(Slot("Aqua", 4, 7))
        self.assertIsNone(solve(domain, {2: 6}, self.f.log))
        self.assertEqual(solve(domain, {2: 7}, self.f.log)[2].start, 4)

    def test_wrong_fertilizer(self):
        f = self.f
        task = f.manager.request("FERTILIZE", "A", 10, {"K": 2})
        dispatch(f)
        self.assertIsNone(task.assigned_robot)
        self.assertTrue(any("không khớp" in line for line in f.logs))

    def test_impossible_deadline_does_not_delay_feasible_water(self):
        f = self.f
        for job in list(f.manager.live.values()):
            f.cancel(job, "kiểm tra hạn chót")
        late = f.manager.request("WATER", "B", resources={"nước": 2}, deadline=1)
        available = f.manager.request("WATER", "A", resources={"nước": 3})
        f.step()
        self.assertIsNone(late.assigned_robot)
        self.assertEqual(available.assigned_robot, "Aqua")
        f.step()
        self.assertEqual(late.status, "CANCELLED")

    def test_capacity_battery_and_access(self):
        f = self.f
        task = f.manager.request("WATER", "A", 10, {"nước": 3})
        u = f.units["Aqua"]
        u.capacity = 2
        self.assertIn("sức chứa", f.routes.plan(u, [task])[1])
        u.capacity = 4
        u.battery = 1
        self.assertIn("sạc", f.routes.plan(u, [task])[1])
        f.routes.closed = frozenset(f.routes.cells["A"])
        self.assertIn("lối", f.routes.plan(u, [task])[1])

    def test_hill_improves_actual_order(self):
        for _ in range(15):
            self.f.step()
        history = self.f.hill
        self.assertLess(history[-1][1], history[0][1])
        self.assertEqual(self.f.units["Terra"].current_task.target_crop, history[-1][0][0])

    def test_conditional_plan(self):
        tree = self.f.policy
        self.assertEqual(tree.branches["ẩm"].action, "Xong")
        dry = tree.branches["khô"]
        self.assertEqual(dry.action, "WATER")
        self.assertEqual(dry.branches["ổn định"].action, "Xong")
        self.assertEqual({s: n.action for s, n in dry.branches["mưa"].branches.items()},
                         {"ẩm": "hủy", "khô": "giữ"})

    def test_minimax_reaches_goal(self):
        p = self.f.routes.problem
        state = Position((9, 9), (8, 9), (9, 8))
        move, reply, scores, replies = search(p, state)
        self.assertEqual(move, state.goal)
        self.assertNotIn(state.rival, scores)
        self.assertNotIn(state.scout, replies)
        self.assertEqual(max(scores.values()), min(replies.values()))
        self.assertEqual(replies[reply], min(replies.values()))

    def test_lab_route_costs(self):
        results, _ = run("S02")
        self.assertEqual(results["bfs"][:2], (4, 10))
        self.assertEqual(results["astar"][:2], (6, 6))
