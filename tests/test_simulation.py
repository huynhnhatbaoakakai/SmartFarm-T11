"""Kiểm tra giao dịch, đồng hồ và đường đi theo tick trên bản đồ thật."""

import unittest
from simulation.engine import Simulation
from simulation.scenarios import CASES, run
from simulation.traffic import resolve


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.f = Simulation()

    def advance(self, n):
        for _ in range(n):
            self.f.step()

    def test_duplicate(self):
        m = self.f.manager
        task = m.request("INSPECT", "A")
        self.assertIs(task, m.request("INSPECT", "A"))
        m.assign(task, self.f.units["Terra"])
        with self.assertRaises(ValueError):
            m.assign(task, self.f.units["Scout"])

    def test_scout_drives_tasks(self):
        self.assertFalse(any(j.task_type == "WATER" for j in self.f.manager.tasks))
        self.advance(8)
        self.assertEqual(self.f.crops["A"].last_inspected, 8)
        for kind in ("WATER", "FERTILIZE"):
            self.assertIn((kind, "A"), self.f.manager.live)

    def test_pause_reset_and_frame_rate(self):
        f = self.f
        f.update(2)
        self.assertEqual(f.manager.now, 0)
        f.paused = False
        for _ in range(40):
            f.update(.125)
        other = Simulation()
        other.paused = False
        other.speed = 4
        other.update(1.25)
        self.assertEqual(f.logs, other.logs)
        f.paused = True
        f.update(2)
        self.assertEqual(f.manager.now, 20)
        f.reset()
        self.assertEqual(f.units, Simulation().units)
        self.assertEqual(f.crops, Simulation().crops)
        self.assertEqual(f.logs, Simulation().logs)

    def test_rain_and_no_spending(self):
        self.advance(13)
        u = self.f.units["Aqua"]
        task = u.current_task
        before = u.inventory.copy()
        self.f.events.trigger(self.f, "rain", 1)
        self.assertIs(u.current_task, task)
        self.f.events.trigger(self.f, "rain")
        self.advance(10)
        self.assertEqual(task.status, "CANCELLED")
        self.assertEqual(u.inventory, before)
        self.assertIsNone(self.f.crops["A"].last_watered)

    def test_recheck_at_bed(self):
        self.advance(13)
        u = self.f.units["Terra"]
        self.assertFalse(u.current_path)
        u.inventory = {"N": 0}
        self.f.step()
        self.assertIsNone(self.f.crops["A"].last_fertilized)
        self.assertEqual(u.inventory, {"N": 0})

    def test_cancel_if_already_fed(self):
        self.advance(13)
        self.f.crops["A"].nutrition = 80
        self.f.step()
        self.assertEqual(self.f.units["Terra"].inventory, {"N": 4})

    def test_resupply(self):
        summary, _ = run("S03")
        for name in ("CHARGE_Aqua", "REFILL_Aqua", "REFILL_Terra"):
            self.assertIn(name, summary["supply"])
        self.assertEqual(summary["done"]["FERTILIZE"], 4)

    def test_no_swap(self):
        u, v, _ = self.f.units.values()
        v.bot.pos = (3, 5)
        resolve(self.f, {u.id: v.position, v.id: u.position})
        self.assertEqual((u.position, v.position), ((2, 5), (3, 5)))

    def test_obstacle_replan(self):
        self.f.step()
        self.f.events.trigger(self.f, "obstacle")
        self.f.step()
        self.assertTrue(any("Lập lại" in line for line in self.f.logs))
        for u in self.f.units.values():
            self.assertNotIn(u.position, self.f.routes.closed)

    def test_drought_pest_and_switches(self):
        f = self.f
        f.events.enabled.clear()
        f.events.trigger(f, "drought")
        self.assertTrue(all(c.moisture == 0 for c in f.crops.values()))
        f.events.trigger(f, "pest")
        self.advance(25)
        self.assertTrue(any("Cảnh báo sâu" in line for line in f.logs))
        self.assertFalse(any("giảm 8%" in line for line in f.logs))

    def test_scenarios_repeat(self):
        for case in CASES:
            with self.subTest(case=case):
                self.assertEqual(run(case), run(case))

    def test_weather_scenario(self):
        summary, _ = run("S05")
        self.assertIn("WATER_A", summary["cancelled"])
        self.assertEqual(summary["water"], 4)
        self.assertNotIn("WATER", summary["done"])

    def test_adversary_moves_with_scout(self):
        f = self.f
        f.events.trigger(f, "rival")
        origin = f.rival
        for _ in range(6):
            f.step()
            if f.rival != origin:
                break
        self.assertNotEqual(f.rival, origin)
        _, _, move, reply = f.minimax
        self.assertEqual((f.units["Scout"].position, f.rival), (move, reply))

    def test_long_runs(self):
        for key in ("sprout", "lotus", "cider"):
            f = Simulation(key)
            f.events.enabled = set(f.events.periods)
            counts = [0, 0, 0]
            for tick in range(1, 3001):
                before = {u.id: u.position for u in f.units.values()}
                f.step()
                after = {u.position for u in f.units.values()}
                self.assertEqual(len(after), 3)
                self.assertNotIn(f.rival, after)
                self.assertFalse(after & f.routes.closed)
                for u in f.units.values():
                    if u.position != before[u.id]:
                        self.assertNotIn(u.position, before.values())
                        self.assertIn(u.position, dict(f.world.neighbors(before[u.id])))
                    self.assertTrue(0 <= u.battery <= u.battery_capacity)
                    self.assertTrue(all(n >= 0 for n in u.inventory.values()))
                    self.assertLessEqual(sum(u.inventory.values()), u.capacity)
                    self.assertLessEqual(len(u.inventory), 1)
                if tick % 500 == 0:
                    current = [u.completed_tasks for u in f.units.values()]
                    self.assertTrue(all(a > b for a, b in zip(current, counts)), (key, tick))
                    counts = current
