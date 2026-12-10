---
name: short-drama-video-prompts
description: Chuyển bản phân cảnh thành prompt video tiếng Việt hoặc tiếng Anh cho các model Omni và Veo qua Flow2API. Đặc tả chuyển động, hướng nhìn, khung đầu và cuối, nguồn âm và các ảnh tham chiếu.
license: MIT
---

# Viết prompt video cho Flow2API

Đọc từng cú máy trong `Phân cảnh.md` và những mục thiết kế mà nó trỏ tới. Trong `Prompt video.md`, tạo một mục `MOTION-*` tương ứng, giữ mã cú máy, thời lượng và thứ tự hình tham chiếu. Chỉ bổ sung chuyển động hoặc âm thanh mà cảnh có thể thể hiện. Với truyện tranh cắt từ ảnh tĩnh, có thể đi thẳng từ khung hình và bản thu sang dựng.

## Viết từng cú máy

1. Chép lại trạng thái mở đầu đủ để người xem nhận ra người, vật và vị trí. Nếu chiếc cốc đang ở tay phải, tay đó phải cầm cốc cho tới khi có hành động đặt xuống hoặc chuyển tay.
2. Mô tả chuyển động chính theo thứ tự nhìn thấy, đặt điểm đổi hướng hoặc nhịp phản ứng vào đúng thời điểm. Ghi hướng máy, cỡ cảnh, vị trí kết thúc. Chỉ rõ âm thanh cần thu cùng clip. Đặt nguyên văn lời thoại bằng ngôn ngữ của kịch bản.
3. Trong khối `### Prompt có thể sao chép`, viết prompt liền mạch để gửi model. Ghi mã nội bộ, đường dẫn tệp và hướng dẫn bàn giao bên ngoài khối prompt. Đọc `short-drama.json#/format/prompt_language` và dùng `video_prompt_language` nếu hồ sơ sản xuất đã đặt riêng cho video.
4. Khi gộp các cú liên tiếp vào `GROUP-*`, liệt kê các `MOTION-*` thuộc nhóm và thời lượng tương ứng. Duy trì điểm nối về hướng nhìn, hành động, trạng thái đạo cụ và âm thanh. Hãy chọn model/chế độ có thể tạo thời lượng đã chốt.
5. Nếu đã có ảnh gốc trong dự án, liên kết ảnh thật và ghi vai trò. Nếu người dùng gắn ảnh ở công cụ khác, lập kế hoạch đính kèm từng ảnh. Trường có ảnh còn thiếu phải thể hiện rõ phần cần bổ sung trước khi gửi sản xuất.

## Chọn chế độ

Dùng [hồ sơ Flow2API](references/flow2api.md) để phân biệt video từ văn bản, đầu/cuối bằng ảnh, nhiều ảnh tham chiếu và nối một clip Flow đã tạo. Kiểm tra model được gateway của người dùng cấp quyền. Khi họ yêu cầu sản xuất, chuyển bản đã chốt sang `short-drama-produce` để duyệt tác vụ. Giọng đọc và nhạc riêng được nhập bằng `short-drama-edit`.

## Tra cứu

- [Cấu trúc prompt video 5 khối & Quy tắc không lặp asset](references/cau-truc-prompt-5-khoi.md)
- [Cấu trúc tài liệu và mã liên kết](references/quy-cach-tai-lieu.md)
- [Viết prompt theo diễn biến trong khung](references/viet-prompt-video.md)
- [Diễn xuất và thời điểm hành động](references/nhip-dien-xuat-va-hanh-dong.md)
- [Máy quay, âm thanh và tính liên tục](references/may-quay-am-thanh-va-tinh-lien-tuc.md)
- [Chọn model, thời lượng và hình thức bàn giao](references/chon-mo-hinh-va-cach-ban-giao.md)
- [Trách nhiệm và quy tắc kiểm tra](references/trach-nhiem-va-quy-tac.md)
