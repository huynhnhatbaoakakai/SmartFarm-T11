"""Kiểm từng lượt trong ảnh, không chỉ so nghiệm cuối."""

import unittest
from examples_class import australia, reduced, vacuum, puzzle
from algorithms.backtracking import BACKTRACKING_SEARCH, CSP
from algorithms.and_or import AND_OR_SEARCH
from algorithms.api import snapshot
from world import ROOT, World
from lab import run


class ClassNotes(unittest.TestCase):
    def execute(self, factory):
        self.rows = []

        def record(var, value, assignment, result):
            self.rows.append((var + str(value), result, dict(assignment)))

        return BACKTRACKING_SEARCH(factory(record))

    def test_australia_eleven_attempts(self):
        solution = self.execute(australia)
        self.assertEqual(list(solution), "WA NT SA Q NSW V T".split())
        self.assertEqual(
            [a for a, r, _ in self.rows], "WAR NTR NTG SAR SAG SAB QR NSWR NSWG VR TG".split()
        )
        self.assertEqual(
            [i for i, (_, r, _) in enumerate(self.rows, 1) if r == "Vi phạm"], [2, 4, 5, 8]
        )
        self.assertEqual("".join(solution.values()), "RGBRGRG")

    def test_six_attempts_and_one_undo(self):
        self.assertEqual(self.execute(reduced), {"WA": "R", "Q": "R", "NT": "G"})
        self.assertEqual(self.rows[4], ("QG", "Quay lui", {"WA": "R"}))
        self.assertEqual(
            [a for a, r, _ in self.rows if r != "Quay lui"], "WAR QG NTR NTG QR NTG".split()
        )

    def test_puzzle(self):
        self.assertEqual(list(self.execute(puzzle).values()), [1, 2, 3, 4, 5, 6, 7, 8, 0])

    def test_vacuum(self):
        self.assertEqual(self.execute(vacuum), {"P": "A", "S(A)": "C", "S(B)": "C"})

    def test_empty_and_failure(self):
        self.assertEqual(self.execute(lambda r: CSP({}, r)), {})
        self.assertIsNone(self.execute(lambda r: CSP({"X": [1], "Y": [1]}, r, [("X", "Y")])))
        self.assertEqual(self.rows[-1][-1], {})

    def test_bfs_child_is_not_queued(self):
        for key, goal, count in [
            ("sprout", (4, 5), 2),
            ("sprout", (6, 5), 14),
            ("lotus", (12, 6), 52),
            ("cider", (8, 5), 11),
        ]:
            p = snapshot(World(ROOT / "maps" / (key + ".json")), key, 0, goal)
            r = run("bfs", p)
            self.assertEqual(len(r.visited), count)
            self.assertNotIn(goal, r.visited)
            self.assertNotIn(goal, r.frames[-1].frontier)
            self.assertEqual(r.path[-2], r.visited[-1])
            self.assertEqual(r.path[-1], goal)

    def test_and_or_depth_limit(self):
        def policy(depth):
            return AND_OR_SEARCH(
                0, lambda i: [("go", {"ok": i + 1})], lambda i: i == 2, max_depth=depth
            )

        self.assertIsNone(policy(1))
        self.assertEqual(policy(2).branches["ok"].action, "go")


class ForwardCheckingPractice(unittest.TestCase):
    def test_restore_failed_branch(self):
        from algorithms.forward_checking import BACKTRACKING_SEARCH as fc

        log = []
        csp = reduced(lambda v, x, a, r: log.append((v, x, r)))
        self.assertEqual(fc(csp), {"WA": "R", "Q": "R", "NT": "G"})
        self.assertIn(("Q", "G", "Miền rỗng"), log)
        self.assertIn(("Q", "G", "Quay lui"), log)
        self.assertEqual(list(csp.domains["NT"]), ["G"])

    def test_restore_unsatisfiable(self):
        from algorithms.forward_checking import BACKTRACKING_SEARCH as fc

        csp = CSP({"X": [1], "Y": [1]}, lambda *items: None, [("X", "Y")])
        self.assertIsNone(fc(csp))
        self.assertEqual(csp.domains, {"X": [1], "Y": [1]})
