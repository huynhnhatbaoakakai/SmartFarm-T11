import os, sys
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import App, pg, FARMS

if __name__ == "__main__":
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "review")
    path.mkdir(parents=True, exist_ok=True)
    app = App((1280, 870), collection=True)
    for i, (key, _) in enumerate(FARMS):
        app.open_farm(i)
        app.tick(1.25)
        app.draw()
        pg.image.save(app.screen, path / (key + ".png"))
        app.grid = app.coords = True
        app.scene.goal = [(4, 5), (12, 6), (8, 5)][i]
        app.draw()
        pg.image.save(app.screen, path / (key + "_grid.png"))
    pg.quit()
