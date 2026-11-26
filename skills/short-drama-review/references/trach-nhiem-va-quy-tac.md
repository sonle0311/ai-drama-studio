# Trách nhiệm và quy tắc trong giai đoạn kiểm duyệt

Giai đoạn này chịu trách nhiệm đưa ra kết luận kiểm duyệt và yêu cầu chỉnh sửa (có thể lưu dưới dạng tài liệu Markdown có thể đọc được hoặc trả lời trực tiếp trong cuộc trò chuyện, chỉ trích dẫn tên tệp, tiêu đề, số dòng hoặc trích đoạn ngắn của văn bản gốc, không tạo bảng JSON ẩn, giá trị băm hoặc bảng phụ trạng thái); bản thảo phải được giao lại cho người có kỹ năng tương ứng.

Bảng dưới đây chỉ áp dụng cho các mức kiểm duyệt không thay đổi (`structural_invariant` và `reviewed_invariant`); phân biệt giữa đánh giá độc lập và tự kiểm tra, loại bỏ các thao tác thừa, thẩm mỹ cá nhân chỉ ghi `note`, kiểm tra chỉ số nhịp điệu, kiểm tra cục bộ ba lần, bảo vệ bản vá cục bộ và phân luồng toàn bộ cùng với thử nghiệm, cũng như các phương pháp kiểm duyệt khác (`craft_default` / `taste_option`) được đề cập trong `SKILL.md`, [phương pháp thay đổi theo mẫu](sua-loi-rap-khuon.md), [hướng dẫn phân luồng xem phim và chỉnh sửa](tham-dinh-anh-va-clip.md) và danh sách kiểm tra cho từng lĩnh vực.

## Quy tắc trong giai đoạn này

### `REV`

| Số | Cấp | Nội dung quy tắc |
|---|---|---|
| REV-01 | structural_invariant | Trước khi đánh giá, cần xác minh xem số tiêu đề có bị thiếu hoặc trùng lặp, liên kết nội bộ có bị ngắt, trích dẫn từ tài liệu khác có bị bỏ không, tổng thời gian của các đoạn văn và nhóm cảnh có phù hợp hay không, v.v. |
| REV-02 | reviewed_invariant | Chỉ rõ từng vấn đề cụ thể trong từng tài liệu và tiêu đề/cảnh/mô tả, ghi lại bằng chứng thực tế, tác động thực tế, yêu cầu sửa đổi, nội dung cần giữ lại, kỹ năng chịu trách nhiệm và mức độ nghiêm trọng. |
| REV-03 | reviewed_invariant | Khi xác định rằng bên thứ ba đã tự sửa đổi hoặc bỏ sót ý nghĩa của bên thứ nhất, phải đối chiếu bản gốc đã được phê duyệt của bên thứ nhất với văn bản xung đột của bên thứ hai. |
| REV-07 | reviewed_invariant | Yêu cầu "hoàn thành bản nháp toàn bộ quy trình một lần" không đồng nghĩa với việc đã hoàn thành đánh giá từng bước; các bản nháp chưa được xác nhận theo dõi như bản nháp đang chờ xác nhận. |
| REV-09 | reviewed_invariant | Sau khi viết lại mô tả hoặc sắp xếp lại các cảnh, cần kiểm tra lại thông tin quan trọng trong kịch bản, trạng thái liên tục và các hạn chế đã xác nhận, không chỉ kiểm tra xem số liệu có đúng hay không mà còn cho phép tiếp tục. |
