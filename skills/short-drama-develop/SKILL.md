---
name: short-drama-develop
description: Xây dựng xung đột, động cơ nhân vật và hành trình từng tập.
license: MIT
---

# Phát triển câu chuyện và dàn ý từng tập

Bắt đầu với câu hỏi mà người xem muốn được trả lời. Xác định ai muốn đạt điều gì, họ cần làm gì ngay bây giờ và vì sao một người khác có lý do để cản họ. Ghi giới hạn chuyển thể, hình thức sản xuất và những lựa chọn người làm phim đã chốt.

- **Ý tưởng mới (kể cả series YouTube 10–15 phút).** Chạy **Cổng 0 (BRIEF)** và **Cổng 1 (Khung AVC cấp Series + AVC từng tập)** theo quy trình `three-act-script-writer`, trình người dùng duyệt khung AVC trước khi viết chi tiết kịch bản 3 hồi. Với phim ngắn, một đề bài cùng khung AVC và dàn ý 3 hồi gọn là đủ để chốt trục câu chuyện.
- **Tiểu thuyết.** Dựa vào kết quả phân tích nguồn. Giữ vai trò nhân vật, trật tự lộ thông tin và những lần trả nút quan trọng. Chia tập theo thay đổi tình thế, không mặc định một chương ứng với một tập.
- **Kịch bản nhiều tập có sẵn.** Lập chỉ mục trước, đọc theo phạm vi tập, cập nhật dàn ý theo từng lô và giữ checkpoint để tiếp tục sau khi bị gián đoạn.

Một dàn ý tập nên chỉ ra trạng thái ban đầu, hành động gây đổi hướng, sự lựa chọn và điều còn dang dở. Khi nhiều tập liên tiếp lặp lại cùng một xung đột, thay đổi cái giá phải trả hoặc vị trí của các bên trong quan hệ. Ghi những điều nhân vật biết vào thời điểm đó và cách một chi tiết sẽ quay lại ở tập sau.

`<PYTHON>` là Python 3.9+. Ví dụ dùng [công cụ nhận kịch bản nhiều tập](scripts/episode_intake.py):

```sh
<PYTHON> "<SKILL_DIR>/scripts/episode_intake.py" index "./Đầu vào/Kịch bản dài.txt" --out "./chi-muc-tap.json"
<PYTHON> "<SKILL_DIR>/scripts/episode_intake.py" check-map "./ban-do-tap.jsonl"
```

Đưa bản đề bài, diễn biến các tập và những quyết định còn mở cho `short-drama-write`. [Mẫu đề bài](assets/Đề%20cương%20sáng%20tác.md) · [Mẫu cơ chế câu chuyện](assets/Cấu%20trúc%20truyện.md)

## Tra cứu theo công việc

- [Chuyển thể và giữ lời hứa của nguyên tác](references/nghe-chuyen-the.md)
- [Đề bài cho đạo diễn](references/viet-de-cuong-dao-dien.md)
- [Thiết kế nhịp và điểm kết tập](references/cau-truc-tung-tap.md)
- [Thể loại và cách tạo móc câu](references/the-loai-va-diem-thu-hut.md)
- [Công thức nội dung thắng thuật toán & thiết kế cho Flow 0 credit](references/cong-thuc-noi-dung-win.md)
- [Bộ thẻ thể loại](references/thu-vien-the-loai.md)
- [Tiếp nhận kịch bản nhiều tập](references/tiep-nhan-nhieu-tap.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
- [Phát triển nhân vật và xung đột](references/phat-trien-truyen-va-nhan-vat.md)

[Mẫu dàn ý từng tập](assets/Dàn%20ý%20từng%20tập.jsonl) có 12 trường tiếng Việt. [Cách đọc, kiểm tra và hợp nhất các tập](references/tiep-nhan-nhieu-tap.md).
