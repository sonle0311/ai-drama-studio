# Đánh giá nhanh về giá trị chỉnh sửa

## Khi nên tiếp tục, khi nên tạm dừng

`triage.md` có thể giúp người sáng tạo đánh giá nhanh xem một tác phẩm dài chưa được định dạng có đáng để chỉnh sửa thành bản riêng, và đề xuất nên chỉnh sửa từ cuốn nào hoặc từ bao nhiêu chương đầu tiên:

- **Tác phẩm dài chưa được định dạng:** Sử dụng `novel_index.py sample --count 12` để lấy mẫu ngẫu nhiên (phải lấy cả đầu và cuối, nếu có các cuốn có số lượng chữ rất ít, hãy kéo dài một chương và ghi rõ), sau khi hoàn thành `triage.md`, báo cáo khoảng chỉnh sửa được đề xuất và yêu cầu người sáng tạo xác nhận.
- **Truyện ngắn hoặc tác phẩm đã được định dạng:** Nếu là truyện ngắn (ví dụ, tổng số chương không quá 30 chương, việc lấy mẫu đã gần như bao phủ toàn bộ tác phẩm) hoặc người sáng tạo đã chỉ định phạm vi chỉnh sửa (ví dụ, "chỉnh sửa 100 chương", "chỉnh sửa mùa đầu tiên"), nếu yêu cầu chỉnh sửa toàn bộ, **không nên tạm dừng ở bước S1 để ra quyết định**, mà hãy chuyển sang bước S2 để trích xuất từng chương (truyện ngắn có thể được tích hợp trực tiếp vào quá trình chỉnh sửa, không cần phải tạm dừng và yêu cầu đánh giá nhanh).

```bash
<PYTHON> "<SKILL_DIR>/scripts/novel_index.py" dự án phát triển/phân tích nguồn - _index.json --count 12
```

Đánh giá này chỉ đánh giá các yếu tố hấp dẫn của cốt truyện và điều kiện chuyển đổi sang hình ảnh, không tạo ra trước các tệp riêng lẻ cho từng chương (`chapters/`) hoặc (`episode-candidates.jsonl`). Sau đó, trong bước S3/S5, dựa trên dữ liệu đã được chỉnh sửa đầy đủ, hãy viết thành văn một cách độc lập, không cần phải điều chỉnh lại theo quyết định ban đầu ở bước S1.

## `triage.md`: Liệt kê 5 điều

Dựa trên kết quả lấy mẫu, sử dụng các giá trị trả về từ kịch bản (`coverage_ratio` và `total_chapters`) để chỉ rõ ranh giới lấy mẫu (tất cả các kết luận phải được giới hạn trong các chương đã lấy mẫu, nếu không lấy được, hãy ghi rõ "khu vực chưa lấy mẫu"):

```markdown
> Đánh giá này dựa trên việc lấy mẫu: đã đọc 12 chương trong tổng số 340 chương (3.5%), số chương được liệt kê trong bảng dưới đây. Các đánh giá sau chỉ áp dụng cho các chương đã lấy mẫu.
```

1. **Cấu trúc câu chuyện và điểm nhấn chính:** So sánh với [Cấu trúc câu chuyện và các đơn vị cốt truyện](gia-tri-chuyen-the.md#khung-câu-chuyện-và-đơn-vị-cốt-truyện) để xác định xem đây là dòng truyện phát triển, tuyến trả thù, kịch bản theo chủ đề, hoặc sự biến đổi thành một tác phẩm dài (nếu không thể xác định, hãy nêu rõ lý do).
2. **Phân phối nội dung theo hình thức sản xuất mục tiêu:** Dựa trên [ba loại đánh giá](gia-tri-chuyen-the.md#ba-loại-đánh-giá) và [phương thức chuyển đổi biểu diễn theo hình thức sản xuất mục tiêu](gia-tri-chuyen-the.md), đánh giá cách biểu diễn của các chương đã lấy mẫu (nếu hình thức sản xuất chưa được xác định, hãy chỉ rõ sự khác biệt giữa quay phim và hoạt hình/dram hài).
3. **Lựa chọn điểm cắt cảnh mở đầu tập:** Tìm ra cảnh có thể giới thiệu rõ ràng nhân vật chính, tình huống hiện tại và mục tiêu hành động (gạch chân chỉ số `sequence`, loại "điểm nhấn", thông tin cần bổ sung trước; nếu có cảnh ấn tượng hơn trong phần sau, hãy liệt kê làm lựa chọn mở đầu ngược).
4. **Kích thước cảnh và rủi ro điều chỉnh cụ thể:** Ước tính số lượng nhân vật, phạm vi cảnh, hiệu ứng đặc biệt và tải thông tin có thể đọc được; chỉ ra cụ thể điểm khó khăn trong việc điều chỉnh ở phần nào của chương mẫu hoặc cấu trúc kịch, tránh sử dụng những lời lẽ chung chung.
5. **Đề xuất chiến lược phân tách và số lượng tập dự kiến:** Ước tính khoảng số lượng tập có thể điều chỉnh dựa trên mật độ cốt truyện, đồng thời đưa ra đề xuất rõ ràng (phân tách toàn bộ / phân tách theo N chương đầu hoặc theo mùa / không nên điều chỉnh).
