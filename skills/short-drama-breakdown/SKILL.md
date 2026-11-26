---
name: short-drama-breakdown
description: Đo nhịp phim mẫu, đối chiếu cú máy và phân tích cách kể chuyện.
license: MIT
---

# Phân tích phim tham chiếu

Với một trích đoạn, có thể mô tả ngay điều xảy ra, vị trí cắt và tác động lên người xem. Với một loạt phim, lấy mẫu qua các tập, ghi rõ nguồn, mốc thời gian, cách đo và độ tin cậy. Dùng kết quả để tìm cách kể phù hợp cho dự án của người dùng. Khi dựng lại kịch bản từ phim, phân biệt điều trực tiếp nhìn/nghe thấy với suy luận về động cơ và cảnh bên ngoài khuôn hình.

## Đo và đọc kết quả

`<PYTHON>` là Python 3.9+, `<SKILL_DIR>` là thư mục của kỹ năng này. Đo hình/âm cần FFmpeg và FFprobe trên PATH. Xác định phụ đề đúng tập trước khi gắn với kết quả đo. Để xem các tùy chọn, mở [công cụ phân tích](scripts/breakdown_tool.py) hoặc chạy lệnh với `--help`.

```sh
<PYTHON> "<SKILL_DIR>/scripts/breakdown_tool.py" measure "./phim-mau.mp4" --out "./do-nhip"
<PYTHON> "<SKILL_DIR>/scripts/breakdown_tool.py" profile "REF-01=./do-nhip" --opening 3
```

Đánh dấu hình đầu tiên, thời điểm xuất hiện xung đột, lượng thông tin mới, câu thoại làm đổi cục diện và chi tiết giữ người xem ở cuối tập. Khi so sánh, đo theo cùng đơn vị và nêu rõ phần mẫu. Một khoảng im lặng dài có thể là dụng ý. Hãy xem lại đúng đoạn phim trước khi kết luận. Nếu người dùng yêu cầu khôi phục kịch bản, viết thành những cảnh và hành động có thể quan sát, kèm nguồn theo thời gian.

## Tra cứu theo công việc

- [Các mặt cần quan sát](references/cac-mat-can-phan-tich.md)
- [Đối chiếu phim mẫu với dự án](references/ra-soat-va-bo-sung.md)
- [Đo và đọc số liệu](references/do-va-doc-ket-qua.md)
- [Khôi phục kịch bản từ phim](references/phuc-dung-phim.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
