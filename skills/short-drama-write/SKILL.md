---
name: short-drama-write
description: Viết hành động có thể quay, lời thoại và điểm kết của từng tập.
license: MIT
---

# Viết kịch bản một tập

Đích giao là `Tập phim/<EP>/Kịch bản.md` kèm hồ sơ `Phát triển dự án/AVC-va-QA-<EP>.md`. Bắt buộc áp dụng quy trình **Ba Hồi & AVC 5 cổng (`three-act-script-writer`)** trong [quy trình biên kịch ba hồi & AVC](references/quy-trinh-ba-hoi-avc.md): hoàn tất Cổng 0 (BRIEF) → Cổng 1 (duyệt AVC) → viết nháp 3 hồi (`<!-- HỒI 1 -->`, `<!-- HỒI 2 -->`, `<!-- HỒI 3 -->`) → tự chấm Cổng 2 (S1–S8), Cổng 3 (C1–C7 bằng code), Cổng 4 (chống rập khuôn + `[GỢI Ý CHỈNH]`) → sửa tối đa 2 vòng → giao bản cuối kèm **Báo cáo QA** cho người dùng duyệt trước khi sang bước hình ảnh/video.

1. Vào cảnh ở thời điểm xung đột bắt đầu có tác dụng. Xác định người muốn điều gì ngay lúc này, trở ngại ở đâu và hành động buộc phía kia phải đáp lại.
2. Mỗi cảnh dùng tiêu đề có mã, nội/ngoại, bối cảnh và thời gian. Viết hành động có thể quay và âm thanh có thể thu. Chuyển nội tâm quan trọng thành hành vi, lựa chọn, im lặng hoặc lời ngoài hình khi cần.
3. Viết lời thoại theo quan hệ và hoàn cảnh. Đọc thành tiếng để phát hiện lời quá dài, thông tin đã thấy trong hình hoặc câu nào nhân vật chỉ nói thay cho tác giả.
4. Giữ logic tiết lộ thông tin. Câu kết hoặc động tác kết cần thay đổi cách hiểu sự việc, tạo một quyết định mới hoặc đẩy hậu quả sang tập tiếp theo.
5. Rà lại nguyên tác, tính liên tục và thời lượng trước khi giao. Người viết sửa kịch bản, người thẩm định đưa nhận xét riêng.

## Ước tính thời lượng

[Công cụ đếm thoại và đoạn hành động](scripts/duration_estimate.py) chạy bằng Python 3.9+. Nếu cần ước tính giây, dùng tốc độ đọc đã đo cho dự án. Kết quả đếm giúp tìm đoạn quá dày lời, còn nhịp biểu diễn cần được đọc thử.

```sh
<PYTHON> "<SKILL_DIR>/scripts/duration_estimate.py" --script "./phim/Tập phim/EP001/Kịch bản.md"
<PYTHON> "<SKILL_DIR>/scripts/duration_estimate.py" --script "./phim/Tập phim/EP001/Kịch bản.md" --project "./phim/short-drama.json" --three-act-qc --target-seconds 720
```

## Tra cứu theo công việc

- [Quy trình biên kịch ba hồi & AVC 5 cổng](references/quy-trinh-ba-hoi-avc.md)
- [Thể hiện kịch bản quay được (Bên trong → Bên ngoài)](references/the-hien-kich-ban-quay-duoc.md)
- [Mẫu hồ sơ AVC & Báo cáo QA](assets/AVC-va-QA.md)
- [Viết thoại theo tình thế](references/viet-loi-thoai.md)
- [Quy cách kịch bản sản xuất](references/quy-uoc-doan-quay.md)
- [Định dạng cảnh và lời thoại](references/dinh-dang-kich-ban.md)
- [Xây cảnh và liên kết nguyên nhân](references/viet-canh.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
