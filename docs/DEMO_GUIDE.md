# Sáu kịch bản bảo vệ

Dùng PowerShell từ thư mục gốc sau Setup.cmd. Mỗi lệnh tạo phiên mới, không phụ thuộc lần chạy trước. Dùng all để in bảng tóm tắt hoặc chạy từng lệnh để đọc log.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 -m simulation.scenarios all --seed 7
& $py -X utf8 -m simulation.scenarios S01 --trace
& $py -X utf8 -m simulation.scenarios S02
& $py -X utf8 -m simulation.scenarios S03 --trace
& $py -X utf8 -m simulation.scenarios S04 --trace
& $py -X utf8 -m simulation.scenarios S05 --trace
& $py -X utf8 -m simulation.scenarios S06 --trace
```

Nguồn [scenarios.run](../simulation/scenarios.py). Các lệnh CLI dùng Sprout ngoài S02. Game mở ở Hồ Sen, bấm F1 để về Sprout. Đầu ca chuẩn dùng seed 7, pin 50, bình 4, túi 4 N, bốn luống như [bảng dữ liệu](SIMULATION.md). Tổng bước và phí Auto cộng cả đội. S02 tính riêng Aqua. Mỗi số liệu bên dưới lấy từ lần chạy, không phải giá trị trả về cố định.

## S01 · Normal Farm

- **Đầu và đích** — Bốn INSPECT đang chờ, cần tưới và bón đủ cả bốn luống.
- **Thao tác và ràng buộc** — Chạy 120 tick, giữ khô dần và giảm dinh dưỡng mặc định. Chỉ làm ở ô kề, tránh trùng vị trí, giữ pin về sạc.
- **Thuật toán** — BFS kiểm tra, AND–OR xác định yêu cầu, Hill Climbing xếp phân, CSP giao việc, A* phục vụ.
- **Dự kiến** — Cả ba hoạt động, có tiếp tế và đo lại.
- **Thực đo** — 221 bước, phí 221. Hoàn thành 4 kiểm tra, 4 tưới, 4 bón, 4 sạc, 3 nạp và 7 đo lại. Ở tick 15, Hill chọn CB phí 36 thay BC phí 97.

## S02 · BFS vs A*

- **Đầu và đích** — Aqua ở (4,5) đến (8,5) trên Đồi Táo.
- **Thao tác và ràng buộc** — Chạy compare trên cùng snapshot, bùn phí 3, bước thường phí 1. Trong Lab dùng F3 → 4, sau đó 5, hoặc thêm 6.
- **Thuật toán và dự kiến** — BFS ít bước, A* ít phí. Dùng UCS làm đối chứng.
- **Thực đo** — BFS 4 bước, phí 10, 11 POP. A* 6 bước, phí 6, 14 POP. UCS 6 bước, phí 6, 31 POP.

## S03 · Resource Management

- **Đầu và đích** — Aqua chỉ còn 6 pin và 0 nước, Terra có 0 K. Cần hoàn thành chăm sóc sau tiếp tế.
- **Thao tác và ràng buộc** — Chạy 150 tick, chỉ nạp tại trạm, không chở lẫn N và K, cần đủ pin dự phòng.
- **Thuật toán và dự kiến** — CSP và A* phải tìm được chặng sạc và nạp trước. Hill Climbing tính cả đường qua kho.
- **Thực đo** — 296 bước, phí 296. Có 6 lần sạc và 5 lần nạp gồm 3 lần tại tháp, 2 lần tại kho. Tưới 4, bón 4.

## S04 · CSP Assignment

- **Đầu và đích** — Có INSPECT_A, REINSPECT_B, WATER_C, hạn 24. Aqua có 2 nước. Cần ba chủ khác nhau trong một đợt.
- **Thao tác và ràng buộc** — Chạy một tick. Chỉ Scout đo lại và chỉ Aqua tưới. Kiểm tra thường có ba ứng viên.
- **Thuật toán và dự kiến** — Backtracking sẽ phải bỏ phép gán A ban đầu. Đọc dòng Quay lui trong Trace.cmd.
- **Thực đo** — 3 lần quay lui. Terra nhận A, Scout nhận B, Aqua nhận C, tổng 3 bước phí 3. Ca dừng sau khi giao việc. [Bảng chạy tay](TASK_ASSIGNMENT.md).

## S05 · Dynamic Weather

- **Đầu và đích** — Ca chuẩn, cần ngừng tưới khi đã đủ ẩm và bảo toàn nước.
- **Thao tác và ràng buộc** — Mưa ngay khi Aqua nhận WATER và đang trên đường tới luống. Chạy tổng 30 tick. Trên Sprout có thể bấm N đến tick 13 rồi chọn Sự kiện → Mưa ở cột trái.
- **Thuật toán và dự kiến** — AND–OR tra nhánh đo lại, điều phối hủy yêu cầu đủ ẩm. Việc bón tiếp tục.
- **Thực đo** — Tick 13 hủy WATER_A đang chạy và WATER_B, WATER_C đang chờ. Còn 4 nước, không tưới, đã bón hai lần, 65 bước phí 65.

## S06 · Adversarial Navigation

- **Đầu và đích** — Tạo đối thủ cạnh Scout trước tick đầu. Scout cần tiến tới ô kiểm tra hợp lệ.
- **Thao tác và ràng buộc** — Chạy 16 tick. Không chiếm ô đứng của nhau. Trong Auto, F1 → Sự kiện → Đối thủ (cột trái) → N.
- **Thuật toán và dự kiến** — Minimax sâu 4 sinh ứng viên và phản ứng từ lưới. Điểm lựa chọn MAX bằng giá trị nhỏ nhất trong phản ứng MIN.
- **Thực đo** — 14 quyết định MAX. Lần cuối MAX chọn (12,6), MIN chọn (12,7), điểm bảo đảm −8. Cả đội đi 43 bước phí 43, xong 3 kiểm tra và 2 bón.
