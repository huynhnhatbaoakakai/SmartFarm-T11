# Ôn vấn đáp T11 cho cả ba thành viên

Mỗi người tự trình bày toàn bộ luồng. Một bạn điều khiển, một bạn dự đoán bước kế, một bạn đối chiếu mã và log. Đổi vai sau mỗi ca trong [hướng dẫn demo](DEMO_GUIDE.md).

## Từ thao tác đến cây thay đổi

1. Lab gọi Player.start, snapshot và lab.run. Result tách đường đi khỏi thứ tự POP. Player.tick phát từng bước, World.step kiểm tra ô và RoleState.apply thực hiện hành động tại mốc.
2. CompactUI.handle nhận F6 để chuyển tab. App.tick gọi Simulation.update. SimulationPanel.action xử lý lệnh N bằng Simulation.step. Ba robot giữ trạng thái riêng trong Unit. Crop dùng chung trong cả phiên.
3. Khởi đầu có bốn việc kiểm tra. CSP gán đợt xuất phát. Một robot tới ô kề mới đo. Scout và hai robot hỗ trợ có thể tạo yêu cầu nước hoặc phân. Scout phụ trách tái kiểm tra và tránh đối thủ.
4. TaskManager chống trùng. Hill Climbing cải thiện thứ tự bón. Routes.plan tính thử đường, pin, kho và sạc. CSP chốt người nhận, traffic.resolve giữ ô và tính phí. Simulation.perform kiểm tra lại nhu cầu rồi cập nhật tài nguyên.
5. Nếu mưa khi Aqua đang đi, environment.trigger đọc nhánh mưa và đóng việc đã đủ ẩm. Phí đi trước đó vẫn giữ. Bảng bên phải lấy dữ liệu thật của phiên.

## Mã giả và ví dụ chạy tay

### BFS

[algorithms/bfs.py · BFS](../algorithms/bfs.py) và [bfs_aqua.solve](../algorithms/bfs_aqua.py).

```text
Nếu gốc là đích thì trả đường chỉ có gốc
Q ← [gốc], đang_chờ ← {gốc}, đã_xét ← {}
Khi Q còn phần tử
    lấy đầu Q, chuyển từ đang_chờ sang đã_xét
    với mỗi con theo phải, xuống, trái, lên
        nếu con chưa ở hai tập
            đặt cha của con
            nếu con là đích thì truy cha và trả đường
            nối cuối Q và thêm vào đang_chờ
Trả thất bại
```

Sprout, (2,5) đến (4,5). POP đầu sinh (3,5), (2,6), (1,5), (2,4). POP thứ hai ở (3,5) sinh (4,5) rồi dừng. Đường gồm ba ô, hai bước. Bản Aqua thử khi POP cần sáu POP cho cùng đích.

### A*

[algorithms/astar.py · A_STAR_SEARCH](../algorithms/astar.py), [routing.py · PriorityQueue và solution](../algorithms/routing.py).

```text
OPEN ← {gốc có g = 0}, CLOSED ← {}
Khi OPEN còn phần tử
    lấy nút n có g + Manhattan × phí_min nhỏ nhất
    nếu n là đích thì truy cha
    thêm n vào CLOSED
    với từng con v chưa đóng
        g_mới ← g(n) + phí vào v
        nếu v chưa chờ hoặc g_mới nhỏ hơn g cũ
            thay nút v trong OPEN với cha n và g_mới
Trả thất bại
```

Đồi Táo, (4,5) đến (8,5). Qua (5,5) vào (5,6) tốn 4. Qua (4,6) chỉ tốn 2. Tại (5,6), h = 4. Thay f = 8 bằng f = 6. Đường tránh ba ô bùn tốn 6 thay vì 10.

### Hill Climbing

[algorithms/hill_climbing.py · HILL_CLIMBING](../algorithms/hill_climbing.py), [simulation/scheduler.py · optimize](../simulation/scheduler.py).

```text
current ← thứ tự đầu, đánh giá bằng âm phí toàn tuyến
Lặp khi còn có thể giảm phí
    sinh mọi hoán đổi hai vị trí của current
    bỏ lịch không thể phục vụ
    nếu hết ứng viên thì dừng
    best ← lịch có điểm cao nhất
    nếu điểm best ≤ điểm current thì dừng
    current ← best và ghi lịch sử
Trả lịch sử
```

Lab F1 → 7. ABC có ba láng giềng BAC, CBA, ACB. BAC đạt phí 13 thay 27. Auto ở tick 15 của S01, BC tốn 97, CB tốn 36 vì tính cả tiếp tế. Chỉ có một phép đổi của hai việc. CSP nhận thứ tự mới để chọn việc tiếp theo.

### CSP Backtracking

[algorithms/backtracking.py · BACKTRACKING_SEARCH](../algorithms/backtracking.py), [task_assignment.py · Assignment.consistent](../algorithms/task_assignment.py).

```text
BACKTRACKING_SEARCH(csp)
    trả BACKTRACK({}, csp)
BACKTRACK(assignment, csp)
    nếu đã đủ biến thì trả assignment
    x ← SELECT_UNASSIGNED_VARIABLE(csp, assignment)
    với v trong ORDER_DOMAIN_VALUES(x, assignment, csp)
        nếu CONSISTENT(x, v, assignment)
            assignment[x] ← v
            kết_quả ← BACKTRACK(assignment, csp)
            nếu thành công thì trả kết_quả
            xóa assignment[x] và ghi Quay lui
        ngược lại ghi Vi phạm
    trả failure
```

S04, A kiểm tra thường có ba lựa chọn. A = Scout khiến B hết người đo lại. Xóa A. Thử A = Aqua và B = Scout khiến C hết người tưới. Xóa B rồi A. Thử A = Terra, B = Scout, C = Aqua thì đủ. Ba lần xóa, nhiều lần bác giá trị. [Dữ liệu miền](TASK_ASSIGNMENT.md).

### AND–OR Search

[algorithms/and_or.py · AND_OR_SEARCH, OR_SEARCH, AND_SEARCH](../algorithms/and_or.py), [simulation/environment.py · policy và observe](../simulation/environment.py).

```text
Tăng giới hạn từ 0 đến max_depth trong ngân sách lượt OR
OR(s, nhánh, d)
    nếu đạt đích thì trả lá Xong
    nếu lặp trên nhánh hoặc d = 0 thì thất bại
    thử từng hành động a
        cây ← AND(các kết quả của a, nhánh thêm s, d − 1)
        nếu đủ cây con thì trả Plan(a, cây)
    trả thất bại
AND(kết_quả, nhánh, d)
    gọi OR cho từng trạng thái ứng với từng tín hiệu
    chỉ cần một tín hiệu thất bại thì trả thất bại
    trả bảng tín hiệu → cây con nếu bảng có phần tử
```

S05, A ban đầu 20%. Đo khô tạo WATER_A. Tick 13 trời mưa cộng 65 thành 85%. Đi theo nhánh mưa → đo lại → ẩm → hủy. Nếu chỉ cộng 1 thành 21%, nhánh khô sẽ giữ việc. Cây đã được tạo trước khi biết kết quả.

### Minimax

[algorithms/minimax.py · MAX_VALUE và MIN_VALUE](../algorithms/minimax.py), [adversarial_navigation.py · search, actions, result, utility](../algorithms/adversarial_navigation.py).

```text
VALUE(s, d)
    nếu d = 0 hoặc Scout tới đích thì trả utility(s)
    tính VALUE(result(s,a), d − 1) cho từng a hợp lệ
    nếu lượt MAX trả giá trị lớn nhất
    nếu lượt MIN trả giá trị nhỏ nhất
Tại gốc lưu điểm mỗi bước MAX và phản ứng MIN tương ứng
Chọn bước có điểm bảo đảm lớn nhất
```

Lab U. MIN trả min(8,2) = 2 bên trái và min(6,5) = 5 bên phải. MAX chọn phải. S06 sinh ô từ lưới. Ở quyết định cuối, bước (12,6) gặp ba phản ứng có điểm 100, 100, −8. MIN chọn (12,7) cho −8. Các bước MAX khác chỉ bảo đảm −16, nên Scout chọn (12,6).

## 48 câu hỏi và đáp án

### Dữ liệu và kiến trúc

1. **T11 giải quyết gì?** Điều phối kiểm tra, tưới và bón cho nhiều giống cây dưới ràng buộc di chuyển, vật tư và môi trường biến động.
2. **Đâu là vị trí thật?** World.Robot.pos. Unit.position đọc lại trường này, còn xy chỉ phục vụ nội suy.
3. **Vì sao luống gồm nhiều ô mà chỉ một việc tưới?** Crop đại diện cả luống. Các ô chỉ xác định vùng cây và tập ô kề.
4. **Sao không đi thẳng lên cây?** Cây không có phí vào ô trong bảng cost nên không walkable. Planner.adjacent tìm ô phục vụ bốn cạnh.
5. **Ai sở hữu số đo?** Crop giữ trạng thái thật và mốc đo. observe biến thông tin thu được thành nhiệm vụ.
6. **Nếu đổi robot lúc đi thì sao?** Auto chỉ đổi active. Lab ngắt phát khi select để tránh dùng nhầm đường của robot khác.
7. **Vì sao tách thuật toán khỏi pygame?** CLI và kiểm thử có thể dùng cùng bộ giải. Tốc độ vẽ không đổi thứ tự duyệt.
8. **FPS giảm còn 20 có đổi quyết định không?** Với cùng số tick, seed và thời điểm sự kiện, logic như cũ. update tích lũy giây để bù tick.

### Tìm đường

9. **Frontier và Explored khác ở đâu?** Frontier giữ nút chờ xét. Explored ghi trạng thái đã mở rộng.
10. **POP có bằng bước đi không?** POP đếm nút lấy ra hợp lệ. Số bước là độ dài path trừ một khi có đường.
11. **Vì sao dùng deque?** Hai thao tác popleft và append giữ FIFO với thời gian hằng số ở hai đầu.
12. **Nếu gốc trùng đích?** BFS lớp trả đường một ô, phí 0 và chưa POP.
13. **Nếu không có đường?** Bộ giải trả path rỗng và note. Auto hoãn việc khi không thể tiếp cận.
14. **Tại sao FIFO cho ít bước?** Mọi con sâu thêm một mức, nên các mức nông được lấy trước.
15. **Bùn làm BFS sai không?** BFS vẫn tối ưu số bước trên lưới. Bùn làm mục tiêu ít phí khác mục tiêu ít bước.
16. **Tại sao A* chờ POP đích?** Một đường rẻ hơn có thể xuất hiện sau khi đích vừa được sinh.
17. **Nếu phí nhỏ nhất bằng 0?** h bằng 0, thứ tự ưu tiên dựa vào g như UCS.
18. **Nếu cho đi chéo phí 1?** Manhattan có thể đánh giá quá cao. Cần đổi heuristic và kiểm tra lại chứng minh nhất quán.
19. **Khi thay nút OPEN có cần thay cha?** Có. Nếu không, tuyến được dựng lại có thể khác tuyến tạo ra g tốt hơn.
20. **Chi phí bộ nhớ của BFS?** Trên đồ thị hữu hạn, tập đã xét và hàng chờ có thể giữ O(V) trạng thái. Lab còn tốn chỗ lưu ảnh hàng đợi mỗi lượt.

### Lịch và CSP

21. **Trạng thái Hill là gì?** Một thứ tự việc bón, ví dụ ABC. Điểm là âm tổng phí lộ trình.
22. **Bốn việc có bao nhiêu láng giềng đổi cặp?** Có 4 × 3 / 2 = 6.
23. **Vì sao dừng khi hòa?** Chỉ nhận cải thiện nghiêm ngặt để không lặp giữa các lịch cùng phí.
24. **Có thể bỏ lỡ lịch tốt hơn không?** Có. Có thể phải chấp nhận một lịch xấu hơn trước khi vượt cực trị cục bộ.
25. **Biến CSP Lab khác Auto thế nào?** Lab gán số chuyến cho việc. Auto gán robot và khoảng thực hiện cho mã nhiệm vụ.
26. **Vì sao không viết ba nhánh cố định?** Kiểm tra thường có nhiều người làm được. Gán sai người có thể làm việc chuyên biệt mất người.
27. **Loại giá trị có phải quay lui?** Chỉ khi xóa một phép gán đã nhận do nhánh con thất bại mới tính quay lui.
28. **Tại sao hai việc khác loại vẫn xung đột?** Một robot không thể giữ hai khoảng lịch giao nhau trong cùng đợt.
29. **Hai khoảng [1,4) và [4,7) có đụng nhau?** Không. Khoảng đầu kết thúc trước thời điểm bắt đầu của khoảng sau theo quy ước nửa mở.
30. **Nếu một việc chắc chắn quá hạn?** CSP loại ứng viên trễ. Việc khác khả thi cùng loại vẫn được xét. Engine hủy việc quá hạn khi sang tick sau.
31. **Nếu không đủ người cho cả nhóm?** dispatch thử nhóm khác rồi giảm số biến, giữ lại các việc chưa giao.
32. **Có tối ưu lịch tất cả robot cả ngày không?** Không. Mỗi đợt lấy nghiệm khả thi đầu tiên theo thứ tự ưu tiên, sau đó quan sát lại.

### Cảm biến và đối thủ

33. **OR cần bao nhiêu lựa chọn thành công?** Một hành động có cây đầy đủ là đủ.
34. **AND thiếu một nhánh thì sao?** Bác hành động tương ứng vì chưa bảo đảm xử lý được mọi tín hiệu.
35. **Vì sao kiểm tra vòng trên nhánh?** Một trạng thái lặp trong nhánh có thể gây lặp vô hạn. Cùng trạng thái ở nhánh độc lập vẫn có thể hợp lệ.
36. **Hết ngân sách có chứng minh vô nghiệm?** Không. Có thể cần cây sâu hơn hoặc nhiều lượt xét hơn.
37. **Mưa nhỏ có luôn hủy tưới?** Không. Cảm biến so kết quả mới với ngưỡng 50%.
38. **Tại sao mưa khác đối thủ?** Mưa cho tín hiệu ngoài kiểm soát. MIN chọn phản ứng làm điểm của MAX thấp nhất.
39. **Độ sâu 4 nghĩa là gì?** Tối đa bốn nửa lượt luân phiên MAX, MIN, MAX, MIN. Có thể dừng sớm ở đích.
40. **Nếu tăng độ sâu?** Có thể thấy nguy cơ xa hơn nhưng số lá tăng theo lũy thừa của hệ số phân nhánh.
41. **Nếu hòa điểm Minimax?** max và min giữ lựa chọn đầu trong thứ tự duyệt xác định.
42. **Điểm Minimax âm có làm pin âm?** Không. Utility dùng để xếp hành động. Pin thật chỉ trừ phí sau World.step hợp lệ.

### Phối hợp và giới hạn

43. **Nếu hai robot cùng thích một ô?** Robot chờ lâu hơn được xét trước. Hòa thì xoay ưu tiên. Ô đã nhận được giữ tới cuối tick.
44. **Vì sao không đổi chỗ trực tiếp?** Tập giữ chỗ chứa cả hai ô nguồn suốt tick.
45. **Nếu đối đầu trên cầu?** Thử đường vòng rồi BFS tìm dãy bước nhường của hai robot còn lại. Nếu không thành công thì nhả lịch sau thời gian chờ.
46. **Aqua còn 9 pin, đi cần 4, về trạm cần 6 thì sao?** Tổng 10 vượt 9. Phải tìm đường sạc trước, nếu không tới được thì hoãn.
47. **Terra còn 3 N, B cần 2 K có đủ không?** Sai loại. Phải đến kho đổi lô, kiểm tra lại dinh dưỡng tại B rồi mới bón.
48. **Đã chạy dài thì có thể bảo đảm không kẹt vĩnh viễn?** Chưa. Test kiểm tra hữu hạn ba bản đồ và một số seed. Địa hình khác có thể cần kế hoạch phối hợp dài hơn ngân sách hiện tại.
