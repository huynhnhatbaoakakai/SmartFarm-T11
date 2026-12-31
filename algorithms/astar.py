"""TV1 • A_STAR_SEARCH theo notebook Greedy_AStar, với bản ghi riêng để phát lại."""

from .api import Frame, Cell, Problem, Result
from .routing import Node, PriorityQueue, child_node, solution, valid_endpoints, failure


# Khoảng cách lưới không có chéo, tạm bỏ qua vật cản.
def manhattan(a: Cell, b: Cell) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def A_STAR_SEARCH(problem, record=True):
    # B1. Lấy cận dưới cho phí mỗi bước. Không đưa ô cấm vào bảng phí.
    minimum = min(problem.costs.values())
    if minimum < 0:
        raise ValueError("A* cần phí không âm.")

    def h(state):
        # Hệ số này bảo đảm h nhất quán trên lưới 4 hướng, kể cả ô phí 0.
        return minimum * manhattan(state, problem.goal)

    # g đã trả, h dự đoán phần còn lại. Không trừ h vào pin thật.
    def f(node):
        return node.path_cost + h(node.state)

    node = Node(problem.initial_state)
    # B2. Tương ứng OPEN trong bài chạy tay. explored là CLOSED.
    frontier = PriorityQueue(order_by=f)
    frontier.insert(node)
    explored = set()
    frames = []

    # Chỉ lưu nhật ký khi cần xem POP. Nhiệm vụ nhiều chặng có thể tắt.
    def save(node, added):
        if record:
            frames.append(
                Frame(node.state, node.path_cost, h(node.state), tuple(added), frontier.ordered())
            )

    while frontier:
        # B3. Chọn f nhỏ nhất. Các nút hòa được lấy theo thứ tự chèn.
        node = frontier.pop()
        # B4. Chờ đến lúc POP vì khi sinh đích lần đầu phí có thể còn giảm.
        if problem.is_goal(node.state):
            save(node, [])
            return solution(
                node, frames, "f = g + h. Manhattan × phí nhỏ nhất. Hòa f thì vào trước ra trước."
            )
        # Với h nhất quán, nút đã POP sẽ không cần mở lại.
        explored.add(node.state)
        added = []
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            # B5. Ô mới thì chèn ngay, ô đã đóng thì bỏ qua.
            if child.state not in explored and child.state not in frontier:
                frontier.insert(child)
                added.append(child.state)
            elif child.state in frontier:
                # B6. Cùng ô nên h như nhau. So f cũng là so g.
                existing = frontier.find(child.state)
                if f(child) < f(existing):
                    # Bỏ cả cha cũ. Chèn child để truy được đường rẻ hơn.
                    frontier.remove(existing)
                    frontier.insert(child)
                    added.append(child.state)
        save(node, added)
    # Không còn nút chờ, nên không thể tới đích trong bản đồ này.
    return failure([f.cell for f in frames], frames)


def solve(problem: Problem, *, record=True) -> Result:
    if not valid_endpoints(problem):
        return Result(note="Cần chọn một ô đích hợp lệ.")
    return A_STAR_SEARCH(problem, record)
