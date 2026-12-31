# SmartFarm · T11 · Nhóm 7

Mô phỏng nông trại 2D bằng Python 3.12 và pygame-ce 2.5.6. Ba robot dùng chung bản đồ, luật va chạm và cách tính chi phí. Có thể quan sát từng lần lấy nút, phát lại một tuyến, chạy cả ca chăm sóc hoặc kiểm tra bằng terminal.

**[Sổ tay A–Z, có mã Python và bài ôn](docs/SmartFarm_A_Z.pdf)** · [Cài môi trường](ENVIRONMENT.md) · [Giao diện bộ giải](algorithms/README.md) · [Hướng dẫn đóng góp](CONTRIBUTING.md) · [Tài nguyên đồ họa](docs/ASSETS.md)

**Ôn vấn đáp toàn hệ thống** · [Bản Terra](docs/SmartFarm_Terra.pdf) · [Bản Scout](docs/SmartFarm_Scout.pdf)

Mỗi người cần tự chạy cả ba robot, phân tích sáu thuật toán và giải thích từ phím bấm đến thay đổi tài nguyên. Cả hai bản vấn đáp đều có đủ nội dung này. Dùng trang 27–28 cho 12 câu tự kiểm tra, trang 29–36 cho 28 câu hỏi chéo kèm vị trí trong code và trang 37 để đổi vai. Trang 38 có bài thực hành riêng. Tra nguyên mã các mô-đun chính trong sổ A–Z từ trang 29.

![Aqua về tháp lấy nước sau hai luống đầu, Đồi Táo](review/irrigation.png)

## 1. Lấy đúng phiên bản

Chọn nhánh **feature/team-ai-guide** trên GitHub và bấm **Code → Download ZIP**, sau đó giải nén. Hoặc dùng Git từ thư mục cha.

```sh
git clone --branch feature/team-ai-guide --single-branch https://github.com/huynhnhatbaoakakai/SmartFarm-T11.git
cd SmartFarm-T11
```

Mở thư mục chứa `main.py`, `maps/`, `assets/`, `algorithms/`, `tests/` và `requirements.txt`. Kho GitHub chứa mã nguồn, tài liệu, hình và kiểm thử. Gói Win64 riêng có thêm Python đi kèm.

## 2. Cài đặt và chạy

### Windows 64 bit có gói Win64

Giải nén toàn bộ. Mở **Play.cmd** để chạy, **Check.cmd** để kiểm thử, **Trace.cmd** để xem A*, AC-3 và ví dụ CSP, **Water.cmd** để đo các ca tưới. Nếu có `runtime/python.exe`, các tệp cmd dùng bản này trước. Dùng lệnh trực tiếp trong PowerShell khi cần chọn Python khác.

### Windows dùng mã nguồn hoặc GitHub

Cài Python 3.12 và mở PowerShell tại thư mục dự án. Dùng trực tiếp trình thông dịch trong môi trường ảo, không cần kích hoạt.

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py
```

Sau khi tạo môi trường có thể mở Play.cmd và Check.cmd. Nếu dùng VS Code, bấm Ctrl+Shift+P → Python: Select Interpreter → chọn Python trong .venv.

### macOS hoặc Linux

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests -v
python main.py
```

Các ví dụ dùng `python` bên dưới giả sử đã chọn đúng môi trường. Trên Windows thay bằng `.\.venv\Scripts\python.exe` hoặc `.\runtime\python.exe -X utf8 -B`. Game cần cửa sổ đồ họa. Để chạy test trong máy Linux không có màn hình, dùng `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -B -m unittest discover -s tests -v`.

## 3. Demo nhanh trên lớp

1. **F3 → 4**, sau đó **5**. Cùng từ (4,5) tới (8,5), BFS đi 4 bước phí 10, A* đi 6 bước phí 6. Bấm Space rồi N để đối chiếu từng POP. Phím V chuyển cách dừng BFS, sau đó chạy lại 4.
2. **F3 → J** và **K**. Cả hai chăm sóc cùng bốn luống. Quan sát đường qua bùn, lúc nạp nước và lúc ghé sạc. Sau mỗi ca chuẩn, bảng so sánh tính lại phương án kia từ cùng điều kiện đầu.
3. **F1 → 7** để Terra cải thiện ABC thành BAC. Bấm **8** xem Terra bón K cho D, ghé kho, nhận N rồi bón cho B. Xem trạng thái vật tư dưới danh sách điểm ghé.
4. **9** để Scout đo ngô. **T → 9** đổi tình huống. Có ba chuỗi tín hiệu theo vòng khô hai lần, đủ ẩm ngay, khô rồi mưa. Khi đo lại thấy ẩm, Scout dừng mà chưa dùng nước tưới.
5. **U** cho hai điểm MIN là 2 và 5. **L → U** tăng điểm lá thứ hai của lối trái từ 2 lên 7. MAX chuyển sang trái. Phím T và L chỉ áp dụng cho lần chạy tiếp theo.

## 4. Phím điều khiển

| Phím hoặc chuột | Hành động |
|---|---|
| F1, F2, F3 | Sprout, Hồ Sen, Đồi Táo, cùng lưới 20 × 12 |
| M, F4, F5 | Đổi nông trại, kho bản đồ cũ, phát lại tuyến mẫu cố định |
| 1, 2, 3 hoặc Tab | Chọn Aqua, Terra, Scout hoặc đổi tuần tự |
| WASD hoặc mũi tên | Đi tay và hủy phiên đang phát |
| G, C, I, H | Bật/tắt lưới, tọa độ, Phòng AI, trợ giúp |
| Cuộn chuột, kéo chuột phải, F, 0 | Thu phóng, di chuyển camera, theo robot, về toàn cảnh |
| Nhấp đất, P, Enter | Đặt/bỏ cờ, chọn mô-đun, chạy từ vị trí hiện tại. Với nhiệm vụ, cờ là điểm ghé cuối |
| 4, 5, 6, V | BFS, A*, UCS, đổi BFS giữa Lab và Sổ Aqua |
| J, K | Tưới tự động bằng BFS hoặc A*. Nhấp cây đã tưới để thêm yêu cầu |
| 7, 8 | Terra chạy Hill Climbing hoặc CSP Backtracking |
| 9, T | Scout chạy AND–OR hoặc đổi tín hiệu cho lần sau |
| U, L | Scout chạy Minimax hoặc đổi bảng lợi ích |
| Space, N, Backspace | Tạm dừng/tiếp tục, tiến một nhịp, hủy phiên |
| R, B, F11, Esc | Đặt lại, đổi sân trống, toàn màn hình, đóng trợ giúp/thoát |

Các phím nhanh đặt lại vị trí ban đầu. P và Enter giữ robot đang chọn. Với sân trống không có cây, hãy dùng 4–6 hoặc chọn cờ cho bài tìm đường. F5 là chuỗi mẫu đã ghi, không dùng để đo thuật toán.

## 5. Đọc mã theo vai trò

| Vai trò | Thuật toán và tệp | Đầu ra nên giải thích |
|---|---|---|
| [Aqua](docs/TV1_Aqua.md) | [BFS](algorithms/bfs.py), [A*](algorithms/astar.py), [điều phối tưới](algorithms/irrigation.py) | Đường ít bước, đường ít phí, khi nào phải nạp và sạc |
| [Terra](docs/TV2_Terra.md) | [Hill Climbing](algorithms/hill_climbing.py), [Backtracking](algorithms/backtracking.py) | Lịch hoán đổi có phí thấp hơn và phép gán chuyến hợp lệ |
| [Scout](docs/TV3_Scout.md) | [AND–OR](algorithms/and_or.py), [Minimax](algorithms/minimax.py) | Kế hoạch cho mọi tín hiệu và lựa chọn có điểm bảo đảm cao nhất |
| Bài bổ sung | [UCS](algorithms/ucs.py), [AC-3](algorithms/ac3.py), [Forward Checking](algorithms/forward_checking.py), [notebook](docs/CSP_Theo_Anh.ipynb) | Đối chứng chi phí, lọc miền và phục hồi miền |

### Luồng dữ liệu

```mermaid
flowchart TD
    A["main.py nhận phím"] --> B["playback.Player"]
    B --> C["api.snapshot"]
    CLI["lab.py hoặc water.py"] --> C
    C --> D["lab.run cho bài đơn"]
    C --> E["Irrigation.decide cho ca J/K"]
    D --> F["Bộ giải trong algorithms"]
    E --> F
    F --> G["api.validate"]
    G --> H["Player.tick"]
    G --> I["Kết quả terminal"]
    H --> J["World.step"]
    H --> K["RoleState.apply hoặc Irrigation.finish"]
    J --> L["fusion.py và inspector.py"]
    K --> L
```

- [world.py](world.py) đọc JSON, cập nhật vị trí, chặn bước sai. Gốc trên trái, phải → xuống → trái → lên. Ô đến mới tính phí. Cây và công trình được phục vụ từ ô kề.
- [api.py](algorithms/api.py) tách bài toán khỏi màn hình. `path` gồm cả gốc. `visited` là thứ tự POP hợp lệ. `frames` chụp trạng thái hàng chờ. `stops` chứa chỉ số, nhãn, mã điểm và tác động.
- [missions.py](algorithms/missions.py) ghép tuyến đến các điểm đã chọn bằng A*. [role_state.py](role_state.py) chỉ cập nhật vật tư, tín hiệu hoặc điểm khi tới đúng mốc. [playback.py](playback.py) điều khiển các nhịp. Thuật toán nằm ngoài vòng vẽ.
- [Tưới tự động](docs/Aqua_Auto.md) dùng pin 50, bình 4, ưu tiên luống khô nhất dưới 50%. Robot giữ đủ pin cho đường về trạm sạc. Sau khi tưới, luống đạt 90%. Một ô cây tương ứng một lượt chăm sóc. Thêm yêu cầu sẽ ẩn so sánh chuẩn.

## 6. Chạy không cần giao diện

```sh
python lab.py bfs --map sprout --goal 4 5 --trace --compare
python lab.py bfs --goal 4 5 --profile aqua --trace
python lab.py astar --map cider --trace --compare
python lab.py ucs --map lotus
python water.py --map cider --detail
python lab.py hill_climbing --trace
python lab.py backtracking --robot Terra --trace
python lab.py backtracking --robot Aqua --trace
python lab.py and_or --reading dry --trace
python lab.py and_or --reading wet --trace
python lab.py and_or --reading rain --trace
python lab.py minimax --risk base --trace
python lab.py minimax --risk safe --trace
python examples_class.py
python -m algorithms.ac3
```

## 7. Kết quả kiểm tra

Mỗi ô bên dưới ghi **bước / phí**. Mốc 4 và 5 là bài đến cờ, J và K là cả ca tưới. Nhiệm vụ 9 ở nhánh khô hai lần, U dùng bảng điểm cơ bản. Các robot khác ở nguyên vị trí xuất phát.

| Map | 4 BFS | 5 A* | J tưới | K tưới | 7 Hill | 8 CSP | 9 AND–OR | U Minimax |
|---|---|---|---|---|---|---|---|---|
| Sprout | 4/4 | 4/4 | 51/51 | 51/51 | 13/13 | 12/12 | 22/22 | 8/8 |
| Hồ Sen | 9/9 | 9/9 | 64/64 | 64/64 | 18/18 | 12/12 | 27/27 | 12/12 |
| Đồi Táo | 4/10 | 6/6 | 45/51 | 39/39 | 23/23 | 38/42 | 42/42 | 1/1 |

BFS bản Lab thử đích khi sinh con mới, bản Aqua thử khi POP. Trên Sprout từ (2,5) đến (4,5), cùng đường 2 bước nhưng lần lượt có 2 và 6 POP. A* và UCS kiểm tra đích khi POP. Hill Climbing dừng ở cực trị cục bộ. CSP dừng tại nghiệm đầu. Điểm Minimax độc lập với phí di chuyển.

## 8. Kiểm thử và sửa lỗi

Mốc kiểm tra trên Linux với SDL giả lập và Python 3.12 là 106 bài unittest. Khi kiểm thử trên Windows, mở thêm Play.cmd để xác nhận kích thước màn hình, phím Fn và hiển thị tiếng Việt trên máy trình bày.

```sh
python -B -m unittest discover -s tests -v
python -B -m unittest discover -s tests -p test_roles.py -v
python -B tools/verify_v2.py
```

| Triệu chứng | Cách kiểm tra |
|---|---|
| Không có pygame | Dùng cùng Python để cài và chạy. Kiểm tra bằng `python -m pip show pygame-ce`. Tránh cài đồng thời pygame và pygame-ce |
| Không thấy assets | Giải nén cả thư mục, kiểm tra vị trí main.py và tên thư mục. Không chạy bên trong ZIP |
| Không chọn được đích | Chọn ô trống cạnh cây. Kiểm tra robot khác, hồ, hàng rào và công trình |
| Số POP khác bài mẫu | Đối chiếu V, map, đầu và đích, thứ tự hàng xóm, vị trí robot khác |
| Bảng không đổi khi chọn T hoặc L | Bấm tiếp 9 hoặc U. Tên trên nút cho biết dữ liệu lần tới |
| Đang phát thì mất đường | Phím đi tay, đổi robot, đổi map hoặc đặt cờ sẽ ngắt phiên |
| F3 điều khiển âm lượng | Thử Fn + F3 hoặc bấm M để chuyển map |

## 9. Giới hạn và đóng góp

Pin, nước, tồn phân và kết quả đo chỉ có hiệu lực trong từng phiên. Độ ẩm không tự giảm theo thời gian. Cảm biến và đối thủ dùng dữ liệu kịch bản. Các ca chạy lần lượt, robot còn lại là vật cản tĩnh. Chưa có phối hợp đồng thời hay lưu trạng thái sau khi đóng game.

Khi sửa một thuật toán, giữ `solve(problem) → Result`, thêm test cho nghiệm, trường hợp biên và thất bại. Ghi lệnh tái hiện trong pull request. Không commit runtime, .venv, bộ nhớ đệm hay tài liệu riêng. [Xem quy trình Git](CONTRIBUTING.md).
