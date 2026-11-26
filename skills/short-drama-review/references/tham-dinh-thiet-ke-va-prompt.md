# Thẩm định thiết kế và prompt ảnh

Đọc cảnh nguồn trước khi xem thiết kế. Với mỗi nhận xét, ghi mã cảnh, tên mục và chi tiết mà khán giả sẽ thấy hoặc nghe. Sửa thiết kế ở `short-drama-assets`. Sửa prompt ảnh ở `short-drama-image-prompts`.

## Nhân vật, bối cảnh và giọng nói

- So mỗi mục mới hoặc tái sử dụng với lần xuất hiện trong kịch bản (`AST-01 · reviewed_invariant`). Phân biệt nhân vật đã có, trang phục mới và trường hợp còn chờ xác nhận danh tính (`AST-02 · reviewed_invariant`). Giữ dấu hiệu nhận diện bền vững tách khỏi vết ướt, vết bẩn hoặc trạng thái thoáng qua (`AST-03 · reviewed_invariant`).
- Lần từ cú máy hoặc prompt về đúng mục trong hồ sơ thiết kế (`AST-05 · structural_invariant`). Khi viết prompt ở ngôn ngữ khác, kiểm tra tên gọi để hai nhân vật không bị gộp làm một (`AST-13 · reviewed_invariant`). Đối chiếu thời đại, vật liệu, thiết bị và cách sử dụng đạo cụ với bối cảnh đã chốt (`AST-14 · reviewed_invariant`).
- Nghe cách phát âm, chất giọng và điểm khác biệt giữa diễn xuất trong một câu với giọng thường ngày của nhân vật (`AST-07 · reviewed_invariant`). Kiểm tra đặc điểm mà mẫu giọng được phép chi phối, cùng tạp âm hoặc tiếng vang cần loại khỏi nhận xét (`AST-08 · reviewed_invariant`). Ghi ai đã nghe hoặc cung cấp mô tả (`AST-09 · reviewed_invariant`). Dùng thống nhất cách phát âm tên riêng đã được duyệt (`AST-10 · reviewed_invariant`).

## Ảnh tham chiếu và prompt

- Theo từng mã IMG tới mục thiết kế và biến thể cụ thể (`IMG-01 · reviewed_invariant`). Trên bảng nhân vật, so mặt, tỷ lệ cơ thể và trang phục ở các góc (`IMG-03 · reviewed_invariant`). Trên bảng bối cảnh, so đồ cố định, vật liệu, hướng nhìn và nguồn sáng (`IMG-04 · reviewed_invariant`, `IMG-10 · reviewed_invariant`). Trên bảng đạo cụ, kiểm tra dáng, kích thước, cấu tạo và trạng thái đóng/mở (`IMG-05 · reviewed_invariant`).
- Khi ảnh phải có chữ, so yêu cầu đọc được với các câu hạn chế trong cùng prompt (`IMG-07 · reviewed_invariant`). Chỉ ghi nhận ảnh sạch hoặc đã kiểm dấu chìm sau khi có căn cứ (`IMG-08 · reviewed_invariant`). Kiểm tra từng ảnh đầu vào, thứ tự và chi tiết mà ảnh được phép chi phối (`IMG-09 · reviewed_invariant`).
- Với ảnh thử phong cách, đánh giá phong cách ở đúng nhịp kể chuyện. Một hình dùng để thử màu vẫn phải giữ bí mật mà nhân vật chưa phát hiện (`IMG-11 · reviewed_invariant`). Đọc cụm từ cố định ở các mục ảnh chịu tác động của một khóa liên tục, so với `Thiết kế hình ảnh.md` (`IMG-13 · reviewed_invariant`).

Một bảng có nhiều góc nhìn hoặc hai ô so sánh trước/sau có thể là dụng ý. Đọc nhãn từng ô và mục tiêu thiết kế trước khi ghi nhận lỗi. Với thay đổi thuần thẩm mỹ, mô tả tác động cụ thể để người sáng tác quyết định.
