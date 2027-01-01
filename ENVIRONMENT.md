# Checklist môi trường SmartFarm

[Trang chính](README.md) · [Giao diện thuật toán](algorithms/README.md) · [Cách gửi bài](CONTRIBUTING.md)

## 1. Chọn gói

- [ ] Giải nén toàn bộ, mở thư mục SmartFarm_T11 có main.py, assets, maps, algorithms và tests.
- [ ] Win64 Portable chỉ có runtime nếu người đóng gói thêm Python. Mở Play.cmd, Check.cmd hoặc Trace.cmd ngay. Nếu dùng dòng lệnh ở thư mục này, thay python bằng `.\runtime\python.exe -X utf8 -B`.
- [ ] Bản Source không chứa runtime. Tạo môi trường Python 3.12 như dưới đây. Trên máy không có màn hình, dùng lab.py hoặc chạy tests với SDL_VIDEODRIVER và SDL_AUDIODRIVER đặt thành dummy.

## 2. Tạo môi trường riêng

### Windows 10/11 · GitHub Source

Nhánh `feature/simple-farm-ui` không chứa Python. Cài Python 3.12 theo [README](README.md) nếu lệnh kiểm tra phiên bản thất bại. Chạy `.\Setup.cmd` để tạo môi trường và cài pygame-ce. Script thử py -3.12 trước, rồi tìm python hoặc py -3 đúng phiên bản 3.12. Nếu đã có .venv, script dùng lại môi trường này. Kiểm tra phiên bản in ở dòng đầu. Nếu sai, đóng IDE và đổi tên thư mục .venv cũ trước khi chạy Setup lại.

Các lệnh PowerShell tương đương ở dưới. Tất cả script chạy từ thư mục dự án kể cả khi mở bằng nhấp đúp.

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import pygame; print(pygame.version.ver)"
.\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe lab.py demo --map cider
.\.venv\Scripts\python.exe main.py
```

Các lệnh dùng trực tiếp Python trong môi trường ảo nên không cần đổi chính sách PowerShell. Từ lần sau có thể mở `Play.cmd` để chơi, `Check.cmd` để test. Nếu dùng gói Win64 riêng có sẵn thư mục `runtime/`, giải nén nguyên gói rồi mở hai file này trực tiếp. 

### macOS / Linux

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests -v
python lab.py demo --map cider
python main.py
```

## 3. Xác nhận trước khi demo

- [ ] Chạy `.\Check.cmd` và `.\Trace.cmd` để xem bài CSP đa robot S04 sau phần Lab.
- [ ] Mở Nông trại → Space rồi N. Xem tick, chọn Terra và kiểm tra lượng phân trước/sau giao dịch.
- [ ] Nếu bị lỗi in tiếng Việt khi chuyển hướng đầu ra, thêm `-X utf8` ngay sau python.exe. Script CMD đã bật sẵn.

- [ ] Trong VS Code, chọn **Python → Select Interpreter** và trỏ tới Python trong `.venv`.
- [ ] Phiên bản pygame-ce là 2.5.6 và bộ kiểm thử kết thúc bằng `OK`.
- [ ] Lệnh demo trả `steps = 6  cost = 6  visited = 0`. Đường được ghi sẵn nên không có lượt duyệt.
- [ ] Chọn Phòng AI rồi F2, nhấn F5, nhấn Space rồi N để xem từng bước qua cầu. Nhấn Space để đi tiếp đến (12,6).
- [ ] Thử 1, 2, 3 và WASD. Nhấn G và C để phân biệt ô bị chặn với ô có phí cao.

## Khi gặp lỗi

| Dấu hiệu | Cách xử lý |
| --- | --- |
| Máy không nhận lệnh py | Kiểm tra Python 3.12 và Python Launcher. Nếu `python --version` đã là 3.12, thay `py -3.12` bằng `python` |
| No module named pygame | Chạy lại lệnh cài bằng đúng Python trong .venv. Tránh cài đồng thời pygame và pygame-ce vào cùng môi trường |
| Không thấy map, ảnh hoặc font | Giải nén lại toàn bộ repo. Giữ nguyên tên và chữ hoa, chữ thường của các thư mục |
| Máy không có màn hình | Dùng lab.py và unittest. Chỉ main.py cần cửa sổ để chơi trực tiếp |
| Phím F điều khiển âm lượng | Thử Fn + F3 và Fn + F5 |


## Ca tưới tự động

Trong Phòng AI bấm J hoặc K để áp dụng BFS hoặc A* vào nhiệm vụ tưới đủ bốn luống. Xem [luồng quyết định và số liệu đã đo](docs/Aqua_Auto.md).
