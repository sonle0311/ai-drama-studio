# Phiếu sản xuất

Phiếu JSON UTF-8 đi cùng tài liệu sáng tác. `job_id` là mã riêng dài tối đa 80 ký tự. `modality` là `image` hoặc `video`. Trường `adapter` mặc định là `flow2api`. `outputs` chứa đúng một đích trong thư mục sản xuất của dự án. Đặt `overwrite: true` chỉ khi đã xem đường dẫn sẽ bị ghi đè.

## Tạo ảnh thiết kế từ mục đã viết

```json
{
  "job_id": "EP001-ANH-LAN",
  "modality": "image",
  "source": "Tập phim/EP001/Prompt ảnh.md",
  "source_entry": "IMG-EP001-LAN",
  "parameters": {
    "model": "gemini-3.1-flash-image",
    "aspect": "9:16",
    "size": "1K",
    "prompt_language": "vi"
  },
  "outputs": ["Tập phim/EP001/Kết quả sản xuất/Ảnh/lan.jpg"]
}
```

Nếu chuẩn bị từ mục kịch bản phân cảnh thì dùng nguồn **Phân cảnh.md** và mã `SHOT-*`. Khi thử một prompt độc lập, có thể cung cấp `prompt` trực tiếp. Muốn đưa ảnh lên gateway, khai báo `references` theo đúng thứ tự hoặc dùng `reference_bindings` đã xác nhận từ mục nguồn. Mỗi liên kết gồm `slot_id`, `order`, `path`, `label`, `role`, `may_control`, `must_not_control`. Đường dẫn phải trỏ tới tệp thật trong dự án. Nếu mô tả và phiếu không khớp, sửa mục sở hữu rồi xem trước lại.

## Tạo video từ khung hình đầu

```json
{
  "job_id": "EP001-CANH-01",
  "modality": "video",
  "prompt": "Lan gấp lá thư rồi quay nhìn về phía cửa. Giữ nguyên mái tóc và góc máy.",
  "references": ["Tập phim/EP001/Kết quả sản xuất/Ảnh/lan.jpg"],
  "parameters": {
    "model": "omni-1.2-flash",
    "mode": "i2v",
    "aspect": "9:16",
    "duration": 5
  },
  "outputs": ["Tập phim/EP001/Kết quả sản xuất/Video/canh-01.mp4"]
}
```

Lúc chuẩn bị phiếu, công cụ lấy ngôn ngữ hướng dẫn phạm vi ảnh từ `format.prompt_language` trong dự án. Với video, `creator_authority.production_profile.choices.video_prompt_language` được ưu tiên khi đã đặt. Dự án mới mặc định `vi-VN`. Có thể đặt `parameters.prompt_language: en` trong riêng một phiếu. Bản xem trước ghi giá trị đã chọn để những lần chạy hoặc thu hồi về sau dùng đúng nội dung đã duyệt.

Khi dùng **Prompt video.md** đã chốt, thay `prompt` và `references` trên bằng `source` và `source_entry` của `MOTION-*` hoặc `GROUP-*`. Dùng khung đầu rồi khung cuối theo đúng thứ tự. **Ảnh tham chiếu đầu vào** dùng tệp thật nếu muốn gửi thẳng từ dự án. Kế hoạch gắn ảnh chưa có tệp phải hoàn thiện trước khi duyệt.

## Bảo vệ dữ liệu và xác nhận

Khóa và địa chỉ riêng thuộc môi trường Flow2API. Lệnh sản xuất luôn gọi bộ kết nối kèm theo. Có thể thay thời gian chờ bằng tệp JSON ngoài dự án, ví dụ `{"timeout_seconds": 1800}`, và tùy chọn `--adapter-config`. Tệp cấu hình không chứa lệnh chạy hoặc khóa. Công cụ giữ bản sao bất biến của đầu vào cho mỗi lần chạy. Các biên nhận và mã khôi phục nằm trong `.short-drama/production/`, chỉ dùng tại máy làm việc. Khi lỗi xảy ra sau khi đã gửi, hãy kiểm tra mã tác vụ trước khi chi thêm hạn mức.
