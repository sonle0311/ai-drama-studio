---
name: short-drama-write
description: Viết hành động có thể quay, lời thoại và điểm kết của từng tập.
license: MIT
---

# Viết kịch bản một tập

Đích giao là `Tập phim/<EP>/Kịch bản.md`. Đọc dàn ý hoặc nguyên liệu người dùng cung cấp và những sự kiện đã xảy ra ở tập trước. Đặt mục tiêu của tập thành một thay đổi có thể quan sát: nhân vật quyết định việc gì, mất điều gì hoặc phát hiện điều gì khiến cảnh sau bắt buộc phải diễn ra.

1. Vào cảnh ở thời điểm xung đột bắt đầu có tác dụng. Xác định người muốn điều gì ngay lúc này, trở ngại ở đâu và hành động buộc phía kia phải đáp lại.
2. Mỗi cảnh dùng tiêu đề có mã, nội/ngoại, bối cảnh và thời gian. Viết hành động có thể quay và âm thanh có thể thu. Chuyển nội tâm quan trọng thành hành vi, lựa chọn, im lặng hoặc lời ngoài hình khi cần.
3. Viết lời thoại theo quan hệ và hoàn cảnh. Đọc thành tiếng để phát hiện lời quá dài, thông tin đã thấy trong hình hoặc câu nào nhân vật chỉ nói thay cho tác giả.
4. Giữ logic tiết lộ thông tin. Câu kết hoặc động tác kết cần thay đổi cách hiểu sự việc, tạo một quyết định mới hoặc đẩy hậu quả sang tập tiếp theo.
5. Rà lại nguyên tác, tính liên tục và thời lượng trước khi giao. Người viết sửa kịch bản, người thẩm định đưa nhận xét riêng.

## Ước tính thời lượng

[Công cụ đếm thoại và đoạn hành động](scripts/duration_estimate.py) chạy bằng Python 3.9+. Nếu cần ước tính giây, dùng tốc độ đọc đã đo cho dự án. Kết quả đếm giúp tìm đoạn quá dày lời, còn nhịp biểu diễn cần được đọc thử.

```sh
<PYTHON> "<SKILL_DIR>/scripts/duration_estimate.py" --script "./phim/Tập phim/EP001/Kịch bản.md"
```

## Tra cứu theo công việc

- [Viết thoại theo tình thế](references/viet-loi-thoai.md)
- [Quy cách kịch bản sản xuất](references/quy-uoc-doan-quay.md)
- [Định dạng cảnh và lời thoại](references/dinh-dang-kich-ban.md)
- [Xây cảnh và liên kết nguyên nhân](references/viet-canh.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
