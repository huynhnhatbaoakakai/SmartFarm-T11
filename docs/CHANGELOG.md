# Thay đổi Phase 2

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
