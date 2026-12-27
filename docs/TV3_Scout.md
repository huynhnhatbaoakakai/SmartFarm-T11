# TV3 · Scout · Ra quyết định

Viết [AND–OR Search](../algorithms/and_or.py) và [Minimax](../algorithms/minimax.py). Đọc [giao diện chung](../algorithms/README.md).

## Tự kiểm tra trên Hồ Sen

Nhấn F2, 3, G, C. Scout bắt đầu ở (10,10). Nhấn W để thử đi vào hồ. Robot vẫn ở (10,10), số bước và phí đều bằng 0. Nhấn D để đi sang (11,10), phí tăng lên 1.

## Hai bài toán cần phân biệt

| Bài toán | Tình huống thử | Kết quả cần giải thích |
| --- | --- | --- |
| AND–OR | Scout chọn kiểm tra luống, cảm biến có thể báo khô hoặc đủ ẩm | Ở nút OR chọn hành động. Ở nút AND cần có cách xử lý cho từng kết quả đo |
| Minimax | Scout chọn giữa hai lối. Đối thủ biết lựa chọn rồi gây cản trở | Nếu hai cặp điểm lá là (8,2) và (6,5), MIN trả 2 và 5. MAX chọn lối thứ hai |

Các điểm số, đối thủ và cảm biến là dữ liệu minh họa cần tạo trong test riêng. Chưa có cơ chế đo hoặc đối thủ trong bản đồ. Đưa kết quả vào note, chọn một nhánh cụ thể để phát nếu có đường hợp lệ. Gửi TV2 quy ước mã yêu cầu chăm sóc để tránh tạo trùng.

Sau khi viết, chạy `python lab.py and_or --map lotus --robot Scout` hoặc thay and_or bằng minimax. Khi trình bày, giải thích vì sao một kết quả đo chưa biết khác với một đối thủ chủ động gây khó.
