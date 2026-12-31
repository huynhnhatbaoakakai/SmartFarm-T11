"""Thực thi điểm dừng của Terra, Scout và bài CSP nước.

Cùng bộ xử lý cho lab.py và pygame. Tách kế hoạch bất biến ra khỏi kho
đang dùng. Chỉ ghi kết quả sau khi robot thực sự tới ô kề mục tiêu.
"""

from algorithms.missions import SITES, Planner


class RoleState:
    def __init__(self, problem, result, module):
        self.result = result
        self.completed = 0
        self.badges = {}
        self.observations = []
        self.score = None
        self.response = None
        self.supplied = {}
        self.module = module
        self.inventory = {}
        self.depot = {}
        # Mỗi phím khởi tạo một ca độc lập. Terra mang sẵn lô phân đầu.
        if module == "hill_climbing":
            self.inventory = {"N": 3}
        elif module == "backtracking" and problem.robot != "Aqua":
            self.inventory, self.depot = {"K": 1}, {"N": 1}
        elif module in ("backtracking", "and_or"):
            self.inventory = {"nước": 1 if module == "and_or" else 4}
        # Kiểm tra vị trí thực bằng cùng tập ô phục vụ với Planner.
        self.valid = Planner(problem).cells
        self.centers = {}
        for site, kind in SITES.items():
            cells = [q for q, v in problem.terrain.items() if v == kind]
            if cells:
                self.centers[site] = tuple(round((sum(v) / len(v) + 0.5) * 64) for v in zip(*cells))

    def apply(self, index, cell):
        """Luôn xử lý mốc tiếp theo, kể cả nhiều mốc chung chỉ số path."""
        if self.completed >= len(self.result.stops):
            raise ValueError("Đã xử lý hết các mốc.")
        # completed vừa là số giao dịch đã xong, vừa là chỉ số mốc kế.
        stop = self.result.stops[self.completed]
        if index != stop.index or self.result.path[index] != cell:
            raise ValueError("Chưa tới điểm thực hiện.")
        site, e = stop.site, stop.effect
        # Cờ cuối chỉ yêu cầu tới nơi, không tiêu hao thêm vật tư.
        if site == "flag" and e is None:
            self.completed += 1
            return
        if not e or cell not in self.valid.get(site, ()):
            raise ValueError("Sai ô phục vụ hoặc thiếu hành động.")
        item, n = e.item, e.amount
        if e.verb == "load":
            # Không trộn hai loại phân. Chỉ đổi sau khi dùng hết lô trước.
            if site != "K" or n <= 0 or any(self.inventory.values()) or self.depot.get(item, 0) < n:
                raise ValueError("Không thể nhận lô phân ở kho.")
            # Giảm tồn kho trước khi đưa lô mới vào túi Terra.
            self.depot[item] -= n
            self.inventory = {item: n}
        elif e.verb == "fill":
            if site != "T" or item != "nước" or n != 4 or item not in self.inventory:
                raise ValueError("Chỉ nạp đầy tại tháp.")
            self.inventory[item] = n
        elif e.verb in ("feed", "water"):
            if site not in ("A", "B", "C", "D") or n <= 0 or self.inventory.get(item, 0) < n:
                raise ValueError("Không đủ vật tư hoặc sai luống.")
            if (e.verb == "water") != (item == "nước"):
                raise ValueError("Loại vật tư không phù hợp.")
            if self.module == "and_or" and self.observations != ["dry", "dry"]:
                raise ValueError("Scout phải xác nhận khô cả hai lần.")
            # Mọi kiểm tra đã qua. Chỉ đến đây mới trừ lượng được giao.
            self.inventory[item] -= n
            self.supplied[site] = (item, n)
            self.badges[site] = f"{site} +{n}{item}" if e.verb == "feed" else f"{site} 90%"
        elif e.verb == "sense":
            if site != "C" or item not in ("wet", "dry"):
                raise ValueError("Kết quả đo không hợp lệ.")
            # Giữ cả hai tín hiệu, tránh tưới lại nếu lần thứ hai đã đủ ẩm.
            self.observations.append(item)
            self.badges[site] = "C khô" if item == "dry" else "C ẩm"
        elif e.verb == "score":
            # Điểm ở nút lá của phản ứng bất lợi nhất, tách khỏi phí đi đường.
            if site not in ("A", "B"):
                raise ValueError("Sai vị trí kiểm tra.")
            self.score, self.response = n, item
            self.badges[site] = f"{site} +{n}"
        else:
            raise ValueError("Không nhận ra nhiệm vụ.")
        self.completed += 1

    # Cùng chuỗi trạng thái xuất hiện trong cả terminal và bảng bên phải.
    def summary(self):
        if self.module == "minimax":
            return (
                "Chờ Scout tới lối đã chọn"
                if self.score is None
                else f"MIN chọn phản ứng {self.response}  ·  Nhận {self.score} điểm"
            )
        item, n = next(iter(self.inventory.items()))
        if self.module == "and_or":
            measured = " → ".join("khô" if x == "dry" else "ẩm" for x in self.observations)
            return f"Nước {n}/4  ·  Đo {measured or '—'}" + (
                "  ·  Đã tưới" if self.supplied else ""
            )
        stock = f"  ·  Kho N {self.depot['N']}" if self.depot else ""
        return f"Còn {n} {item}{stock}  ·  Đã cấp {', '.join(self.supplied) or '—'}"
