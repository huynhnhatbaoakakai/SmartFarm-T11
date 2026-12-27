"""Optional silent capture of actual frames. Requires ffmpeg on PATH, separate from gameplay."""

import os
import sys
import subprocess
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import App, pg


def record(filename):
    app = App((1280, 870), collection=True)
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x870",
        "-r",
        "30",
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-preset",
        "veryfast",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(filename),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as output:
        # Fixed manual input replay, one frame every 1/30 second.
        for idx, keys, goal, seconds in [
            (0, "dddd", (6, 5), 3),
            (1, "ddddddddd", (12, 6), 5),
            (2, "dddd", (8, 5), 3.5),
            (2, "wdddds", (8, 5), 4),
        ]:
            app.open_farm(idx)
            app.scene.goal = goal
            for frame in range(round(seconds * 30)):
                step = frame - 27
                if 0 <= step < 8 * len(keys) and step % 8 == 0:
                    key = ord(keys[step // 8])
                    for typ in [pg.KEYDOWN, pg.KEYUP]:
                        app.handle(pg.event.Event(typ, key=key))
                app.tick(1 / 30)
                app.draw()
                output.stdin.write(pg.image.tobytes(app.screen, "RGB"))
            assert app.w.bots[0].pos == goal
            print(idx, app.w.bots[0].pos, app.w.bots[0].steps, app.spent[0])
        output.stdin.close()
        if output.wait():
            raise RuntimeError("ffmpeg failed")
    pg.quit()


if __name__ == "__main__":
    record(sys.argv[1] if len(sys.argv) > 1 else "SmartFarm_V5.mp4")
