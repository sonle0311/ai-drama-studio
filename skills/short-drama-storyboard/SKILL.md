---
name: short-drama-storyboard
description: Chia kịch bản thành cú máy, mô tả khung đầu và khung cuối.
license: MIT
---

# Lập phân cảnh

Đọc kịch bản và thiết kế hình ảnh của tập. Hình dung không gian thực: ai đứng đâu, cách bao xa, nhìn về hướng nào và vật trên tay đổi chủ lúc nào. Đích giao là `Phân cảnh.md`. Nếu người dùng chỉ muốn thử một cảnh, có thể viết một cụm cú máy trước.

## Chia cảnh thành cú máy

1. Chọn hình ảnh đầu, chi tiết cần khán giả nhìn và trạng thái cuối. Ghi mã cảnh thật trong trường `Nguồn`. Mỗi cú có lý do riêng, chẳng hạn đổi người nắm thông tin hoặc cho thấy một phản ứng.
2. Chốt cỡ cảnh, độ cao máy, vị trí máy so với trục và hướng di chuyển. Khi nhân vật hoặc máy vượt trục, thể hiện cho người xem biết không gian đã đổi thế nào.
3. Điền thời lượng, điểm đầu, hành động, điểm cuối và âm thanh. Với hành động phức tạp, xác định thứ tự động tác, vật được cầm và tay nào thực hiện. Kiểm tra cùng một thời điểm giữa hai người trong khung.
4. Ghi mã ảnh thiết kế và mục xuất hiện trong hồ sơ, kèm chi tiết mà từng mục chi phối. Chỉ liên kết tệp ảnh thật khi tệp đã có. Khi phải đính kèm ngoài, đánh dấu kế hoạch và thứ tự ảnh. Nếu là văn bản thành video, ghi lựa chọn đó.
5. Viết `### Prompt khung đầu` như ảnh tĩnh tại đúng lúc cú máy bắt đầu — **áp dụng Luật Vật Lý `i2v`**: nếu cú máy quay cảnh *rơi, đập, mở nắp, đẩy trượt*, khung đầu phải chụp đúng khoảnh khắc **TRƯỚC khi vật chạm đích** (tay đang cầm/chạm vào đạo cụ, hoặc đạo cụ đang rơi lưng chừng giữa không trung), tuyệt đối không đặt đạo cụ nằm yên trên bàn/sàn rồi bắt video tự đẩy cho nó chuyển động vô lý. Theo `short-drama.json#/format/prompt_language`. Khi cần khung cuối để nối hoặc gửi kèm model, viết riêng trạng thái kết thúc. Đối chiếu tất cả cảnh nguồn, ghi rõ cảnh nào chủ ý không quay.

So lại hướng nhìn, ánh sáng, đạo cụ và thông tin được tiết lộ giữa các cú liền nhau theo **Bài kiểm tra Khán giả Mù Kịch bản (`Cold-Viewer Test`)**: tự xem chuỗi cú máy như người chưa đọc kịch bản — mọi đạo cụ rơi/xuất hiện bất ngờ phải có cú **nguyên nhân (`Origin Beat`)** cho thấy nó rơi từ cặp/túi/tay ai trước khi cắt sang cú hậu quả (*cut on action*), và mọi mẩu giấy/nhãn đạo cụ phải ghi đủ ngữ cảnh để hiểu ngay trong 1 giây. Tránh chia các cú máy bằng nhau chằn chặn (kiểu mọi cú đều 6s); hãy xen kẽ nhịp cắt ngắn (`2–3.5s` khi căng thẳng/phản ứng) với cú dài (`4–6s` cho hành động/đối thoại), giữ trục 180 độ và dùng khung cuối của cảnh trước làm điểm nối ánh sáng/không gian cho cảnh sau. Chuyển bản phân cảnh đã chốt cho `short-drama-video-prompts`; lỗi thuộc hồ sơ hình ảnh thì giao lại `short-drama-assets`.

## Tra cứu theo công việc

- [Sơ đồ Blocking & Quy tắc Trong khung (In-Frame Only)](references/blocking-va-trong-khung.md)
- [Bố trí người, vật và trục máy](references/bo-tri-khong-gian.md)
- [Thiết kế cảnh hành động hư cấu](references/phan-canh-hanh-dong.md)
- [Cấu trúc tài liệu và ví dụ](references/quy-cach-tai-lieu.md)
- [Viết khung hình đầu và cuối](references/thiet-ke-khung-dau-cuoi.md)
- [Ví dụ từ kịch bản đến khung hình](references/vi-du-tu-kich-ban-den-khung-hinh.md)
- [Ngữ pháp cú máy](references/thiet-ke-cu-may.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
