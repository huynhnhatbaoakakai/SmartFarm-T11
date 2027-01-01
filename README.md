# SmartFarm · T11 · Nhóm 7

**Trí tuệ nhân tạo (Artificial Intelligence) · Phase 2 · Python 3.12 · pygame-ce 2.5.6**

Nông trại có bốn giống cây và ba robot. Mục tiêu T11 là phát hiện luống cần chăm sóc, tìm ô phục vụ an toàn, phân công theo khả năng mang vật tư, pin và thời hạn, rồi điều chỉnh lịch khi mưa hoặc đường đi thay đổi. Có thể chạy từng thuật toán để vấn đáp hoặc xem cả đội làm việc theo tick.

**Chạy lần đầu trên Windows** · Từ thư mục có `main.py`, chạy `.\Setup.cmd` với Python 3.12 rồi `.\Play.cmd`. Game mở ở **Nông trại** trên Hồ Sen và chờ bạn bấm **Bắt đầu**. Bấm **N** để đi từng tick. Bấm **F6** hoặc chọn **Phòng AI** để thử một thuật toán riêng.

![Nông trại trên Hồ Sen sau một lần bấm N](review/simple_farm.png)

Cờ trong Nông trại là đích của chặng đang chạy. Chọn thẻ robot hoặc bấm vào robot để xem việc, pin và kho. Nhấp vào luống để xem số đo. Nhật ký nằm cạnh bản đồ, lọc theo robot, bấm một dòng để xem lý do. Bật **Dừng theo đoạn** (phím **D**) để game tự dừng mỗi khi có việc mới. Dùng **I** xem log gốc. **Esc** đóng bảng đang mở. Khi chuyển tab, chỉ phiên đang hiển thị tiếp tục chạy. Đổi bản đồ hoặc đặt lại sẽ làm mới riêng phiên đó.

[Phòng AI và hàng đợi A*](review/simple_lab.png) · [Demo và số liệu](docs/DEMO_GUIDE.md) · [Vấn đáp toàn nhóm](docs/ORAL_EXAM.md) · [Thay đổi Phase 2](docs/CHANGELOG.md)

| Nội dung | Algorithm Lab | SmartFarm Auto |
|---|---|---|
| Bắt đầu | F6, chọn bài hoặc đặt cờ | Space hoặc Bắt đầu |
| Robot | Một robot chạy bài, hai robot còn lại giữ vị trí | Ba robot cùng đề xuất bước, giữ ô nguồn và ô đích |
| Quan sát | Frontier, Explored, POP, đường và chi phí | Nhấp robot hoặc cây, đọc lịch, pin, hàng chờ, thời tiết và log |
| Trạng thái | Có thể chạy lại ca chuẩn bằng phím tắt | Giữ pin, nước, phân và lịch sử khi chọn robot hoặc về Lab |
| Thử thách | Bài chạy tay, tín hiệu và bảng điểm mẫu | Đất khô, mưa, thiếu phân, sâu, chặn ô, đối thủ Minimax |

**Aqua** tưới và nạp nước ở tháp. **Terra** đổi phân N/K tại kho và cải thiện thứ tự ghé. **Scout** tuần tra, đo lại sau mưa và gửi yêu cầu chăm sóc. Cả ba có thể kiểm tra cơ bản, cùng dùng trạm sạc. Đổi bản đồ Auto hoặc Reset sẽ bắt đầu ca mới.

| Thuật toán | Bài toán trong Auto | Dấu hiệu để kiểm chứng |
|---|---|---|
| BFS | Tìm đường ít bước đến ô kiểm tra ban đầu | Dòng BFS và bài đối chứng S02 |
| A* | Tính phí đi chăm cây, tiếp tế, dự phòng tới sạc | Phí địa hình và số pin còn lại |
| Hill Climbing | Đổi cặp việc bón phân, tính cả kho và sạc | Lịch và phí trước/sau ở bảng robot |
| CSP Backtracking | Gán robot rảnh và khoảng thời gian hợp lệ | S04 có hoàn tác phép gán |
| AND–OR | Tạo kế hoạch cho đo khô/ẩm và đo lại khi mưa | S05 hủy tưới sau khi đủ ẩm |
| Minimax | Scout chọn bước trước phản ứng của đối thủ | S06 ghi MAX, MIN, độ sâu và giá trị từng ô |

### Sổ ôn chung cho nhóm

Cả ba PDF đều có sáu thuật toán, so sánh với UCS, ví dụ chạy tay và sáu ca S01–S06. Trong sổ A–Z, xem trang 5 để dùng phím, 78 để hiểu cờ, 85 để chạy Nông trại, 87 để giải thích ba lần quay lui và 91 để tra mã Phase 2. Trong sổ Terra và Scout, xem trang 46–51 để ôn mô phỏng và câu hỏi chéo.

**[Sổ tay A–Z, có mã Python và bài ôn](docs/SmartFarm_A_Z.pdf)** · [Cài môi trường](ENVIRONMENT.md) · [Giao diện bộ giải](algorithms/README.md) · [Hướng dẫn đóng góp](CONTRIBUTING.md) · [Tài nguyên đồ họa](docs/ASSETS.md)

**Ôn vấn đáp toàn hệ thống** · [Bản Terra](docs/SmartFarm_Terra.pdf) · [Bản Scout](docs/SmartFarm_Scout.pdf)

Mỗi người cần tự chạy cả ba robot, phân tích sáu thuật toán và giải thích từ phím bấm đến thay đổi tài nguyên. Cả hai bản vấn đáp đều có đủ nội dung này. Dùng trang 27–28 cho 12 câu tự kiểm tra, trang 29–36 cho 28 câu hỏi chéo kèm vị trí trong code và trang 37 để đổi vai. Trang 38 có bài thực hành riêng. Tra nguyên mã các mô-đun chính trong sổ A–Z từ trang 29.

![Phòng AI, Đồi Táo, A* ở lượt POP thứ sáu](review/simple_lab.png)

## 1. Lấy đúng phiên bản

**Nếu đã clone** hãy lưu các thay đổi cục bộ trước khi chuyển nhánh. Dòng fetch dưới đây dùng được cả với bản clone chỉ lấy một nhánh.

```powershell
git fetch origin feature/simple-farm-ui:refs/remotes/origin/feature/simple-farm-ui
git switch feature/simple-farm-ui
.\Setup.cmd
.\Play.cmd
```

Nếu Git chưa tự tạo nhánh cục bộ, dùng `git switch -c feature/simple-farm-ui origin/feature/simple-farm-ui`. Khi đã ở đúng nhánh và cần cập nhật lần sau, dùng `git pull --ff-only origin feature/simple-farm-ui`.

**Máy mới** · Chọn nhánh **feature/simple-farm-ui** trên GitHub và bấm **Code → Download ZIP**, sau đó giải nén. Hoặc dùng Git từ thư mục cha.

```sh
git clone --branch feature/simple-farm-ui --single-branch https://github.com/huynhnhatbaoakakai/SmartFarm-T11.git
cd SmartFarm-T11
```

Mở thư mục chứa `main.py`, `maps/`, `assets/`, `algorithms/`, `tests/` và `requirements.txt`. Kho GitHub chứa mã nguồn, tài liệu, hình và kiểm thử. Gói Win64 riêng có thêm Python đi kèm.

## 2. Cài đặt và chạy

### Gói Win64 có sẵn runtime (tùy phiên bản)

Gói cũ có thể thiếu Phase 2. Dùng GitHub Source ở dưới để có đúng giao diện mới. Giải nén toàn bộ. Mở **Play.cmd** để chạy, **Check.cmd** để kiểm thử, **Trace.cmd** để xem A*, AC-3 và ví dụ CSP, **Water.cmd** để đo các ca tưới. Nếu có `runtime/python.exe`, các tệp cmd dùng bản này trước. Dùng lệnh trực tiếp trong PowerShell khi cần chọn Python khác.

### GitHub Source trên Windows

**Bản clone từ GitHub không kèm runtime/python.exe.** Kiểm tra bằng `py -3.12 --version`. Nếu thiếu, tải [Python 3.12.10 cho Windows](https://www.python.org/downloads/release/python-31210/), chọn Windows installer (64-bit), bật Python Launcher và pip, cài rồi mở lại PowerShell. Tại thư mục có main.py chạy hai lệnh sau.

```powershell
.\Setup.cmd
.\Play.cmd
```

Hoặc tự tạo môi trường bằng các lệnh dưới đây. Không cần kích hoạt hay đổi Execution Policy.

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -v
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

Các ví dụ dùng `python` bên dưới giả sử đã chọn đúng môi trường. Trên Windows thay bằng `.\.venv\Scripts\python.exe` kèm `-X utf8`. Game cần cửa sổ đồ họa. Để chạy test trong máy Linux không có màn hình, dùng `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -B -m unittest discover -s tests -v`.

## 3. Demo nhanh trên lớp

Trong Nông trại bấm **F1** để về Sprout. Nhấn **N** 13 lần rồi chọn **Sự kiện → Mưa** ở cột trái. Cột Nhật ký hiện ngay dòng Hủy việc tưới A. Bấm I để xem log gốc có WATER_A CANCELLED. Bấm **R** rồi chọn **Sự kiện → Đối thủ** ở cột trái trước khi nhấn Space để xem MAX/MIN. Cột phải chỉ bật/tắt sự kiện định kỳ. Thử nghiệm từ cùng seed bằng PowerShell sau khi cài bản Source.

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 -m simulation.scenarios all --seed 7
& $py -X utf8 -m simulation.scenarios S04 --trace
```

Thay S04 bằng S01 đến S06 để chạy riêng. [Sáu kịch bản và cách đối chiếu](docs/DEMO_GUIDE.md) dùng cùng bộ mô phỏng với giao diện, riêng S02 gọi bộ so sánh của Lab.

| Ca | Kết quả đo với seed 7 |
|---|---|
| S01 · Normal Farm | 120 tick, 221 bước, 4 tưới và 4 bón |
| S02 · BFS vs A* | Đồi Táo, BFS 4 bước phí 10, A* 6 bước phí 6 |
| S03 · Resource Management | 150 tick, 296 bước, 6 sạc và 5 nạp |
| S04 · CSP Assignment | 3 lần quay lui, Terra nhận A, Scout nhận B, Aqua nhận C |
| S05 · Dynamic Weather | Mưa tick 13, hủy 3 yêu cầu tưới, còn 4 nước |
| S06 · Adversarial Navigation | 16 tick, 14 quyết định MAX, cả đội đi 43 bước |

### Bài riêng trong Lab

Chọn **Phòng AI**. Để tự đặt đích, chọn BFS, A* hoặc UCS ở danh sách dưới bản đồ, nhấp ô trống rồi bấm **Bắt đầu**. Bấm **Giải thích** rồi **N** để theo dõi từng lượt POP. Các phím nhanh bên dưới đặt lại bài mẫu và tự chọn robot. Muốn giữ robot hiện tại, dùng **P** đến đúng thuật toán rồi **Enter**.

1. **F3 → 4**, sau đó **5**. Cùng từ (4,5) tới (8,5), BFS đi 4 bước phí 10, A* đi 6 bước phí 6. Bấm Space rồi N để đối chiếu từng POP. Phím V chuyển cách dừng BFS, sau đó chạy lại 4.
2. **F3 → J** và **K**. Cả hai chăm sóc cùng bốn luống. Quan sát đường qua bùn, lúc nạp nước và lúc ghé sạc. Sau mỗi ca chuẩn, bảng so sánh tính lại phương án kia từ cùng điều kiện đầu.
3. **F1 → 7** để Terra cải thiện ABC thành BAC. Bấm **8** xem Terra bón K cho D, ghé kho, nhận N rồi bón cho B. Bấm Giải thích để xem vật tư và các điểm ghé.
4. **9** để Scout đo ngô. **T → 9** đổi tình huống. Có ba chuỗi tín hiệu theo vòng khô hai lần, đủ ẩm ngay, khô rồi mưa. Khi đo lại thấy ẩm, Scout dừng mà chưa dùng nước tưới.
5. **U** cho hai điểm MIN là 2 và 5. **L → U** tăng điểm lá thứ hai của lối trái từ 2 lên 7. MAX chuyển sang trái. Phím T và L chỉ áp dụng cho lần chạy tiếp theo.

## 4. Phím điều khiển

**F6** chuyển qua lại giữa Lab và Auto. **H** mở trợ giúp. **F11** dùng chung. Để mở giao diện cũ với thanh bên, chạy `.\.venv\Scripts\python.exe main.py --classic`.

| Auto | Hành động |
|---|---|
| Space, N, R, X | Bắt đầu hoặc dừng/tiếp tục, một tick, đặt lại, tốc độ ×1/×2/×4 |
| 1–3, Tab, nhấp thẻ hoặc robot | Chọn robot và xem tuyến |
| Nhấp luống, I, cuộn | Chi tiết cây, log gốc, xem lịch sử |
| D | Bật/tắt Dừng theo đoạn |
| F1–F3, M, G, C, Esc | Chọn hoặc đổi map, lưới, tọa độ, về Lab |
| Sự kiện → Mưa, Hạn, Vật cản, Đối thủ, Sâu bệnh, Thiếu phân | Kích hoạt ngay cả khi dừng |
| Cột Tự động | Bật/tắt riêng từng sự kiện lặp |

### Phím trong Lab

| Phím hoặc chuột | Hành động |
|---|---|
| F1, F2, F3 | Sprout, Hồ Sen, Đồi Táo, cùng lưới 20 × 12 |
| M hoặc [ và ], F4, F5 | Đổi nông trại, kho bản đồ cũ, phát lại tuyến mẫu cố định |
| 1, 2, 3 hoặc Tab | Chọn Aqua, Terra, Scout hoặc đổi tuần tự |
| WASD hoặc mũi tên | Đi tay và hủy phiên đang phát |
| G, C, H | Bật/tắt lưới, tọa độ, trợ giúp. Giải thích luôn hiện ở cột phải |
| Cuộn chuột hoặc +/−, kéo chuột phải, F, 0 | Thu phóng, di chuyển camera, theo robot, về toàn cảnh |
| Nhấp đất, P, Enter | Đặt/bỏ cờ, chọn mô-đun, chạy từ vị trí hiện tại. Với nhiệm vụ, cờ là điểm ghé cuối |
| 4, 5, 6, V | BFS, A*, UCS, đổi BFS giữa Lab và Sổ Aqua |
| J, K | Tưới tự động bằng BFS hoặc A*. Nhấp cây đã tưới để thêm yêu cầu |
| 7, 8 | Terra chạy Hill Climbing hoặc CSP Backtracking |
| 9, T | Scout chạy AND–OR hoặc đổi tín hiệu cho lần sau |
| U, L | Scout chạy Minimax hoặc đổi bảng lợi ích |
| Space, N, X, Backspace | Chạy hoặc dừng, tiến một nhịp, tốc độ, hủy phiên |
| R, B, F11, Esc | Đặt lại, đổi sân trống, toàn màn hình, đóng trợ giúp/thoát |

Các phím nhanh đặt lại vị trí ban đầu. P và Enter giữ robot đang chọn. Với sân trống không có cây, hãy dùng 4–6 hoặc chọn cờ cho bài tìm đường. F5 là chuỗi mẫu đã ghi, không dùng để đo thuật toán.

## 5. Đọc mã theo vai trò

| Vai trò | Thuật toán và tệp | Đầu ra nên giải thích |
|---|---|---|
| [Aqua](docs/TV1_Aqua.md) | [BFS](algorithms/bfs.py), [A*](algorithms/astar.py), [điều phối tưới](algorithms/irrigation.py) | Đường ít bước, đường ít phí, khi nào phải nạp và sạc |
| [Terra](docs/TV2_Terra.md) | [Hill Climbing](algorithms/hill_climbing.py), [Backtracking](algorithms/backtracking.py) | Lịch hoán đổi có phí thấp hơn và phép gán chuyến hợp lệ |
| [Scout](docs/TV3_Scout.md) | [AND–OR](algorithms/and_or.py), [Minimax](algorithms/minimax.py) | Kế hoạch cho mọi tín hiệu và lựa chọn có điểm bảo đảm cao nhất |
| Bài bổ sung | [UCS](algorithms/ucs.py), [AC-3](algorithms/ac3.py), [Forward Checking](algorithms/forward_checking.py), [notebook](docs/CSP_Theo_Anh.ipynb) | Đối chứng chi phí, lọc miền và phục hồi miền |

### Kiến trúc và cấu trúc mã

```text
main.py                     Nhận sự kiện, chọn tab
playback.py, inspector.py   Phát và hiển thị Lab
world.py, maps/             Lưới, phí và va chạm
algorithms/                 Bộ giải độc lập pygame
simulation/                 Dữ liệu, lập lịch, giao thông, môi trường và CLI
ui/compact.py               Hai tab, điều khiển, nhật ký và Giải thích
ui/farm_style.py            Màu, chữ và biểu tượng
ui/simulation_panel.py      Điều khiển Auto và bảng cũ
assets/, fusion.py          Pixel art và kết xuất
tests/, tools/              Kiểm thử và chụp ảnh
docs/, review/              Tài liệu, PDF và ảnh thực tế
```

```mermaid
flowchart LR
    App[main.py] --> Lab[playback.Player]
    App --> UI[SimulationPanel]
    UI --> Engine[Simulation.step]
    CLI[simulation.scenarios] --> Engine
    Engine --> Scheduler[TaskManager và scheduler]
    Scheduler --> AI[algorithms]
    Lab --> AI
    Engine --> Traffic[traffic.resolve]
    Traffic --> W[World.step]
    Lab --> W
    W --> Render[Fusion]
```

### Vòng đời một việc

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> ASSIGNED
    PENDING --> BLOCKED
    BLOCKED --> ASSIGNED
    ASSIGNED --> IN_PROGRESS
    IN_PROGRESS --> BLOCKED
    IN_PROGRESS --> COMPLETED
    PENDING --> CANCELLED
    BLOCKED --> CANCELLED
    IN_PROGRESS --> CANCELLED
    COMPLETED --> [*]
    CANCELLED --> [*]
```

### Phối hợp trên cùng luống

```mermaid
sequenceDiagram
    participant S as Scout
    participant T as Điều phối và CSP
    participant A as Aqua
    participant B as Terra
    S->>T: Quan sát ẩm và dinh dưỡng
    par Thiếu nước
        T->>A: WATER và lượng nước
    and Thiếu phân
        T->>B: FERTILIZE và loại phân
    end
    alt Đủ ẩm sau mưa
        T->>A: Hủy tưới
        T->>S: Kiểm tra lại
    else Vẫn khô
        A->>T: Xác nhận đã tưới
    end
    B->>T: Xác nhận đã bón
```

### Luồng dữ liệu Lab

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

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -X utf8 lab.py bfs --map sprout --goal 4 5 --trace --compare
& $py -X utf8 lab.py bfs --goal 4 5 --profile aqua --trace
& $py -X utf8 lab.py astar --map cider --trace --compare
& $py -X utf8 lab.py ucs --map lotus
& $py -X utf8 water.py --map cider --detail
& $py -X utf8 lab.py hill_climbing --trace
& $py -X utf8 lab.py backtracking --robot Terra --trace
& $py -X utf8 lab.py backtracking --robot Aqua --trace
& $py -X utf8 lab.py and_or --reading dry --trace
& $py -X utf8 lab.py and_or --reading wet --trace
& $py -X utf8 lab.py and_or --reading rain --trace
& $py -X utf8 lab.py minimax --risk base --trace
& $py -X utf8 lab.py minimax --risk safe --trace
& $py -X utf8 examples_class.py
& $py -X utf8 -m algorithms.ac3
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

Bản này đạt **135/135** trên Linux với SDL giả lập, gồm 130 bài Phase 2 và 5 bài giao diện. Sáu ca seed 7 giữ nguyên số liệu sau khi đổi giao diện. Xem [kết quả Phase 2](docs/TEST_RESULTS.md) và chạy `.\Check.cmd` hoặc dùng PowerShell. Khi kiểm thử trên Windows, mở thêm Play.cmd để xác nhận kích thước màn hình, phím Fn và hiển thị tiếng Việt trên máy trình bày.

```powershell
.\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -X utf8 -B -m unittest discover -s tests -p test_roles.py -v
.\.venv\Scripts\python.exe -X utf8 -B tools/verify_v2.py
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

Auto lập lịch theo từng đợt xuất phát và kiểm tra lại khi bị chặn. Bảo đảm an toàn từng bước chưa chứng minh được mọi đội hình đều thoát kẹt. Hill Climbing tối ưu cục bộ, Minimax giới hạn độ sâu 4. Tháp và kho có nguồn cung vô hạn. Sâu làm giảm sức khỏe và tăng ưu tiên kiểm tra, chưa có phun thuốc. Phiên chỉ nằm trong RAM. Lab vẫn dùng các ca độc lập.

Tạo nhánh riêng bằng `git switch -c feature/ten-cong-viec`, stage đúng tệp, chạy test và `git diff --cached --check`, commit rồi push nhánh và mở pull request về `feature/simple-farm-ui`.

Khi sửa một thuật toán, giữ `solve(problem) → Result`, thêm test cho nghiệm, trường hợp biên và thất bại. Ghi lệnh tái hiện trong pull request. Không commit runtime, .venv, bộ nhớ đệm hay tài liệu riêng. [Xem quy trình Git](CONTRIBUTING.md).

## 10. Đọc sâu Phase 2

[Kiến trúc](docs/ARCHITECTURE.md) · [Mô phỏng](docs/SIMULATION.md) · [Sáu thuật toán](docs/ALGORITHMS.md) · [Vai trò robot](docs/ROBOT_ROLES.md) · [CSP phân việc](docs/TASK_ASSIGNMENT.md) · [Đồ họa và luồng Lab cũ](docs/V5.md)
