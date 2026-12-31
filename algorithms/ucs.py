"""Mở rộng • UCS theo AI_Search_Lab. Ưu tiên g, chỉ thử đích sau khi lấy ra."""

from heapq import heappop, heappush
from itertools import count
from .api import Frame, Problem, Result
from .routing import Node, child_node, solution, failure, valid_endpoints


def UCS(problem):
    # Biến đếm phá hòa khi hai g bằng nhau, tránh so sánh hai Node.
    serial = count()
    frontier = []

    # heap ưu tiên phần tử đầu tiên của tuple, ở đây là g.
    def enqueue(node):
        heappush(frontier, (node.path_cost, next(serial), node))

    node = Node(problem.initial_state, path_cost=0)
    enqueue(node)
    # Ghi giá nhỏ nhất từng thấy tại mỗi ô để ngăn đường đắt hơn.
    frontier_cost = {node.state: 0}
    explored = set()
    frames = []

    def save(node, added):
        # Chỉ hiện bản tốt nhất chưa xét. Bản cũ chỉ còn nằm trong heap vật lý.
        pending = tuple(
            n.state
            for g, _, n in sorted(frontier)
            if n.state not in explored and g == frontier_cost[n.state]
        )
        frames.append(Frame(node.state, node.path_cost, 0, tuple(added), pending))

    while frontier:
        # Một ô có thể có bản cũ và bản mới cùng nằm trong heap.
        _, _, node = heappop(frontier)
        # Bản có g nhỏ hơn đã được lấy trước. Bỏ qua bản cũ khi gặp lại.
        if node.state in explored:
            continue
        # Nếu sinh G phí 9 rồi cải thiện còn 5, chỉ chốt G lúc lấy nó ra.
        if problem.is_goal(node.state):
            save(node, [])
            return solution(node, frames, "UCS chọn g nhỏ nhất. Chỉ kết luận khi POP đích.")
        explored.add(node.state)
        added = []
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            if child.state in explored:
                continue
            # Giảm g thì đẩy phiên bản mới với cha mới. Hòa giữ cha cũ.
            if child.state not in frontier_cost or child.path_cost < frontier_cost[child.state]:
                frontier_cost[child.state] = child.path_cost
                enqueue(child)
                added.append(child.state)
        save(node, added)
    return failure([f.cell for f in frames], frames)


def solve(problem: Problem) -> Result:
    if not valid_endpoints(problem):
        return Result(note="Cần chọn một ô đích hợp lệ.")
    if min(problem.costs.values()) < 0:
        raise ValueError("UCS cần phí không âm.")
    return UCS(problem)
