# Aqua tự tưới · Hướng dẫn chạy và thuyết trình

Giải nén, mở Play.cmd. Chọn F1 Sprout, F2 Hồ Sen hoặc F3 Đồi Táo. Bấm **J** cho BFS, **K** cho A*. Cả hai nút cũng có trên bảng Phòng AI. Mỗi lần bấm sẽ bắt đầu lại ca từ cùng vị trí và tài nguyên. Phím 4 và 5 vẫn chạy bài tìm một đích cũ.

![Aqua đang tự về tháp nạp nước](../review/irrigation.png)

- Space tạm dừng hoặc tiếp tục. N đi một bước, thực hiện một hành động hoặc lập chặng tiếp theo khi robot đã đứng yên. I đóng hoặc mở bảng.
- Luống có giọt xanh là luống còn khô. Dấu tích cho biết luống đủ ẩm. Viền vàng chỉ luống mà Aqua đang tới tưới.
- Nhấn vào **cây trên luống đã tưới** để đặt độ ẩm về 10%. Nếu robot đang đi, nó hoàn thành chặng hiện tại rồi xét lại danh sách. Hết ca vẫn có thể nhấp để tưới tiếp. Pin và nước đang còn được giữ nguyên. Khi có yêu cầu thêm, bảng so ca chuẩn tự ẩn.
- Backspace thoát ca. Đi tay, đổi robot, đặt cờ đích trên đất, đổi bản đồ, đổi chế độ BFS hoặc chạy thuật toán khác cũng kết thúc phiên. Dữ liệu phiên không lưu ra đĩa.

## Cô hỏi Aqua ra quyết định thế nào?

1. **Chọn việc.** Lọc các luống có độ ẩm dưới 50%, lấy luống khô nhất. Nếu bằng nhau thì theo thứ tự A, B, C, D. Đây là quy tắc ưu tiên của ứng dụng.
2. **Xét nước.** Bình chứa 4 đơn vị. Nếu không đủ cho cả luống, đích tạm thời là tháp nước. Không tự nạp giữa đường.
3. **Tìm đường.** Với mỗi ô đứng được kề bốn cạnh của đích, chạy đúng hàm solve trong bfs.py hoặc astar.py. BFS lấy tuyến ít bước nhất, A* lấy tuyến ít phí nhất. Hòa giữa các ô phục vụ thì chọn tọa độ nhỏ nhất theo x rồi y. Hòa bên trong hàng chờ vẫn theo thứ tự vào của bài lab.
4. **Xét pin.** Từ ô phục vụ, dùng cùng thuật toán ước tính phí một đường thực tế tới trạm sạc. Nếu pin hiện tại nhỏ hơn phí đi cộng phí dự phòng, ghé sạc trước. Nếu không thể sạc hoặc pin đầy vẫn không đủ, phiên dừng và báo lý do. Đây là chính sách dự phòng cho tuyến được chọn, không phải tối ưu toàn bộ lịch.
5. **Di chuyển.** World.step kiểm tra từng bước. Mỗi ô đi vào trừ số pin đúng bằng phí địa hình. Sạc đầy đưa pin lên 50 nhưng tổng phí luôn cộng dồn. Chỉ khi đứng cạnh luống mới trừ nước, đưa độ ẩm lên 90% và tính số cây. Mỗi ô trồng tính một cây, tưới lại được tính thêm lượt.
6. **Lặp** cho tới khi không còn luống khô. Robot dừng bên luống cuối, không tự lái về trạm khi đã xong.

| Luống | Ẩm ban đầu | Nước cần |
|---|---:|---:|
| A · Bắp cải | 20% | 3 |
| B · Cà chua | 10% | 2 |
| C · Ngô | 15% | 2 |
| D · Cà rốt | 25% | 1 |

Dữ liệu minh họa cố định để so sánh công bằng giữa hai lần chạy. Độ ẩm thay đổi khi tưới hoặc nhận yêu cầu thủ công. Chưa mô phỏng bay hơi theo thời gian. Chỉ tính pin di chuyển, chưa tính điện cho bơm hay thời gian chờ sạc.

## Tự kiểm tra bằng tay trên F3

Lộ trình cơ bản là B → C → tháp nước → A → D. Sau khi tưới A, BFS còn 9 pin. Tuyến đến D và phần dự phòng để về trạm vượt 9, nên Aqua ghé trạm sạc. A* còn 15 pin, đi đến D tốn 4 và dự phòng 8, tổng 12 nên đi thẳng tới D.

| Map | BFS bước / phí / sạc | A* bước / phí / sạc | Số cây | Nước dùng |
|---|---|---|---:|---:|
| Sprout | 51 / 51 / 1 | 51 / 51 / 1 | 24 | 8 |
| Hồ Sen | 64 / 64 / 1 | 64 / 64 / 1 | 24 | 8 |
| Đồi Táo | 45 / 51 / 1 | 39 / 39 / 0 | 22 | 8 |

![So sánh cuối ca Đồi Táo](../review/irrigation_end.png)

BFS tối ưu số bước từng chặng. Thêm chặng ghé sạc có thể làm tổng số bước cả ca lớn hơn A*. Mức tiết kiệm 12 pin trong ca F3 gồm khác biệt phí đường đi và chặng sạc. Ca cũ phím 4 và 5 chỉ đi từ (4,5) đến cờ (8,5) nên số đo khác.

## Đọc code theo luồng

| Mở file | Chú ý |
|---|---|
| [main.py](../main.py) | ai_shortcut chuyển J và K cho bộ phát |
| [playback.py](../playback.py) | irrigate bắt đầu ca, _next_leg chọn chặng, _irrigation_tick di chuyển và xác nhận đến nơi |
| [algorithms/irrigation.py](../algorithms/irrigation.py) | BEDS, BATTERY, TANK và DRY là thông số có thể thay đổi. Đọc decide, route, advance và finish |
| [BFS](../algorithms/bfs.py) và [A*](../algorithms/astar.py) | Mã tìm đường theo lab được gọi lại cho từng chặng |
| [inspector.py](../inspector.py) và [fusion.py](../fusion.py) | Vẽ thông số, biểu tượng và tia nước. Không tìm đường trong hàm vẽ |
| [water.py](../water.py) | Bản chạy nhanh cho cả hai cách tìm đường |
| [tests/test_irrigation.py](../tests/test_irrigation.py) | Kiểm tra giao diện, quỹ pin, độ ẩm, va chạm và các ca bị chặn |

Trong bản Windows mở Water.cmd để xem từng chặng trên cả ba map. Với môi trường đã cài Python có thể dùng các lệnh sau.

```sh
python water.py --map cider --detail
python -B -m unittest discover -s tests -p test_irrigation.py -v
```
