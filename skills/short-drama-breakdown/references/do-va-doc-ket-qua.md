# Đo đạc và xem

## Lấy mẫu

Dựa trên các tiêu chí tập trung, chọn bộ phim mẫu (giữ nguyên phương pháp lấy mẫu khi so sánh nhiều bộ phim, lấy cặp tập phim gần nhau ở giữa và cuối để làm rõ sự liên kết giữa các tập):

- **Lấy toàn bộ tập đầu tiên** (khuyến nghị từ tập 1 đến tập 12): Để xem rõ vấn đề chính của tập đầu tiên, cách chỉnh sửa trong vài tập đầu và nhịp độ phát triển trước khi tập có nội dung đặc biệt;
- **Lấy cặp tập phim gần nhau** (ví dụ, lấy một cặp tập phim mỗi 20 tập): Để xem liệu tập phim thông thường có trở thành một khoảng thời gian cố định hay không, nhịp độ ở giữa có bị chậm hoặc kéo dài hay không;
- **Lấy 2-3 tập cuối:** Để xem cao trào và cách kết thúc.

Nếu có nhiều phiên bản khác nhau của cùng một cốt truyện từ nguyên tác (ví dụ, đổi tên, quay lại, hoặc thay đổi phong cách), hãy coi chúng là một câu chuyện duy nhất. Trong báo cáo phân tích, hãy ghi rõ "Có bao nhiêu bộ phim hoàn chỉnh, thuộc về các câu chuyện độc lập", và khi thống kê tần suất xuất hiện của các kỹ thuật có thể học hỏi, hãy tính theo số lượng câu chuyện độc lập để tránh việc một kịch bản được sử dụng nhiều lần.
## Nguồn gốc của phụ đề và bản ghi âm

Không sử dụng bản kịch bản để chuyển đổi văn bản thành giọng nói. Thay vào đó, chọn từ các nguồn sau theo thứ tự:

1. Các tệp phụ đề được cung cấp trực tiếp bởi nền tảng hoặc nhà sáng tạo (ví dụ: SRT, WebVTT);
2. Các tệp phân đoạn có dấu thời gian được xuất ra từ công cụ nhận dạng giọng nói (dạng JSON, mỗi đoạn chứa `start`, `end`, `text`), hoặc sau khi quét và đối chiếu với bản `subtitles`, `text`, `*.subtitles.json`;
3. Nếu không có thông tin nào ở trên, hãy bắt đầu bằng cách đo độ dài và khoảng cách giữa các cảnh quay. Để trống tỷ lệ âm thanh, tốc độ nói và thời gian của câu đầu tiên. Không nên ước tính dựa trên cảm giác (Khi cần trích xuất lời thoại và đường thời gian từ bản ghi âm, hãy tham khảo [Tái tạo toàn bộ hoặc nhiều tập](phuc-dung-phim.md)).

## Chạy kịch bản đo
"Phân tích toàn bộ mặc định chỉ chạy `measure` (phiên bản nhỏ), cùng với `transcript` và `profile`. Khi phân tích nhiều tập, nó sẽ chạy liên tục mà không cần dừng lại giữa các tập để hỏi thêm; chỉ chạy `shots` (cắt từng cảnh) cho các tập hoặc đoạn quan trọng được chỉ định bởi người sáng tạo:
- `measure`: Tạo ra các khung hình đại diện với thông tin `*.measure.json` (bao gồm khung hình cuối với ngưỡng thấp và điểm cắt tiềm năng `tail_candidate_cuts`) và ảnh chụp nhỏ với nhãn thời gian cho từng cảnh (`*.sheet.jpg`). (Đối với mỗi cảnh, chọn khung hình ở giữa; khi cảnh đầu và cảnh cuối dài, thêm khung hình mở đầu `OPEN` và khung hình kết thúc `END`; khi có nhiều tập phim, có thể thêm ảnh chụp `--no-sheet` để bỏ qua). Kết quả đo được lưu trữ trong thư mục `đầu vào/so sánh/<REF-ID>/measure`.
- `profile`: Sắp xếp và ghép các tập theo số tập trong tên tệp (ví dụ: `E001`, `EP01`, `Số1tập`), tách các tập mở đầu (ví dụ: `--opening`, mặc định là 3 tập đầu) và các tập thường lệ, sau đó thống kê sự khác biệt về thời lượng, phân bố khung hình và nhịp điệu của đối thoại sau khi chuyển đổi.

Sau khi có bản dựng hình từ các khung hình đại diện và bản ghi âm đã được chuyển thành văn bản, hãy so sánh các tập mở đầu với các tập trung giữa [phân tích theo chiều sâu](cac-mat-can-phan-tich.md) và ghi lại kết quả quan sát.

## Những "bẫy" dễ mắc khi chỉ nhìn vào số liệu thống kê

| Tiêu chí thống kê | Dễ bỏ sót điều gì khi chỉ nhìn vào số liệu | Cách xác minh và bổ sung |
|---|---|---|
| Thời gian chuyển | Nhận diện sai khi mô hình nhận diện âm nhạc hoặc tiếng ồn ở cuối phim thành các câu văn dài hơn thời lượng phim, hoặc nhầm lẫn các dòng văn vô thời gian | `transcript` tự động bỏ qua các đoạn văn bị đảo ngược/vô thời gian và cảnh báo về các đoạn văn quá dài, `profile` chỉ thống kê các đoạn văn trong giới hạn thời lượng phim |
| Điểm cắt và độ dài khung hình | Giá trị ngưỡng mặc định có thể bỏ sót các hiệu ứng chuyển cảnh chậm, hoặc nhầm lẫn các cảnh quay nhanh, các cảnh nổ trên toàn màn hình thành các cảnh cắt thẳng | So sánh với bản dựng hình từ các khung hình đại diện, đặc biệt là các tập có cảnh hành động hoặc hiệu ứng đặc biệt; điều chỉnh `--scene-threshold` và chạy lại nếu có nhiều sai sót, ghi chú về giá trị ngưỡng |
| Tỷ lệ âm thanh và tốc độ nói | Bản ghi thường không phân biệt đối thoại giữa các nhân vật, bình luận và âm thanh hệ thống, đôi khi tính cả lời bài hát | Đọc bản ghi và đánh dấu các bình luận và âm thanh hệ thống, tính riêng tỷ lệ bình luận |
| Thời điểm bắt đầu câu | Sử dụng hiệu ứng âm thanh hoặc hình ảnh mạnh ở đầu có thể khiến câu đầu tiên bị trễ; nếu kịch bản giấy không có phân cảnh, khó thể hiện chính xác thời điểm bắt đầu của bình luận trên khung hình đầu tiên | So sánh với bản dựng hình, ghi lại khung hình đầu tiên và thời điểm bắt đầu thực tế |
| Thời gian trống sau câu cuối và lặp lại giữa các tập | Thời gian trống sau câu cuối có thể là sự im lặng hoặc kết thúc phim; việc lặp lại phần cuối của tập trước (bao gồm cả việc diễn lại bằng hình ảnh hoặc thay đổi lời thoại) không thể xác định chỉ bằng thời lượng và số liệu văn bản | Kiểm tra thủ công 2-3 cặp tập liên tiếp, so sánh với bản dựng hình và bản ghi âm |
