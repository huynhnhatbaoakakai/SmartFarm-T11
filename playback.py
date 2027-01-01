"""Frame-by-frame player for already validated paths. Does not search the map."""

from dataclasses import replace
from lab import ENTRIES, MODULES, NAVIGATION, PRESETS, compare, run
from algorithms.api import Result, snapshot, cost
from algorithms.demo import ROUTES
from algorithms.irrigation import Irrigation, DRY, simulate
from collections import deque
from role_state import RoleState
import traceback
import sys


def report(message):
    """Giữ bản Unicode cho giao diện khi terminal Windows chỉ nhận CP1252."""
    try:
        print(message)
    except UnicodeEncodeError:
        print(message.encode(sys.stdout.encoding, errors="replace").decode(sys.stdout.encoding))


class Player:
    def __init__(self):
        self.name = "demo"
        self.reading = "dry"
        self.profile = "class"
        self.risk = "base"
        self.clear()

    # Hủy toàn bộ dữ liệu của phiên. Giữ profile, reading, risk cho lần chạy sau.
    def clear(self, scene=None):
        self.role = None
        self.irrigation = None
        self.failure = ""
        self.irrigation_stats = {}
        self.extra_request = False
        self.path = deque()
        self.visited = deque()
        self.preview = []
        self.shown = []
        self.paused = False
        self.cooldown = 0
        self.outcome = ""
        self.result = Result()
        self.prices = {}
        self.fee = 0
        self.completed = 0
        self.arrived = 0
        self.active = False
        if scene is not None:
            scene.role = None
            scene.irrigation = None
            scene.last_service = None
            scene.trace = scene.route = scene.checkpoints = ()

    # Phím P chọn mô-đun kế tiếp, chỉ Enter mới thực sự gọi bộ giải.
    def cycle(self, scene):
        self.clear(scene)
        self.name = MODULES[(MODULES.index(self.name) + 1) % len(MODULES)]

    def preset(self, app, map_id, key):
        """Ca demo độc lập. Giữ vị trí robot hiện tại khi dùng P/Enter thay cho phím tắt."""
        name, robot = PRESETS[key]
        if app.w.empty:
            app.open_farm(app.farm)
        else:
            app.reset()
        app.select(next(i for i, b in enumerate(app.w.bots) if b.name == robot))
        self.name = name
        app.scene.goal = ROUTES[map_id][-1] if name in NAVIGATION else None
        app.inspect_ai = True
        app.layout()
        self.start(app, map_id)

    # Chạy một lần khi nhận lệnh. Lưu dữ liệu để phát qua nhiều khung hình.
    def start(self, app, map_id):
        scene = app.scene
        self.clear(scene)
        app.held.clear()
        try:
            if self.name == "demo" and scene.goal is None:
                scene.goal = ROUTES[map_id][-1]
            # Chỉ đọc thế giới khi robot đã đứng yên.
            p = snapshot(app.w, map_id, app.active, scene.goal)
            p = replace(p, reading=self.reading, profile=self.profile, risk=self.risk)
            # lab.run gọi solve rồi kiểm tra đường trước khi dùng.
            result = run(self.name, p)
            # Tạo kho ban đầu riêng cho từng phiên Terra, Scout hoặc CSP nước.
            if result.stops:
                self.role = scene.role = RoleState(p, result, self.name)
            if self.name in NAVIGATION:
                self.prices = compare(p, self.name, result)
        except Exception as exc:
            if not isinstance(exc, ValueError):
                traceback.print_exc()
            self.outcome = str(exc) or type(exc).__name__
            report(self.outcome)
            return
        scene.checkpoints = tuple(result.path[stop.index] for stop in result.stops)
        self.result = result
        self.fee = cost(p, result.path)
        self.visited.extend(result.visited)
        # Bỏ gốc vì robot đã ở đó. visited vẫn cần gốc nếu đã POP.
        self.path.extend(result.path[1:])
        self.preview = result.path
        self.active = bool(self.visited or self.preview)
        self.outcome = result.note
        if result.path:
            self.outcome = f"{ENTRIES[self.name]} · {len(result.path) - 1} bước · phí {cost(p, result.path)} · {len(result.visited)} lượt duyệt"
        if result.note:
            report(result.note)

    def irrigate(self, app, map_id, method):
        # Mỗi lần J/K mở một ca mới để hai thuật toán có cùng điều kiện đầu.
        if app.w.empty:
            app.open_farm(app.farm)
        else:
            app.reset()
        self.name = method
        app.inspect_ai = True
        app.layout()
        problem = replace(snapshot(app.w, map_id, app.active, None), profile=self.profile)
        app.scene.irrigation = self.irrigation = Irrigation(problem, method)
        self.active = True
        self._next_leg(app)

    def request_water(self, kind):
        # Tạo yêu cầu tiếp theo ngay trong phiên, không đổ đầy bình miễn phí.
        session = self.irrigation
        if session.moisture[kind] >= DRY and not self.failure:
            session.moisture[kind] = 10
            self.active = True
            self.extra_request = True
            self.irrigation_stats = {}
            if not session.leg:
                self.outcome = "Đã thêm yêu cầu"

    # Chọn một chặng mới sau khi xử lý xong chặng trước.
    def _next_leg(self, app):
        try:
            leg = self.irrigation.decide()
        except ValueError as exc:
            self.active = False
            self.failure = self.outcome = str(exc)
            return
        if not leg:
            self.active = self.paused = False
            self.outcome = "Đã tưới đủ"
            # So ca chuẩn với cùng điều kiện đầu. Nếu người chơi đã thêm việc,
            # không so với một ca chỉ có bốn yêu cầu.
            if not self.extra_request:
                session = self.irrigation
                other = "bfs" if session.method == "astar" else "astar"
                try:
                    # Chạy đối chứng từ đầu với cùng snapshot, không dùng tài nguyên cuối ca.
                    alternative = simulate(session.problem, other)
                except ValueError:
                    return
                self.irrigation_stats = {
                    s.method: (s.steps, s.spent, s.charges) for s in (session, alternative)
                }
            return
        self.result = leg.result
        self.preview = app.scene.route = leg.result.path
        app.scene.checkpoints = (self.preview[-1],)
        self.outcome = leg.label
        self.cooldown = 0.48

    # Đường đã chọn chỉ thay đổi khi hoàn tất chặng hoặc hủy ca.
    def _irrigation_tick(self, app, bot):
        # tick() đã bảo đảm robot đứng yên. Chỉ tới đây mới có thể tưới.
        session = self.irrigation
        leg = session.leg
        if not leg:
            self._next_leg(app)
            return
        if session.index + 1 < len(leg.result.path):
            x, y = leg.result.path[session.index + 1]
            app.walk((x - bot.pos[0], y - bot.pos[1]))
            if bot.pos != (x, y):
                self.failure = self.outcome = "Đường bị chặn. Bấm J hoặc K để thử lại."
                self.active = False
                return
            # Đã tới được bước hợp lệ mới ghi phí vào bộ đếm pin.
            session.advance(bot.pos)
            self.fee = session.spent
            self.cooldown = 0.19
            return
        session.finish()
        app.scene.last_service = (leg.site, app.t)
        app.scene.route = app.scene.checkpoints = ()
        self.completed += 1
        self.outcome = leg.label + " xong"
        self.cooldown = 0.78
        if not session.pending:
            self._next_leg(app)

    # once=True cho phép phím N vượt qua trạng thái pause và thời gian chờ.
    def tick(self, app, dt, once=False):
        if not self.active or (self.paused and not once):
            return
        self.cooldown -= dt
        bot = app.w.bots[app.active]
        if bot.progress < 1 or (self.cooldown > 0 and not once):
            return
        if self.irrigation:
            self._irrigation_tick(app, bot)
            return
        # Phát thứ tự xét trước. Các ô này có thể không kề nhau.
        if self.visited:
            self.shown.append(self.visited.popleft())
            app.scene.trace = tuple(self.shown)
            self.cooldown = 0.055
            return
        # Chỉ ghi nhận hành động sau khi robot đã đứng yên tại ô phục vụ.
        self.arrived = max(0, len(self.preview) - 1 - len(self.path))
        if self.completed < len(self.result.stops):
            stop = self.result.stops[self.completed]
            if stop.index == self.arrived:
                try:
                    # Giao dịch theo chỉ số ô. Nếu hai mốc trùng ô thì xử lý ở hai nhịp.
                    self.role.apply(self.arrived, bot.pos)
                except ValueError as exc:
                    self.failure = self.outcome = str(exc)
                    self.active = False
                    return
                self.completed += 1
                self.cooldown = 0.65
                app.notice = stop.action
                app.until = app.t + 0.62
                app.scene.route = self.preview
                return
        app.scene.route = self.preview
        if not self.path:
            self.active = False
            self.paused = False
            return
        # Lấy ô kế, đổi tọa độ tuyệt đối thành hướng trước khi gọi World.step.
        x, y = self.path.popleft()
        app.walk((x - bot.pos[0], y - bot.pos[1]))
        if bot.pos != (x, y):
            self.clear(app.scene)
            self.outcome = "Đường bị chặn. Hãy chạy lại."
            return
        self.cooldown = 0.28
