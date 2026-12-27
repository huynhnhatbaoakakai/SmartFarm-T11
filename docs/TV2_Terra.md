# TV2 · Terra · Lập lịch

Viết [CSP với Backtracking](../algorithms/backtracking.py) và [Hill Climbing](../algorithms/hill_climbing.py). Đọc [giao diện chung](../algorithms/README.md).

## Tự kiểm tra trên Sprout

Nhấn F1, 2, G, C. Terra ở (17,6). Nhấn W ba lần rồi A để đến (16,3), cạnh luống cà chua. Nhấn A lần nữa, robot bị chặn tại (15,3). Bộ đếm giữ ở 4 bước, phí 4.

## Kịch bản cho bộ giải

Tạo dữ liệu thử riêng trong tests. Hai việc B và D cần hai loại phân khác nhau. Mỗi chuyến chở được một loại. Có hai chuyến và D phải làm ở chuyến 1.

1. Với CSP, mô tả biến, miền và ràng buộc. Kết quả kiểm tra phải là D ở chuyến 1 và B ở chuyến 2. Ép cả hai việc vào chuyến 1 để kiểm tra trường hợp vô nghiệm.
2. Với Hill Climbing, thêm nhiều điểm ghé cùng loại phân. So sánh hai lịch hợp lệ bằng phí tuyến do TV1 cung cấp. Thử một lần đổi thứ tự và ghi lịch trước, sau, lý do giữ hoặc bỏ.
3. Trong demo, truyền lịch qua note. Khi có lộ trình cụ thể, trả thêm path để phát một chuyến.

Sau khi viết, chạy `python lab.py backtracking --map sprout --robot Terra` hoặc thay backtracking bằng hill_climbing. Nêu rõ giới hạn về thời gian, hàng hóa là giả định trong kịch bản. Trò chơi hiện chưa quản lý các tài nguyên này.
