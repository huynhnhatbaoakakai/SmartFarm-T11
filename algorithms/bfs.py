"""TV1 • Lab BFS. Thử đích khi sinh con, trước khi đưa vào frontier."""

from collections import deque
from .api import Frame, Problem, Result
from .routing import Node, child_node, solution, failure, valid_endpoints


def BFS(problem):
    frames = []
    # B1. Đặt robot tại gốc. Gốc có depth = 0, parent = None.
    node = Node(problem.initial_state)
    # Trường hợp biên S = G không cần lấy nút nào ra.
    if problem.is_goal(node.state):
        return solution(node, frames, "Gốc đã là đích. Chưa POP lần nào.")

    # B2. deque giữ thứ tự FIFO. Hai set dưới giúp kiểm tra trùng nhanh.
    frontier = deque([node])
    frontier_states = {node.state}
    # Ô đang chờ chưa được xem là đã mở rộng.
    explored = set()
    while frontier:
        # B3. Đầu trái luôn là nút cũ nhất đang đợi.
        node = frontier.popleft()
        # Chuyển ô từ tập đang chờ sang tập đã xét.
        frontier_states.remove(node.state)
        explored.add(node.state)
        added = []

        # Chụp Q sau lượt xét để giao diện phát chậm, không sửa Q thật.
        def record():
            frames.append(
                Frame(node.state, node.depth, 0, tuple(added), tuple(n.state for n in frontier))
            )

        # B4. Phải, xuống, trái, lên. Thứ tự này quyết định đường khi hòa.
        for action in problem.actions(node.state):
            child = child_node(problem, node, action)
            # Bỏ cả ô đã xét và ô còn chờ để không tạo hai bản cùng ô.
            if child.state not in explored and child.state not in frontier_states:
                # B5. Dừng ngay khi sinh con đích. parent đã đủ để truy đường.
                if problem.is_goal(child.state):
                    record()  # Đích chưa vào Q nên không xuất hiện ở cột thêm.
                    return solution(
                        child, frames, f"FIFO. Sinh đích {child.state} thì dừng, chưa POP đích."
                    )
                # B6. Con mới nối cuối, luôn đứng sau phần còn lại của tầng trước.
                frontier.append(child)
                frontier_states.add(child.state)
                added.append(child.state)
        record()
    # Hết Q mà không thấy đích. Vẫn giữ lịch sử để giải thích thất bại.
    return failure([f.cell for f in frames], frames)


def solve(problem: Problem) -> Result:
    if not valid_endpoints(problem):
        return Result(note="Cần chọn một ô đích hợp lệ.")
    # Phím V chỉ đổi thời điểm thử đích của BFS.
    if problem.profile == "aqua":
        from .bfs_aqua import solve as aqua_bfs

        return aqua_bfs(problem)
    return BFS(problem)
