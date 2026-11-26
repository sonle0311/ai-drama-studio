# Bảng kiểm tra nội dung và kịch bản

Phân loại theo mục đích: Bảng so sánh nội dung và kịch bản, và các vấn đề liên quan đến nhập cảnh nhiều tập (gửi đến `short-drama-develop`); Vấn đề liên quan đến tập đơn ("Kịch bản.md") gửi đến `short-drama-write`.

## 1. Kiểm tra mức độ phát triển và chỉnh sửa (đường dẫn → `short-drama-develop`)

- **Tiến triển và nguyên nhân:** Sự xung đột cần dẫn đến những thay đổi thực tế trong tình huống, không lặp lại các đoạn hội thoại hoặc diễn xuất một cách vô nghĩa (gửi đến `STY-03 · reviewed_invariant`); Các tập liên kết và những gợi ý cần tham chiếu đến các ghi chú đã biết, các mục chưa xác định (gửi đến `STY-05 · reviewed_invariant`); Những bí mật và sự đảo ngược phải được đưa ra một cách hợp lý từ các sự kiện trước đó, thực sự thay đổi tình hình, nhận thức hoặc mối quan hệ (gửi đến `STY-09 · reviewed_invariant`).
- **Giữ nguyên bản và kết nối trong quá trình chỉnh sửa:** Duy trì vị thế, cách hành xử và mối quan hệ cốt lõi của nhân vật gốc, đồng thời bảo toàn tác dụng và sự khác biệt thông tin của kịch bản (gửi đến `STY-07 · reviewed_invariant`, nếu vi phạm, hãy sử dụng `REV-03` để liệt kê nguyên bản và chỉnh sửa); Báo cáo dự án phải đảm bảo rằng các sự kiện đã được thực hiện trong giai đoạn này hoặc chỉ rõ tập tiếp theo (gửi đến `STY-23 · reviewed_invariant`); Việc sắp xếp lại (gửi đến `move_earlier` / `cold_open`) cần bổ sung các yếu tố nền hoặc thời gian, đồng thời điều chỉnh vị trí (gửi đến `STY-29 · reviewed_invariant`).
- **Chỉ mục nhập cảnh nhiều tập (`STY-18 · structural_invariant`):** Kiểm tra xem nội dung đã được đọc chính xác bằng chỉ số byte và xác minh bởi `verify`, tổng độ dài, khoảng thời gian, thứ tự tăng dần của tập và sự tương ứng của dòng, đồng thời đảm bảo rằng bản gốc đã được tái tạo chỉ mục và `merge` không ghi lại các tập không xác định.

## 2. Kiểm tra mức độ kịch bản (đường dẫn → `short-drama-write`)

- **Có thể trình diễn (`SCR-03 · reviewed_invariant`):** Những thay đổi về tâm lý trong cốt truyện quan trọng phải được thể hiện bằng các hành động, bằng chứng hoặc ghi chú rõ ràng (gửi đến `[VO]`/`[OS]`), không sử dụng các đoạn giải thích thuần túy để thay thế cho hành động trong kịch bản.
- **Ngữ pháp và quy tắc đánh dấu sản xuất:** `[Tính liên tục]` Giới hạn:`[Chữ trên hình]`, `[VO]`/`[OS]`, `[SFX]`, `[Tính liên tục]`, `[Chuyển cảnh]` Sử dụng cấu trúc ngữ pháp và từ ngữ nhất định, đồng thời đảm bảo tính rõ ràng trong việc chỉ định (`SCR-05 · structural_invariant`); `[Tính liên tục]` Chỉ ghi lại trạng thái đã diễn ra của các hành động trong phần trước, không được đưa ra những tuyên bố mơ hồ trong ghi chú như "từng xảy ra hoặc chưa từng tiếp xúc với..." (`SCR-25 · reviewed_invariant`). Nội dung không được lẫn với các loại máy quay hoặc các cụm từ đặc biệt.
- **"Giá trị cố định và ý định của các bên liên quan trước đây"**: Nếu nội dung sau này trực tiếp bác bỏ các giá trị cố định, bằng chứng hoặc yếu tố liên quan đã được đề ra trong phần trước, thì sẽ báo lỗi theo `CON-02 · reviewed_invariant`. Nếu tác giả không đưa ra giới hạn, nhưng người biên tập tự ý sửa đổi hoặc loại bỏ các yếu tố cốt lõi của xung đột đã được thống nhất trước đó, thì sẽ so sánh và đối chiếu các đoạn văn gốc từ cả hai phía theo `REV-03 · reviewed_invariant`.
## 3. Đa dạng chủ đề để tránh các tình huống nguy hiểm (`craft_default` / `taste_option`, không kích hoạt `REVISE`)

Các yếu tố sau thuộc về lựa chọn chủ đề và phong cách, nhưng nếu gây ảnh hưởng tiêu cực đến kịch bản, hãy ưu tiên ghi nhớ trong `minor` / `note`. **Tuyệt đối không từ chối dựa trên điều này.**
- **Không coi "mỗi cảnh phải có đối nghịch" là rào cản tuyệt đối giữa các thể loại**: Nếu cốt truyện có các manh mối, sự bất thường, xung đột cảm xúc/sinh hoạt, và các đoạn phụ, miễn là có sự tăng trưởng thông tin, tạo sự căng thẳng, hoặc duy trì tính liên tục, thì vẫn được coi là hợp lệ.
- **Cao trào và kết thúc theo từng giai đoạn tùy thuộc vào thể loại**: Không áp dụng tiêu chí "phải có ba yếu tố của cao trào" để tính điểm; nếu có các yếu tố như tiết lộ bí ẩn, tạo không khí lạnh, hoặc các đoạn đời thường, thì vẫn được coi là hợp lệ (chỉ khi có sự phản bác rõ ràng đối với nội dung trước đó, sẽ bị đánh dấu `CON-02 · reviewed_invariant`).
- **"Móc" và cài đặt hệ thống**: Phân biệt rõ các quy tắc trong kịch bản và các yếu tố được tiết lộ trong phim; việc tiết lộ dần vẫn là một cách tạo sự căng thẳng hợp lý. Chỉ đánh dấu các trường hợp cố tình vi phạm các quy tắc đã được tiết lộ trước đó, hoặc các lỗi diễn xuất trực tiếp trên màn hình, khi có xung đột với cài đặt toàn cục.
- **Quyết định khó khăn, bằng chứng tranh chấp, đếm ngược chính xác, giới hạn vòng quay, giải thích các yếu tố mới trong nguyên tác và phương pháp quay thay thế**: Chỉ áp dụng các hướng dẫn kỹ thuật khi kịch bản đã xác định rõ yếu tố này là trọng tâm hoặc khi nhà sáng tạo chủ động yêu cầu phương pháp quay thay thế; các quyết định thông thường, đạo cụ thông thường, hoặc phương pháp quay thay thế sẽ bị đánh dấu `minor` / `note`.

## 4. Kiểm tra nhịp điệu
Chỉ kích hoạt khi `short-drama.json#/creator_authority/rhythm_profile` bằng với `status: "accepted"` (bỏ qua nếu `unset` hoặc `proposed`). Thực hiện kiểm tra số học so sánh với giá trị mục tiêu đã xác nhận, và đánh dấu `craft_default` là cảnh báo nếu vượt quá khoảng: (ghi rõ tên chỉ số, giá trị mục tiêu, giá trị đo được và vị trí, người sáng tạo có thể giải thích lý do để giữ lại):

| Trường chỉ số | Tiêu chí kiểm tra |
|---|---|
| `first_hook_seconds` | Số giây từ đầu tập đến thời điểm xuất hiện lần đầu của một tình huống khẩn cấp, bất thường, xung đột hoặc sự hé lộ của yếu tố cốt truyện chính. |
| `beat_interval_seconds_max` | Khoảng thời gian lớn nhất tính từ hai điểm nhấn (xung đột, hành động quan trọng hoặc tiết lộ thông tin mới) liền kề trong kịch bản. |
| `opposed_reversals_per_episode_min` | Số lần đối tượng phản diện thúc đẩy hoặc có sự đảo ngược trong tập phim. |
| `end_on_peak` | Liệu cảnh cuối cùng có tập trung vào cao trào hoặc khoảnh khắc tạo dựng sự hồi hộp, hay không? Không nên kéo dài hoặc kết thúc một cách nhẹ nhàng. |
| `reprise_previous_last_beat` | Liệu cảnh mở có tiếp nối với cảnh cuối của tập trước (`EP001` không áp dụng)? |
| `vo_share_max` | `[VO]` Tỷ lệ số lượng từ chiếm tổng số lượng từ trong thoại (sau khi loại bỏ khoảng trắng, dấu ngoặc và giữ dấu câu);`[OS]` Chỉ tính vào mẫu số). |
| `first_major_payoff_by_episode` | Trong quá trình kiểm tra toàn bộ, xác định tập phim nào là tập đầu tiên đạt được những điểm nổi bật quan trọng như đã đề cập. |

Các yếu tố `target_avg_shot_seconds` và `close_shot_share_min` liên quan đến phân cảnh được kiểm tra theo danh sách [Kiểm tra phân cảnh, khung đầu và cuối cùng, và động tác video](tham-dinh-hinh-anh-va-chuyen-dong.md).

## 5. Kiểm tra chuyên sâu theo từng khu vực

Sau khi xem toàn bộ tập phim, thực hiện ba vòng kiểm tra chuyên sâu theo từng khu vực (chỉ để nhắc nhở `craft_default`, trừ khi có những yếu tố bất biến ngăn chặn):

1. **Kiểm tra mở đầu:** Xem xét vài cảnh đầu tiên, đảm bảo rằng tập phim nhanh chóng đưa khán giả vào tình huống mà không làm nặng nề bối cảnh. **Ưu tiên các đoạn hội thoại và âm thanh phù hợp với chủ đề** (ví dụ: thông báo, tiếng kêu cứu/gọi điện trong phim trinh thám, lời thoại đời thường), miễn là có thể tạo ra sự hồi hộp hoặc căng thẳng ngay lập tức, không bị đánh giá tiêu cực chỉ vì phụ thuộc vào lời thoại hoặc âm thanh ở cảnh đầu tiên.
2. **Kiểm tra kết thúc:** Xem xét vài cảnh cuối cùng, kiểm tra xem các yếu tố như kết thúc, sự đảo ngược hoặc điểm rơi cảm xúc có rõ ràng và hiệu quả hay không.
3. **Kiểm tra sâu trong phần giữa:** Đánh giá xem các tình tiết trong kịch bản có tạo ra sự bất ngờ và thay đổi hướng đi hay không; đánh giá xem các manh mối, thử nghiệm quy tắc hoặc xung đột trong thể loại trinh thám/kỳ bí/sinh tồn có tiến triển hay không, và liệu các tình tiết có bị "đóng băng" hay không.

### Kiểm tra tính mạch lạc và sự hài hước (`craft_default`, không gây ra lỗi)

Đối với các dự án chuyển thể hoặc các tác phẩm hài/cười nhẹ, hãy kiểm tra ba yếu tố sau khi đọc: (Nếu có sự suy giảm rõ ràng, hãy ghi `minor` / `note` để nhắc nhở và kèm theo so sánh với bản gốc hoặc đoạn trước; chỉ nâng cấp khi có vi phạm rõ ràng về mục tiêu ban đầu `STY-23 · reviewed_invariant` hoặc thay đổi ý nghĩa của phần trước `REV-03`):

- **Các tình tiết hài/cười bị cắt giảm:** Liệu các tình tiết hài hoặc sự tương phản đã được loại bỏ để nhồi nhét thêm các sự kiện, dẫn đến việc các tình tiết sau đó trở nên vô nghĩa và trống rỗng;
- **Các cuộc đối thoại ngắn bị hợp nhất thành một đoạn dài:** Các cuộc đối thoại ngắn, các đoạn cắt ngang hoặc các cuộc tranh cãi đã được sử dụng để tạo điểm nhấn, giờ đây đã bị hợp nhất thành một đoạn thông tin dài hoặc một bài phát biểu đơn độc;
- **Các ẩn ý và tình tiết hài bị giải thích trực tiếp bằng lời:** Các ẩn ý hoặc tình tiết hài được tạo ra thông qua việc cắt ghép các cảnh, chi tiết đạo cụ hoặc lời thoại, giờ đây đã bị giải thích trực tiếp trong lời thoại, tin nhắn hoặc `[Chữ trên hình]`.
