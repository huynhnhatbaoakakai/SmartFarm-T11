# Bản đồ và tài nguyên hình ảnh

[Trang chính](../README.md) · [Cơ chế hiển thị](V5.md) · [Thư mục asset](../assets/)

| Lớp | Nguồn trong repo | Cách sử dụng |
| --- | --- | --- |
| Robot Astra | [atlas và các hướng](../assets/fusion/astra/) | atlas.png chứa mặt trước. directions.png bổ sung mặt bên và phía sau. [astra_robots.py](../astra_robots.py) lật hình bên phải để tạo hướng trái |
| Công trình và cây | [atlas.json](../assets/fusion/astra/atlas.json) | Tên và khung cắt trong atlas.png. [landscapes.py](../landscapes.py) chọn biến thể theo bản đồ |
| Nền luống và tháp nước Hồ Sen | [soil](../assets/fusion/soil/) và [tower_64x64.png](../assets/fusion/tower_64x64.png) | Các miếng đất ghép và tháp từ Anti V4 |
| Đường và đạo cụ | [Claude](../assets/claude/sprites/) và [themes](../assets/themes/) | Ghép với cỏ, nước, bùn, rào và hiệu ứng của bộ vẽ |
| Chữ giao diện mới | [Nunito Bold](../assets/nunito/Nunito_700Bold.ttf) | [SIL OFL 1.1](../assets/nunito/OFL.txt) · giữ giấy phép khi phân phối |
| Phông chữ | [DejaVu](../assets/fonts-license.txt) | Giữ kèm thông tin giấy phép khi phân phối |
| Ảnh kiểm tra | [review](../review/) | Mỗi bản đồ có ảnh thường và ảnh bật lưới |

## Đọc bản đồ

| Tệp | Ảnh có lưới | Ô đi được trước khi xét robot | Phí vào ô |
| --- | --- | ---: | --- |
| [sprout.json](../maps/sprout.json) | [Sprout](../review/sprout_grid.png) | 200 | Cỏ và đường 1 |
| [lotus.json](../maps/lotus.json) | [Hồ Sen](../review/lotus_grid.png) | 131 | Cỏ, đường và cầu 1 |
| [cider.json](../maps/cider.json) | [Đồi Táo](../review/cider_grid.png) | 148 | Cỏ và đường 1, bùn 3 |

Mỗi ô hiển thị 64 × 64 px ở tỷ lệ 1×. Dữ liệu hình chữ nhật trong JSON theo thứ tự `[loại, x, y, rộng, cao]`. Lớp terrain được áp dụng trước objects. Robot dùng tọa độ theo ô. Khi thấy ảnh phủ qua mép ô, nhấn G để kiểm tra vùng va chạm thật.

Nếu chỉ thay hình, giữ nguyên kích thước khung và nền trong suốt hoặc cập nhật JSON cắt ảnh tương ứng. Hãy xem cả bốn hướng bằng WASD, kiểm tra lại G, C và chạy bộ test trước khi gửi. Thành viên làm thuật toán dùng problem.neighbors, không cần đọc màu pixel.
