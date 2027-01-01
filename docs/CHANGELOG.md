# Thay đổi Phase 2

## Chữ nét trên mọi cỡ cửa sổ

- Khung 1800 × 944. Cột nhật ký rộng thêm 120 px và chữ to hơn 2 cỡ. Bản đồ vẫn 1280 × 768.
- Vẽ thẳng ở độ phân giải cửa sổ, không còn vẽ cỡ cố định rồi co giãn cả ảnh. Mọi lệnh vẽ đi qua `pen` trong `ui/farm_style.py`.
- Khai báo nhận biết DPI để Windows không tự phóng cửa sổ khi tỉ lệ hiển thị là 125% hoặc 150%.
- Không đổi `algorithms/`, `simulation/`, `maps/` và `main.py`. Thêm 2 bài kiểm thử.

## Nhật ký cạnh bản đồ

- Khung vẽ đổi từ 1320 × 944 sang 1680 × 944. Bản đồ giữ 1280 × 768, nhật ký dùng phần trống bên phải.
- `ui/timeline.py` đổi log gốc thành sự kiện theo tick. `ui/side_panel.py` vẽ bộ lọc, lý do, log gốc và lời giải Phòng AI.
- Thẻ robot hiện pin, vật tư và việc đang làm. Bản đồ vẽ tuyến theo màu từng robot.
- Dừng theo đoạn (phím D) chạy tới tick kế có nhận việc, đo, hoàn tất, hủy hoặc biến cố rồi dừng.
- Không đổi `algorithms/`, `simulation/`, `maps/` và `main.py`. Thêm 3 bài kiểm thử, sửa 4 chỗ trong `tests/test_compact.py` theo giao diện mới.

## Trước Phase 2 · feature/team-ai-guide · b87c9eb

Có Sprout, Hồ Sen, Đồi Táo, thư viện bản đồ, ba sprite robot, camera và điều khiển tay. Player phát từng bài Lab hoặc ca tưới. Robot còn lại là vật cản. Phân chuyến, đo và bảng điểm đối kháng dùng ví dụ riêng. Bộ gốc 106 test.

## Phase 2 · feature/multi-robot-simulation

- F6 mở Auto với ba bộ điều khiển, bốn luống, sổ nhiệm vụ chung và đồng hồ theo tick. Lab giữ phiên riêng.
- Thêm CSP phân robot và thời gian, Hill Climbing tính cả đường tới trạm, AND–OR xử lý đo lại và Minimax trên lưới. Có nhường lối, kiểm tra tài nguyên trước giao dịch và hủy theo thời tiết.
- Thêm sáu ca CLI, bảng quan sát, hai ảnh SDL, kiểm thử dài và hướng dẫn vấn đáp. Sửa in ghi chú khi Windows dùng CP1252. Chuẩn hóa xuống dòng CMD bằng .gitattributes.

### Tệp mới

- `algorithms/{adversarial_navigation,task_assignment}.py`
- `simulation/{__init__,engine,environment,routing,scenarios,scheduler,state,task_manager,traffic}.py`
- `ui/{__init__,simulation_panel}.py`
- `tests/{test_auto_ui,test_simulation,test_task_assignment}.py`
- `tools/capture_auto.py`, `review/auto_1366.png`, `review/auto_1920.png`
- `.gitattributes`, `Setup.cmd`, `IMPLEMENTATION_STATUS.md`
- `docs/{ARCHITECTURE,SIMULATION,ALGORITHMS,ROBOT_ROLES,TASK_ASSIGNMENT,DEMO_GUIDE,TEST_RESULTS,ORAL_EXAM,CHANGELOG}.md`

### Tệp sửa

`main.py`, `playback.py`, `Play.cmd`, `Check.cmd`, `Trace.cmd`, `Water.cmd`, `README.md`, `ENVIRONMENT.md`, `CONTRIBUTING.md`, `algorithms/README.md`.

### Giới hạn còn lại

CSP xét một đợt xuất phát, không tối ưu lịch toàn ngày. Dự toán chưa tính thời gian nhường đường. Minimax giới hạn bốn nửa lượt. Tìm chỗ nhường cục bộ có ngân sách. Không lưu ca sau khi đóng. Nguồn cung trạm vô hạn, chỉ tính pin di chuyển, sâu mới dừng ở phát hiện và theo dõi. Ba PDF SmartFarm_A_Z, SmartFarm_Terra và SmartFarm_Scout giữ nguyên nội dung Lab phiên bản trước.
