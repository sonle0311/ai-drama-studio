# So sánh và phân công công việc

## Sử dụng cùng một thước

Khi so sánh theo chiều ngang, hãy sử dụng cùng một chiếc thước để đo và ghi rõ số liệu đến từ ước tính trên giấy hoặc kết quả đo thực tế (`measure`):

- Kịch bản và bản phác thảo của dự án này được tổng hợp và đối chiếu với số liệu đo thực tế (`Phân cảnh.md`) và ước tính thời lượng (`short-drama-write`), đồng thời thực hiện đối chiếu thủ công. Các đoạn phim đã hoàn thành do tự tạo và so sánh với các đoạn phim từ bên ngoài phải sử dụng `measure` để đo, đồng thời đảm bảo tính nhất quán của phụ đề và bản ghi chép.
- So sánh các tập đầu và các tập thường lệ với các tập tiếp theo; trước khi so sánh thời lượng của từng tập, hãy kiểm tra xem liệu hai bên đã hoàn thành các nút thắt cốt truyện tương ứng trong cùng một tập hay chưa.

## Bảng so sánh sự khác biệt

Trong mỗi hàng, ghi rõ các tiêu chí so sánh, kết quả đo đạc thực tế của kịch bản, tình hình hiện tại của dự án, đánh giá về bản chất (cần bổ sung / có vẻ như được thiết kế để người sáng tạo quyết định), các đề xuất điều chỉnh cụ thể và kỹ năng chịu trách nhiệm:

```markdown
| Tiêu chí | Kết quả đo thực tế | Tình hình hiện tại của dự án | Đánh giá | Gợi ý điều chỉnh | Kỹ năng chịu trách nhiệm |
|---|---|---|---|---|---|
| Thời lượng tập đầu | 8 trong 9 tập có tập đầu dài hơn 90 giây, tập kéo dài để thể hiện các lá bài quan trọng | Tập đầu chỉ dài 60 giây, các lá bài quan trọng xuất hiện ở tập 3 | Cần cải thiện | Mở rộng thời lượng tập đầu, hoặc đưa các lá bài quan trọng xuất hiện ở tập đầu | `short-drama-develop` |
| Bắt đầu tập tiếp theo | Trong 117 cặp tập liên tiếp, chỉ có 4 cặp lặp lại kết thúc tập trước | Mỗi tập bắt đầu lặp lại 4 giây kết thúc tập trước | Để nhà sáng tạo quyết định | Nền tảng phát trực tiếp có thể loại bỏ việc lặp lại ở đầu, và tiếp tục diễn xuất | `short-drama-develop` |
```

## Chuyển giao khoảng cách đến kỹ năng phù hợp

| Khoảng cách nằm ở đâu | Kỹ năng chịu trách nhiệm | Hành động điều chỉnh điển hình |
|---|---|---|
| Thời lượng tập (bao gồm mở rộng tập đầu), cách nhập cảnh, thời điểm xuất hiện các lá bài quan trọng, kết thúc tập, chuyển tiếp giữa các tập, mục tiêu nhịp độ | `short-drama-develop` | Xác định hoặc cập nhật mục tiêu nhịp độ của dự án, điều chỉnh dàn dựng và điểm nhập cảnh ở tập đầu |
| Mức độ thoại, tỷ lệ thời gian có âm thanh, tỷ lệ phần giọng đọc, thông tin quan trọng được diễn hay nói | `short-drama-write` | So sánh với kết quả đo `speech_share`, điều chỉnh tỷ lệ thoại và giọng đọc theo mục tiêu nhịp độ đã xác định |
| Thay đổi góc quay, nhịp độ khung hình, điều phối vị trí, chèn vật thể vào khung hình | `short-drama-storyboard` | Điều chỉnh phân cảnh và góc quay theo mục tiêu nhịp độ đã xác định |
| Hình ảnh bị lệch, điểm ghép nhiều khung hình không chính xác | `short-drama-video-prompts` | Điều chỉnh đoạn, phong cách hình ảnh và mô tả thời lượng theo hướng dẫn của mô hình video tương ứng |
| Danh sách nhân vật, bảng điều khiển hệ thống, vị trí và kiểu dáng của phụ đề | `short-drama-edit` | Đặt vào lớp chỉnh sửa hậu kỳ, không đưa vào hướng dẫn tạo video |
| Hình ảnh dọc/ngang, thói quen trên nền tảng, lựa chọn hình thức sản xuất | `short-drama` | Sử dụng `configure` để cập nhật cấu hình toàn bộ dự án |

## Lưu trữ vào báo cáo phân tích

Sắp xếp kết quả này vào `Dự án/Phân tích và so sánh.md`: Ghi lại các thông tin sau: so sánh với `REF-ID` (ranh giới về quyền riêng tư và bảo mật, tham khảo [Tiêu chuẩn giai đoạn](trach-nhiem-va-quy-tac.md) và `BRK-02`), hình thức sản xuất, kết quả kiểm tra, phương pháp có thể áp dụng, bảng so sánh kích thước, kỹ năng cần điều chỉnh, và sự khác biệt mà nhà sáng tạo đã xác định. Sau đó, nếu cần xem xét lại kịch bản hoặc phim hoàn chỉnh, hãy sử dụng [công cụ so sánh tương tự]() để ước tính lại hoặc chạy lại `measure` để so sánh các giá trị.
