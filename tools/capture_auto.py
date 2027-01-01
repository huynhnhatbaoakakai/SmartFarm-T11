"""Kết xuất màn hình ứng dụng thật ở hai kích thước trình chiếu."""

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import App, pg


def capture(size, index, ticks):
    app = App(size, collection=True)
    app.open_farm(index)
    app.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_F6))
    app.draw()
    for _ in range(ticks):
        app.handle(pg.event.Event(pg.KEYDOWN, key=pg.K_n))
    if index:
        app.auto.selected = app.auto.farm.crops["B"]
    app.draw()
    pg.display.flip()
    pg.image.save(app.screen, f"review/auto_{size[0]}.png")


if __name__ == "__main__":
    capture((1366, 768), 0, 15)
    capture((1920, 1080), 1, 24)
    pg.quit()
