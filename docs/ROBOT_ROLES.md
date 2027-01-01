# Vai trò và tài nguyên

Mở [state.py](../simulation/state.py), [routing.py](../simulation/routing.py) và [engine.py](../simulation/engine.py). Cả đội dùng cùng đối tượng Crop. Mỗi Unit có pin riêng 50, tổng phí và số bước riêng. Sạc chỉ khôi phục pin. Mọi phép thử lịch dùng bản sao vật tư.

| Robot | Được nhận | Tài nguyên và nơi phục vụ |
|---|---|---|
| Aqua | INSPECT, WATER | Bình 4 nước, về T cạnh tháp khi không đủ tưới trọn luống |
| Terra | INSPECT, FERTILIZE | Túi 4, ban đầu 4 N. Trả phần thừa ở K cạnh kho rồi nhận đủ một loại |
| Scout | INSPECT, REINSPECT | Không mang phân hay nước. Tạo yêu cầu từ số đo, dùng Minimax khi có đối thủ |
| Cả ba | CHARGE khi cần | Đứng cạnh S, kiểm tra khả năng đi tới trước khi nhận tuyến |

## Tình huống để giải thích

- **Aqua** còn một nước, B cần hai. Routes.plan ghép T rồi B. Mỗi chặng yêu cầu pin ≥ phí chặng + đường từ đích đến S. Nếu thiếu, thử tới S trước. Nếu không đủ tới S hoặc sạc đầy vẫn thiếu, hoãn việc. Mưa làm B đủ ẩm thì đóng cả yêu cầu và chặng phụ đang mở.
- **Terra** còn hai N, B cần hai K. Đủ số lượng vẫn phải đổi loại ở kho. Hill Climbing chấm cả chi phí đổi loại và sạc. Tới đúng ô kề, perform tính lại nhu cầu rồi mới trừ K.
- **Scout** thấy bắp cải khô và thiếu phân. observe ghi tick đo, gửi hai yêu cầu độc lập. Tới lượt sau CSP có thể giao cả hai robot. Nếu xuất hiện sâu, mức ưu tiên yêu cầu mới tăng và lên lịch kiểm tra lại. Không có thao tác diệt sâu.
- **Robot hỗ trợ** có thể kiểm tra cơ bản lúc đầu ca, còn đo lại định kỳ dành cho Scout. Tránh giả định Aqua hoặc Terra biết mọi thay đổi tức thì. Cảm biến mưa có thể hủy tưới ngay để tránh lãng phí.

Trong Lab, các phím nhanh vẫn dùng luật và dữ kiện riêng. Xem [Aqua](TV1_Aqua.md), [ca tưới J/K](Aqua_Auto.md), [Terra](TV2_Terra.md) và [Scout](TV3_Scout.md).
