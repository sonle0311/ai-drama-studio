---
name: short-drama-novel-analyze
description: Lập chỉ mục chương và đánh giá khả năng chuyển thể thành phim.
license: MIT
---

# Phân tích nguyên tác trước khi chuyển thể

Xác định mục tiêu của lần đọc. Với truyện dài, có thể bắt đầu bằng một mẫu ở đầu, giữa và cuối để trả lời có nên chuyển thể. Khi cần dàn ý toàn bộ, lập chỉ mục, đọc từng chương và ghi lại bằng chứng cho các quyết định cốt truyện. Nêu rõ những phần chưa đọc trong mọi nhận xét về toàn bộ tác phẩm.

## Lập chỉ mục và theo dõi phạm vi

`<PYTHON>` là Python 3.9+, `<SKILL_DIR>` là thư mục kỹ năng. [Công cụ lập chỉ mục](scripts/novel_index.py) nhận tiêu đề như `Chương 1`. Lưu nguyên văn nguồn. Nếu thay nguồn hoặc cách chia chương, tạo chỉ mục mới và kiểm tra lại trước khi tiếp tục.

```sh
<PYTHON> "<SKILL_DIR>/scripts/novel_index.py" index "./Đầu vào/truyen.txt" --out "./chi-muc-chuong.json"
<PYTHON> "<SKILL_DIR>/scripts/novel_index.py" verify "./chi-muc-chuong.json" "./Đầu vào/truyen.txt"
```

Ghi ai làm gì, động cơ, hành động gây hậu quả và chi tiết người xem chưa được biết. Với mỗi tuyên bố quan trọng, chỉ chương và đoạn làm căn cứ. Giữ riêng những chi tiết được suy đoán và những thay đổi đề xuất để quay được. Khi đề xuất phân tập, giải thích vì sao một điểm cắt tạo ra quyết định hoặc câu hỏi mới. Dùng `coverage` để rà những chương chưa có phân tích và chuyển dàn ý ứng viên cho `short-drama-develop`.

## Tra cứu theo công việc

- [Đánh giá nhanh từ chương mẫu](references/chon-phan-chuyen-the.md)
- [Giá trị chuyển thể và rủi ro](references/gia-tri-chuyen-the.md)
- [Chắt lọc sự kiện theo chương](references/trich-xuat-chuong.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
