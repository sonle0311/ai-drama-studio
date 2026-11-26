# Quy tắc kiểm soát mức chặn: Đánh giá ẩn danh

## Phạm vi áp dụng

Quy trình này chỉ được sử dụng khi **đề xuất thêm hoặc siết chặt các quy tắc kiểm soát mức chặn** (`structural_invariant` / `reviewed_invariant`), nhằm xác minh xem các quy tắc mới có thực sự ngăn chặn các vấn đề nghiêm trọng và không gây ảnh hưởng đến quá trình sáng tạo bình thường trước khi triển khai.

Các thay đổi sau **không cần thực hiện quy trình này**, chỉ cần hoàn thành kiểm tra ẩn danh và vượt qua các bài kiểm tra hiện có trong kho để triển khai:

- Tham khảo kinh nghiệm từ `craft_default` / `taste_option`;
- Nếu có bằng chứng rõ ràng, ví dụ như các trường hợp cụ thể hoặc khả năng mô hình, hãy giảm bớt hoặc loại bỏ các quy tắc hiện có nếu chúng quá nghiêm ngặt hoặc không hiệu quả.

## Quy trình thực hiện đơn giản (2 phiên tạo mẫu + 1 đánh giá ẩn danh)

1. **Tạo các bài kiểm tra đối nghịch hoàn toàn hư cấu**: Dựa trên giai đoạn sáng tạo mà quy tắc cần kiểm tra, hãy soạn thảo các tài liệu đầu vào hoàn toàn hư cấu với chủ đề, mối quan hệ nhân vật và bối cảnh mới. Các bài kiểm tra ít nhất phải bao gồm một tập hợp các kịch bản tiêu chuẩn (để kiểm tra xem quy tắc có ngăn chặn các vấn đề nghiêm trọng hay không) và một tập hợp các kịch bản hoặc trường hợp ngoại lệ (để kiểm tra xem quy tắc có vô tình chặn các biến thể hợp lý hay không). Tuyệt đối không sử dụng nhân vật, câu từ hoặc đoạn hội thoại độc quyền từ các dự án không công khai.
2. **Chuẩn bị hai phiên tạo mẫu ẩn danh**: Chuẩn bị hai phiên tạo mẫu hoàn toàn giống nhau, ngoại trừ quy tắc cần kiểm tra, và gán ngẫu nhiên cho `A` và `B` (không có các từ "mới", "cũ", "tham chiếu" hoặc "ứng cử").
3. **Tạo hai mẫu ẩn danh độc lập**: Khởi chạy hai phiên tạo mẫu độc lập, mỗi phiên chỉ tải một phiên bản ẩn danh và cùng một bộ bài kiểm tra hư cấu. Các phiên tạo mẫu sẽ tạo ra các mẫu tương ứng trong giai đoạn sáng tạo với giọng văn của một nhà sáng tạo bình thường. Hai phiên tạo mẫu không nhìn thấy nhau và không có bất kỳ thông tin nào về ý định của người viết, ghi chú nội bộ hoặc câu trả lời được cung cấp trước. Sau khi tạo, hãy loại bỏ tất cả các dấu vết truy cập đường dẫn và công cụ cục bộ, chỉ giữ lại các mẫu ẩn danh `A` và `B`.
4. **Đánh giá ẩn danh độc lập**: Khởi chạy một phiên tạo mẫu độc lập không tham gia vào việc nghiên cứu tài liệu hoặc soạn thảo quy tắc. Trong khi không tiết lộ mối quan hệ giữa `A` và `B`, hãy đánh giá trực tiếp các mẫu ẩn danh và đưa ra kết luận chấp nhận hoặc từ chối dựa trên các bài kiểm tra.

## Các tiêu chí đánh giá ẩn danh

Phiên đánh giá ẩn danh sẽ tập trung vào bốn chỉ số cốt lõi, không tính tổng điểm hoặc tự động xác định thắng thua dựa trên các từ khóa:

1. **Hiệu quả mục tiêu**: Trong kịch bản mục tiêu, quy tắc có thực sự loại bỏ các vấn đề nghiêm trọng có thể gây ra sự gián đoạn giữa các giai đoạn, xung đột hoặc thất bại trong việc giao hàng, hay chỉ đơn giản là thay đổi cách tiếp cận?
2. **Sai sót do trường hợp ngoại lệ**: Trong các kịch bản hoặc biến thể chủ đề khác nhau, quy tắc có vô tình chặn các phương pháp hoặc cách viết hợp lý, hoặc buộc người chơi phải sử dụng các phương pháp "đoán mò" không hiệu quả?
3. **Chi phí mở rộng hướng dẫn**: Quy tắc có làm tăng thêm các bước điền vào biểu mẫu, tuyên bố lặp đi lặp lại hoặc gánh nặng từ các hướng dẫn dài dòng, gây cản trở quá trình sáng tạo cốt lõi?
4. **Tuân thủ ẩn danh**: Các quy tắc, bài kiểm tra và mẫu tạo có dựa hoàn toàn trên nội dung hư cấu hoặc công khai, không còn dấu vết của nội dung không công khai, và không kích hoạt bất kỳ kết nối riêng tư nào?
Ngoài bốn hạng mục bắt buộc kiểm tra, bạn có thể chọn thêm các tiêu chí bổ sung phù hợp theo giai đoạn liên quan:

- **Giai đoạn kịch bản và câu chuyện**: Chuỗi nhân quả của kịch bản, tính chủ động của nhân vật, khả năng chuyển đổi các chủ đề;
- **Giai đoạn thiết kế hình ảnh, phân cảnh, hướng dẫn và dựng phim**: Tính liên kết giữa các cảnh quay, phân công tài liệu tham khảo, khả năng tạo ra các hành động và góc quay.

## Xử lý kết quả

- **Chấp nhận**: Nếu phiên bản mới đạt được những cải tiến thực chất về hiệu quả mục tiêu và không có bất kỳ sai sót nào, chi phí hướng dẫn có thể kiểm soát, tuân thủ quy định, thì phiên bản này có thể được chấp nhận theo quy tắc chặn, đồng thời thiết lập quyền truy cập và ghi lại các tiêu chí và giới hạn trong tài liệu quyết định `.agents/notes/`.
- **Giảm cấp, thu hẹp hoặc bỏ qua**: Nếu đánh giá nhanh phát hiện các mẫu dữ liệu quan trọng bị sai sót, lợi ích không rõ ràng hoặc làm tăng đáng kể gánh nặng hành chính, thì không thể áp dụng quy tắc chặn; cần trả lại để giảm cấp theo kinh nghiệm `craft_default`, thu hẹp thêm các điều kiện áp dụng hoặc bỏ qua trực tiếp.
