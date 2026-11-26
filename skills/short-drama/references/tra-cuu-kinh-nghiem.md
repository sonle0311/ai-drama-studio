# Tìm kỹ năng theo việc đang làm

| Việc cần giải quyết | Kỹ năng phụ trách |
|---|---|
| Lập mục lục nguồn truyện dài, đọc thử, trích chi tiết từng chương và chọn đoạn có thể thành tập | `short-drama-novel-analyze` |
| Đo nhịp phim tham chiếu, xác định thủ pháp, so sánh bản dựng, khôi phục kịch bản từ phim | `short-drama-breakdown` |
| Phát triển ý tưởng, lập phương án chuyển thể, đường dây từng tập và mục tiêu nhịp kể | `short-drama-develop` |
| Viết cảnh, hành động, lời thoại, âm thanh và ước lượng thời lượng kịch bản | `short-drama-write` |
| Lập hồ sơ nhân vật, tạo hình, bối cảnh, đạo cụ, chất giọng và các chi tiết phải giữ liên tục | `short-drama-assets` |
| Viết prompt ảnh nhân vật ba góc, bảng bối cảnh và bảng đạo cụ | `short-drama-image-prompts` |
| Chia cú máy, bố trí người trong cảnh, đặt máy, viết prompt khung đầu và khung cuối | `short-drama-storyboard` |
| Viết prompt chuyển động hoặc âm thanh trong clip, nhóm cú máy và chọn cách nối cho Omni hoặc Veo | `short-drama-video-prompts` |
| Xem trước và gửi yêu cầu tạo ảnh, video qua Flow2API, nhận tư liệu đầu ra | `short-drama-produce` |
| Lập danh sách dựng, nhập và ghép âm thanh, chèn chữ, phụ đề, xuất phim | `short-drama-edit` |
| Đọc thẩm định độc lập, kiểm tra nhịp và truy nguyên vấn đề từ phim về tài liệu phụ trách | `short-drama-review` |
| Khởi tạo dự án, chọn hình thức sản xuất, mở bàn làm phim, kiểm tra và xuất bàn giao | `short-drama` |

## Mức độ ràng buộc

- `structural_invariant` dùng cho điều máy có thể xác định dứt khoát, như mã bị trùng, tệp không tồn tại, đường dẫn vượt khỏi dự án, thời lượng cộng sai, thiếu trường bắt buộc hoặc thiếu xác nhận gửi tác vụ. Vi phạm tạo lỗi và có thể chặn bước tiếp theo.
- `reviewed_invariant` cần người đọc đối chiếu ngữ cảnh, như sai ý nguyên tác hoặc nhân vật phản ứng với thông tin chưa biết. Công cụ có thể đưa ra `WARNING`. Kỹ năng thẩm định đánh giá tác động và nêu chỗ cần sửa.
- `craft_default` là cách làm thường hiệu quả, chẳng hạn giữ trục trong cuộc đối thoại. Người làm phim có thể chọn cách khác khi giải thích được tác dụng.
- `taste_option` là lựa chọn thẩm mỹ của dự án. Sở thích cá nhân không đủ để buộc tác giả sửa.

Khi hai hướng dẫn mâu thuẫn, ưu tiên quyết định cốt lõi và giới hạn chuyển thể do người sáng tạo chốt, tiếp đến đề cương tập đã duyệt cùng các sự kiện liên tục đã xác lập. Sau đó đối chiếu quy tắc của công đoạn trong `references/trach-nhiem-va-quy-tac.md` của kỹ năng phụ trách. Các thẻ thể loại, hình thức sản xuất và kinh nghiệm chung giúp xử lý những phần còn mở.
