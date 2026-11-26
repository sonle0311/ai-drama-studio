# Danh mục phát hành của dự án nguồn

Danh mục `publish.json` thuộc kho `zenstory-ai/drama-skills`. Các tên hiển thị, chủ sở hữu, quyền, phiên bản và dấu kiểm gói tại đó ghi nhận bản phân phối của dự án nguồn. Quy trình phát hành và đối soát ClawHub của nguồn chỉ chạy trong chính kho ấy. Bộ tiếng Việt cài trực tiếp từ các thư mục trong `skills/`. Xem [hướng dẫn cài đặt](../README.md).

## Quyền và nội dung gói

Ngày 03/10/2026, người lập tổ chức ZenStory ghi nhận việc thành lập tổ chức và sự đồng ý của các tác giả đối với phân phối gói kỹ năng theo MIT-0. Mã nguồn mang giấy phép của kho. Khi một kỹ năng chưa có bản giấy phép riêng, công cụ đóng gói sao chép `LICENSE` từ thư mục gốc. Chủ sở hữu của các mục đã phát hành được ghi theo từng mục.

Trường `path` xác định gốc của mỗi gói. Các mẫu `include` chỉ lấy tệp trong phạm vi đó. Từng gói độc lập chứa hướng dẫn, tài liệu tham khảo, script, mẫu và thông tin cho agent. Danh mục được đối chiếu qua đường dẫn, SHA-256 và kích thước tệp gốc. `packageDigest` khóa danh sách tệp theo đường dẫn. Dấu của ClawHub v0.23.3 phụ thuộc thứ tự `localeCompare()` trong JavaScript, nên phải kiểm tra và ghi bằng cùng runtime. Bản phát hành có byte hoặc phiên bản gói đồng hành thay đổi phải có phiên bản và dấu mới.

## Hồ sơ triển khai của nguồn

`bootstrapSha` chỉ ảnh nguồn đã được duyệt ban đầu. Phát hành từ tag, đối soát định kỳ và khởi tạo đều dùng một quy trình ghi trung tâm, đối chiếu chủ sở hữu, slug, phiên bản và dấu nội dung. Mục mới bắt đầu từ `1.0.0`. Mục đã tồn tại tiếp tục theo chủ sở hữu và phiên bản trong danh mục. `runtimeDependsOn` mô tả điều kiện thực thi. `supportedRuntimes` chỉ ghi môi trường đã chạy thử chính gói đó.
