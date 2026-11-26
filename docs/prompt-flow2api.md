# Từ phân cảnh đến một tác vụ Flow2API

Trong kịch bản, An xoay tấm vé về phía đèn bến. Một ảnh tham chiếu cho thấy tay cô và vị trí vết chai. Prompt ảnh xác định hình ảnh cần giữ. Prompt video mô tả động tác khiến hình ảnh thay đổi.

1. Chọn khung 9:16, xác định lúc bắt đầu và lúc động tác kết thúc. Với model cần tệp khung đầu, tạo và duyệt ảnh trước.
2. Ghi rõ động tác, sự thay đổi ánh sáng và nguồn âm. Giữ nguyên câu thoại tiếng Việt dù mô tả chuyển động bằng tiếng Anh.
3. Chọn đúng chế độ Omni/Veo, thời lượng và số ảnh mà gateway cho phép. Duyệt phiếu tác vụ. Khi gateway đã cấp mã job, tra cứu lại mã đó nếu mất kết nối.
4. Dựng từ clip đã tải về. Nhập bản thu và nhạc bằng công cụ dựng, đặt điểm bắt đầu và nghe lại mức âm lượng.

[Hồ sơ viết prompt](../skills/short-drama-video-prompts/references/flow2api.md) · [Quy trình duyệt và gửi tác vụ](../skills/short-drama-produce/SKILL.md) · [Tập mẫu](../examples/chuyen-pha-cuoi/README.md)
