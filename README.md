# SmartFarm · T11 · Nhóm 7

Mô phỏng nông trại bằng Python và pygame-ce. Chọn một trong ba robot, đặt đích trên lưới và quan sát từng bước di chuyển. Nhóm có thể thêm thuật toán trong [algorithms/](algorithms/) rồi dùng chung bản đồ, luật va chạm và bộ đếm chi phí.

**[Cài môi trường](ENVIRONMENT.md) · [Viết thuật toán](algorithms/README.md) · [Gửi bài lên GitHub](CONTRIBUTING.md) · [Bản đồ và asset](docs/ASSETS.md)**

![Aqua, Terra và Scout trên bản đồ Hồ Sen](review/lotus.png)

## Chạy thử lần đầu trên Windows

Tải [ZIP mã nguồn](https://github.com/huynhnhatbaoakakai/SmartFarm-T11/archive/refs/heads/main.zip), giải nén, mở Terminal tại thư mục có `main.py`. Nếu đã có Python 3.12, chạy lần lượt các lệnh sau.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Nhấn **F3** rồi **F5**. Aqua đi vòng qua bùn trên Đồi Táo và dừng ở (8,5) sau 6 bước, tổng phí 6. Nhấn **R**, sau đó nhấn **D** bốn lần để so sánh. Đi thẳng chỉ mất 4 bước nhưng phí là 10.

**F5 phát đường đã ghi sẵn.** Sáu thuật toán chính và UCS mở rộng đang để trống. Pin, tưới, bón phân, yêu cầu chăm sóc và đối thủ chưa được mô phỏng. Chi phí hiển thị là tổng phí vào ô.

## Chọn bản đồ

| Phím | Bản đồ 20 × 12 | Ca thử của Aqua | Bước | Phí |
| --- | --- | --- | ---: | ---: |
| F1 | [Sprout](review/sprout.png) | (2,5) → (6,5) dưới luống bắp cải | 4 | 4 |
| F2 | [Hồ Sen](review/lotus.png) | (3,6) → (12,6) qua cầu | 9 | 9 |
| F3 | [Đồi Táo](review/cider.png) | (4,5) → (8,5) qua hàng 4 | 6 | 6 |

## Điều khiển

| Phím | Thao tác |
| --- | --- |
| 1 / 2 / 3 | Chọn Aqua / Terra / Scout |
| WASD hoặc mũi tên | Đi theo bốn hướng, hủy phát lại khi đi tay |
| G / C / nhấp trái | Bật lưới / hiện tọa độ / đặt hoặc bỏ cờ đích |
| P → Enter | Chọn mô-đun rồi chạy. Nếu mô-đun còn trống, ứng dụng sẽ thông báo |
| F5 | Đặt lại bản đồ hiện tại và phát đường mẫu của Aqua |
| Space / N | Tạm dừng hoặc tiếp tục / tiến một lượt duyệt hoặc một bước |
| Backspace / R | Xóa đường đang phát / đặt lại robot và bộ đếm |
| B / M / F4 | Sân trống / đổi bản đồ / mở kho bản cũ. Nhấn F1–F3 để về chế độ nhóm |
| H / Esc | Xem phím tắt / đóng hướng dẫn hoặc thoát |

## Chọn phần để làm

Mỗi thành viên có thể học sâu hai thuật toán và dùng ca thử của hai bạn còn lại để giải thích bốn thuật toán khác. Đây là cách chia đề xuất.

| Tài liệu | Hai thuật toán | Câu hỏi khi demo |
| --- | --- | --- |
| [TV1 · Aqua](docs/TV1_Aqua.md) | BFS, A* | Vì sao đi ít bước vẫn có thể tốn nhiều phí? |
| [TV2 · Terra](docs/TV2_Terra.md) | Hill Climbing, CSP với Backtracking | Lịch nào hợp lệ và nên đổi thứ tự nào để giảm phí? |
| [TV3 · Scout](docs/TV3_Scout.md) | AND–OR Search, Minimax | Kết quả cảm biến khác gì lựa chọn của đối thủ? |

Đọc [quy ước đầu vào và đầu ra](algorithms/README.md) trước khi sửa mã. [Ghi chú kỹ thuật](docs/V5.md) mô tả cách dữ liệu đi từ bản đồ tới màn hình.
