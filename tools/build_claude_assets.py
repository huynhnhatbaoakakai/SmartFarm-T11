"""Rebuild every Claude Sprout sprite from the pixel scripts in tools/claude_art.

    python -B tools/build_claude_assets.py

Writes assets/claude/sprites/**.png, assets/claude/manifest.json,
assets/claude/palette.gpl and review sheets in assets/claude/sheets/.
"""

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "claude_art"))

from PIL import Image  # noqa: E402

import buildings  # noqa: E402
import crops  # noqa: E402
import fx  # noqa: E402
import robots  # noqa: E402
import terrain  # noqa: E402
from palette import SHADOW, palette_hex  # noqa: E402

ROOT = HERE.parent
OUT = ROOT / "assets" / "claude"
SPR = OUT / "sprites"


def save(canvas, rel):
    p = SPR / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    canvas.image().save(p)
    return "sprites/" + rel


def shadow_png(canvas, rel):
    mask = canvas.image().split()[3]
    tint = Image.new("RGBA", mask.size, SHADOW)
    img = Image.composite(tint, Image.new("RGBA", mask.size, (0, 0, 0, 0)), mask)
    p = SPR / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    img.save(p)
    return "sprites/" + rel


def main():
    man = {
        "name": "Claude Sprout",
        "version": 1,
        "tile": 32,
        "scale": 2,
        "logical": [640, 384],
        "buildings": {},
        "terrain": {},
        "crops": {},
        "robots": {},
        "fx": {},
    }
    for k, make in buildings.BUILDERS.items():
        c = make()
        man["buildings"][k] = {
            "sprite": save(c, f"buildings/{k}_64.png"),
            "shadow": shadow_png(buildings.make_shadow(k, c), f"shadows/{k}_shadow.png"),
            "cells": [2, 2],
        }
    for k, c in terrain.all_tiles().items():
        man["terrain"][k] = save(c, f"terrain/{k}.png")
    for k, make in crops.BUILDERS.items():
        man["crops"][k] = [save(make(f), f"crops/{k}_{f}.png") for f in (0, 1)]
    for k, c in robots.frames().items():
        man["robots"][k] = save(c, f"robots/{k}.png")
    for k, c in fx.all_fx().items():
        man["fx"][k] = save(c, f"fx/{k}.png")
    man["counts"] = {
        "grass": terrain.GRASS_VARIANTS,
        "calm": terrain.CALM_VARIANTS,
        "road_centres": 3,
    }
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1), encoding="utf8")
    cols = palette_hex()
    gpl = ["GIMP Palette", "Name: Claude Sprout", "Columns: 8", "#"]
    for h in cols:
        r, g, b = (int(h[i:i + 2], 16) for i in (1, 3, 5))
        gpl.append(f"{r:3d} {g:3d} {b:3d}\t{h}")
    (OUT / "palette.gpl").write_text("\n".join(gpl) + "\n", encoding="utf8")
    make_sheets(man)
    print(f"Built {sum(1 for _ in SPR.rglob('*.png'))} sprites, {len(cols)} palette colours -> {OUT}")


def _on(bg, rel, shadow=None, size=None):
    im = Image.open(OUT / rel).convert("RGBA")
    base = Image.new("RGBA", size or im.size, bg)
    if shadow:
        sh = Image.open(OUT / shadow).convert("RGBA")
        base.alpha_composite(sh.crop((0, 0) + base.size))
    base.alpha_composite(im)
    return base


def make_sheets(man):
    """Review sheets (4x nearest-neighbour) for the team."""
    grass, sand, ink = (103, 180, 71, 255), (226, 182, 115, 255), (17, 33, 34, 255)
    sheets = OUT / "sheets"
    sheets.mkdir(exist_ok=True)
    # buildings with their cast shadows
    tiles = [_on(grass, v["sprite"], v["shadow"], (72, 68)) for v in man["buildings"].values()]
    out = Image.new("RGBA", (len(tiles) * (72 * 4 + 16) - 16, 68 * 4), ink)
    for i, t in enumerate(tiles):
        out.paste(t.resize((288, 272), Image.NEAREST), (i * 304, 0))
    out.save(sheets / "buildings.png")
    # robots: rows = robot, columns = facing x frame + blink, alternating ground
    names = ("Aqua", "Terra", "Scout")
    cols = [f"{f}_{n}" for f in ("down", "up", "left", "right") for n in (0, 1)] + ["blink"]
    out = Image.new("RGBA", (len(cols) * 136, len(names) * 136), ink)
    for j, name in enumerate(names):
        for i, col in enumerate(cols):
            t = _on(grass if (i // 2) % 2 == 0 else sand, man["robots"][f"{name}_{col}"])
            out.paste(t.resize((128, 128), Image.NEAREST), (i * 136, j * 136))
    out.save(sheets / "robots.png")
    # crops on their beds, both frames
    out = Image.new("RGBA", (8 * 136, 136), ink)
    for i, (k, frames) in enumerate(man["crops"].items()):
        for f, rel in enumerate(frames):
            t = _on((0, 0, 0, 0), man["terrain"]["bed_15"])
            t.alpha_composite(Image.open(OUT / rel).convert("RGBA"))
            out.paste(t.resize((128, 128), Image.NEAREST), ((2 * i + f) * 136, 0))
    out.save(sheets / "crops.png")
    # terrain autotiles
    keys = [k for k in man["terrain"]]
    per = 12
    out = Image.new("RGBA", (per * 68, ((len(keys) + per - 1) // per) * 68), ink)
    for i, k in enumerate(keys):
        t = Image.open(OUT / man["terrain"][k]).convert("RGBA")
        out.paste(t.resize((64, 64), Image.NEAREST), ((i % per) * 68, (i // per) * 68))
    out.save(sheets / "terrain.png")


if __name__ == "__main__":
    main()
