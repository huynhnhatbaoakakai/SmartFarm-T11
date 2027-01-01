# Kiến trúc Phase 2

[Trang chính và ba sơ đồ](../README.md) · [Vận hành](SIMULATION.md) · [Phân công](TASK_ASSIGNMENT.md)

## Ranh giới giữa hai phiên

Trước đây App nối một World với Player, Inspector và Fusion. Mỗi lần chạy bài mới, Player nhận một Problem và phát lại Result. RoleState hoặc Irrigation chỉ tồn tại trong ca đó. Xem [luồng Lab cũ](V5.md).

Trong Phase 2, App giữ nguyên cụm Lab và tạo SimulationPanel ở lần đầu nhấn F6. Panel có Simulation và Fusion riêng. Chỉ tab đang mở nhận tick, nên quay về Lab vẫn giữ cờ và ca đang chạy. Khi vào lại Auto, robot tiếp tục từ đúng vị trí, pin và hàng chờ đã giữ. Đổi bản đồ của tab nào tạo lại phiên của tab đó.

| Thành phần | Đầu vào → đầu ra | Quyền thay đổi |
|---|---|---|
| [main.py](../main.py) | Sự kiện, dt → tab và khung hình | Vòng ứng dụng và trạng thái Lab |
| [ui/simulation_panel.py](../ui/simulation_panel.py) | Click, phím → lệnh điều khiển | Lựa chọn hiển thị và lệnh mô phỏng |
| [engine.py](../simulation/engine.py) | Một tick → kết quả từng robot | Giao dịch tại ô kề, tạo chặng tiếp tế |
| [state.py](../simulation/state.py) | World và BEDS → Crop, Unit, Task | Dữ liệu gốc trong RAM |
| [environment.py](../simulation/environment.py) | Seed, thời gian, thao tác → tín hiệu | Đất, mưa, sâu, chặn ô và báo việc |
| [task_manager.py](../simulation/task_manager.py) | Yêu cầu → việc duy nhất, lịch sử | Chủ sở hữu và trạng thái |
| [scheduler.py](../simulation/scheduler.py) | Việc mở, robot rảnh → đợt gán | Chọn lịch và gọi TaskManager.assign |
| [routing.py](../simulation/routing.py) | Danh sách việc → chặng hoặc lý do lỗi | Tính thử trên bản sao kho, pin và vị trí |
| [traffic.py](../simulation/traffic.py) | Đề xuất → bước được phép | Gọi World.step, trừ pin đúng một lần |
| [algorithms](../algorithms/README.md) | Bài toán → tuyến, lịch, cây hoặc nước đi | Không phụ thuộc pygame |

## Một tick

1. Hoàn tất nội suy hình của bước trước, tăng đồng hồ và áp dụng môi trường.
2. Đưa kiểm tra định kỳ vào hàng chờ. Hủy việc quá hạn hoặc đã đủ ẩm/phân, kể cả chặng phụ đang mở.
3. Nếu đội đang nhường lối, phát một bước lùi đã kiểm tra và giữ các robot khác đứng yên. Nếu không, chọn đợt việc mới.
4. Mỗi robot chuẩn bị chặng, đề xuất một bước hoặc thực hiện đúng một giao dịch. Thông tin mới từ cảm biến được xét ở đợt phân công kế tiếp.
5. Giải xung đột bằng tập ô giữ chỗ, kiểm tra lại phí và cập nhật World. Tìm cách nhường nếu có robot chờ lâu.

World.bot.pos là nguồn vị trí duy nhất. Unit chỉ tham chiếu robot đó. Problem là ảnh chụp tĩnh, không thay đổi khi vẽ. Routes dùng khóa gồm gốc, điểm phục vụ, phương pháp và tập chặn. Tuyến né robot tạm thời không lưu vào bộ nhớ dài hạn.

## Chạy không có pygame

`python -m simulation.scenarios` gọi thẳng engine hoặc lab.compare. `tools/capture_auto.py` mới khởi tạo SDL và gửi sự kiện thật cho App. Các bộ giải không gọi hàm vẽ. Lịch sử và bộ nhớ tuyến sống tới lúc đặt lại hoặc đóng phiên.
