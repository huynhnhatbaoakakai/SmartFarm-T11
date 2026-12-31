# Nạp hình một lần và giữ trong cache. Fusion kế thừa phần dựng nền và camera.
"""Claude Sprout: 2.5D pixel-art renderer for the Sprout map.

Logical canvas 640 x 384 (20 x 12 cells of 32 px), scaled exactly 2x with
nearest-neighbour to the 1280 x 768 map area. Text, grid and coordinates
are drawn after scaling, exactly like the original board.

All art lives in assets/claude (PNG + manifest.json) and is produced by
tools/build_claude_assets.py; this module only loads and composes it.
If the pack is missing or broken, Sprout() falls back to the original
renderer in sprout.py so the game always starts.
"""

from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path
from random import Random

import pygame as pg
from pygame.draw import ellipse, rect

import sprout as legacy
from scenery import text
from world import CROPS, ROOT

ASSETS = ROOT / "assets" / "claude"
TILE = 32
SCALE = 2
BUILDINGS = ("tower", "barn", "charger", "glass")
FACINGS = ("down", "up", "left", "right")
_CACHE: dict[Path, dict] = {}


def clear_cache():
    _CACHE.clear()


def load_pack(root: Path | None = None) -> dict:
    """Load every sprite once and keep it for later scenes (B, map switch)."""
    base = Path(root or ASSETS).resolve()
    if base in _CACHE:
        return _CACHE[base]
    man = json.loads((base / "manifest.json").read_text(encoding="utf8"))

    def img(rel):
        path = base / rel
        if not path.is_file():
            raise FileNotFoundError(path)
        s = pg.image.load(str(path))
        return s.convert_alpha() if pg.display.get_surface() else s

    pack = {
        "manifest": man,
        "buildings": {k: img(v["sprite"]) for k, v in man["buildings"].items()},
        "shadows": {k: img(v["shadow"]) for k, v in man["buildings"].items()},
        "terrain": {k: img(v) for k, v in man["terrain"].items()},
        "crops": {k: [img(p) for p in v] for k, v in man["crops"].items()},
        "robots": {k: img(v) for k, v in man["robots"].items()},
        "fx": {k: img(v) for k, v in man["fx"].items()},
    }
    missing = [k for k in BUILDINGS if k not in pack["buildings"]]
    missing += [k for k in CROPS if k not in pack["crops"]]
    missing += [f"road_{m:02d}" for m in range(16) if f"road_{m:02d}" not in pack["terrain"]]
    missing += [f"bed_{m:02d}" for m in range(16) if f"bed_{m:02d}" not in pack["terrain"]]
    if missing:
        raise KeyError("Claude Sprout pack is missing: " + ", ".join(missing))
    _CACHE[base] = pack
    return pack


class ClaudeSprout:
    """Same interface as sprout.Sprout: base/frame/overlay/labels, put(), draw()."""

    def __init__(self, w, asset_dir: Path | None = None):
        self.world = w
        self.art = self
        self.goal = None
        self.size = (1280, 768)
        self.logical_size = (w.w * TILE, w.h * TILE)
        self.ambient = True          # crop breeze + beacon blink; off = frozen frames
        self.pack = load_pack(asset_dir)
        self.asset_source = "claude"
        p = self.pack
        self.images = {k: p["buildings"][k] for k in BUILDINGS}
        self.images.update({k: p["crops"][k][0] for k in CROPS})
        for b in w.bots:
            self.images[b.name] = p["robots"].get(f"{b.name}_down_0")
            self.images[b.name + "R"] = p["robots"].get(f"{b.name}_right_0")
        self.reset_pose()

        self.base = pg.Surface(self.logical_size)
        self.work = pg.Surface(self.logical_size)
        self.frame = pg.Surface(self.size)
        self.overlay = pg.Surface(self.size, pg.SRCALPHA)
        self.labels = pg.Surface(self.size, pg.SRCALPHA)
        self._crop_cells: list[tuple[str, int, int, float]] = []
        self._build_base()
        self._build_overlays()

    # ------------------------------------------------------------ static map
    def _kind(self, u, v):
        w = self.world
        u = max(0, min(w.w - 1, u))          # roads run on past the map edge
        v = max(0, min(w.h - 1, v))
        return w.terrain.get((u, v))

    def _mask(self, u, v, test):
        return ((1 if test(self._kind(u, v - 1)) else 0)
                | (2 if test(self._kind(u + 1, v)) else 0)
                | (4 if test(self._kind(u, v + 1)) else 0)
                | (8 if test(self._kind(u - 1, v)) else 0))

    def _build_base(self):
        w, d, tiles = self.world, self.base, self.pack["terrain"]
        counts = self.pack["manifest"]["counts"]
        rng = Random(2026)
        is_road = (lambda k: k == "road")
        is_crop = (lambda k: k in CROPS)
        centres = [tiles["road_15"]] + [tiles[f"road_15_{i}"] for i in range(counts["road_centres"])]
        for (u, v), k in sorted(w.terrain.items(), key=lambda kv: (kv[0][1], kv[0][0])):
            x, y = u * TILE, v * TILE
            if k == "road":
                m = self._mask(u, v, is_road)
                d.blit(centres[(u * 3 + v * 5) % len(centres)] if m == 15 else tiles[f"road_{m:02d}"], (x, y))
                for corner, (du, dv) in (("nw", (-1, -1)), ("ne", (1, -1)), ("sw", (-1, 1)), ("se", (1, 1))):
                    if m & (1 if dv < 0 else 4) and m & (8 if du < 0 else 2) and not is_road(self._kind(u + du, v + dv)):
                        d.blit(tiles[f"road_in_{corner}"], (x, y))
            elif k in CROPS:
                d.blit(tiles[f"bed_{self._mask(u, v, is_crop):02d}"], (x, y))
                self._crop_cells.append((k, x, y, u * 0.9 + v * 1.7))
            elif w.empty:
                d.blit(tiles[f"calm_{rng.randrange(counts['calm'])}"], (x, y))
            else:
                # building cells get calm grass so nothing busy peeks out around the sprite
                if k in BUILDINGS:
                    d.blit(tiles[f"calm_{(u + v) % counts['calm']}"], (x, y))
                else:
                    d.blit(tiles[f"grass_{rng.randrange(counts['grass'])}"], (x, y))
        if not w.empty:
            for k, u, v, a, b in w.objects:
                d.blit(self.pack["shadows"][k], (u * TILE, v * TILE))
            for k, u, v, a, b in w.objects:
                d.blit(self.pack["buildings"][k], (u * TILE, v * TILE))

    def _build_overlays(self):
        w = self.world
        for (u, v) in w.terrain:
            tile = (u * 64, v * 64, 64, 64)
            if not w.walkable((u, v)):
                rect(self.overlay, (64, 20, 44, 96), tile)
            rect(self.overlay, (35, 36, 29, 85), tile, 1)
            rect(self.labels, "#223935", (u * 64 + 9, v * 64 + 43, 46, 18), 3)
            text(self.labels, f"{u},{v}", u * 64 + 32, v * 64 + 52, 12, center=True)

    # ------------------------------------------------------------ HUD icons
    def put(self, d, k, x, y, width, height):
        if k == "cabbage":
            img = self.pack["crops"]["cabbage"][0]
        else:
            img = self.pack["robots"].get(f"{k}_down_0") or self.images.get(k)
        if img is not None:
            d.blit(img, img.get_rect(midbottom=(x, y + 2)))

    # ------------------------------------------------------------ robots
    def reset_pose(self):
        self._dirs = ["down"] * len(self.world.bots)
        self._last = [b.pos for b in self.world.bots]
        self._steps = [b.steps for b in self.world.bots]

    def _update_dirs(self):
        for i, r in enumerate(self.world.bots):
            if r.steps == 0 and self._steps[i] != 0:
                self._dirs[i] = "down"
            src = r.prev if r.progress < 1 else self._last[i]
            dx, dy = r.pos[0] - src[0], r.pos[1] - src[1]
            if dx or dy:
                self._dirs[i] = "right" if dx > 0 else "left" if dx < 0 else "down" if dy > 0 else "up"
            self._last[i] = r.pos
            self._steps[i] = r.steps

    def robot_frame(self, r, i, t):
        robots = self.pack["robots"]
        facing = self._dirs[i]
        if r.progress < 1:
            f = int(r.progress * 4) % 2      # two frames per step, timing unchanged
        elif r.name == "Scout" and self.ambient:
            f = int(t * 2.5 + i) % 2         # gentle hover
        else:
            f = 0
        if facing == "down" and r.progress >= 1 and self.ambient and (t + i * 0.9) % 3.2 > 3.05:
            return robots[f"{r.name}_blink"]
        return robots[f"{r.name}_{facing}_{f}"]

    # ------------------------------------------------------------ frame
    def paint_actor(self,d,r,i,t,x,y):
        d.blit(self.robot_frame(r, i, t), (x, y))

    def paint_foreground(self,s,shown,t):
        pass

    def environment(self,d,t):
        pass

    def draw(self, t, active, grid, coords, cell):
        self._update_dirs()
        w, d, p = self.world, self.work, self.pack
        d.blit(self.base, (0, 0))
        self.environment(d,t)
        if not w.empty:
            for k, x, y, phase in self._crop_cells:
                sway = self.ambient and math.sin(t * 1.8 + phase) > 0.8
                d.blit(p["crops"][k][1 if sway else 0], (x, y))
        if self.goal is not None:
            gx, gy = self.goal[0] * TILE, self.goal[1] * TILE
            rect(d, "#fff8e6", (gx + 1, gy + 1, 30, 30), 1)
            rect(d, "#1c1424", (gx, gy, 32, 32), 1)
            d.blit(p["fx"]["flag_%d" % (int(t * 3) % 2 if self.ambient else 0)], (gx, gy))
        shown = [(i, r) for i, r in enumerate(w.bots) if not (w.empty and i != active)]
        for i, r in sorted(shown, key=lambda ir: ir[1].xy[1]):
            x, y = round(r.xy[0] * TILE), round(r.xy[1] * TILE)
            on_road = w.terrain[r.pos] in ("road","mud","bridge")
            shade = "#b07a46" if on_road else "#3b7a3a"
            if r.name == "Scout":
                ellipse(d, shade, (x + 10, y + 27, 12, 3))
            else:
                ellipse(d, shade, (x + 6, y + 26, 20, 5))
            if i == active:
                d.blit(p["fx"]["reticle"], (x, y))
            self.paint_actor(d,r,i,t,x,y)
        r = w.bots[active]
        x, y = round(r.xy[0] * TILE), round(r.xy[1] * TILE)
        bounce = int(math.sin(t * 5) > 0) if self.ambient else 0
        d.blit(p["fx"]["marker"], (x + 12, y - 7 + bounce))
        s = self.frame
        pg.transform.scale(d, self.size, s)
        self.paint_foreground(s,shown,t)
        if grid:
            s.blit(self.overlay, (0, 0))
        if coords:
            s.blit(self.labels, (0, 0))
        if cell in w.terrain:
            rect(s, "#fffdea", (cell[0] * 64, cell[1] * 64, 64, 64), 3)
        return s


def Sprout(w):
    """Scene factory used by main.py: Claude art, or the original board if
    the asset pack cannot be loaded."""
    try:
        return ClaudeSprout(w)
    except (OSError, KeyError, ValueError, pg.error) as exc:
        msg = f"[Claude Sprout] {exc} - using the original Sprout renderer."
        warnings.warn(msg, RuntimeWarning, stacklevel=2)
        print(msg, file=sys.stderr)
        return legacy.Sprout(w)
