# Bắt đầu đọc code từ đâu?

Chạy `python lab.py bfs --goal 4 5 --trace` ở thư mục có main.py. Mở [BFS](bfs.py) trước, đặt breakpoint ở frontier.popleft() và problem.is_goal(child.state). Sau đó mở [API](api.py) để xem problem.actions loại ô ngoài map, cây và robot khác. Toàn bộ tệp trong thư mục này chạy độc lập với pygame.

```mermaid
flowchart TD
    UI["main.py nhận phím"] --> P["playback.Player.start"]
    P --> S["snapshot từ World"]
    CLI["lab.py cli"] --> S
    S --> R["lab.run"]
    R --> D["solve trong algorithms"]
    D --> M["Planner nối chặng nhiệm vụ"]
    M --> A["A* tới ô kề"]
    D --> V["validate Result"]
    A --> V
    V --> C["In bảng CLI"]
    V --> B["Player.tick"]
    B --> I["inspector.py và fusion.py"]
    B --> W["World.step kiểm va chạm"]
```

## Đối chiếu với tài liệu

| Tệp | Hàm cần xem | Mốc đối chiếu |
|---|---|---|
| [bfs.py](bfs.py) | BFS | AI Search Lab, thử gốc rồi thử con mới trước enqueue. deque và frontier_states tách khỏi explored |
| [bfs_aqua.py](bfs_aqua.py) | solve | Sổ Aqua tr. 27, thử đích khi POP, chọn bằng V |
| [astar.py](astar.py) | A_STAR_SEARCH | Greedy_AStar, tìm existing rồi remove và insert nếu f giảm. Không mở lại explored với h nhất quán của map |
| [ucs.py](ucs.py) | UCS | AI Search Lab, frontier_cost, bỏ bản đã xét. Hòa g thì ưu tiên thứ tự vào |
| [hill_climbing.py](hill_climbing.py) | HILL_CLIMBING | Hill_Climbing, chọn max, dừng khi điểm không tăng. Lịch là trạng thái, điểm bằng âm chi phí |
| [backtracking.py](backtracking.py) | BACKTRACKING_SEARCH, BACKTRACK | Ảnh 2 và notebook CSP_Backtracking, biến đầu chưa gán. Không tự chọn MRV hay gọi INFERENCE |
| [and_or.py](and_or.py) | AND_OR_SEARCH, OR_SEARCH, AND_SEARCH | Notebook AND_OR_Search, tăng giới hạn sâu từ 0 đến 20, tối đa 50.000 lượt OR. Lưu cây Plan theo nhãn cảm biến |
| [minimax.py](minimax.py) | MINIMAX_SEARCH, MAX_VALUE, MIN_VALUE | Đề cương phần đối kháng và sổ Aqua tr. 24. Trả thêm điểm để hiển thị. Không cắt tỉa |
| [ac3.py](ac3.py) | ac3, REVISE | Bài phụ trên lớp. Hàng đợi tới khi rỗng hoặc có miền rỗng |
| [forward_checking.py](forward_checking.py) | INFERENCE, BACKTRACK | Bài phụ từ notebook CSP_Forward_Checking. Dùng một CSP mới cho mỗi lần gọi vì miền có thể đã bị thu hẹp khi thành công |

Đây là bản áp dụng trên lưới. Mã lab dùng action riêng, trên farm mỗi action là ô kế tiếp. BFS và A* ghép parent thành dãy ô kể cả gốc. Ngoài kết quả, code ghi thêm các bước để phát chậm. Bài AND–OR giữ nhãn wet/dry cho từng trạng thái kết quả. Không dùng độ ẩm làm điểm số Minimax. Các bài IDS, Greedy, Local Beam và Belief DFS trong tài liệu tham khảo nằm ngoài sáu thuật toán của nhóm.

## Dữ liệu chạy qua hệ thống

- [api.py](api.py) tạo Problem bất biến lúc robot đứng yên. Gốc tọa độ ở trên trái. Đi phải, xuống, trái, lên. Không đi chéo. Khi robot khác chiếm ô, ô đó bị chặn. Kiểm tra địa hình và va chạm lần nữa trong World.step.
- [routing.py](routing.py) chứa Node, cha, độ sâu, phí, PriorityQueue và hàm truy đường. A* dùng cấu trúc từ lab, tìm min trên các nút đang chờ. Điều này dễ theo dõi với lưới 20 × 12.
- [missions.py](missions.py) dùng A* từ vị trí hiện tại tới các ô kề hợp lệ. Mỗi chặng chọn phí thấp nhất, rồi số ô và tọa độ. Không cộng hai lần điểm nối. Tối ưu từng chặng chưa bảo đảm tối ưu cả chuyến.
- solve(problem) trả Result. path gồm cả đầu và cuối. visited chỉ gồm các POP hợp lệ trong bộ giải điều hướng. frames cùng thứ tự visited. stops gắn hành động vào chỉ số của path, hai hành động có thể dùng cùng vị trí. Nếu không có đường, trả Result(note="lý do") với path rỗng.
- lab.run kiểm tra đầu vào, gọi đúng module và validate trước khi robot di chuyển. compare dùng cùng ảnh chụp bản đồ. Chỉ khi đi vào ô mới thì bộ đếm thực tế mới tăng. Màn hình có thể rút gọn Q, CLI --trace cho xem đầy đủ.

## Kiểm thử khi thay đổi

Chạy unittest từ thư mục cha. test_aqua.py tính lại đường ngắn nhất và phí rẻ nhất bằng nới lỏng cạnh độc lập cho mọi đích Aqua tới được. test_inspector.py điều khiển cửa sổ ảo bằng sự kiện. test_missions.py kiểm tra cả nhánh vô nghiệm và chặn lối. test_class.py kiểm thứ tự thử từng màu, hoàn tác và cách dừng ở đích.


## Ca tưới tự động

Bấm J hoặc K để áp dụng BFS hoặc A* vào nhiệm vụ tưới đủ bốn luống. Xem [luồng quyết định và số liệu đã đo](../docs/Aqua_Auto.md).

## Phase 2 · Auto

- [task_assignment.py](task_assignment.py) mở rộng CSP của Lab. Slot lưu thời điểm bắt đầu và kết thúc loại trừ. Assignment.consistent kiểm tra nguyên nhân loại từ kế hoạch tuyến, hạn chót và giao lịch. Dùng nguyên BACKTRACK trong [backtracking.py](backtracking.py).
- [adversarial_navigation.py](adversarial_navigation.py) tạo cây từ Position, tính điểm theo phí, khoảng cách và độ an toàn. Tại gốc, search trả cả các lựa chọn MAX và phản ứng MIN. Bài phím U vẫn dùng [minimax.py](minimax.py).
- [Routes.plan](../simulation/routing.py) gọi BFS cho INSPECT, A* cho các chặng khác, dùng lại Planner.adjacent và thông số tưới. [scheduler.optimize](../simulation/scheduler.py) chấm từng hoán vị bằng tổng phí chặng. [environment.policy](../simulation/environment.py) tạo cây AND–OR mà observe và mưa cùng tra cứu.

Xem [chi tiết sáu thuật toán](../docs/ALGORITHMS.md), [S04](../docs/TASK_ASSIGNMENT.md) và [bài ôn](../docs/ORAL_EXAM.md).
