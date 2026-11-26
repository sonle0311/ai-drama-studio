# Chuyến phà cuối

Tập thử gồm một cú máy sáu giây ở bến phà. Truyện nguồn có hai chương tiếng Việt. Thư mục EP001 có đủ năm tài liệu sáng tác cùng danh sách dựng. Tệp nguồn của cú dựng là `Kết quả sản xuất/Video/tam-ve.mp4`, đường dẫn tính từ thư mục tập. Bạn có thể tạo clip bằng Flow2API sau khi xem trước và xác nhận, hoặc đặt clip của bạn vào đường dẫn đó.

Trong thư mục gốc bộ skill:

```sh
python3 skills/short-drama/scripts/creator_markdown_check.py "examples/chuyen-pha-cuoi/Tập phim/EP001" --project-root examples/chuyen-pha-cuoi
python3 skills/short-drama-edit/scripts/edit_tool.py check "examples/chuyen-pha-cuoi/Tập phim/EP001" --project-root examples/chuyen-pha-cuoi --plan-only
python3 skills/short-drama/scripts/dashboard_server.py --workspace examples/chuyen-pha-cuoi --port 0 --detach --open
```

Chép thư mục dự án mẫu ra nơi làm phim trước khi sửa. Để dựng với giọng đọc hoặc nhạc riêng, dùng `import_audio.py` theo hướng dẫn trong README gốc và dán dòng thời gian vào đoạn `CUT-EP001-001`. Không cần khóa Flow2API để đọc tập, kiểm tra hồ sơ, nhập âm thanh hoặc dựng từ clip có sẵn.

## Xem trước tác vụ Flow2API cho chính tập này

Sau khi sao chép mẫu ra thư mục làm phim, lưu từng khối sau vào một tệp JSON bên ngoài dự án. Các mã nguồn trỏ đến mục đã có trong tập. Bạn có thể đổi model trong phiếu nếu khóa của bạn được cấp quyền cho model khác.

`phieu-anh.json`:

```json
{
  "job_id": "PHA-ANH-001",
  "modality": "image",
  "source": "Tập phim/EP001/Prompt ảnh.md",
  "source_entry": "IMG-AN-TAY",
  "parameters": {"model": "gemini-3.1-flash-image", "aspect": "9:16", "size": "1K", "prompt_language": "vi-VN"},
  "outputs": ["Tập phim/EP001/Kết quả sản xuất/Ảnh/ban-tay.jpg"]
}
```

`phieu-video.json`:

```json
{
  "job_id": "PHA-VIDEO-001",
  "modality": "video",
  "source": "Tập phim/EP001/Prompt video.md",
  "source_entry": "MOTION-EP001-001",
  "parameters": {"model": "omni-1.2-flash", "mode": "auto", "aspect": "9:16", "duration": 6, "prompt_language": "vi-VN"},
  "outputs": ["Tập phim/EP001/Kết quả sản xuất/Video/tam-ve.mp4"]
}
```

Nếu bản sao dự án và hai phiếu ở cùng thư mục cha của bộ skill, chạy từ thư mục gốc bộ skill:

```sh
python3 skills/short-drama-produce/scripts/production_tool.py prepare-batch "../chuyen-pha-cuoi" --jobs "../phieu-anh.json" "../phieu-video.json"
```

Lệnh trên hiển thị prompt, model, số lượng, tham số và đường dẫn đích, chỉ ghi phiếu xem trước cục bộ. Người làm phim đọc bản xem trước rồi quyết định có chạy cả lô hay không. Clip mẫu sử dụng văn bản thành video. Muốn dùng ảnh vừa tạo làm khung đầu, hãy duyệt ảnh trước, cập nhật tham chiếu trong phân cảnh và chuẩn bị lại phiếu video theo chế độ `i2v`.
