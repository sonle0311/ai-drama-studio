# Bộ mẫu hồi quy tám tập

Dự án hư cấu này được dùng để thử khả năng đọc lại các hồ sơ có cấu trúc của những phiên bản trước. Mỗi tập có kịch bản, chỉ mục kịch bản, dữ liệu hình ảnh, phân cảnh và prompt. Các biên bản quyết định cho biết người sáng tác đã chấp nhận phiên bản nào. Thư mục thẩm định ghi phát hiện và kết luận ở bước duyệt.

Đọc theo thứ tự từ ý tưởng trong `Đầu vào/`, bản phát triển trong `Phát triển dự án/`, rồi đến từng tập trong `Tập phim/`. Tra trạng thái nhân vật và đạo cụ ở `Hồ sơ thiết kế/`, đối chiếu với `Quyết định sáng tác/` và `Thẩm định/`. Bộ mẫu gồm văn bản và dữ liệu JSON. Một mục mang trạng thái `candidate` là phương án đang chờ người sáng tác chốt.

Để kiểm tra liên kết giữa các tập, dựng lại chỉ mục và đối chiếu biên bản chấp thuận, chạy từ thư mục gốc của bộ skill:

```sh
python3 -B -m unittest tests.test_golden_project -v
```

Để tạo một dự án mới bằng Markdown và Dashboard hiện tại, mở [tập mẫu Chuyến phà cuối](../chuyen-pha-cuoi/README.md).
