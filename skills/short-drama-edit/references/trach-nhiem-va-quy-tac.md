# Trách nhiệm và quy tắc trong giai đoạn dựng phim

Giai đoạn này chỉ chịu trách nhiệm duy trì và xuất bản các bản dựng hoàn chỉnh từ `Tập phim/<EP>/Danh sách dựng.md` (tiêu chuẩn và mục `CUT-...`) và `Tập phim/<EP>/Kết quả sản xuất/Phim hoàn chỉnh/`, đồng thời không được chỉnh sửa ngược lại các tài liệu đã hoàn chỉnh như "kịch bản.md", "thiết kế hình ảnh.md", "phân cảnh.md" hoặc "câu hướng.md".

Bảng dưới đây chỉ liệt kê các quy tắc không thay đổi (`structural_invariant` và `reviewed_invariant`); kinh nghiệm thực tế về việc xử lý đối thoại, cắt cảnh L/J, điểm cắt cảnh hành động, tự động nối cảnh, sai lệch âm thanh, phong cách dựng phim và lựa chọn nhịp điệu (`craft_default` / `taste_option`) có thể tham khảo tại [Hướng dẫn thực tế dựng phim ngắn](huong-dan-dung-phim.md).

## Quy tắc trong giai đoạn này

### `EDT`

| Số | Phân loại | Giải thích quy tắc |
|---|---|---|
| EDT-01 | structural_invariant | Mỗi mục `CUT-...` phải được liên kết với một mục nguồn tồn tại và một tệp phương tiện có thể đọc được: đoạn video tương ứng với `MOTION-...` hoặc `GROUP-...`, đoạn tĩnh tương ứng với `SHOT-...` hoặc `IMG-...`. Các đoạn dựng phim không có tài liệu tương ứng không được ghi vào danh sách dựng phim. |
| EDT-02 | structural_invariant | `Điểm vào`, `Điểm ra` và `Thời lượng` phải nhất quán (`Điểm ra - Điểm vào == Thời lượng`) và phải là số không âm. Thời lượng đoạn video trong `Điểm ra` không được vượt quá thời lượng thực tế của tài liệu; đoạn tĩnh bắt đầu từ `0`, `Điểm ra` tương đương với `Thời lượng`, giới hạn tối thiểu là `2` khung (khoảng `0.08s`), các đoạn tĩnh ngắn hơn `0.50s` sẽ được đánh dấu để xem xét lại. |
| EDT-03 | reviewed_invariant | Trong giai đoạn dựng phim, có thể thực hiện các thao tác chỉnh sửa như cắt ngắn, sắp xếp lại, thử nghiệm cục bộ hoặc thêm phụ đề, nhưng không được chỉnh sửa ngược lại các tài liệu đã hoàn chỉnh như "kịch bản.md", "phân cảnh.md", "câu hướng.md"; nếu cần phải sửa đổi kịch bản, văn bản thoại hoặc quay lại cảnh mới, hãy trả lại cho giai đoạn nguồn để sửa đổi. |
| EDT-04 | reviewed_invariant | Tất cả các câu thoại trong bản dựng phải có âm thanh rõ ràng và dễ nghe. Nếu âm thanh mạch lạc và cốt truyện rõ ràng, cảnh có thể được cắt trong đoạn thoại; các mục `Lồng tiếng` độc lập có thể tiếp tục qua điểm cắt, giọng nói gốc của video cần được xử lý trước bằng công cụ bên ngoài khi cần loại bỏ tiếng người. |
| EDT-05 | structural_invariant | Khi bật phụ đề, tất cả các đoạn thoại còn lại trong bản phim phải được sao chép từ "kịch bản.md" một cách chính xác, bao gồm cả dấu câu. Trong giai đoạn dựng, dấu câu có thể được chuyển đổi theo quy tắc hiển thị trên màn hình; việc chuyển đổi giọng nói chỉ dùng để xác định thời điểm bắt đầu và kết thúc phát âm, không được thay đổi nội dung gốc trong kịch bản. |
| EDT-06 | structural_invariant | Khi sử dụng hai đoạn cắt từ cùng một đoạn video, khoảng thời gian của nguồn video phải không trùng lặp; nếu cần phải lặp lại hoặc nhấn mạnh, cần ghi rõ trong đoạn cắt: "- Lặp lại: <Lý do kể chuyện>" để làm rõ; hình ảnh tĩnh có thể được sử dụng lại trong nhiều đoạn. |
| EDT-07 | reviewed_invariant | Điểm vào và điểm ra của mỗi đoạn phải nằm trong khoảng thời gian của nguồn video, `Lý do lựa chọn` cần ghi rõ hành động, biểu cảm hoặc thay đổi cảnh mà người xem có thể thấy tại các điểm vào và ra; không được chỉ đưa ra những lời lẽ chung chung như "để tạo nhịp điệu". |
| EDT-10 | reviewed_invariant | Kiểm tra xem âm thanh và nhạc có bất kỳ sự thay đổi đột ngột nào trước và sau điểm cắt hay không, điều chỉnh nếu cần; trình render tích hợp sẽ không thực hiện các hướng dẫn trộn âm được ghi trong ghi chú bằng ngôn ngữ tự nhiên. |
| EDT-11 | reviewed_invariant | Khi giao hàng, tất cả các cảnh chưa được dựng phải được ghi rõ lý do (ví dụ: thiếu file, chất lượng không phù hợp hoặc lựa chọn kể chuyện); khi sử dụng `--partial` để thử nghiệm, các cảnh chưa được đưa vào sẽ được ghi nhận và không ngăn chặn quá trình render. |
| EDT-16 | reviewed_invariant | Đối với các cảnh liên tiếp trong cùng một cảnh, dưới cùng một điều kiện ánh sáng, cần kiểm tra sự khác biệt về màu sắc giữa màu da nhân vật, quần áo giống nhau hoặc tường trắng, ghi lại thông số điều chỉnh màu sau đó và xem lại; không cần phải cố gắng làm cho ánh sáng hoặc nhiệt độ thay đổi nhất quán với cốt truyện. |
| EDT-17 | reviewed_invariant | Sau khi tạo lại tài liệu, cần kiểm tra lại khoảng thời gian phát âm và cập nhật thời gian của phụ đề và hình ảnh trước khi giao hàng; nếu thời điểm chỉnh sửa tài liệu sau thời điểm ghi trong bản dựng, sẽ được hiển thị làm cảnh báo, nhưng không ngăn chặn quá trình render. |
