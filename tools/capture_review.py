"""Render two standard comparison frames and a map-only view offline."""
import os
import sys
from pathlib import Path
from collections import Counter

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from main import App, pg


def capture():
    dest = root / "review"
    dest.mkdir(exist_ok=True)
    app = App((1280, 870))
    app.switch(-1)
    app.tick(1.25)
    w = app.w
    assert (w.theme, w.w, w.h, w.tile) == ("sprout", 20, 12, 64)
    assert [(b.name, b.pos) for b in w.bots] == [
        ("Aqua", (2, 5)), ("Terra", (17, 6)), ("Scout", (9, 9))
    ]
    assert w.cost == {"grass": 1, "road": 1}
    assert Counter(w.terrain.values()) == Counter(
        road=104, grass=96, cabbage=6, tomato=6, corn=6, carrot=6,
        tower=4, barn=4, charger=4, glass=4
    )
    assert app.worldrect == pg.Rect(0, 62, 1280, 768), "Disable any outer border"
    assert not (app.grid or app.coords or w.empty or app.active)
    app.mouse = (-1, -1)
    app.draw()
    pg.image.save(app.screen, dest / "normal.png")
    pg.image.save(app.screen.subsurface(app.worldrect), dest / "map.png")
    for key in (pg.K_g, pg.K_c):
        app.handle(pg.event.Event(pg.KEYDOWN, key=key))
        app.handle(pg.event.Event(pg.KEYUP, key=key))
    app.handle(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=(288, 414)))
    assert app.grid and app.coords and app.scene.goal == (4, 5)
    app.draw()
    pg.image.save(app.screen, dest / "grid.png")
    print("Saved normal.png, map.png and grid.png in", dest)


if __name__ == "__main__":
    try:
        capture()
    finally:
        pg.quit()
