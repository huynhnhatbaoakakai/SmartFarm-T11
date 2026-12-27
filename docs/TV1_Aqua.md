# TV1 · Aqua · Điều hướng

Viết [BFS](../algorithms/bfs.py) và [A*](../algorithms/astar.py). Đọc [giao diện chung](../algorithms/README.md) trước khi bắt đầu.

## Tự kiểm tra trên Sprout

Nhấn F1, G, C. Aqua ở (2,5). Đi D rồi W để tới (3,4). Nhấn D lần nữa, luống bắp cải ở (4,4) phải chặn robot. Bộ đếm vẫn là 2 bước, phí 2. Đây là một ô phục vụ hợp lệ. Ô (4,5) cũng cách điểm đầu 2 bước.

Khi đã viết xong, thử cùng một đầu vào.

```sh
python lab.py bfs --map sprout --goal 6 5
python lab.py astar --map sprout --goal 6 5
```

Cả hai cần tìm được đường 4 bước, phí 4. Ghi lại số lượt mở rộng và cách xử lý khi hai ô có cùng mức ưu tiên.

## So sánh trên Đồi Táo

Nhấn F3 rồi D bốn lần. Ba ô bùn tốn 3 mỗi ô, ô cuối tốn 1. Tổng là 10. Nhấn F5 để xem đường vòng 6 bước, phí 6. Khi thử lại bằng mô-đun của bạn, dùng đích (8,5).

Giải thích vì sao BFS tối ưu số bước, còn A* với chi phí vào ô và ước lượng Manhattan có thể ưu tiên đường vòng. Chuyển bảng chi phí đã đo cho TV2 và danh sách ô tiếp cận được cho TV3.
