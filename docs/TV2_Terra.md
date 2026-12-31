# TV2 · Terra · Xếp chuyến và cải thiện lịch

## Phím 8 · CSP

Đọc [BACKTRACK](../algorithms/backtracking.py), chạy `python examples_class.py` và xem [notebook](CSP_Theo_Anh.ipynb). Cùng một hàm quay lui xử lý tô màu và xếp chuyến. Biến là tên việc, giá trị là số chuyến. D cần phân K ở chuyến 1. B cần phân N, đi chuyến 1 hoặc 2. Mỗi chuyến tối đa 4 đơn vị, một loại. Xét D rồi B đúng thứ tự khai báo.

| Lần thử | Kết quả | Phép gán hiện có |
|---|---|---|
| D=1 | Nhận | D=1 |
| B=1 | Loại vì N khác K | D=1 |
| B=2 | Nhận, đủ biến | D=1, B=2 |

Mở F1 → 8. Terra tới cạnh D, đổi phân ở kho rồi ghé B, tổng phí 12. Trường hợp trên chỉ loại một giá trị. Muốn thấy xóa phép gán của cha, xem Q=Green trong ví dụ rút gọn hoặc test_backtrack. Chạy `python lab.py backtracking --robot Aqua` để thử bình 4, A cần 3 và C cần 2. Nạp tại tháp giữa hai chuyến.

## Phím 7 · Hill Climbing

Mở F1 → 7. Cả ba việc dùng cùng loại phân. Xét các lịch đổi chỗ hai vị trí. Điểm bằng âm phí, vì thế lịch BAC có điểm −13 tốt hơn ABC có điểm −27. Khi không còn láng giềng tốt hơn, giữ lịch hiện tại. Không cam kết tối ưu toàn cục. Xem [HILL_CLIMBING](../algorithms/hill_climbing.py). Phí lấy từ A* trên farm, khác bảng phí giả định của bài giấy.

## Theo dõi kho trong ca

Chạy `python lab.py backtracking --trace`. Túi Terra ban đầu có 1 K và kho có 1 N. Mỗi lần tới mốc, role_state.py kiểm tra ô, số lượng và loại phân rồi mới cập nhật kho. Với ca 7, túi bắt đầu có 3 N, đến mỗi luống trừ đúng 1 N. Phím tắt mới khởi tạo lại ca.
