# Quy tắc giai đoạn thiết lập hình ảnh

Giai đoạn này chịu trách nhiệm duy trì nhân vật và tạo hình, địa điểm và góc máy, đạo cụ và trạng thái, giọng nói và diễn xuất của nhân vật, cũng như ghi lại các cảnh liên tục trong `Tập phim/<EP>/Thiết kế hình ảnh.md`. Dựa trên kịch bản đã hoàn thành, không được đưa ra quyết định tạm thời cho từng cảnh quay, cách cầm nắm, bố cục, điểm kết thúc hành động hoặc hướng dẫn bằng hình ảnh/video. Mỗi lần xuất hiện của nhân vật trong kịch bản phải được ghi nhận trong cùng một tài liệu, xác định là tiếp tục sử dụng thiết lập cũ, tạo mới, thêm tạo hình/trạng thái mới hoặc chờ sự đồng ý của nhà sáng tạo. Không được tạo thêm các tệp JSON ẩn hoặc nhật ký ngược.

Bảng dưới đây chỉ áp dụng cho các mức kiểm soát không thay đổi (`structural_invariant` và `reviewed_invariant`); kinh nghiệm sáng tạo khác như lựa chọn giọng nói, cách viết theo phong cách thời kỳ, gợi ý về nhân vật và ngoại lệ liên quan đến cảnh liên tục không tuyến tính (`craft_default` / `taste_option`) có thể tìm thấy trong [Hướng dẫn phân tích thiết lập hình ảnh](huong-dan-thiet-ke-hinh-anh.md), [Thiết lập giọng nói và diễn xuất](chi-dao-giong-noi.md) và [Hướng dẫn về cảnh liên tục và khóa cảnh](quy-uoc-lien-tuc.md).

## Bảng quy tắc cho giai đoạn này

### `AST`

| Số | Mức | Nội dung quy tắc |
|---|---|---|
| AST-01 | reviewed_invariant | Các mục thiết lập mới hoặc tiếp tục sử dụng phải tương ứng với ID cảnh và mô tả hình ảnh trong `Kịch bản.md`. |
| AST-02 | reviewed_invariant | Mỗi lần xuất hiện phải được xác định rõ ràng là tiếp tục sử dụng thiết lập cũ, tạo mới, thêm tạo hình/trạng thái mới hoặc chờ sự đồng ý của nhà sáng tạo; nếu tên gọi hoặc đại từ không rõ ràng, hãy liệt kê các lựa chọn cần quyết định, không được đoán mò. |
| AST-03 | reviewed_invariant | Ghi lại các lớp khác nhau cho nhân vật và tạo hình trong cảnh, góc máy và trạng thái, đạo cụ và trạng thái có thể thay đổi; tách biệt nghiêm ngặt các yếu tố không thay đổi trong `Đặc điểm ngoại hình` và trạng thái tạm thời (bị thương, ướt, mở/đóng, mất điện...) theo từng cảnh, không được lẫn lộn. |
| AST-05 | structural_invariant | Mỗi thiết lập được trích dẫn từ các cảnh quay sau và hướng dẫn phải tương ứng với mục cụ thể và trạng thái hiện tại trong `Thiết kế hình ảnh.md`. |
| AST-07 | reviewed_invariant | Giọng nói, tên riêng và cách phát âm của nhân vật trong các tập phim khác nhau phải được phân tách nghiêm ngặt, cũng như tiếng thở, cảm xúc, âm lượng và cách diễn xuất thoại. |
| AST-08 | reviewed_invariant | Với bản thu giọng tham chiếu để chọn giọng và chỉ đạo diễn viên, nêu rõ đặc điểm được dùng. Tiếng vang phòng, tạp âm và cảm xúc riêng của lượt thu thuộc **Không được chi phối**. |
| AST-09 | reviewed_invariant | Ghi căn cứ của nhận xét về bản thu, gồm mô tả do người làm phim hoặc chủ bản thu cung cấp, hoặc đặc điểm đã được nghe và đối chiếu thật. Nếu mới nhận tệp, ghi **chưa nghe đối chiếu**. |
| AST-10 | reviewed_invariant | Sau khi xác nhận cách đọc một từ riêng, chỉ sử dụng cách viết duy nhất trong toàn bộ `Thiết kế hình ảnh.md` để tránh việc thay đổi cách viết trong các tập khác. |
| AST-13 | reviewed_invariant | Nếu mô tả và tiêu đề mục tương đồng về ngôn ngữ, không cần điền vào `- Tên dùng trong prompt:` (chỉ cần điền vào `Không` nếu có mục trùng với từ thông thường); nếu có sự khác biệt về ngôn ngữ, nên sử dụng `Nhân vật` (và các mục `Tạo hình` / `Bối cảnh` / `Đạo cụ` theo nhu cầu) với cách viết chính xác (kết hợp nhiều ngôn ngữ sử dụng `, ` song song, không sử dụng `Không`); kịch bản chỉ cung cấp thông báo mềm `WARNING` để nhắc nhở kiểm tra khi có sự thiếu sót về nhân vật đa ngôn ngữ, không gây ra sự cản trở cứng. |
| AST-14 | reviewed_invariant | Các vật dụng như kiến trúc, thiết bị, trang phục, kênh truyền thông, v.v., được mô tả trong `Thiết kế hình ảnh.md` và các mô tả tiếp theo không được xung đột với bối cảnh gốc hoặc bối cảnh đã được xác định của dự án; vật dụng phải thể hiện cảm giác vật lý tự nhiên phù hợp với hoàn cảnh nhân vật và địa điểm (ví dụ: vết xước, vết ố, vết nứt, phai màu), nhưng không được viết về các cảnh hiện đại thành những ngôi nhà cũ hoặc thiết bị lỗi thời mà không có cơ sở. |
### `CON`

| Số thứ tự | Cấp độ | Nội dung quy định |
|---|---|---|
| CON-01 | reviewed_invariant | Giữa hai cú hoặc hai cảnh nối nhau, điểm cuối của cú trước và điểm đầu của cú sau phải khớp về vị trí, hướng nhìn, vật đang cầm và môi trường. Nếu cố ý nhảy thời gian hoặc cắt gián đoạn, ghi rõ lý do. |
| CON-02 | reviewed_invariant | Giữ nhất quán những gì nhân vật biết, vết thương, vết bẩn, người giữ đạo cụ, trạng thái đóng/mở, thời tiết, ánh sáng và không gian. Mỗi thay đổi qua điểm cắt cần có căn cứ trong kịch bản. |
| CON-07 | reviewed_invariant | Mỗi khóa liên tục trong `Thiết kế hình ảnh.md` có mã `LOCK-*` duy nhất, phạm vi cú máy/mục ảnh và cụm từ cố định. Kiểm tra cấu trúc và mã tham chiếu bằng script. Người duyệt đối chiếu cụm từ trong prompt khung đầu và prompt video. Ảnh khung đầu hoặc tham chiếu chủ thể/trang phục đã khóa đúng chi tiết có thể thay mô tả lặp lại. Tham chiếu chỉ chi phối phong cách hoặc bố cục vẫn cần mô tả chi tiết đó. |
