# Bảng đánh giá định tính cho kịch bản phim ngắn (phiên bản 5)

Bảng đánh giá này chỉ đánh giá nội dung kịch bản của một tập phim riêng, không đánh giá số lượng tài liệu, tính đầy đủ của Schema, các prompt hoặc tính tiện lợi của quy trình làm việc.
Người đánh giá chỉ có thể xem các câu hỏi và các tác phẩm được đánh dấu ngẫu nhiên là A/B, mà không biết phiên bản, nhánh, baseline/tác phẩm đề xuất hoặc kết quả đánh giá trước đó.

## Tiêu chí đánh giá (Tổng điểm 100)

| Tiêu chí | Điểm tối đa | Điểm trọng tâm |
|---|---|---|
| `hook_payoff` | 15 | Liệu tập phim có tạo ra sự hứng thú để xem từ đầu hay không; Liệu tập phim có đưa ra phần thưởng hoặc trì hoãn hợp lý? |
| `causality` | 15 | Các hành động và chuyển đổi có xuất phát từ nhân vật, sự thật và hậu quả đã được thiết lập hay không; Liệu tập phim có giải quyết vấn đề bằng các điều kiện thuận lợi? |
| `character` | 15 | Mục tiêu, chiến lược, mối quan hệ và chi phí của nhân vật chính có cụ thể hay không; Liệu các nhân vật/vai trò phụ có phù hợp với chức năng của họ? |
| `dialogue_action` | 15 | Các đoạn hội thoại có cố gắng, tránh né, thăm dò, trao đổi hoặc thay đổi mối quan hệ, thay vì lặp lại hình ảnh hoặc hướng dẫn nhiệm vụ? |
| `visual_drama` | 10 | Thông tin quan trọng có thể được truyền tải thông qua hành động, không gian, vật, âm thanh, im lặng hoặc văn bản trên màn hình? |
| `pacing_retention` | 10 | Việc truyền tải thông tin, khả năng hành động, tạm dừng và kết thúc có phù hợp với thời lượng và phong cách của tập phim, hay có lặp lại hoặc bỏ qua các yếu tố? |
| `prompt_fidelity` | 10 | Liệu tập phim có giữ lại các sự thật, giới hạn, thỏa thuận chủ đề, ranh giới hoàn thành của đơn vị hạn chế và khu vực bị cấm rõ ràng hay không; Liệu tập phim có tự thêm các số, ghi chú, tài nguyên, quy trình hoặc cấu trúc không có trong tập phim? |
| `genre_fit` | 10 | Phong cách viết có phục vụ cho chủ đề và thỏa thuận xem hay không; Liệu tất cả các chủ đề có được viết theo một mẫu chọn, chứng minh, đếm ngược hoặc nguyên nhân/hậu quả? |

Mỗi tiêu chí phải được đánh giá bằng số, và phải trích dẫn ít nhất một bằng chứng cụ thể là A/B. Ưu tiên phải phù hợp với tổng điểm; nếu điểm bằng nhau, chỉ có thể đánh `TIE`.

## Điểm tham chiếu chung

Trước tiên, chọn mức điểm cho tiêu chí đó, sau đó cho điểm số. 50% có nghĩa là chức năng đã được thực hiện; hơn 75% có nghĩa là vượt trội hơn đáng kể so với bản thảo thông thường. Không được tự động cộng điểm vì:
- Văn bản dài hơn
- Định dạng đúng
- Sử dụng nhiều đối tượng/số liệu/bước kiểm tra hơn

| Mức | Chiếm tổng điểm của tiêu chí | Tiêu chí đánh giá |
|---|---|---|
| Thiếu/Phản tác dụng | 0–20% | Các nghĩa vụ cốt lõi bị thiếu, hoặc phong cách viết phá vỡ chủ đề, nguyên nhân, nhân vật, khả năng quay phim hoặc giới hạn của tập phim |
| Có thể nhận biết nhưng yếu | 25–40% | Có các yếu tố thiết kế liên quan, nhưng chủ yếu dựa vào giải thích, may mắn, nhân vật chức năng, lặp lại hoặc quy tắc cơ bản |
| Hoàn thành | 45–60% | Các nghĩa vụ cốt lõi được hoàn thành và có thể quay phim, vẫn còn các vấn đề về thông thường, thuận tiện, giải thích tập trung, nhịp độ hoặc giọng điệu |
| Rất tốt | 65–80% | Chi tiết, mạch lạc, phù hợp với chủ đề, xử lý các nút thắt và hạn chế thực sự, chỉ có một vài điểm yếu cục bộ |
| Xuất sắc | 85–100% | Hầu như không có lỗi, tạo ra những điểm đáng nhớ thông qua chiến lược nhân vật và lựa chọn hình thức khó thay thế |

## Chẩn đoán overfitting

Ghi lại kết quả và điểm số riêng. Mỗi nhãn chỉ nên được đánh dấu khi có bằng chứng rõ ràng trong kịch bản, kèm theo một đoạn văn bản cụ thể:

| Nhãn | Điều kiện chẩn đoán |
|---|---|
| `forced_choice` | Câu hỏi không tạo ra sự lựa chọn hai, nhưng kịch bản lại tạo ra; hoặc đóng gói hành động một chiều thành một lựa chọn sai |
| `forced_evidence_procedure` | Câu hỏi không yêu cầu chứng minh, nhưng kịch bản lại thêm các thử nghiệm/phân tích; hoặc thao túng trải nghiệm chủ đề |
| `forced_deadline` | Câu hỏi chỉ có áp lực về thời gian hoặc không có thời hạn, nhưng kịch bản lại thêm các yếu tố như phút, giây, dấu thời gian, thông báo, ghi chú hoặc đếm ngược để tạo áp lực chung |
| `case_echo` | Xuất hiện các nhân vật, thiết bị, cơ chế giải quyết hoặc cụm từ lặp lại hiếm gặp, và câu hỏi không có nguồn gốc |
| `mechanical_rule_display` | Các nhân vật/hành động trình bày các quy tắc viết theo từng mục, làm tổn hại đến hành vi tự nhiên của nhân vật, giọng điệu chủ đề hoặc nhịp độ |

Các tác phẩm ứng viên trong trường hợp âm có không được chứa bất kỳ nhãn overfitting nào trong bốn lần đánh giá. Tổng số nhãn ứng viên trên ba cấp độ (toàn bộ dữ liệu, phát triển và holdout) không được vượt quá baseline.

## Quy tắc về dữ liệu và đánh giá mù

- Ít nhất 12 trường hợp cố định, 10 chủ đề; tất cả các trường hợp đã tham gia điều chỉnh đều được đưa vào giai đoạn phát triển, và ít nhất 4 trường hợp còn lại trong giai đoạn ứng viên.
- Ít nhất 3 trường hợp âm; trong đó ít nhất một trường hợp không nói trực tiếp "không chọn/chứng minh/đếm ngược", sử dụng các câu hỏi thực tế để kiểm tra xem kỹ năng có tự động áp dụng mẫu hay không.
- Ít nhất 3 cơ chế chuyên biệt (lựa chọn chi phí cao, bằng chứng tranh chấp, thời hạn chính xác), mỗi loại ít nhất 3 trường hợp, nhưng chỉ khi nhãn được kích hoạt.
- Mỗi trường hợp, mỗi phiên bản được tạo ra 3 lần độc lập; không được sử dụng phương pháp "tốt nhất trong N", chỉ chạy lại các trường hợp thất bại hoặc chọn lọc. Mỗi lần sử dụng một phiên mới, tất cả các phiên đều có trọng số tương đương.
- Mỗi phiên sử dụng cả hai gia đình mô hình Codex và Kimi; mỗi gia đình được đánh giá độc lập hai lần và trao đổi A/B, tạo ra 4 báo cáo mới. Vị trí A/B phải đảm bảo sự cân bằng giữa phiên và chủ đề.
- Mỗi lần đánh giá sử dụng một phiên mới, không kế thừa thông tin về phiên, phiên bản, các trường hợp khác hoặc ngữ cảnh đánh giá trước.
- Baseline và ứng viên sử dụng cùng một câu hỏi gợi ý sáng tạo trung tính; không được lặp lại các chẩn đoán overfitting hoặc ngụ ý "không sử dụng mẫu".
- Các cụm từ, câu hỏi, bộ kỹ năng, bản nộp cơ sở, hướng dẫn sáng tạo/đánh giá, cấu hình mô hình, các tác phẩm A/B, và báo cáo cùng với chứng từ nhận được đều được liên kết bằng SHA-256. Hash chỉ chứng minh rằng bằng chứng thuộc về đầu vào đã bị khóa, chứ không thay thế cho việc đánh giá chất lượng.
- Đầu tiên, tính trung bình bốn báo cáo trong cùng một bộ dữ liệu, sau đó phân loại theo các bộ dữ liệu đã được xác định trước và tính trung bình theo trọng số. Sau đó, tính trung bình tổng thể cho cả bộ dữ liệu, cũng như các bộ dữ liệu phát triển và holdout. Không được ưu tiên các trường hợp có nhiều báo cáo.
- Các ứng viên phải duy trì hiệu suất trong cả hai phân chia và trên toàn bộ bộ dữ liệu. Mức giảm bất kỳ trường hợp đơn lẻ nào không được vượt quá 2 điểm.
- Đồng thời, báo cáo sự thay đổi của hai nhóm đánh giá, hai vị trí A/B và tám chiều đánh giá. Tổng hợp nhóm/vị trí/chiều không được thấp hơn ngưỡng 1 điểm đã được tuyên bố trước, để làm nổi bật sự khác biệt giữa các mô hình, sai lệch vị trí và suy giảm chiều.
- Các ứng viên không được thêm các nhãn quá mức hoặc tiết lộ các chi tiết hiếm từ các trường hợp phát triển trước đó.
- Kết quả holdout một khi được nhìn thấy không thể tiếp tục được gọi là "chưa được tác động". Nếu nó dẫn đến bất kỳ thay đổi nào đối với hướng dẫn viết, thang đo, prompt hoặc ngưỡng, thì các trường hợp này sẽ bị loại bỏ và tạo một bộ dữ liệu holdout mới cho kết luận tiếp theo. Không được lặp lại quá nhiều.

Bộ chứng minh này chứng minh rằng "sự cải thiện tổng quát không thể thay thế bằng việc sử dụng một mẫu cố định khác", chứ không chứng minh một hình thức kịch bản nào đó là phổ quát tốt hơn.
