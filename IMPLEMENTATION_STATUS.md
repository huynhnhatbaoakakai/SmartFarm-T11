# Tiến độ Phase 2

## Giao diện đơn giản

Nhánh `feature/simple-farm-ui` kế thừa `fa97bed`. Giữ nguyên algorithms, simulation, bản đồ và va chạm. Nông trại mặc định Hồ Sen. Phòng AI mặc định Sprout. Có thể chạy `python main.py --classic` để đối chiếu. Bộ mới đạt 135/135 trên SDL dummy. Xem README và ba sổ PDF đã cập nhật trong docs.

## Nhật ký bản nền

Nền `b87c9eb`, nhánh `feature/multi-robot-simulation`. Đã fetch, kiểm tra cây sạch và đối chiếu tài liệu. Windows 3.12.10 có 106/106 test gốc đạt với -X utf8. Nếu để CP1252 thì hai bài TeamWindow lỗi in Unicode. Không thấy FINAL TOPICS(2).pdf.

Đã triển khai mô phỏng và sáu ca (6736188), cài đặt (cc847e3), giao diện và hai ảnh (8b1f1e1), xử lý hạn chót (b01aae6). Đã kiểm tra 9.000 tick seed 7 và chạy thêm 27.000 tick với sáu seed khác. Bộ Phase 2 đạt 130/130. Đã chạy lại sáu kịch bản và kiểm tra 17 lệnh CLI trong README.

Xem [số liệu kiểm thử](docs/TEST_RESULTS.md), [hướng dẫn demo](docs/DEMO_GUIDE.md) và [danh mục thay đổi](docs/CHANGELOG.md). Khi tiếp tục từ bản clone, dùng `git rev-parse HEAD` và `git ls-remote --heads origin feature/multi-robot-simulation` để đối chiếu SHA.
