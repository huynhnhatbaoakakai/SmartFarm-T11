# Vận hành SmartFarm Auto

[Nông trại](../review/simple_farm.png) · [Phòng AI](../review/simple_lab.png) · [Sáu ca mẫu](DEMO_GUIDE.md)

Play.cmd mở Nông trại trên Hồ Sen. F1/F2/F3 lần lượt chọn Sprout, Hồ Sen, Đồi Táo. Space khởi động. N tiến một tick và giữ dừng. X chuyển 1×, 2×, 4×. R tạo lại ca. G/C bật lưới và tọa độ. Esc đóng bảng đang mở. F6 chuyển sang Phòng AI. Tab và các phím 1–3 chỉ thay robot quan sát.

Ở tốc độ 1×, mỗi 0,25 giây tích lũy sinh một tick. Một bước đi hay một giao dịch cần một tick. Chuyển động giữa hai ô dùng progress của World, không quyết định pin hay kết quả tìm đường. Khi dừng, thời gian không trôi. Các nút tạo biến cố trực tiếp vẫn áp dụng ngay. Bấm I để mở rộng nhật ký, cuộn lên để xem quyết định cũ, đóng bảng mở rộng để xem chi tiết robot hoặc luống.

## Trạng thái cây

| Nhãn | Cây | Ẩm đầu | Nước mỗi lần | Phân mỗi lần |
|---|---|---:|---:|---|
| A | Bắp cải | 20% | 3 | 2 N |
| B | Cà chua | 10% | 2 | 2 K |
| C | Ngô | 15% | 2 | 2 N |
| D | Cà rốt | 25% | 1 | 1 K |

Dinh dưỡng khởi tạo 25%. Mỗi chỉ số dưới 50% tạo nhu cầu tương ứng khi có số đo. Tưới hay bón thành công đưa chỉ số đó lên 90%. Sức khỏe bắt đầu từ 100 điểm rồi trừ 25 nếu khô, 20 nếu thiếu dinh dưỡng và 30 nếu có sâu. Đây là quy ước mô phỏng để chạy bài trên lớp. Giao diện hiện trạng thái thật. Bộ lập lịch nhận nhu cầu qua nhiệm vụ từ lần đo. Sau 36 tick chưa đo lại, hệ thống gọi Scout.

## Sự kiện

Dòng **Tự động** bật tắt từng chu kỳ. Hàng trên và hai nút cuối hàng dưới đưa vào sự kiện tức thời. Tắt chu kỳ sẽ ngăn lần phát kế tiếp. Biến cố đã phát có hiệu lực theo thời lượng còn lại.

| Biến cố | Chu kỳ (tick) | Ban đầu | Tác động |
|---|---:|---|---|
| Khô dần | 20 | Bật | Giảm 8 điểm ẩm cả bốn luống |
| Thiếu phân | 32 | Bật | Một luống giảm 18 điểm dinh dưỡng, nút tay giảm 55 |
| Sâu bệnh | 103 | Tắt | Đảo trạng thái một luống, yêu cầu kiểm tra. Nếu phát hiện sâu thì hẹn đo lại sau 24 tick |
| Mưa | 173 | Tắt | Tăng 65 điểm ẩm, chặn ở 100. Tra cây AND–OR để giữ hoặc hủy tưới |
| Chặn lối | 127 | Tắt | Đóng một ô trống ưu tiên trên tuyến trong 18 tick |
| Đối thủ | 211 | Tắt | Xuất hiện gần Scout trong 16 tick và đáp theo MIN |

Sự kiện → Hạn giảm ngay 55 điểm ẩm. Mưa và hạn giữ nhãn thời tiết 15 tick. Biến cố không ghi vào JSON. Đối thủ hoặc vật cản chỉ xuất hiện khi tìm được ô trống. Seed mặc định 7. Để đổi seed ở terminal, dùng `python -m simulation.scenarios S03 --seed 42 --trace`. Cùng seed cần cùng bản đồ, số tick và thứ tự thao tác.

## Khi hai robot đối đầu

Tập đặt chỗ ban đầu giữ mọi ô nguồn, ô cấm và ô đối thủ. Mỗi ô đích được chấp nhận chỉ một lần. Robot chờ lâu được xét trước, hòa thì luân phiên. Không cho bước vào ô vừa có người rời nên không có đổi chỗ trực tiếp.

Khi bị chặn, thử A* tránh vị trí khác. Sau hai tick chờ, nếu có robot nằm trên đường, clear_lane dùng BFS trên cặp vị trí hai robot còn lại để tìm bước nhường. Ưu tiên robot có ít pin ngoài phần dự phòng. Mỗi bước lùi cũng trả phí. Tìm kiếm dừng ở 1.200 trạng thái hoặc hết hàng đợi. Sau sáu tick chờ liên tiếp, nhả việc để xét lại. Việc BLOCKED được xét vào tick chia hết cho 8. Đây là giải pháp cục bộ, có thể chưa tìm thấy đường nhường trên bản đồ mới.
