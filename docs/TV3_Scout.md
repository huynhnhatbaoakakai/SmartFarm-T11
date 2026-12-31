# TV3 · Scout · AND–OR và Minimax

## Phím 9 · Chưa biết kết quả đo

Đọc [AND_OR_SEARCH](../algorithms/and_or.py). OR thử một hành động. AND yêu cầu có phương án cho mọi kết quả của hành động đó. OR loại chu trình trên nhánh hiện tại, tăng dần giới hạn độ sâu. Hết ngân sách tìm kiếm chưa chứng minh vô nghiệm.

- Đủ ẩm thì dừng ở C. Trên Sprout đi 3 bước.
- Nếu khô và lượng nước giả định còn 1, tới tháp nạp rồi quay lại C đo tiếp. Nếu vẫn khô mới tưới 2 đơn vị. Trên Sprout đi 22 bước. Cây cũng chứa trường hợp đo lại đủ ẩm.
- T rồi 9 chuyển qua ba trường hợp khô hai lần, ẩm ngay, khô rồi mưa. Nhánh mưa đo lại thấy ẩm và giữ 4 nước. Nếu không thể về tháp và quay lại C, toàn kế hoạch thất bại kể cả khi chỉ muốn phát nhánh ẩm.

Thử `python lab.py and_or --reading wet` và `python lab.py and_or --reading dry`.

## Phím U · Đối thủ chọn bất lợi nhất

Đọc [MAX_VALUE và MIN_VALUE](../algorithms/minimax.py). Với hai lối tới A và B, MIN cho trái min(8,2)=2, phải min(6,5)=5. MAX chọn phải vì 5 lớn hơn 2. Hòa điểm giữ lựa chọn đầu. Khi chỉ một lối đến được, chỉ đưa lối đó vào cây. Điểm 5 là lợi ích giả định. Phí thật khi đi đến B trên Sprout là 8. Thử `python lab.py minimax`. Bấm L rồi U hoặc chạy `python lab.py minimax --risk safe --trace`. Trái đổi thành (8,7), bảo đảm 7 điểm nên thắng phải. Dùng `python lab.py and_or --reading rain --trace` để xem nhánh mưa.

Ở bài AND–OR cần bao quát mọi kết quả đo có thể xảy ra. Ở bài Minimax, đối thủ chủ động giảm điểm của ta.
