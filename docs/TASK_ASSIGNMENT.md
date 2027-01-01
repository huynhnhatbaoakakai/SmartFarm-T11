# CSP phân công đa robot

[Khung quay lui Lab](../algorithms/backtracking.py) · [Miền và ràng buộc](../algorithms/task_assignment.py) · [Bộ chọn đợt](../simulation/scheduler.py)

## Biến, miền và ràng buộc

Một lần dispatch chỉ quyết định đợt có thể xuất phát ở tick hiện tại. Chọn tối đa số robot rảnh, ưu tiên hạn gần, điểm cao và tuổi việc. Cứ 20 tick chờ, điểm tăng một. Với cùng chuyên môn, lấy ứng viên đầu khả thi. Các việc bón không có hạn được Hill Climbing sắp lại trước khi lập miền. Công việc còn lại ở hàng chờ.

- **X** gồm task_id trong nhóm đang thử. Mỗi biến xuất hiện đúng một lần.
- **D** chứa Slot(robot, start, end) cho từng robot rảnh. Khoảng nửa mở [start, end) tính một tick cho mỗi bước và một tick mỗi thao tác, cả tiếp tế. Deadline của Task là tick cuối được phép làm, nên so end với deadline + 1.
- **C** do Routes.plan và Assignment.consistent phối hợp kiểm tra. Kiểm tra chuyên môn, đúng nhu cầu của giống cây, sức chứa, loại phân, đường đến đích và đường sạc, pin, hạn và trùng lịch. Miền giữ cả ứng viên bị loại để in rõ lý do. Giữ một loại phân nhờ đổi cả lô tại kho.

Thử nhóm đông nhất trước. Nếu không có nghiệm đủ biến thì xét nhóm khác và giảm kích thước. Không ghi việc tạm vào robot trong đệ quy. Sau khi có nghiệm mới gọi TaskManager.assign. Lịch là dự toán theo địa hình hiện tại. Giao thông có thể gây chậm, vì vậy engine hủy khi đã quá hạn.

## Chạy tay S04

Từ thư mục gốc, chạy `.\.venv\Scripts\python.exe -X utf8 -m simulation.scenarios S04 --trace`. A cần kiểm tra cơ bản, B cần kiểm tra lại, C cần 2 nước. Aqua mang đúng 2. Hạn là tick 24. Thứ tự thử kiểm tra thường là Scout, Aqua, Terra.

| Bước | Phép thử | Lý do |
|---|---|---|
| 1 | A = Scout | Đúng riêng lẻ. B chỉ có Scout nên B hết miền và phải bỏ A |
| 2 | A = Aqua, B = Scout | C chỉ có Aqua, bị trùng lịch. B hết lựa chọn nên bỏ B, rồi bỏ A |
| 3 | A = Terra, B = Scout, C = Aqua | Cả ba hợp lệ, khoảng dự toán lần lượt [1,14), [1,10), [1,5) |

Tổng cộng có **ba lần xóa phép gán**. Dòng Vi phạm chỉ từ chối giá trị đang thử. Dòng Quay lui xuất hiện khi mức con trả failure và mức cha xóa giá trị đã nhận. Bài 8 trong Lab vẫn là CSP chia chuyến với biến D và B, giá trị là số chuyến.

## Chống giao trùng

TaskManager.live dùng khóa (loại, đích). Nạp và sạc dùng tên robot làm đích để hai robot có thể cùng cần sạc. Task chính giữ chủ khi đang ghé trạm. Sau khi hủy, mục live được giải phóng. tasks giữ bản ghi cuối, history giữ từng chuyển trạng thái. Dùng tests/test_task_assignment.py để đối chiếu cả trường hợp vô nghiệm và quá hạn.
