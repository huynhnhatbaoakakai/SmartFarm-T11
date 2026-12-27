"""Checks for the Claude Sprout art pack and renderer (the 17 original tests are untouched)."""

import os
import shutil
import tempfile
import unittest
import warnings
from collections import Counter
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame as pg

import claude_sprout
import sprout as legacy
from main import App
from world import CROPS, ROOT, World

PACK = ROOT / "assets" / "claude"


def palette():
    out = set()
    for line in (PACK / "palette.gpl").read_text(encoding="utf8").splitlines()[4:]:
        r, g, b = (int(v) for v in line.split("\t")[0].split())
        out.add((r, g, b))
    return out


class PackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg.display.init()
        claude_sprout.clear_cache()
        cls.pack = claude_sprout.load_pack()

    def test_pack_complete_and_sized(self):
        p = self.pack
        for k in ("tower", "barn", "charger", "glass"):
            self.assertEqual(p["buildings"][k].get_size(), (64, 64), k)
            self.assertIn(k, p["shadows"])
        for m in range(16):
            self.assertEqual(p["terrain"][f"road_{m:02d}"].get_size(), (32, 32))
            self.assertEqual(p["terrain"][f"bed_{m:02d}"].get_size(), (32, 32))
        for k in CROPS:
            self.assertEqual(len(p["crops"][k]), 2)
            for s in p["crops"][k]:
                self.assertEqual(s.get_size(), (32, 32))
        for name in ("Aqua", "Terra", "Scout"):
            for facing in claude_sprout.FACINGS:
                for f in (0, 1):
                    self.assertEqual(p["robots"][f"{name}_{facing}_{f}"].get_size(), (32, 32))
            self.assertIn(f"{name}_blink", p["robots"])

    def test_binary_alpha_and_one_palette(self):
        pal = palette()
        groups = [self.pack["buildings"], self.pack["terrain"], self.pack["robots"], self.pack["fx"]]
        sprites = [s for g in groups for s in g.values()]
        sprites += [s for v in self.pack["crops"].values() for s in v]
        for s in sprites:
            w, h = s.get_size()
            for y in range(h):
                for x in range(w):
                    c = s.get_at((x, y))
                    self.assertIn(c.a, (0, 255))
                    if c.a:
                        self.assertIn((c.r, c.g, c.b), pal)

    def test_shadows_use_one_flat_tint(self):
        for k, s in self.pack["shadows"].items():
            seen = {tuple(s.get_at((x, y))) for y in range(s.get_height()) for x in range(s.get_width())}
            self.assertLessEqual(len(seen - {(0, 0, 0, 0)}), 1, k)

    def test_no_square_platform_under_buildings(self):
        for k, s in self.pack["buildings"].items():
            corners = [s.get_at(p).a for p in ((0, 0), (63, 0), (0, 63), (63, 63))]
            self.assertEqual(corners, [0, 0, 0, 0], k)
            opaque = sum(s.get_at((x, y)).a > 0 for y in range(64) for x in range(64))
            self.assertLess(opaque / 4096, 0.85, k)

    def test_names_do_not_clash_with_scenery_glob(self):
        # scenery.py looks up assets/*/<name>.png and needs exactly one hit
        assets = ROOT / "assets"
        for name in ("barn", "tower", "charger", "glass", "Aqua", "Terra", "Scout",
                     "cabbage", "tomato", "corn", "carrot", "grass", "road", "soil"):
            hits = list(assets.glob("*/" + name + ".png"))
            self.assertLessEqual(len(hits), 1, name)
            for h in hits:
                self.assertNotEqual(h.parent.name, "claude")

    def test_independent_of_other_entries(self):
        src = (ROOT / "claude_sprout.py").read_text(encoding="utf8").lower()
        for word in ("sprout_v2", "sprout_v3", "sprout_v4", "astra", "meadow"):
            self.assertNotIn(word, src)


class SceneTests(unittest.TestCase):
    def setUp(self):
        self.app = App((1280, 870))
        self.app.switch(-1)

    def test_main_uses_claude_scene(self):
        a = self.app
        self.assertIsInstance(a.scene, claude_sprout.ClaudeSprout)
        self.assertEqual(a.scene.base.get_size(), (640, 384))
        frame = a.scene.draw(0, 0, False, False, None)
        self.assertEqual(frame.get_size(), (1280, 768))
        self.assertEqual(a.worldrect, pg.Rect(0, 62, 1280, 768))

    def test_map_rules_unchanged(self):
        w = self.app.w
        self.assertEqual((w.w, w.h, w.tile), (20, 12, 64))
        self.assertEqual(w.cost, {"grass": 1, "road": 1})
        self.assertEqual(Counter(w.terrain.values()), Counter(
            road=104, grass=96, cabbage=6, tomato=6, corn=6, carrot=6,
            tower=4, barn=4, charger=4, glass=4))
        self.assertEqual(sum(w.walkable(c) for c in w.terrain), 200)
        self.assertEqual([(b.name, b.pos) for b in w.bots],
                         [("Aqua", (2, 5)), ("Terra", (17, 6)), ("Scout", (9, 9))])

    def test_exact_2x_pixels(self):
        frame = self.app.scene.draw(0.0, 0, False, False, None)
        for y in range(0, 768, 2):
            for x in range(0, 1280, 22):
                c = frame.get_at((x, y))
                self.assertEqual(c, frame.get_at((x + 1, y)))
                self.assertEqual(c, frame.get_at((x, y + 1)))

    def test_four_facings_without_timing_change(self):
        a, s = self.app, self.app.scene
        for key, facing in ((pg.K_d, "right"), (pg.K_s, "down"), (pg.K_a, "left"), (pg.K_w, "up")):
            a.handle(pg.event.Event(pg.KEYDOWN, key=key))
            a.handle(pg.event.Event(pg.KEYUP, key=key))
            a.tick(0.05)
            s.draw(a.t, a.active, False, False, None)
            self.assertEqual(s._dirs[0], facing)
            self.assertLess(a.w.bots[0].progress, 1)
            a.tick(1 / 6)
            self.assertEqual(a.w.bots[0].progress, 1)
        self.assertEqual(a.w.bots[0].pos, (2, 5))
        self.assertEqual(a.w.bots[0].steps, 4)

    def test_grid_coords_flag_and_practice(self):
        a = self.app
        for key in (pg.K_g, pg.K_c):
            a.handle(pg.event.Event(pg.KEYDOWN, key=key))
            a.handle(pg.event.Event(pg.KEYUP, key=key))
        a.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(288, 414)))
        self.assertEqual(a.scene.goal, (4, 5))
        a.draw()
        a.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_b))
        self.assertTrue(a.w.empty)
        self.assertIsInstance(a.scene, claude_sprout.ClaudeSprout)
        self.assertEqual(sum(a.w.walkable(c) for c in a.w.terrain), 240)
        a.draw()

    def test_pack_is_cached_between_scenes(self):
        first = self.app.scene.pack
        self.app.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_b))
        self.assertIs(self.app.scene.pack, first)


class FallbackTests(unittest.TestCase):
    def test_missing_pack_falls_back_to_original_board(self):
        pg.display.init()
        pg.font.init()
        tmp = Path(tempfile.mkdtemp())
        try:
            shutil.copytree(PACK, tmp / "claude")
            (tmp / "claude" / "sprites" / "buildings" / "barn_64.png").unlink()
            old = claude_sprout.ASSETS
            claude_sprout.ASSETS = tmp / "claude"
            claude_sprout.clear_cache()
            with warnings.catch_warnings(record=True):
                warnings.simplefilter("always")
                scene = claude_sprout.Sprout(World(ROOT / "maps/sprout.json"))
            self.assertIsInstance(scene, legacy.Sprout)
        finally:
            claude_sprout.ASSETS = old
            claude_sprout.clear_cache()
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
