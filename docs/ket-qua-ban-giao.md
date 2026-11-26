# Một cú máy đi qua sáu tài liệu

Mở [tập mẫu Chuyến phà cuối](../examples/chuyen-pha-cuoi/README.md). Ở cảnh đầu, An đưa tấm vé ướt về phía đèn bến phà. Sáu tài liệu giữ các quyết định khác nhau về cùng một hành động.

1. **Kịch bản.** Cảnh `EP001-SC001` cho biết An xoay cổ tay sau hồi còi. Động tác có điểm bắt đầu, kết thúc, nguyên nhân và một chi tiết được hé lộ.
2. **Thiết kế hình ảnh.** Hồ sơ An mô tả bàn tay rám nắng với vết chai trên đốt ngón cái. Hồ sơ bến phà xác định vị trí đèn màu hổ phách.
3. **Prompt ảnh.** Mục `IMG-AN-TAY` mô tả bàn tay và chất giấy ướt để có hình tham chiếu.
4. **Phân cảnh.** Cú `SHOT-EP001-001` dài sáu giây. Máy giữ nguyên vị trí. Thay đổi nhìn thấy được đến từ bàn tay và hướng đón sáng của tấm vé.
5. **Prompt video.** Mục `MOTION-EP001-001` nối thẳng tới cú trên, đưa diễn biến và âm thanh của cảnh vào một khối văn bản dùng cho Flow2API.
6. **Danh sách dựng.** Đoạn `CUT-EP001-001` lấy sáu giây của clip. Có thể giữ tiếng nước và tiếng còi, hoặc chèn thêm một bản thu qua lệnh nhập âm thanh.

[Ví dụ dài hơn với 22 cú máy](../examples/creator-first/README.md)
