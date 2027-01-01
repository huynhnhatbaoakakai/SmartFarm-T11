# Sáu thuật toán trên cùng nông trại

[Hợp đồng Lab](../algorithms/README.md) · [Mã giả và chạy tay](ORAL_EXAM.md) · [CSP](TASK_ASSIGNMENT.md)

## 1. BFS · tìm kiếm không thông tin

[algorithms/bfs.py](../algorithms/bfs.py) dùng deque FIFO. frontier_states hỗ trợ kiểm tra trùng, explored chứa ô đã lấy ra. Parent của con trỏ về nút sinh nó. Bản lớp thử gốc trước, thử đích khi sinh con, dừng trước khi đưa đích vào hàng đợi. Phím V chuyển sang [bfs_aqua](../algorithms/bfs_aqua.py) thử khi POP. INSPECT trong Auto dùng BFS đến từng ô kề khả thi rồi so số bước. Đường ít bước chưa chắc tốn ít pin khi có bùn.

## 2. A* · tìm kiếm có thông tin

[algorithms/astar.py](../algorithms/astar.py) chọn f = g + h nhỏ nhất. g cộng phí ô đến, h là Manhattan nhân phí nhỏ nhất. Một bước bốn hướng giảm Manhattan tối đa một nên h nhất quán. Khi cùng ô có f thấp hơn, thay nút chờ và cha. Dừng khi POP đích. PriorityQueue của Lab duyệt tuyến tính để chọn min và giữ thứ tự chèn khi hòa. Auto dùng A* để tới luống, kho, tháp, chỗ sạc và đi vòng.

## 3. Hill Climbing · tìm kiếm cục bộ

[HILL_CLIMBING](../algorithms/hill_climbing.py) nhận thứ tự việc và hàm tính phí. [optimize](../simulation/scheduler.py) gọi Routes.plan trên bản sao vật tư cho từng lịch. Mỗi láng giềng đổi hai vị trí. Một lượt có n(n−1)/2 cặp. Lấy láng giềng giảm phí nhiều nhất, dừng khi hòa hoặc không cải thiện. Không đi qua cao nguyên điểm bằng nhau. Khi thực thi, CSP chỉ chốt việc đầu khả thi trong đợt. Công việc mới hoặc xung đột có thể làm lịch kế tiếp thay đổi.

## 4. Backtracking · thỏa ràng buộc

[BACKTRACK](../algorithms/backtracking.py) duyệt biến đầu chưa gán rồi thử từng giá trị. [Assignment](../algorithms/task_assignment.py) thay hàm consistent và record để xét lịch thay vì số chuyến. Một giá trị hợp lệ ở mức cha có thể làm mức con hết lựa chọn. Khi đó bỏ gán và thử tiếp. Với n biến và miền kích thước d, có thể xét tới d mũ n phép gán đầy đủ. Mỗi đợt Auto chỉ xét tối đa ba biến. Xem [S04](TASK_ASSIGNMENT.md).

## 5. AND–OR · môi trường nhiều kết quả

[AND_OR_SEARCH](../algorithms/and_or.py) tăng dần giới hạn. OR cần một hành động có kế hoạch khả thi. AND cần đủ cây con cho từng kết quả. Kiểm tra chu trình trên nhánh hiện tại, có ngân sách tổng số lượt OR. [policy](../simulation/environment.py) dùng độ sâu tối đa 5. Bài Auto có một thao tác khả dụng tại mỗi trạng thái chưa kết thúc. Việc tìm kiếm xác minh mọi nhánh trước khi nhận số đo.

| Nút | Tín hiệu | Hành động kế |
|---|---|---|
| Đo | Ẩm | Hoàn tất phần nước |
| Đo | Khô | Gửi WATER |
| Sau yêu cầu | Ổn định | Kết thúc quan sát, để Aqua xử lý |
| Sau yêu cầu | Mưa | Đo lại |
| Đo lại | Ẩm hoặc khô | Hủy hoặc giữ WATER |

Dinh dưỡng được xét độc lập. Nếu mưa rơi khi đang tưới theo kế hoạch, cảm biến cho số đo mới, trigger tra nhánh mưa rồi yêu cầu Scout đến xác minh.

## 6. Minimax · tìm kiếm đối kháng

[adversarial_navigation.search](../algorithms/adversarial_navigation.py) xét độ sâu 4 nửa lượt, MAX là Scout và MIN là đối thủ. Mỗi bên đi một ô hợp lệ hoặc chờ. Các robot còn lại và ô đóng là vật cản trong ảnh chụp. Gốc giữ cả ô Scout vừa rời. Kết quả đi qua resolve để kiểm tra đặt chỗ và pin.

Điểm lá = 100 nếu tới đích (ngược lại 0), trừ 8 lần khoảng cách Manhattan tới đích, trừ phí tích lũy và cộng 2 lần khoảng cách tới đối thủ giới hạn ở 3 ô. Chờ có phạt 1 trong mô hình đánh giá nhưng không trừ pin thật. MIN chọn nhỏ nhất, MAX chọn lớn nhất. Với tối đa 5 hành động mỗi lượt, tăng độ sâu làm cây tăng theo hàm mũ. Không cắt alpha–beta. Bài U ở Lab giữ nguyên bảng lợi ích trong [minimax.py](../algorithms/minimax.py).
