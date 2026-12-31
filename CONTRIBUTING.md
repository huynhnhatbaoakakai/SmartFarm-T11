# Gửi phần của bạn cho nhóm

Repo [SmartFarm-T11](https://github.com/huynhnhatbaoakakai/SmartFarm-T11) công khai. Ai cũng tải được. Để gửi thay đổi, dùng GitHub và chọn một trong hai cách dưới đây.

## 1. Tạo nhánh làm việc

**Nếu chưa có quyền ghi**, bấm Fork trên GitHub rồi clone bản fork. Thay TEN_GITHUB bằng tên tài khoản của bạn.

```sh
git clone https://github.com/TEN_GITHUB/SmartFarm-T11.git
cd SmartFarm-T11
git remote add upstream https://github.com/huynhnhatbaoakakai/SmartFarm-T11.git
git fetch upstream feature/team-ai-guide
git switch -c feature/aqua-bfs upstream/feature/team-ai-guide
```

**Nếu đã có quyền ghi**, clone repo nhóm rồi tạo nhánh riêng. Nếu đã clone, bắt đầu từ lệnh git switch feature/team-ai-guide trong thư mục dự án.

```sh
git clone https://github.com/huynhnhatbaoakakai/SmartFarm-T11.git
cd SmartFarm-T11
git switch feature/team-ai-guide
git pull --ff-only
git switch -c feature/aqua-bfs
```

Đổi tên nhánh theo công việc. Các ví dụ tiếp theo dành cho BFS. Nếu đang có bản ZIP đã sửa, chép riêng tệp thay đổi sang nhánh vừa tạo và kiểm tra bằng `git status`.

## 2. Viết và kiểm tra

1. Làm theo [checklist cài đặt](ENVIRONMENT.md) và chạy demo trước.
2. Đọc hàm solve trong [mô-đun của bạn](algorithms/README.md). Giữ nguyên map, chi phí và luật va chạm khi so sánh.
3. Thêm ca kiểm thử trong `tests/test_aqua.py` hoặc tệp tương ứng. Thử một ca bình thường, một ca biên và một ca thất bại.
4. Chạy toàn bộ test, ghi lại kết quả thật và thử trong cửa sổ bằng P → Enter. Các lệnh bên dưới dùng Python trong môi trường đã cài.

```sh
python -B -m unittest discover -s tests -v
python lab.py bfs --map sprout --robot Aqua --goal 6 5
git status --short
git add algorithms/bfs.py tests/test_aqua.py
git diff --cached
git commit -m "Implement BFS for Aqua and test route validity"
git push -u origin feature/aqua-bfs
```

## 3. Mở pull request

Trên GitHub chọn **Compare & pull request**, kiểm tra đích là `huynhnhatbaoakakai/SmartFarm-T11` nhánh `feature/team-ai-guide`. Đối chiếu thẻ Files changed để loại tệp riêng, môi trường Python và asset không liên quan. Ghi rõ các mục sau trong mô tả.

- Thuật toán và mục tiêu tối ưu
- Bản đồ, robot, điểm đầu, đích hoặc dữ liệu kịch bản
- Lệnh chạy lại và kết quả thực tế
- Số bước, phí, lượt duyệt hoặc điểm đánh giá phù hợp với bài
- Một trường hợp còn hạn chế và cách giải thích khi demo

Mỗi bạn có thể chạy ca của người khác rồi thử giải thích cách chọn bước tiếp theo, điều kiện dừng và một tình huống thuật toán làm chưa tốt.
