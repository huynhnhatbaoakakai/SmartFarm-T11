# Thêm thuật toán và quan sát robot

[Trang chính](../README.md) · [Môi trường](../ENVIRONMENT.md) · [Mã giao diện](api.py) · [Đường mẫu](demo.py)

## 1. Chọn đúng tệp

| Robot đề xuất | Mô-đun | Tệp cần sửa | Đích |
| --- | --- | --- | --- |
| Aqua | BFS | [bfs.py](bfs.py) | Bắt buộc |
| Aqua | A* | [astar.py](astar.py) | Bắt buộc |
| Terra | Hill Climbing | [hill_climbing.py](hill_climbing.py) | Tùy bài toán |
| Terra | CSP với Backtracking | [backtracking.py](backtracking.py) | Tùy bài toán |
| Scout | AND–OR Search | [and_or.py](and_or.py) | Tùy bài toán |
| Scout | Minimax | [minimax.py](minimax.py) | Tùy bài toán |
| Mở rộng | UCS | [ucs.py](ucs.py) | Bắt buộc |

Mỗi tệp có một hàm `solve(problem: Problem) -> Result`. Thay dòng `raise NotImplementedError(...)` bằng phần xử lý của bạn. Các tệp đã có trong danh sách chọn của [lab.py](../lab.py). Giữ mã thuật toán trong thư mục này, tách khỏi pygame và vòng lặp vẽ.

## 2. Đọc dữ liệu

Ứng dụng chụp trạng thái khi các robot đứng yên. Tọa độ là `(x, y)`, góc trên trái là `(0, 0)`. Sang phải tăng x, đi xuống tăng y. Trên ba bản đồ chính, x từ 0 đến 19 và y từ 0 đến 11.

| Dữ liệu trong problem | Ý nghĩa |
| --- | --- |
| map_id, width, height, practice | Tên map, số cột, số hàng, có đang ở sân trống hay không |
| robot, start, goal | Tên robot, vị trí hiện tại và cờ đích. Khi chưa đặt cờ, goal là None |
| terrain[cell], costs[kind] | Loại ô và phí vào ô. Loại ô không có trong costs thì bị chặn |
| blocked | Các ô do robot khác chiếm. Tập này rỗng trên sân tập |
| walkable(cell) | Kiểm tra cả biên, địa hình và robot khác |
| neighbors(cell) | Sinh từng cặp (ô kề hợp lệ, phí vào ô đó) theo thứ tự phải, xuống, trái, lên |

Để xem dữ liệu thật, mở Python trong thư mục gốc và thử đoạn sau.

```python
from world import ROOT, World
from algorithms.api import snapshot

world = World(ROOT / "maps/cider.json")
p = snapshot(world, "cider", 0, (8, 5))
print(p.robot, p.start, p.goal)
print(list(p.neighbors(p.start)))
```

Kiểm tra ô (5,5) có phí 3 và ô (4,4) có phí 1. Khi cần tới luống hoặc công trình, hãy chọn ô đi được sát cạnh. Đi chéo và đi xuyên luống đều bị chặn.

## 3. Trả kết quả

- `path` gồm cả ô đầu và ô cuối. Mỗi bước phải sang đúng một ô kề. Khi start trùng goal, trả `(problem.start,)` để biểu diễn 0 bước. Tổng phí bỏ qua ô đầu.
- `visited` chứa các ô hợp lệ theo thứ tự bạn muốn phát. Chúng có thể cách xa nhau. Để so sánh BFS và A*, nhóm nên thống nhất ghi một lượt cho mỗi lần mở rộng một nút.
- `note` giải thích quyết định hoặc lý do không có đường. Trường này bắt buộc khi `path` rỗng. Nếu chỉ có kết quả lập lịch, trả `Result(note="...")` và đọc ghi chú đầy đủ trong terminal.

Ví dụ dưới đây kiểm tra bộ phát trên F1 với Aqua, đích (3,5). Đây là một bước cố định để thử giao diện. Có thể chạy trong Python từ thư mục gốc mà không sửa tệp nào.

```python
from world import ROOT, World
from algorithms.api import Result, snapshot, validate, cost

p = snapshot(World(ROOT / "maps/sprout.json"), "sprout", 0, (3, 5))
r = Result(path=((2, 5), (3, 5)), visited=((2, 5),), note="Thử một bước")
print(validate(p, r))
print(len(r.path) - 1, cost(p, r.path))  # 1 1
```

Bộ kiểm tra xác nhận đường hợp lệ. Để chứng minh tối ưu, nhóm cần viết test riêng có kết quả đối chiếu.

## 4. Chạy và quan sát

Trong môi trường đã cài, chạy từ thư mục gốc. Trên Windows có thể thay `python` bằng `.\.venv\Scripts\python.exe`.

```sh
python lab.py demo --map sprout
python lab.py demo --map lotus
python lab.py demo --map cider
python -B -m unittest discover -s tests -v
```

Sau khi viết BFS, chạy `python lab.py bfs --map sprout --robot Aqua --goal 6 5`. Đường ít bước nhất có 4 bước. Nếu tệp còn trống, chương trình báo chưa được viết. Thêm `--practice` để thử thuật toán của bạn trên sân cỏ trống.

Trong cửa sổ, khởi động lại sau khi sửa mã, chọn F1, robot 1, nhấp (6,5), nhấn P đến BFS rồi Enter. Các chấm xanh cho biết lượt duyệt, đường vàng là lộ trình. Nhấn Space để dừng, nhấn N từng lần sau khi robot dừng ở ô. F5 luôn quay về đường mẫu của Aqua.

Hàm solve chạy xong rồi mới phát lại. Space và N điều khiển phần phát. Hãy giới hạn số vòng lặp hoặc độ sâu khi thử bài lớn để cửa sổ vẫn phản hồi.

## 5. Với lập lịch và tìm kiếm đối kháng

Problem hiện chỉ chứa trạng thái di chuyển. Hạn việc, độ ẩm, kết quả đo và hành động đối thủ phải do nhóm định nghĩa trong dữ liệu thử riêng. Giữ bộ giải chính độc lập, dùng solve để chuyển kết quả thành ghi chú hoặc một đường cụ thể. Một lịch nhiều chuyến hay cây chiến lược cần kiểm thử cấu trúc riêng. Bộ phát hiện chỉ trình diễn một đường trong một lần chạy.
