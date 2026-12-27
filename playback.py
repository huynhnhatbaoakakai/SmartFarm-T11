"""Frame-by-frame player for already validated paths. Does not search the map."""

from lab import ENTRIES, MODULES, run
from algorithms.api import snapshot, cost
from algorithms.demo import ROUTES
from collections import deque
import traceback


class Player:
    def __init__(self):
        self.name = "demo"
        self.clear()

    def clear(self, scene=None):
        self.path = deque()
        self.visited = deque()
        self.preview = []
        self.shown = []
        self.paused = False
        self.cooldown = 0
        self.outcome = ""
        self.active = False
        if scene is not None:
            scene.trace = scene.route = ()

    def cycle(self, scene):
        self.clear(scene)
        self.name = MODULES[(MODULES.index(self.name) + 1) % len(MODULES)]

    def start(self, app, map_id):
        scene = app.scene
        self.clear(scene)
        app.held.clear()
        try:
            if self.name == "demo" and scene.goal is None:
                scene.goal = ROUTES[map_id][-1]
            p = snapshot(app.w, map_id, app.active, scene.goal)
            result = run(self.name, p)
        except Exception as exc:
            if not isinstance(exc, (NotImplementedError, ValueError)):
                traceback.print_exc()
            self.outcome = str(exc) or type(exc).__name__
            print(self.outcome)
            return
        self.visited.extend(result.visited)
        self.path.extend(result.path[1:])
        self.preview = result.path
        self.active = bool(self.visited or self.preview)
        self.outcome = result.note
        if result.path:
            self.outcome = f"{ENTRIES[self.name]} · {len(result.path)-1} bước · phí {cost(p,result.path)} · {len(result.visited)} lượt duyệt"
        if result.note:
            print(result.note)

    def tick(self, app, dt, once=False):
        if not self.active or (self.paused and not once):
            return
        self.cooldown -= dt
        bot = app.w.bots[app.active]
        if bot.progress < 1 or (self.cooldown > 0 and not once):
            return
        if self.visited:
            self.shown.append(self.visited.popleft())
            app.scene.trace = tuple(self.shown)
            self.cooldown = 0.055
            return
        app.scene.route = self.preview
        if not self.path:
            self.active = False
            self.paused = False
            return
        x, y = self.path.popleft()
        app.walk((x - bot.pos[0], y - bot.pos[1]))
        if bot.pos != (x, y):
            self.clear(app.scene)
            self.outcome = "Đường bị chặn. Hãy chạy lại."
            return
        self.cooldown = 0.28
