---
name: short-drama-review
description: Đối chiếu kịch bản, phân cảnh, prompt và bản phim theo nguồn.
license: MIT
---

# Thẩm định tài liệu và bản phim

Xác định tập, phiên bản, tài liệu và câu hỏi cần đánh giá. Ưu tiên người chưa tham gia viết phiên bản đó. Khi tác giả tự kiểm tra, ghi rõ là tự kiểm tra. Một lần sửa văn bản chưa phải kết luận rằng tất cả vấn đề đã được giải quyết.

## Quy trình

1. Đọc phần nguồn cần thiết. Lần theo mã từ cú máy về cảnh, từ prompt về thiết kế và từ điểm cắt về tệp thực. Từ khóa nhất quán chỉ là dấu hiệu để tìm đoạn cần đọc.
2. Với mỗi phát hiện, ghi vị trí, bằng chứng, tác động tới người xem và cách kiểm chứng sau khi sửa. Ví dụ, một bảng giờ có chữ trong kịch bản nhưng không xuất hiện ở phân cảnh cần được đưa trở lại một cú máy hoặc giải quyết rõ ở hậu kỳ.
3. Phân biệt lỗi cấu trúc chắc chắn với vấn đề nội dung phải đọc theo ngữ cảnh. Có thể yêu cầu sửa khi mạch nguyên nhân bị đứt, động cơ đổi vô cớ hoặc thiết kế sai so với quyết định đã chốt. Không dùng một tỷ lệ, số từ hay sở thích về phong cách làm điều kiện tự động để trả bản.
4. Với phim đã dựng, xem đoạn trước và sau chỗ lỗi, nghe thoại cùng âm nền. Xác định lỗi phát sinh ở kịch bản, ảnh gốc, chuyển động, âm thanh hay dựng rồi giao đúng kỹ năng xử lý.
5. Kết luận trong phạm vi thực tế đã xem. Liệt kê phần chưa có tư liệu, chẳng hạn chỉ mới kiểm tra danh sách dựng trên giấy hoặc chưa nghe âm thanh. Kiểm tra lại đúng phiên bản đã sửa trước khi kết luận.

## Cổng QC/QA Video đối chiếu kịch bản (Bắt buộc trước khi dựng phim)

Dùng [công cụ kiểm tra clip theo kịch bản](scripts/video_qa_tool.py) (Python 3.9+, FFmpeg/FFprobe) để đo thông số kỹ thuật, trích dải 4 khung hình/clip vào `Thẩm định/frames/<EP>/`, sinh phiếu `Thẩm định/QA-video-<EP>.md` chấm đủ 7 tiêu chí `V1–V7` và chốt cổng trước khi sang `short-drama-edit`:

```sh
<PYTHON> "<SKILL_DIR>/scripts/video_qa_tool.py" extract-frames "./phim/Tập phim/EP001/Kết quả sản xuất/Video"
<PYTHON> "<SKILL_DIR>/scripts/video_qa_tool.py" audit "./phim" --episode EP001 --extract-frames --write-report
<PYTHON> "<SKILL_DIR>/scripts/video_qa_tool.py" verify-gate "./phim/Thẩm định/QA-video-EP001.md"
```

## Tra cứu theo công việc

- [Cổng QC/QA video đối chiếu kịch bản (V1–V7)](references/qc-video-theo-kich-ban.md)
- [Mẫu báo cáo QA video theo kịch bản](assets/QA-video-theo-kich-ban.md)
- [Sửa lối viết rập khuôn](references/sua-loi-rap-khuon.md)
- [Thẩm định ảnh và clip đã tạo](references/tham-dinh-anh-va-clip.md)
- [Rà thiết kế và prompt](references/tham-dinh-thiet-ke-va-prompt.md)
- [Rà bản phân tích nguồn](references/tham-dinh-phan-tich-nguon.md)
- [Rà truyện và kịch bản](references/tham-dinh-truyen-va-kich-ban.md)
- [Rà hình ảnh và chuyển động](references/tham-dinh-hinh-anh-va-chuyen-dong.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
