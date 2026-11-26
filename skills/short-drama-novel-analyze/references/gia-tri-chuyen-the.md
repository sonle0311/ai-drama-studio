# Giá trị chỉnh sửa và ứng cử viên tập

Tài liệu này bao gồm S3 (`story-units.md`, `rhythm-and-emotion.md`) và S5 (`gia-tri-chuyen-the.md`, `episode-candidates.jsonl`): Trước tiên, hãy tóm tắt các chương trong phạm vi mục tiêu thành các đơn vị cốt truyện liên kết theo nguyên nhân và kết quả, sau đó kết hợp với hình thức sản xuất mục tiêu để đưa ra các lựa chọn chỉnh sửa và ứng cử viên tập. Khi phân tích theo phạm vi chương được chỉ định (ví dụ: 100 chương hoặc mùa đầu tiên), mỗi tài liệu phải làm nổi bật số chương bắt đầu và kết thúc được bao gồm trong phiên bản đó (`sequence`).

## Khung câu chuyện và đơn vị cốt truyện

### 1. Xác định khung câu chuyện

Xem xét tóm tắt của từng chương trong phạm vi mục tiêu, và nêu rõ cấu trúc chính ở `story-units.md` (nếu không thể xác định được khung câu chuyện, hãy ghi rõ "Cấu trúc câu chuyện không rõ ràng" và lý do, không cố định, cũng không cần phải thỏa hiệp với kết quả ban đầu):

| Khung | Cơ sở chia nhỏ | Hướng dẫn cho tập ngắn |
|---|---|---|
| Dòng tiến | Bước nhảy cấp hoặc giai đoạn bản đồ | Các bước đột phá hoặc thay đổi bản đồ tự nhiên phù hợp để phân chia thành các tập |
| Dòng trả thù | Mục tiêu trả thù hoặc giai đoạn phản công | Mỗi khi đánh bại một đối thủ, hãy thực hiện một phần thưởng |
| Kịch bản đơn | Một vụ án độc lập hoặc câu chuyện hoàn chỉnh | Cấu trúc tập ngắn phù hợp nhất để kể một câu chuyện trong vài tập |
| Đan xen nhiều tuyến | Chia các tuyến nhân vật, đánh dấu các điểm giao nhau | Giao diện dọc dễ gây ấn tượng, cần thu hẹp góc nhìn khi sắp xếp tập |
| Biến đổi | Các sự kiện quan trọng thay đổi tính cách nhân vật | Sự thay đổi trong tâm trạng phải được thể hiện thông qua các hành động và hậu quả cụ thể bên ngoài |

### 2. Chia nhỏ đơn vị cốt truyện

Một đơn vị cốt truyện phù hợp phải có mục tiêu rõ ràng, trở ngại cụ thể hoặc đối thủ, các nhân vật chính, và một chuỗi hoàn chỉnh (từ chuẩn bị - đối đầu - kết thúc) (không trộn lẫn các chương ngắn lẻ vào các đơn vị liền kề, không chia nhỏ các chủ đề rộng lớn thành hàng trăm chương vô nghĩa). Mỗi đơn vị phải ghi lại sáu yếu tố: **Tiêu đề** (dưới 15 từ), **Phạm vi chương** (chỉ mục từ `sequence`), **Tình huống mở đầu**, **Xung đột chính**, **Hậu quả**, **Tình huống kết thúc**. Các tình huống của các đơn vị liền kề phải liên kết theo nguyên nhân và kết quả; các đoạn phụ hoặc manh mối không thuộc bất kỳ xung đột chính nào, hãy liệt kê theo số chương ở cuối `story-units.md` để tham khảo, không cố gắng ép buộc các đơn vị không liên quan, cũng không dựa vào tỷ lệ bao phủ cố định để phân loại.

## Bảng điểm khoái cảm

Trong `rhythm-and-emotion.md`, hãy làm nổi bật chuỗi các yếu tố thúc đẩy, điểm bùng nổ cảm xúc, và các đoạn chuyển đổi ổn định (các đoạn dài không có sự thay đổi rõ ràng, hãy ghi rõ cách tác giả giữ chân khán giả, để giúp sắp xếp tập), và sắp xếp các điểm cao điểm trong phạm vi mục tiêu theo thứ tự dựa trên mức độ hấp dẫn (`craft_default`, chỉ sắp xếp theo thứ tự tương đối, không sử dụng điểm số):

| Cột | Viết gì |
|---|---|
| `PAY-<N>` | Mã định danh cố định, để tham khảo khi chọn tập |
| Vị trí | Số chương (`sequence`) và số cảnh |
| Loại | Đánh gục, kỳ quan, đảo ngược, tiết lộ danh tính, nhận thưởng, bộc phát khủng hoảng, phá băng mối quan hệ, định hình cảm xúc, sự tương phản hài hước |
| Người tạo điều kiện và điểm nhấn | Ai tạo điều kiện (nhân vật chính, nhân vật phản diện hoặc nhóm khán giả thay đổi lời/hỗ trợ) và điểm nhấn rơi vào ai |
| Tiềm năng mở đầu và phụ thuộc | Liệu có thể đồng thời thiết lập nhân vật chính, khủng hoảng và mục tiêu (có thể dùng làm tập hoặc mở đầu lạnh)? Khán giả cần biết trước những tình tiết trước đó |

## Giữ nguyên giọng văn và điểm nhấn của nguyên tác

Ở cuối `rhythm-and-emotion.md`, hãy tạo một đoạn tóm tắt ngắn gọn các điểm nhấn và giọng văn của các chương này (`craft_default`), tuân thủ nghiêm ngặt `NVA-04`, không sao chép toàn bộ đoạn văn bản, chỉ trích xuất các từ khóa ngắn nhất và kèm theo số chương và số dòng, để các chương `short-drama-develop` và `short-drama-write` có thể tiếp tục làm việc mà không chỉ nhìn thấy tóm tắt cốt truyện sau khi đã chỉnh sửa:

- **Giọng nói của nhân vật chính:** Trích xuất giọng nói sắc bén và trực tiếp của nhân vật chính, nhân vật phản diện chính và các nhân vật phụ thường xuyên (ví dụ, nhân vật chính thích sử dụng lời nói sắc bén để phản công hay nhẹ nhàng ẩn chứa, nhân vật phản diện thích dùng lời nói trực tiếp để gây khó khăn hay ẩn ý);
- **Nhịp điệu và sự hài hước:** Làm nổi bật nhịp điệu đặc trưng của nguyên tác (ví dụ, đoạn ngắn cắt ngang, sự đối xứng hài hước, sự im lặng xen kẽ với lời thoại), tránh việc hợp nhất thành câu dài;
- **Phản hồi và kết nối các tình huống hài hước:** Liệt kê các "vị trí tạo tiền đề" (số chương/số dòng) và "vị trí thu hồi" (số chương/số dòng) cho các tình huống hài hước, đồng thời ghi rõ cần giữ hoặc loại bỏ theo cặp khi chỉnh sửa, không được để lại những tình huống hài hước không có kết quả.

## Ba loại đánh giá

Trong `gia-tri-chuyen-the.md`, đánh giá tổng thể về con đường chuyển đổi hình ảnh và âm thanh theo **đơn vị cốt truyện** (tham khảo S2 [Phương thức ghi chép](trich-xuat-chuong.md#ghi-chú) và **căn cứ vào hình thức sản xuất mục tiêu để đưa ra quyết định**):

| Đánh giá | Ý nghĩa | Xử lý tiếp theo |
|---|---|---|
| `screen_ready` (Có thể quay trực tiếp) | Trong hình thức sản xuất mục tiêu, có thể sử dụng hành động, biểu cảm, đối thoại hoặc bố cục hình ảnh để thực hiện | Vào danh sách ứng viên tập |
| `needs_carrier` (Cần thay đổi phương pháp biểu diễn) | Mâu thuẫn kịch tính vẫn còn, nhưng trong hình thức sản xuất mục tiêu, cốt truyện sẽ trở nên nhàm chán hoặc sai lệch | Ghi rõ các thay đổi cụ thể về hình ảnh, vật chứng hoặc âm thanh; nếu không có cách nào thực hiện, hãy loại bỏ |
| `prose_only` (Chỉ bằng văn bản) | Hiệu quả chỉ dựa vào cách kể chuyện bằng văn bản hoặc suy luận trừu tượng, việc quay cảnh sẽ không hiệu quả | Làm rõ nội dung cần loại bỏ và các phương án thay thế |

### Kết hợp hình thức biểu diễn theo hình thức sản xuất mục tiêu
Nếu kịch bản có nhiều đối thoại hoặc tập trung vào miêu tả tâm lý, việc điều chỉnh cao độ rủi ro, nhưng cách điều chỉnh sẽ khác nhau tùy thuộc vào hình thức sản xuất mục tiêu:

| Cách viết trong nguyên tác (phương án) | Sự khác biệt về hình thức sản xuất mục tiêu và cách điều chỉnh hiệu quả |
|---|---|
| Nhân vật suy nghĩ về việc tìm ra lỗ hổng trong kế toán của đối phương (miêu tả tâm lý) | **Phim thực tế / 3D:** Thay đổi bằng cách dừng lại, tập trung vào chỗ bị thiếu chữ trên giấy tờ và hỏi ngay lập tức về sự khác biệt thời gian, khiến lỗ hổng xuất hiện trong hành động dừng lại, cận cảnh vật chứng và biểu cảm của đối phương (`needs_carrier`).<br>**Hoạt hình 2D / Phiên bản Q:** Có thể giữ nguyên cận cảnh tĩnh với lời thoại nhanh và miêu tả tâm lý (`[OS]`) và làm nổi bật lỗ hổng bằng khung, không cần phải xóa bỏ những lời nói (`screen_ready`). |
| Sự tương phản giữa vẻ ngoài ngoan ngoãn và lời nói thô lỗ + nhiều đoạn mô tả chi tiết về nguồn gốc (miêu tả tâm lý + giải thích) | Loại bỏ những đoạn mô tả chi tiết; giữ lại những hành động cơ thể vụng về trên màn hình, thêm một câu thoại ngắn gọn và tương phản (`[VO]`), tạo hiệu ứng hài hước thông qua sự khác biệt giữa âm thanh và hình ảnh (`needs_carrier`). |
| Sử dụng lời kể để che giấu danh tính hoặc ngoại hình của nhân vật, tạo ra sự hiểu lầm trong toàn bộ kịch bản (chiêu trò bằng văn bản) | Nhân vật xuất hiện trên màn hình sẽ làm rõ ngoại hình, phương pháp "mánh khóe" bằng văn bản không hiệu quả trong bất kỳ hình thức sản xuất nào, nên loại bỏ trực tiếp (`prose_only`) và thay thế bằng sự bí ẩn. |
Đối với mọi đơn vị thuộc `needs_carrier`, cần ghi rõ **nguyên văn**, **cách chỉnh sửa cụ thể theo mục tiêu**, **vai trò kịch tính được bảo toàn** và **mức độ giảm sút**; đồng thời, cần đánh giá mức độ phức tạp của từng cảnh và gắn nhãn chủ đề, để `short-drama-develop` có thể sắp xếp thứ tự công việc một cách hiệu quả.

## Đề xuất phân chia tập

Chia theo **phân bố điểm nhấn, tiến trình của từng tập và bí ẩn ở cuối tập** (`NVA-10`), không chia theo chương hoặc số lượng từ: hợp nhất các chương chuyển đổi mượt mà hoặc đánh dấu các chương có thể xóa, các chương có hai điểm nhấn lớn có thể chia thành hai tập, các cảnh kịch tính quan trọng ở cuối tập có thể được đề xuất làm mở đầu lạnh trước trong bản tóm tắt.

Mỗi tập cần trả lời rõ bốn điều: **mở đầu với tình huống đã biết**, **tiến triển hoặc điểm nhấn của tập**, **quyết định hoặc bí ẩn ở cuối tập**, **thực tế cần được tiếp nối trong tập tiếp theo**. Kết quả cần được ghi vào `episode-candidates.jsonl`, mỗi dòng là một bản ghi JSON nhẹ (chứa `candidate_id`, `chapter_range`, `story_units`, `screen_judgement`, `payoffs`, `entering_knowledge`, `promise_paid`, `exit_pressure`, `inherited_facts`, `needs_carrier`, và `carrier_change` khi cần thiết, không cần sử dụng các trường mẫu phức tạp với hơn mười lớp).

## Kiểm tra trước khi chuyển giao giai đoạn phát triển
- Các đoạn `screen_ready` và `needs_carrier` trong phạm vi mục tiêu của lô này đã được đưa vào danh sách ứng cử viên phân tập hoặc giải thích lý do loại bỏ;
- Mức độ, số tiền, chương xuất hiện và lời thoại có thể được kiểm tra lại đến bản phác thảo hoặc dòng văn bản gốc, nếu không có thông tin, ghi rõ "Không có trong bản gốc";
- Phạm vi chương, đoạn bị loại bỏ (`prose_only`), bỏ qua chương và rủi ro chỉnh sửa chính đã được ghi rõ trong `gia-tri-chuyen-the.md`, và được chuyển giao cho `short-drama-develop` để thực hiện. Các quyết định về điểm bắt đầu của tập 1, tuyến truyện cần giữ, và kết thúc dự kiến đều do nhà sáng tạo quyết định. Báo cáo phân tích chỉ đưa ra các ưu nhược điểm, không thay thế quyết định của nhà sáng tạo hoặc khóa các bước trong quy trình (`taste_option`).
