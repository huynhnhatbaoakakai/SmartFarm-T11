"""Sự kiện thay đổi dữ liệu thật. Cây quyết định chuyển số đo thành yêu cầu."""

from random import Random
from algorithms.and_or import AND_OR_SEARCH
from algorithms.irrigation import DRY
from world import NAMES


def policy():
    """OR chọn thao tác có thể xử lý đủ các tín hiệu, kể cả mưa giữa đường."""
    def actions(state):
        if state == "đầu":
            yield "đo", {"khô": "gửi", "ẩm": "xong"}
        elif state == "gửi":
            yield "WATER", {"ổn định": "xong", "mưa": "lại"}
        elif state == "lại":
            yield "đo lại", {"khô": "giữ", "ẩm": "hủy"}
        elif state in ("giữ", "hủy"):
            yield state, {"ok": "xong"}

    return AND_OR_SEARCH("đầu", actions, lambda s: s == "xong", max_depth=5)


def observe(farm, unit, crop):
    """Chỉ công bố số đo sau khi tới luống. Mức ưu tiên tăng khi phát hiện sâu."""
    m = farm.manager
    crop.last_inspected = m.now
    farm.log(f"[{unit.id}] {NAMES[crop.crop_type]} ẩm {crop.moisture}% "
             f"dinh dưỡng {crop.nutrition}% " + ("có sâu" if crop.pest_status else "khỏe" if crop.health == 100 else "cần chăm"))
    priority = 10 if crop.pest_status else 3
    signal = "khô" if crop.moisture < DRY else "ẩm"
    branch = farm.policy.branches[signal]
    farm.log(f"[AND–OR] {crop.id} {signal} → {branch.action}")
    if branch.action == "WATER":
        m.request("WATER", crop.id, priority, crop.demand("WATER"))
    if crop.demand("FERTILIZE"):
        m.request("FERTILIZE", crop.id, priority, crop.demand("FERTILIZE"))
    if crop.pest_status:
        farm.log(f"[{unit.id}] Cảnh báo sâu tại {crop.id}, ưu tiên kiểm tra lại")
        farm.follow_up[crop.id] = m.now + 24


class Environment:
    """Bật tắt độc lập từng biến cố định kỳ. Seed quyết định luống chịu tác động."""

    periods = {"dry": 20, "nutrition": 32, "pest": 103, "rain": 173,
               "obstacle": 127, "rival": 211}

    def __init__(self, seed):
        self.rng = Random(seed)
        self.enabled = {"dry", "nutrition"}
        self.weather = "Nắng"
        self.until = 0
        self.reopen = 0
        self.rival_until = 0

    def tick(self, farm):
        now = farm.manager.now
        if now >= self.until:
            self.weather = "Nắng"
        if now >= self.reopen:
            farm.routes.closed = frozenset()
        if now >= self.rival_until:
            farm.rival = None
        for key, interval in self.periods.items():
            if key in self.enabled and now % interval == 0:
                self.trigger(farm, key)

    def trigger(self, farm, key, amount=None):
        """Áp dụng một sự kiện, không thay terrain hay giá bước trong JSON."""
        now = farm.manager.now
        crops = list(farm.crops.values())
        if key == "rain":
            self.weather, self.until = "Mưa", now + 15
            gain = 65 if amount is None else amount
            farm.log(f"[Mưa] +{gain}% độ ẩm")
            for crop in crops:
                crop.moisture = min(100, crop.moisture + gain)
                task = farm.manager.live.get(("WATER", crop.id))
                if task:
                    # Cảm biến tại luống cho kết quả ngay, Scout còn phải tới kiểm chứng.
                    node = farm.policy.branches["khô"].branches["mưa"]
                    signal = "khô" if crop.moisture < DRY else "ẩm"
                    act = node.branches[signal].action
                    farm.log(f"[AND–OR] {node.action} {crop.id} {signal} → {act}")
                    if act == "hủy":
                        farm.cancel(task, "đủ ẩm sau mưa")
                    farm.inspect(crop.id)
        elif key in ("drought", "dry"):
            if key == "drought":
                self.weather, self.until = "Hạn", now + 15
            loss = 55 if key == "drought" else 8
            for crop in crops:
                crop.moisture = max(0, crop.moisture - loss)
            farm.log(f"[Đất] Độ ẩm giảm {loss}%")
        elif key in ("nutrition", "pest"):
            crop = self.rng.choice(crops)
            if key == "nutrition":
                crop.nutrition = max(0, crop.nutrition - (amount or 18))
                farm.log(f"[Đất] {crop.id} dinh dưỡng còn {crop.nutrition}%")
            else:
                crop.pest_status = not crop.pest_status
                farm.log(f"[Sâu] {crop.id} " + ("xuất hiện" if crop.pest_status else "đã hết"))
                farm.inspect(crop.id)
        elif key in ("obstacle", "rival"):
            busy = {u.position for u in farm.units.values()} | {farm.rival} | farm.routes.closed
            next_cells = [u.current_path[0] for u in farm.units.values() if u.current_path]
            near = [q for q, _ in farm.world.neighbors(farm.units["Scout"].position)]
            options = near if key == "rival" else next_cells + near
            cell = next((q for q in options if q not in busy), None)
            if cell is not None:
                if key == "obstacle":
                    farm.routes.closed = frozenset({cell})
                    self.reopen = now + 18
                else:
                    farm.rival = cell
                    self.rival_until = now + 16
                farm.log(f"[Môi trường] {key} {cell}")
        else:
            raise ValueError("Sự kiện không hợp lệ")
