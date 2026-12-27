# Checklist môi trường SmartFarm

[Trang chính](README.md) · [Giao diện thuật toán](algorithms/README.md) · [Cách gửi bài](CONTRIBUTING.md)

## 1. Lấy mã nguồn

- [ ] Cài Python 3.12. Nếu muốn gửi bài bằng Git, xem mục fork trong [hướng dẫn Git](CONTRIBUTING.md) trước khi clone.
- [ ] Để chạy thử, tải [ZIP từ main](https://github.com/huynhnhatbaoakakai/SmartFarm-T11/archive/refs/heads/main.zip) và giải nén toàn bộ, hoặc dùng Git như bên dưới.
- [ ] Mở terminal ở thư mục có `main.py`, `requirements.txt`, `assets/` và `maps/`.

```sh
git clone https://github.com/huynhnhatbaoakakai/SmartFarm-T11.git
cd SmartFarm-T11
```

## 2. Tạo môi trường riêng

### Windows 10/11 · PowerShell hoặc CMD

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import pygame; print(pygame.version.ver)"
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe lab.py demo --map cider
.\.venv\Scripts\python.exe main.py
```

Các lệnh dùng trực tiếp Python trong môi trường ảo nên không cần đổi chính sách PowerShell. Từ lần sau có thể mở `Play.cmd` để chơi, `Check.cmd` để test. Nếu dùng gói Win64 riêng có sẵn thư mục `runtime/`, giải nén nguyên gói rồi mở hai file này trực tiếp. ZIP trên GitHub chỉ chứa mã nguồn và tài nguyên.

### macOS / Linux

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests -v
python lab.py demo --map cider
python main.py
```

## 3. Xác nhận trước khi viết thuật toán

- [ ] Trong VS Code, chọn **Python → Select Interpreter** và trỏ tới Python trong `.venv`.
- [ ] Phiên bản pygame-ce là 2.5.6 và bộ kiểm thử kết thúc bằng `OK`.
- [ ] Lệnh demo trả `steps = 6  cost = 6  visited = 0`. Đường được ghi sẵn nên không có lượt duyệt.
- [ ] Vào F2, nhấn F5, nhấn Space rồi N để xem từng bước qua cầu. Nhấn Space để đi tiếp đến (12,6).
- [ ] Thử 1, 2, 3 và WASD. Nhấn G và C để phân biệt ô bị chặn với ô có phí cao.

## Khi gặp lỗi

| Dấu hiệu | Cách xử lý |
| --- | --- |
| Máy không nhận lệnh py | Kiểm tra Python 3.12 và Python Launcher. Nếu `python --version` đã là 3.12, thay `py -3.12` bằng `python` |
| No module named pygame | Chạy lại lệnh cài bằng đúng Python trong .venv. Tránh cài đồng thời pygame và pygame-ce vào cùng môi trường |
| Không thấy map, ảnh hoặc font | Giải nén lại toàn bộ repo. Giữ nguyên tên và chữ hoa, chữ thường của các thư mục |
| Nhấn Enter thấy “chưa được viết” | Đúng với các hàm mẫu còn trống. Nhấn F5 để kiểm tra bộ phát hoặc tự viết solve rồi khởi động lại |
| Máy không có màn hình | Dùng lab.py và unittest. Chỉ main.py cần cửa sổ để chơi trực tiếp |
| Phím F điều khiển âm lượng | Thử Fn + F3 và Fn + F5 |
