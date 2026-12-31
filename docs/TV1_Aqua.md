# TV1 · Aqua · BFS và A*

Đọc [BFS](../algorithms/bfs.py) rồi [A*](../algorithms/astar.py). Chạy từ thư mục dự án. Cột POP chỉ đếm nút lấy ra hợp lệ, kể cả đích nếu có lấy ra.

| Ca | BFS bước / phí | POP Lab / Aqua | A* bước / phí / POP | UCS bước / phí / POP |
|---|---|---|---|---|
| Sprout (2,5) → (4,5) | 2 / 2 | 2 / 6 | 2 / 2 / 3 | 2 / 2 / 6 |
| Sprout (2,5) → (6,5) | 4 / 4 | 14 / 24 | 4 / 4 / 5 | 4 / 4 / 24 |
| Hồ Sen (3,6) → (12,6) | 9 / 9 | 52 / 58 | 9 / 9 / 10 | 9 / 9 / 58 |
| Đồi Táo (4,5) → (8,5) | 4 / 10 | 11 / 18 | 6 / 6 / 14 | 6 / 6 / 31 |

1. `python lab.py bfs --goal 4 5 --trace`. POP (2,5) sinh phải, xuống, trái, lên. POP (3,5) sinh ngay đích (4,5). Gắn cha để dựng tuyến và dừng. Cờ không xuất hiện trong Q.
2. Thêm `--profile aqua`. Bây giờ phải chờ (4,5) đến đầu Q. Đường cũ, thêm bốn POP. Số lượt không phải số bước robot.
3. `python lab.py astar --map cider --trace --compare`. Lượt 2 từ (5,5) sinh (5,6) có g=4. Lượt 3 từ (4,6) tới (5,6) chỉ có g=2. Cùng h=4, thay bản f=8 bằng bản f=6. Lưu cha mới.
4. BFS ít bước nhất trên lưới này. UCS tối ưu phí không âm. A* dùng h bằng Manhattan nhân phí nhỏ nhất. Mỗi bước chỉ giảm được nhiều nhất một đơn vị Manhattan, nên h nhất quán. Khi hòa ưu tiên nút vào trước.

Đích cạnh luống và đích mẫu khác nhau. Trên Sprout, thử (3,4) hoặc (4,5) nếu cần phục vụ bắp cải. Không nhấp lên cây.


## Ca tưới tự động

Bấm J hoặc K để áp dụng BFS hoặc A* vào nhiệm vụ tưới đủ bốn luống. Xem [luồng quyết định và số liệu đã đo](Aqua_Auto.md).
