# Trách nhiệm và quy tắc trong giai đoạn phát triển

## Ranh giới trách nhiệm

- **Giai đoạn này chịu trách nhiệm:** Điểm nhấn cốt lõi của toàn bộ kịch bản, xung đột cốt lõi và cơ chế phát triển, đường đi của nhân vật và cốt truyện chính, phác thảo tập theo yêu cầu; phạm vi thông tin, mục tiêu, mối quan hệ và trạng thái chuyển giao của nhân vật trong mỗi tập; lựa chọn và cách tiếp cận nội dung từ nguyên tác.
- **Giai đoạn này tiếp tục sử dụng:** Hướng dẫn và tiêu chí sáng tạo đã được xác định, vị trí và kỳ vọng của khán giả.
- **Giai đoạn này không vượt quá:** Không viết chi tiết từng cảnh, không chỉ định các trường tham số mô hình, không quyết định cách diễn một cảnh cụ thể trong kịch bản; khi các tập phim gặp khó khăn trong cấu trúc tập, các tập phim sẽ quay lại giai đoạn này để cập nhật theo phương pháp [tái cấu trúc, hợp nhất và ngoại hóa cảnh](nghe-chuyen-the.md).

## Giai đoạn sản xuất cần gì

Hướng dẫn trực quan và hình thức sản xuất đã được xác định bởi người sáng tạo sẽ được chuyển đến cấp dự án (thuộc `craft_default`, không thay đổi danh tính nhân vật, bố cục không gian, sở hữu vật dụng và cách xử lý văn bản trong cảnh). Giai đoạn này không tải hướng dẫn sản xuất, chỉ tập trung vào việc ghi rõ bốn điều trong báo cáo khởi động dựa trên hình thức đã chọn:

- **Hiệu quả của cảnh:** Phong cách hoặc hình thức quay này có thể giúp khán giả hiểu và cảm nhận điều gì (không sử dụng các cụm từ chung chung như "cao cấp", "cảm giác điện ảnh").
- **Phân bổ hành động:** Những cảnh nào cần các hành động liên tục và hoàn chỉnh, những cảnh nào có thể đạt được hiệu quả thông qua tư thế tĩnh, chuyển động nhỏ, sai lệch ống kính hoặc cắt ghép, từ đó kiểm soát quy mô cảnh.
- **Những khó khăn cần kiểm tra:** Những cảnh nào chưa rõ ràng và cần phải thử nghiệm trước.
- **Điểm khởi đầu nhịp điệu:** Mục tiêu nhịp điệu của dự án này bắt nguồn từ giá trị mặc định nào (xem [Kiến trúc tập phim và thiết kế nhịp điệu](cau-truc-tung-tap.md)).

## Quy tắc của giai đoạn này
Bảng dưới đây chỉ liệt kê các biến không đổi (`structural_invariant` và `reviewed_invariant`) liên quan đến việc chặn các yếu tố. Các phương pháp sáng tạo khác, bao gồm dự đoán các điểm chính, phát triển nhân vật, phân chia tập theo nhịp điệu, tiết lộ và đảo ngược, các "móc" đa chủ đề, bảng quy tắc khái niệm cao, chỉnh sửa và cắt tập theo nhiều phần, v.v. (`craft_default` / `taste_option`) có thể tìm thấy trong [phat-trien-truyen-va-nhan-vat.md](phat-trien-truyen-va-nhan-vat.md), [cau-truc-tung-tap.md](cau-truc-tung-tap.md), [nghe-chuyen-the.md](nghe-chuyen-the.md), [the-loai-va-diem-thu-hut.md](the-loai-va-diem-thu-hut.md) và [tiep-nhan-nhieu-tap.md](tiep-nhan-nhieu-tap.md).

### `STY`

| Số | Cấp độ | Nội dung quy tắc |
|---|---|---|
| STY-03 | reviewed_invariant | Mỗi cảnh hoặc tập phải làm tăng sự xung đột, đồng thời thay đổi tình huống một cách thực tế, không chỉ lặp lại một vấn đề đã biết. |
| STY-05 | reviewed_invariant | Việc tiếp nối giữa các tập, đặt và sử dụng lại manh mối phải hướng đến các thông tin đã biết, các yếu tố chưa xác định phải được nêu rõ. |
| STY-07 | reviewed_invariant | Trong quá trình chỉnh sửa, việc hợp nhất, thay đổi cách thể hiện, nén, sắp xếp lại hoặc thêm mới phải bảo toàn vị thế và cách hành xử của nhân vật chính trong tác phẩm gốc, mối quan hệ cốt lõi và mạch truyện chính, đồng thời không xung đột với các sự kiện trong tác phẩm gốc (ngoại trừ những thay đổi đã được xác nhận bởi người sáng tạo); nếu đề xuất thay đổi vị thế hoặc mối quan hệ của nhân vật, cần nêu rõ điểm thay đổi và yêu cầu người sáng tạo xác nhận. Khi hợp nhất nhân vật hoặc cảnh, cần bảo toàn vai trò, sự khác biệt thông tin, vị trí quan hệ và mối liên hệ nhân quả đã có. |
| STY-09 | reviewed_invariant | Việc tiết lộ và đảo ngược phải xuất phát từ các sự kiện đã được đào bới trước đó, thực sự làm thay đổi kế hoạch ban đầu, viết lại nhận thức cũ, thay đổi mối quan hệ hoặc buộc đưa ra quyết định có giá trị cao. |
| STY-18 | structural_invariant | Khi nhập kịch bản cho nhiều tập, cần đọc theo chỉ số byte chính xác theo từng tập và sử dụng `verify` để kiểm tra tổng độ dài, tính hợp lệ của khoảng, thứ tự tăng dần của tập và mối tương ứng giữa hàng/byte (hỗ trợ bắt đầu từ tập không phải tập đầu tiên hoặc bỏ qua tập); bản gốc phải được tái tạo chỉ mục nếu có thay đổi. `merge` cho phép ghi đè và cập nhật các bản ghi tập đã có bằng dữ liệu mới từ `episode_id`, đồng thời duy trì các số tập hợp hợp lệ, đồng thời nghiêm cấm ghi trong vòng lặp hiện tại các số tập không thuộc tập hợp được khai báo trong chỉ mục hiện tại. |
| STY-23 | reviewed_invariant | Các thông tin quan trọng trong bản dựng cần được ghi rõ là yếu tố cốt lõi của tác phẩm gốc, và phải được thể hiện trong hình ảnh cụ thể trong vòng lặp hiện tại hoặc được chỉ rõ sẽ được trình bày trong tập nào. Các chi tiết chỉ có ý nghĩa khi có sự tương phản giữa trước và sau phải được giải thích rõ ràng cả hai phía; thế giới quan có thể được giải thích trong tập đầu tiên khi nó ảnh hưởng đến quyết định của nhân vật. |
| STY-29 | reviewed_invariant | Việc thay đổi và sắp xếp lại theo `move_earlier` hoặc `cold_open` phải giải thích rõ ràng, tập nào là nền tảng cần bổ sung (hoặc khán giả hiểu được dòng thời gian như thế nào), và vị trí ban đầu cần được điều chỉnh như thế nào để tránh tình huống cao trào bị đẩy lên trước dẫn đến sự gián đoạn nguyên nhân kết quả. |
