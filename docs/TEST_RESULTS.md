# Kết quả kiểm thử Phase 2

## Giao diện hai tab · feature/simple-farm-ui

Linux, Python 3.12.16, pygame-ce 2.5.6, trình điều khiển SDL dummy. Bản fa97bed qua 130/130. Bản hai tab qua **135/135**. [Năm bài bổ sung](../tests/test_compact.py) kiểm tra nhấp chuột khi co giãn, đổi tab và giữ tài nguyên, mưa ở tick 13, cờ BFS, dừng khi trợ giúp, tốc độ và phím tắt. Hai kích thước cửa sổ thử nghiệm là 1366 × 768 và 1920 × 1080.

Kết quả `python -m simulation.scenarios all --seed 7` trùng khớp từng dòng trước và sau. [Ảnh Nông trại](../review/simple_farm.png) và [ảnh Phòng AI](../review/simple_lab.png) chụp từ pygame ở 1320 × 944. Chưa chạy lại trên Windows cho nhánh này. Số liệu Windows bên dưới thuộc phiên bản trước.

## Phase 2 gốc · feature/multi-robot-simulation

Windows, Python 3.12.10, pygame-ce 2.5.6, SDL 2.32.10. Lệnh dưới đây chạy tại thư mục gốc bản Source.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 -B -m unittest discover -s tests -v
& $py -X utf8 -B tools/verify_v2.py
& $py -X utf8 -B -m simulation.scenarios all --seed 7
& $py -X utf8 -B tools/capture_auto.py
```

| Hạng mục | Quan sát |
|---|---|
| Nền b87c9eb | 106/106 với -X utf8. Chạy mặc định qua luồng CP1252 gặp hai lỗi Unicode khi in ghi chú F5 |
| Bộ Phase 2 | 130/130, một lần chạy 16,088 giây. Không sửa các bài gốc |
| [test_task_assignment.py](../tests/test_task_assignment.py) | 9 bài gồm hoàn tác thật, vô nghiệm, hạn chót, sức chứa, đường, pin, phân, Hill, AND–OR, Minimax và chi phí Lab |
| [test_simulation.py](../tests/test_simulation.py) | 14 bài gồm nhiệm vụ trùng, giao dịch, thời gian, đặt chỗ, động lực môi trường, tái hiện và chạy dài |
| [test_auto_ui.py](../tests/test_auto_ui.py) | 1 bài có hai kích thước. Sự kiện chuột và phím, chọn luống, giữ trạng thái qua F6, đổi ba map, pause, từng bước và reset |
| verify_v2 | Kiểm tra lại Sprout, Classic và Maple. Classic thẳng 4/10, vòng 6/6. Maple thẳng 5/13, vòng 7/9 |
| Cài đặt | Setup.cmd dùng lại .venv và tạo mới trong thư mục có khoảng trắng, import pygame-ce thành công. Trace.cmd in được S04 |
| Kết xuất SDL | [1366 × 768](../review/auto_1366.png) và [1920 × 1080](../review/auto_1920.png), dùng trình điều khiển dummy và chính App.draw, chưa kiểm tra màn chiếu vật lý |

## Tích hợp dài

Trong test_long_runs bật sáu chu kỳ cho mỗi bản đồ, seed 7. Kiểm tra mỗi tick không có robot trùng ô, đi vào ô nguồn của robot khác, bước nhảy, đi vào ô đóng, pin hoặc vật tư ngoài giới hạn. Mỗi 500 tick so số việc chính đã xong của từng robot với mốc trước. Các việc sạc và nạp tính riêng trong lịch sử.

| 3.000 tick mỗi bản đồ | Aqua | Terra | Scout |
|---|---:|---:|---:|
| Sprout | 31 | 29 | 241 |
| Hồ Sen | 27 | 30 | 182 |
| Đồi Táo | 31 | 31 | 181 |

Từng phát hiện kẹt đối đầu trên Hồ Sen và Đồi Táo trong lượt 400 tick trước khi có clear_lane. Sau sửa, cả ba tăng số việc ở mỗi mốc. Ngoài bộ unittest, chạy 1.500 tick cho mỗi tổ hợp ba bản đồ và seed 0, 1, 2, 11, 42, 99 với toàn bộ chu kỳ. Trong 500 tick cuối của từng lượt, mỗi robot hoàn tất thêm việc. Tổng 27.000 tick bổ sung. Các phép thử hữu hạn chưa chứng minh được không kẹt cho mọi đầu vào.

## Kết quả demo

Xem [sáu lần đo và điều kiện đầu](DEMO_GUIDE.md) cùng [bảng chi phí Lab](../README.md). test_scenarios_repeat so cả kết quả và log của hai lần chạy độc lập cho mỗi mã S01–S06.
