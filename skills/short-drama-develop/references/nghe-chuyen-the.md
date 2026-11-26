# Điều chỉnh, nén, hợp nhất và ngoại hóa hình ảnh

Điểm cốt lõi của việc điều chỉnh là nắm bắt những điểm hay nhất và sự hấp dẫn của nhân vật trong nguyên tác, và tổ chức các sự kiện theo nhịp điệu âm thanh và hình ảnh. Việc cắt giảm và sắp xếp phải tuân theo nguyên tắc điều chỉnh đã được xác định bởi tác giả: giữ nguyên những đoạn quan trọng ở phần mở đầu, loại bỏ hoặc tinh chỉnh những đoạn chậm rãi, tuyệt đối không áp dụng quy tắc "cắt bỏ 10 chương đầu và chèn vào tập phim thứ nhất" một cách tùy tiện.

## 1. Lập danh sách các yếu tố cần giữ nguyên

| Danh mục | Nội dung | Phương pháp xử lý |
|---|---|---|
| Các yếu tố cần giữ nguyên | Quan điểm và tính cách của nhân vật chính, mối quan hệ chính, mạch truyện chính, quyết định quan trọng, kết cục, quy tắc thế giới cốt lõi | Giữ nguyên như trong nguyên tác, đảm bảo tính chân thực và hiệu quả kịch tính |
| Các cách thể hiện thay thế | Thứ tự kể chuyện, địa điểm xảy ra, nhân vật phụ, cách tiết lộ thông tin | Có thể cắt giảm hoặc hợp nhất, ghi nhớ những thay đổi |
| Các đoạn phụ không cần thiết | Giải thích bối cảnh lặp đi lặp lại, các đoạn chuyển cảnh đơn giản, lặp lại thông tin | Cắt bỏ sau khi xác nhận không bỏ sót các chi tiết quan trọng |
| Các mâu thuẫn trong nguyên tác | Mâu thuẫn giữa các phần của nguyên tác hoặc ranh giới điều chỉnh chưa rõ ràng | Liệt kê các vấn đề riêng và yêu cầu tác giả đưa ra quyết định, không ép buộc tác giả |

### Sử dụng ghi chú điều chỉnh theo khối lượng, không ép buộc tạo ra toàn bộ bản ghi

- **Truyện ngắn hoặc tiểu thuyết có mạch truyện rõ ràng:** Chỉ cần ghi lại các yếu tố cần giữ nguyên, các thay đổi chính và bổ sung trong `Đề cương sáng tác.md`, **không cần phải tạo ra toàn bộ tệp JSONL để ghi lại từng thay đổi theo chương**.
- **Truyện dài hàng triệu từ, nhiều tuyến truyện hoặc dự án sắp xếp lại lớn:** Lưu trữ nguyên bản trong thư mục `Đầu vào/` (không công khai), sử dụng `Phát triển dự án/Bản đồ chuyển thể.jsonl` để ghi lại các đoạn quan trọng, tóm tắt vai trò của các cảnh, và các thay đổi/thêm mới lớn (ví dụ: tham khảo `assets/Bản đồ chuyển thể.mẫu.jsonl`), không sử dụng regex để tạo ra kịch bản.

### Khi viết nội dung, hãy kiểm tra nguyên tác và đồng bộ hóa hai chiều

Khi viết dàn ý tập hoặc kịch bản, cần kiểm tra chi tiết trong nguyên tác, tuân thủ ba nguyên tắc (`craft_default`):

1. **Tìm kiếm thông tin cụ thể, không chỉ tìm các từ khóa chung chung:** Sử dụng truy vấn như "nhân vật + địa điểm/vật thể + hành động hoặc xung đột", tránh sử dụng các từ khóa xuất hiện thường xuyên trong toàn bộ tác phẩm;
2. **Đọc lại đoạn văn gốc, không chỉ dựa vào tóm tắt kết quả tìm kiếm:** Ngoài việc xác định ai nói trước, ai bắt đầu, vật thể đang ở ai, cần phải đọc lại đoạn văn gốc để nắm bắt "cảm xúc", "tốc độ" và "mâu thuẫn" (nếu có các điểm neo cảm xúc và mâu thuẫn đã được xác định trong giai đoạn biên soạn, hãy so sánh và nén chúng), tránh đưa ra tóm tắt cốt truyện sau khi đã xử lý màu;
3. **Kiểm tra tiến độ thông tin hiện tại, nếu gặp phải tình huống tắc nghẽn, quay lại bản phác thảo:** Trước khi viết, hãy kiểm tra phạm vi thông tin của đoạn và tình huống trong tập này để tránh thông tin trước đó ảnh hưởng đến nội dung sau; nếu bạn đang viết kịch bản cho một tập riêng và phát hiện ra rằng việc cắt, làm nổi bật hoặc sắp xếp các yếu tố cốt truyện có thể gây ra tắc nghẽn, hãy cung cấp lý do và quay lại tài liệu `short-drama-develop` (và sử dụng `Dàn ý từng tập.jsonl` hoặc `Bản đồ chuyển thể.jsonl` khi cần thiết), thay vì sửa trực tiếp.

## 2. Làm rõ vai trò và sau đó cắt bỏ

**`STY-07 · reviewed_invariant`**: Kết hợp, thay thế, nén, sắp xếp lại hoặc thêm các yếu tố, nhưng phải đảm bảo rằng vị trí và cách hành xử của nhân vật chính, mối quan hệ cốt lõi và mạch truyện chính vẫn được giữ nguyên, không xung đột với sự thật trong tác phẩm gốc (trừ những thay đổi đã được xác nhận bởi người sáng tạo). Ví dụ, một người thầy nghiêm khắc nhưng lại có trái tim ấm áp, có thể thể hiện bằng cách nói thẳng, nhưng không nên biến thành một người xấu bụng bí mật; nếu bạn đề xuất thay đổi vị trí hoặc mối quan hệ của nhân vật, hãy ghi rõ và yêu cầu người sáng tạo xác nhận.

### Giữ các yếu tố nổi bật, cắt bỏ các tuyến phụ và hợp nhất các nhân vật phụ

- **`craft_default`**: Khi nén, hãy ưu tiên giữ lại các khoảnh khắc quan trọng nhất trong tác phẩm gốc (điểm nhấn, điểm ngọt, điểm đau), sau đó cắt bỏ các tuyến phụ không liên quan đến cốt truyện chính và hợp nhất các nhân vật có vai trò tương tự; số lượng điểm nhấn sẽ thay đổi theo mật độ (nén các đoạn dài thành một hoặc hai tập, hoặc xóa các đoạn dài nếu có nhiều cao trào trong một chương), không cắt thành các chương và tập một cách máy móc.
- **Ưu tiên tính toàn vẹn của tình huống hơn số lượng sự kiện**: Khi đưa các chương trên hai trở lên vào một tập, hãy ưu tiên cắt bỏ hoặc chuyển các sự kiện phụ, tránh cắt bỏ các tình huống hài hước hoặc tương phản quan trọng để "lấp đầy" tất cả các sự kiện (ví dụ, xóa bỏ tiền đề chỉ để giữ lại kết thúc), cũng như ép các cuộc đối thoại ngắn trong tác phẩm gốc.
- **Cắt bỏ tuyến phụ trước, sau đó hợp nhất nhân vật**: Kiểm tra xem tuyến phụ có đóng vai trò trong việc hé lộ hoặc cung cấp thông tin quan trọng hay không (`gieo_và_gặt`), kiểm tra xem tuyến phụ có chứa các yếu tố cần thiết cho cốt truyện chính hay không; nếu tuyến phụ chậm rãi chứa đựng các yếu tố cần thiết, hãy đưa chúng vào tuyến chính trước khi thực hiện bất kỳ thay đổi nào.
- **Hợp nhất nhân vật và cảnh**: Chỉ hợp nhất khi mục tiêu, phạm vi thông tin và vị trí của hai nhân vật không xung đột (ví dụ, nếu tác phẩm gốc có sự đảo ngược "người kế toán nhận hối lộ từ chủ nhà", việc hợp nhất sẽ tạo ra "chủ nhà nhận hối lộ"), hãy đảm bảo rằng chủ nhà chịu trách nhiệm đối chiếu hóa đơn, thay vì biến nó thành một nhân vật khác. Khi hợp nhất hai cảnh, thời gian và không gian phải liên tục, các yêu cầu phải có thể đối đầu và không gây ra sự nhầm lẫn về thứ tự.

## 3. Biến lời lẽ thành hành động và đối thoại trên màn hình

**`craft_default`**: Thay vì tập trung vào những chi tiết tâm lý và bối cảnh trong tiểu thuyết, hãy ưu tiên đưa chúng vào các hành động, bằng chứng vật chất, vị trí không gian hoặc đối thoại có ý nghĩa, tránh biến những hành động vô nghĩa như "đổ nước, nhìn ra ngoài cửa sổ, nắm chặt tay" thành những hành động vô nghĩa:
- **Tổng quan về bối cảnh, kết hợp với xung đột trực tiếp:** Loại bỏ các đoạn giới thiệu về bối cảnh, thay vào đó, trong cuộc đối đầu giữa hai bên tranh giành hợp đồng, ký giấy hoặc ngăn cản, hãy làm nổi bật mối quan hệ và lợi thế của họ.
- **Thay đổi tình huống thông qua sự thay đổi tâm lý:** Các cảnh có xung đột mạnh có thể sử dụng các hành động quyết định như xé, rút, khóa, v.v. để thể hiện sự thay đổi; trong khi các cảnh mô tả cuộc sống hàng ngày có thể sử dụng các thay đổi tinh tế như cất bát, để lại chìa khóa, v.v.
- **Sự tương phản giữa lời nói và hành động hoặc sự cô đọng những chi tiết quan trọng `[VO]`**: Khi nhân vật thể hiện sự lịch sự bề ngoài nhưng lại có những suy nghĩ trái ngược hoàn toàn, hoặc cần một câu nói để giải tỏa những mâu thuẫn kéo dài, hãy giữ lại những khoảnh khắc ngắn gọn `[VO]` và tương tác với hình ảnh, thay vì cố gắng loại bỏ chúng để tạo ra một cảnh diễn đơn giản.
## 4. Xếp lại và kết nối nhân quả mới
### Cần ghi lại các thay đổi

Khi di chuyển các cảnh hoặc bắt đầu tập phim (`move_earlier`) hoặc bắt đầu tập phim (`cold_open`), cần hoàn thành ba việc sau để tránh gián đoạn: (`reviewed_invariant · STY-29`):
- **Xác định rõ nguyên nhân dẫn đến cao trào:** Cao trào phụ thuộc vào yếu tố nào, hoặc là tạo dựng trước bằng hành động, hoặc là sử dụng một vài câu thoại để làm rõ tình huống (ví dụ, khi đưa ra cảnh "Bữa tiệc gia đình" với chứng nhận kết hôn và thỏa thuận ly hôn mới, cần phải làm rõ "Ba năm trước, bạn đã đốt chứng nhận kết hôn và nói rằng không thể ly hôn – bây giờ đã được sửa lại", để khán giả hiểu lý do tại sao chồng lại có vẻ mặt tái nhợt);
- **Đảm bảo sự nhất quán về thời gian:** Khi chuyển từ cảnh mở sang cảnh kể chuyện, sử dụng phụ đề (ví dụ, "48 giờ trước"), trạng thái của đạo cụ hoặc lời thoại để chỉ rõ thời gian;
- **Không lặp lại cảnh quay:** Thay đổi vị trí của cảnh quay ban đầu thành phản ứng sau khi đối đầu hoặc xóa bỏ hoàn toàn.

### Các nội dung mới được xác nhận riêng

Khi cần đưa lên màn hình cuộc đối chất hoặc chiến đấu tâm lý thuần túy, cần thêm yếu tố xung đột hoặc áp lực thời gian, hãy liệt kê riêng (`craft_default`): Ưu tiên sử dụng các nhân vật, quy tắc hoặc thời hạn đã có trong nguyên tác để gây áp lực (ví dụ, khi nữ chính ghi âm trong xe của người chồng sắp cưới, tiếng bước chân của người chồng và mẹ từ ngoài cửa), không cố tình đưa ra các nhân vật mới hoặc thay đổi các nhân vật bạn bè thành kẻ xấu; Các nhân vật hoặc đoạn hội thoại mới quan trọng cần được liệt kê trong báo cáo dự án để nhà sáng tạo xác nhận.

## 5. Xác minh sự thật

**`STY-23 · reviewed_invariant`**: Các yếu tố cốt lõi trong nguyên tác cần được xác nhận trong báo cáo dự án, và phải được thể hiện trong các cảnh quay hoặc đoạn phim cụ thể trong số các tập, hoặc phải được chỉ rõ sẽ được trình bày ở tập nào (bạn có thể giữ lại các thiết lập thế giới cho đến khi nó ảnh hưởng đến quyết định của nhân vật); Các chi tiết chỉ có ý nghĩa khi có sự tương phản cần được quay cả hai phía, không chỉ ghi vào bản phác thảo. Chi tiết về quy trình làm việc có thể tham khảo [Trách nhiệm và quy tắc trong giai đoạn phát triển](trach-nhiem-va-quy-tac.md).

## Ghi bản đồ chuyển thể

Dùng [mẫu bản đồ chuyển thể](../assets/Bản%20đồ%20chuyển%20thể.mẫu.jsonl) khi cần lần lại quyết định đến đúng đoạn của nguyên tác. Mỗi dòng là một phương án cho một đoạn nguồn. Trong dự án thật, lưu các dòng ở `Phát triển dự án/Bản đồ chuyển thể.jsonl`.

- `vai_trò_đoạn_gốc` nêu điều người xem cần biết hoặc cảm được sau đoạn này. `người_và_vật_được_nhắc` đối chiếu tên trong bản gốc với nhân vật, địa điểm hoặc đạo cụ của phim.
- Trong `phương_án_chuyển_thể`, chọn `cách_xử_lý` thích hợp như “giữ nguyên”, “đổi cách thể hiện”, “gộp”, “lược bỏ” hoặc “thêm mới”. Ghi `tập_dự_kiến`, việc khán giả sẽ thấy, tác dụng được giữ lại và phần mất đi. Nếu việc lược bỏ làm đứt một nguyên nhân, điền `cách_nối_lại_nhân_quả`. Khi thêm chất liệu mới, điền `lý_do_thêm`.
- `duyệt_của_tác_giả.trạng_thái` bắt đầu ở “chờ duyệt”. Sau khi tác giả quyết định, ghi “đã duyệt” hoặc “cần sửa” và lưu tham chiếu quyết định vào `decision_ref` nếu có.
- Giữ nguyên các khóa kỹ thuật `mapping_id`, `source_ref` và `source_span` để truy lại xuất xứ. Số dòng bắt đầu từ 1 và gồm cả dòng cuối. Phạm vi byte dùng UTF-8, bắt đầu từ 0 và dừng ngay trước `byte_end`.

Muốn thử đúng các con số trong mẫu, lưu ba dòng dưới đây vào `Đầu vào/Bản thảo.txt` bằng UTF-8, dùng LF và giữ dấu xuống dòng cuối. Phạm vi lấy đủ ba dòng là `[0, 248)`.

```text
Chú Châu kéo cửa sổ quầy vé xuống được một nửa.
Người cộng sự cũ đẩy qua khe cửa tờ giấy cho phép phà rời bến. Trên giấy có hai lỗ bấm.
Chú Châu nhìn ngày ghi trên giấy, vội hạ giọng.
```
