# Tiêu chuẩn giai đoạn phân tích nguyên tác

## Phạm vi và giới hạn trách nhiệm

- **Giai đoạn này chịu trách nhiệm tạo ra:** Chỉ mục của `Phát triển dự án/source-analysis/`, đánh giá nhanh về khả năng chuyển thể, trích xuất theo chương, phân tích cốt truyện, sắp xếp nhịp điệu và điểm nhấn, danh sách ứng cử viên nhân vật và thế giới, đánh giá và lựa chọn phương án chuyển thể, và đề xuất phân chia tập.
- **Điều kiện đầu vào:** Vật liệu gốc do người sáng tạo cung cấp và hướng dẫn sử dụng hợp pháp, phạm vi chương mục tiêu (toàn bộ tác phẩm hoặc một số chương cụ thể), ngôn ngữ dự án, yêu cầu thời lượng khung hình và hình thức sản xuất mục tiêu.
- **Giới hạn trách nhiệm:** Không chỉnh sửa `Đầu vào/`; không viết kế hoạch chuyển thể, báo cáo đề xuất, thiết lập xung đột cốt lõi hoặc `Bản đồ chuyển thể.jsonl` (giao cho `short-drama-develop`); không xây dựng nhân vật và bối cảnh chính thức; không viết kịch bản, lời thoại, phân cảnh và hướng dẫn; không tạo ra hình ảnh hoặc âm thanh; tất cả các đề xuất phân chia đều thuộc về người sáng tạo và các bên liên quan, không tự quyết định.

## Quy tắc của giai đoạn này

Bảng dưới đây chỉ áp dụng cho các quy tắc không thay đổi (`structural_invariant` và `reviewed_invariant`); các quy tắc liên quan đến việc hợp nhất, chọn lọc, sắp xếp tương đối và quyền quyết định của người sáng tạo về cốt truyện (`craft_default` / `taste_option`) có thể được tham khảo tại [Đánh giá nhanh về khả năng chuyển thể](chon-phan-chuyen-the.md), [Trích xuất theo chương và sắp xếp nhân vật](trich-xuat-chuong.md) và [Khả năng chuyển thể và đề xuất tập](gia-tri-chuyen-the.md).

### `NVA`

| Số | Cấp độ | Nội dung quy tắc |
|---|---|---|
| NVA-01 | structural_invariant | Sử dụng phạm vi chỉ mục chương dựa trên bản gốc trong tất cả các giai đoạn; chỉ khi không xác định được bất kỳ chương hoặc chỉ mục nào, hoặc khoảng dòng không liên tục bao phủ bản gốc, `verify` mới trả về kết quả khác 0, và thông tin về số chương, số chương hoặc lời mở đầu của chương trong bản gốc được ghi vào `warnings` mà không gây ra sự gián đoạn. Bản gốc phải được xây dựng lại khi có thay đổi. |
| NVA-02 | reviewed_invariant | Mỗi kết luận được trích xuất phải kèm theo vị trí và số dòng trong bản gốc; bất kỳ tuyên bố nào không có số dòng đều không được sử dụng trong các giai đoạn tiếp theo. |
| NVA-03 | structural_invariant | Hỗ trợ phân tách toàn bộ tác phẩm, cũng hỗ trợ phân tách theo phạm vi chương do người sáng tạo chỉ định (ví dụ: 100 chương, tập đầu tiên hoặc mùa đầu tiên); trước khi tổng hợp lần này, `chapters/` phải bao phủ đầy đủ phạm vi chương mục tiêu đã được xác định, và tất cả các tệp tổng hợp và đề xuất tập phải ghi rõ phạm vi chương bắt đầu và kết thúc, cũng như các chương bị bỏ qua. |
| NVA-04 | reviewed_invariant | Tập trung vào việc tóm tắt cốt truyện sau khi phân tích, chỉ trích dẫn ngắn gọn những từ và cụm từ cần thiết, không sao chép nguyên văn các câu. |
| NVA-05 | reviewed_invariant | Phân tích nhanh phải chỉ rõ tỷ lệ bao phủ của mẫu, đồng thời tất cả các đánh giá phải được giới hạn trong các chương đã đọc. |
| NVA-06 | reviewed_invariant | Việc tóm tắt cốt truyện phải nêu rõ đoạn này đã thay đổi quyết định của nhân vật, sự khác biệt về thông tin, vị thế mạnh/yếu hoặc mối quan hệ giữa các nhân vật, không chỉ mô tả những gì đã xảy ra trên bề mặt. |
| NVA-07 | reviewed_invariant | Các chi tiết cụ thể như cấp bậc, khoảng cách, lời thoại, chương mà nhân vật xuất hiện, v.v., phải có thể truy xuất từ bản ghi hoặc số dòng trong nguyên tác; nếu không có trong nguyên tác, hãy ghi rõ "Không có trong nguyên tác". Không dựa vào suy đoán hoặc khuôn mẫu về chủ đề. |
| NVA-09 | reviewed_invariant | Kết hợp chỉnh sửa và lựa chọn để đánh giá hình thức sản xuất mục tiêu: những cảnh nào có thể quay trực tiếp, những cảnh nào cần thay đổi cách thể hiện âm thanh và hình ảnh, và những cảnh nào chỉ có thể sử dụng văn bản. Lưu ý các giải thích tâm lý hoặc bối cảnh thuần túy phải được ghi rõ về hình ảnh, phản ứng hoặc giọng nói ngoài cảnh theo hình thức sản xuất mục tiêu. |
| NVA-10 | reviewed_invariant | Phân chia tập theo tiến trình của từng tập và điểm nút cuối tập, không phân chia theo số chương hoặc số từ cố định. |
