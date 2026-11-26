# Hướng dẫn phân tích và thiết kế hình ảnh

## 1. Xác định hình thức, bối cảnh thời gian và kiểu vật dụng (`AST-14`)

Trước khi bắt đầu thiết kế, hãy đọc kỹ hướng dẫn và ý tưởng hình ảnh của dự án, cũng như các yếu tố trong nguyên tác và kịch bản (ví dụ: điện thoại thông minh màn hình toàn cảnh, màn hình LCD, thẻ ra vào), kênh truyền thông (video ngắn, phát trực tiếp, các từ khóa phổ biến), và ước tính khoảng thời gian của câu chuyện dựa trên ngôn ngữ hoặc năm cụ thể. Ghi rõ ở phần `Thiết kế hình ảnh.md`: `- Hình thức: <Phong cách hình ảnh và khung hình>` và ở phần `- Bối cảnh thời đại:` (năm hoặc khoảng thời gian + thiết bị, trang phục, đồ nội thất, kiểu chiếu sáng), địa điểm, hình dáng và đạo cụ bị ảnh hưởng bởi thời gian, cùng với kiểu dáng cụ thể:
```markdown
- Hình thức sản xuất: Đoạn phim ngắn hiện thực với diễn viên (khung hình dọc 9:16)
- Bối cảnh: Hiện tại (những năm 2020); Thiết bị: Điện thoại thông minh màn hình toàn cảnh, máy tính siêu mỏng, màn hình LCD; Trang phục: Áo sơ mi hiện đại; Nội thất: Bàn làm việc màu trắng, ghế văn phòng lưới; Ánh sáng trong nhà: Đèn LED màu trắng lạnh tích hợp.
```
- Khi không thể xác định niên đại cụ thể của nguyên tác và kịch bản, hãy đánh dấu là "chờ nhà sáng tạo quyết định", tránh tự ý giả định là từ một thời kỳ nào đó.
- **Để tránh sự khác biệt về niên đại, cho phép tái tạo hiện thực hợp lý (`AST-14`)**: Vật dụng phải phù hợp với niên đại của câu chuyện (ví dụ: nhân vật sử dụng điện thoại thông minh để đặt hàng, phát trực tiếp, không nên mô tả căn hộ hoặc nhà hàng là TV CRT từ những năm 90 hoặc máy tính BP). Các yếu tố vật lý tái tạo phù hợp với hoàn cảnh nhân vật hoặc môi trường xung quanh (ví dụ: tay áo công nhân bị mài, mặt bàn gỗ cũ bị ố, tường bên sông bị xỉn màu, mái hiên bị phai màu dưới ánh nắng, `worn cuff`, `faded canvas`, `dusty top shelf`) đều có thể sử dụng bình thường; nếu kịch bản chỉ đề cập đến việc một vật dụng bị hỏng, chỉ cần ghi chú trên vật dụng hoặc đồ đạc đó, không nên cố gắng thay đổi toàn bộ không gian hiện đại thành một ngôi nhà cũ từ nhiều thập kỷ trước.

## 2. Tổng hợp và phân loại cảnh quay theo mục đích sử dụng (`AST-01` / `AST-02`)
Đọc kỹ kịch bản, đối chiếu với ID cảnh để ghi lại thông tin về nhân vật, địa điểm và đồ vật xuất hiện, cũng như mô tả chi tiết, chỉ ghi lại những thông tin ảnh hưởng đến việc nhận diện nhân vật, chuyển cảnh, sử dụng lại lời thoại, hoặc liên kết các cảnh phim trong `Thiết kế hình ảnh.md`:

- **Ghi lại thông tin về cảnh quay thực tế so với các cách xuất hiện khác**
- **Giọng đọc ngoài (chỉ nghe giọng):** Ghi lại thông tin nhân vật (nếu nhân vật được sử dụng trong tập này, bất kể có đối thoại trong "Kịch bản.md" (`- Chất giọng nhân vật:`, `[VO]` hoặc `[OS]`) hoặc không, tất cả phải được ghi nhận với thông tin `- Chất giọng nhân vật:`, đảm bảo thông tin không bị bỏ trống và không trùng với `Không`); trong cảnh này, nhân vật không xuất hiện với trang phục;
- **Xuất hiện trong ảnh, màn hình hoặc tranh:** Ghi rõ liệu sử dụng trang phục theo thời kỳ lịch sử hay chỉ là hình ảnh mờ; không mặc định là tạo hình nhân vật rõ ràng;
- **Chỉ đề cập trong lời thoại:** Không tạo mục "Thiết lập hình ảnh", chỉ tạo khi cần quay rõ ràng một tài liệu hoặc vật thể cụ thể.
- **Đồ vật cá nhân không lộ mặt (ví dụ: "Giữ sổ trong lòng và che bằng lớp áo")**: Chỉ ghi chú vị trí đặt và trạng thái của lớp áo, không sử dụng hình ảnh gốc để tham khảo khi không hiển thị vật dụng trong lòng, nhằm ngăn chặn mô hình 3D vẽ trực tiếp vật dụng vào tay.
 - **Bối cảnh và đạo cụ:** Cửa, cửa sổ, công tắc và bàn ghế thông thường thuộc khu vực bối cảnh. `Đồ vật cố định` Hoặc các yếu tố như bối cảnh, đạo cụ; cần các chi tiết cận cảnh, thao tác trực tiếp, chuyển giao, đọc rõ chữ hoặc theo dõi liên tục trên nhiều cảnh. `Đạo cụ` Các mục.
- **Xác định rõ ràng các nhân vật và vật thể (`AST-02`)**: Khi có nhiều cách diễn giải khác nhau về một nhân vật hoặc vật thể, hãy liệt kê các lựa chọn khả thi và đánh dấu chúng là "chờ nhà biên tập quyết định". Tuyệt đối không nên đoán mò:
  - Khi có nhiều người trong cảnh nhưng chỉ sử dụng đại từ "cô/anh" hoặc "cái chìa khóa khác" mà không rõ ai sở hữu → đánh dấu để chờ quyết định.
- Trong phần trước, đề cập đến các đại diện ngoại hình (ví dụ: "người mặc áo mưa"), sau đó tiết lộ tên thật → Xác minh tính hợp lệ và hợp nhất vào cùng một mục, không chỉ dựa vào màu sắc quần áo để ghép trước;
- Nếu có cùng một tiêu đề nhưng là những người khác nhau (hai "nhân viên trực"), tạo mục riêng cho từng người; nếu một người thay đổi tên gọi (tên thật, chức danh, tên thân mật), thì thuộc về cùng một mục. Khi diễn viên phụ có vai trò quan trọng hoặc giao phó các vật dụng quan trọng, tạo mục riêng cho nhân vật đó.

## 3. Xác định rõ nhân vật, trạng thái và phân chia cảnh quay (`AST-03`)
Mỗi lần xuất hiện, cần tuân thủ một trong bốn loại sau: sử dụng **bối cảnh cũ**, **thêm hình dáng/trạng thái mới**, **tạo mục mới**, hoặc **chờ nhà biên kịch quyết định**:

| Danh mục | Về cơ bản (giữ nguyên) | Hình dáng/trạng thái mới (tạo hình dáng/góc nhìn mới hoặc ghi vào trạng thái của tập phim) | Hành động tạm thời trong một cảnh (gọi phân cảnh, không ghi vào thiết lập hình ảnh) |
|---|---|---|---|
| Nhân vật | Đặc điểm khuôn mặt, tư thế đầu, đặc điểm vĩnh viễn (sẹo, vết sẹo, lông mày), vai trò trong phim | Trang phục, kiểu tóc, trang điểm, vết thương/băng bó liên tục, khoảng tuổi, tạo dáng | Biểu cảm, tư thế đứng/ngồi, điểm nhìn, cử động tay, góc máy |
| Địa điểm | Bố cục không gian, phân vùng chức năng, kết nối lối vào/ra, đồ vật cố định, kích thước chủ đạo | Góc máy thường dùng, thay đổi đồ vật, thời gian (ngày/đêm), thời tiết (mưa/nắng), trạng thái ánh sáng (mở/tắt đèn, cắt điện) | Góc máy, lựa chọn tiêu, tư thế diễn viên |
| Đồ vật | Kiểu dáng, kích thước, cấu trúc bộ phận, kết cấu chủ đạo, dấu hiệu riêng | Người giữ, vị trí đặt, mở/đóng, hư hỏng, nội thất, thay đổi chữ viết | Tay nào cầm, cử động đưa tay, vị trí trên khung hình (bên trái hoặc bên phải) |
- **Khi nào nên ghi riêng `Tạo hình`/góc nhìn, khi nào chỉ ghi `Trạng thái trong tập`**: Khi thay đổi liên quan đến nhiều cảnh, lặp đi lặp lại hoặc cần ghi chú các hình ảnh tham khảo riêng (ví dụ: mặc áo mưa và thay đồ trong ba cảnh, kéo dài đến nửa tập sau khi mất điện) → Ghi riêng mục `Tạo hình` hoặc trạng thái góc nhìn theo địa điểm, chỉ ghi chép sự khác biệt so với cài đặt cơ bản; Khi chỉ có một vài cảnh thay đổi nhỏ (ví dụ: bị ướt vai bên phải trong vài cảnh, lau bụi trên ngón tay) → Ghi trực tiếp vào `Trạng thái trong tập`, không chia nhỏ các mục.
- **Khi nào nên tạo một mục độc lập**: Khi có các nhân vật khác nhau (ví dụ: cặp sinh đôi, nhân vật giả mạo có hình dạng mới); Khi có các phòng riêng trong cùng một tòa nhà với lối vào và ra khác nhau (phòng chờ và phòng làm việc được xây dựng thành hai địa điểm khác nhau và ghi rõ cửa nối); Khi cần theo dõi các món đồ giống nhau (ví dụ: hai chiếc biển hiệu giống nhau được thay đổi).
- **Quy tắc đặt tên**: Sử dụng `tên nhân vật – hậu tố` hoặc tên ngắn tự nhiên cho việc thay đổi trang phục hoặc trạng thái (ví dụ: `Cù Hè – áo mưa màu cam`), ghi chú về hướng hoặc trạng thái trong ngoặc đơn cho từng cảnh (ví dụ: `Phòng làm việc của ga Cổ Hè (hướng Bắc, mất điện)`); Khi trích dẫn từ `Thiết kế hình ảnh.md` trong các tài liệu khác, hãy sử dụng tiêu đề trực tiếp.
## 4. Yêu cầu về tạo hình nhân vật và tạo hình theo từng giai đoạn (`AST-03` / `AST-13`)
- **Xác định nhân vật** `Đặc điểm ngoại hình`**: Mô tả rõ ràng cấu trúc xương khuôn mặt, đặc điểm khuôn mặt, đường nét trên môi, mi, và kiểu tóc, cũng như các dấu hiệu đặc trưng lâu dài. Tránh sử dụng các từ ngữ chung chung như "thanh lịch", "tinh tế" thay thế cho mô tả cụ thể về ngoại hình; bổ sung:** Mô tả rõ ràng hình dáng, tỷ lệ cơ thể (trước, bên, và phía sau), cũng như các đặc điểm nhận dạng (ví dụ: hàm hẹp, đỉnh đầu tóc hướng xuống, vai hơi nghiêng phải) và chiều cao, vóc dáng của nhân vật chính để tham khảo.
- **Điều chỉnh phong cách hình ảnh:** Chọn các yếu tố nhận diện hiệu quả phù hợp với hướng thẩm mỹ của dự án – phong cách tập trung vào chi tiết như tỷ lệ cơ thể, kết cấu quần áo, trong khi phong cách tập trung vào đường nét, tư thế, hình dạng phụ kiện và sự tương phản màu sắc. Phong cách hình ảnh chỉ thay đổi phương pháp biểu diễn, không phù hợp để thay đổi đáng kể về độ tuổi và thể trạng của nhân vật.
- **Giai đoạn** `Tạo hình`**: Chỉ ghi lại các lớp trang phục, kiểu tóc, trang điểm, phụ kiện và vật dụng y tế cần sử dụng trong cùng một khoảng thời gian, đồng thời ghi rõ lý do thay đổi và các cảnh cụ thể. Vật dụng cầm tay vẫn thuộc danh mục vật dụng.** Khi đã sử dụng trong tập phim này. `- Chất giọng nhân vật:`"Tất cả các đoạn thoại (bao gồm cả lời thoại) trong file `Thiết kế hình ảnh.md` mà có phát cảnh trong file `Kịch bản.md`."`[VO]`, `[OS]`) `Nhân vật` Tất cả các mục phải được điền đầy đủ và không được để trống. `Không` của `- Chất giọng nhân vật:`, chi tiết hơn, vui lòng tham khảo [Hướng dẫn về giọng và cách diễn xuất của nhân vật]chi-dao-giong-noi.md).
- **Từ vựng đa ngôn ngữ (`- Tên dùng trong prompt:`, `AST-13`)**: Nếu tiêu đề và mô tả cùng sử dụng một ngôn ngữ, không cần điền (chỉ các mục như "điện thoại", "chìa khóa" có thể bị nhầm lẫn với các từ thông thường nên sử dụng `- Tên dùng trong prompt:Không`). Khi có sự khác biệt ngôn ngữ (ví dụ: tiêu đề tiếng Việt với mô tả bằng tiếng Anh), nên sử dụng `Nhân vật` (và các biến thể `Tạo hình`, `Bối cảnh`, `Đạo cụ` theo nhu cầu) để đảm bảo cách viết nhất quán (ví dụ: `- Tên dùng trong prompt:Guhe`, mỗi mục ít nhất hai ký tự, chữ hoa/thường thống nhất; đối với các dự án kết hợp ngôn ngữ, sử dụng `, ` để liệt kê các cách viết thực tế). Nếu không cần chỉ định hoặc cần loại bỏ các trường hợp trùng lặp, sử dụng `- Tên dùng trong prompt:Không`; khi thiếu nhân vật trong kịch bản đa ngôn ngữ, chỉ cung cấp thông báo mềm (`WARNING`) để Agent kiểm tra, không ngăn chặn.

## 5. Bố trí địa điểm và thiết lập góc quay
- **Xác định cấu trúc không gian trước, sau đó viết về cảm giác:** Làm rõ chiều rộng, chiều dài của căn phòng, hướng kết nối của lối vào/ra, và các vật thể cố định như `Đồ vật cố định`. Ưu tiên sử dụng vị trí tương đối giữa đồ nội thất để mô tả hướng trong phòng (ví dụ: "Bàn gỗ nằm song song với cửa sổ phía Đông", "Hộp điện gắn ở phía Bắc của cửa sau bàn"). Đồng thời, sử dụng hướng cố định (cửa Bắc, cửa Đông) để tránh việc chỉ mô tả "Cửa lớn bên trái" một cách đơn thuần, từ đó ngăn chặn tình trạng thay đổi góc máy và hình ảnh bị lộn ngược. Khi mô tả đồ nội thất mà nhân vật ngồi, dựa, hoặc đứng, hãy ghi rõ chiều cao tương đối (ví dụ: "Bàn gỗ cao khoảng 90 cm, mặt bàn ngang với eo của người lớn").
- **Phân chia góc nhìn và trạng thái môi trường:** Khi nhiều máy quay cùng sử dụng một hướng chụp hoặc trạng thái ánh sáng cụ thể (ví dụ: đèn trần tắt sau khi đóng rèm, chỉ còn ánh sáng từ cửa sông), và cần tham khảo hình ảnh, hãy bổ sung thông tin về hướng nhìn, đồ nội thất và trạng thái ánh sáng của góc quay đó trong mục mô tả địa điểm. Để lại việc thay đổi góc nhìn hoặc tiêu cự cho phần dựng phim.
## 6. Hình dạng và quy tắc đánh dấu của các loại vật dụng

- **Hình dạng cố định và sự thay đổi trạng thái**: Ghi rõ kích thước tham chiếu (ví dụ: chiều dài bàn tay, kích thước khi gấp A4), cấu trúc bộ phận, kết cấu vật liệu và dấu hiệu riêng; ghi lại việc mở/đóng, hư hỏng, bẩn, nội dung bên trong và sự chuyển đổi của người sử dụng theo mã `Trạng thái trong tập` (ví dụ: bàn tay nào cầm, cách giao phân cảnh từng khung). Phân biệt **trạng thái vật dụng** và **thông tin nhân vật** (việc có biển số trên hộp là thực tế của vật dụng, nhân vật mới biết khi mở ra là điểm thông tin trong kịch bản). Ghi rõ các vật dụng gây hạn chế vận động như gậy, túi, khóa tay, vị trí và các cảnh liên quan.
- **Lựa chọn một trong năm cách xử lý đánh dấu trên vật dụng**: Đối với các vật dụng có chữ viết, số hoặc giao diện, hãy chọn một cách xử lý duy nhất:
  1. **Chữ viết rõ ràng**: Ghi lại chính xác nội dung, ngôn ngữ, cỡ chữ và nguồn gốc từ kịch bản; không được sử dụng các từ cấm chung trong hướng dẫn;
  2. **Chỉ giữ hình dạng**: Giữ lại màu sắc và hình dạng của nhãn, tem hoặc dấu, không tạo ra các ký tự có thể nhận biết;
  3. **Không có chữ trên bề mặt**: Bề mặt của vật dụng phải sạch sẽ và không có chữ viết nào.
4. **Các cụm từ cần được nhà sáng tạo xác nhận**: Kịch bản yêu cầu nhìn rõ các cụm từ, nhưng nội dung cụ thể chưa được xác định, hoặc tác phẩm gốc chứa các thương hiệu/logo thực tế (liệt kê các lựa chọn: "Giữ nguyên tên / Chỉ vẽ kiểu dáng, loại bỏ logo / Thay bằng tên hư cấu") để được phê duyệt;
5. **Chỉ thêm vào sau**: Các thành phần giao diện, cửa sổ pop-up hoặc hiệu ứng chữ chỉ được thêm vào sau, đảm bảo khu vực tương ứng trong ảnh tĩnh và video vẫn trống rỗng.

## 7. Ví dụ tổng hợp (Cảnh đêm tại nhà ga)

```markdown
## Nhân vật · Cù Hè

- Đặc điểm ngoại hình: Nữ, khoảng 28 tuổi, khuôn mặt dài, đường nét thanh mảnh, có một vết sẹo nhỏ ở cuối lông mày, tóc đen tự nhiên hơi xoăn, được buộc gọn phía sau cổ, dáng người gầy, khi đứng, vai hơi nghiêng về phía trước.
- Giọng nói: Giọng nữ, hơi khô khan, tốc độ nói bình thường, kết thúc câu ngắn gọn; khi biểu cảm căng thẳng, giảm âm lượng, thở nhanh.
- Tên gợi ý: Guhe

## Trang phục · Cù Hè—Áo mưa đêm
- Đặc điểm ngoại cảnh: Áo kho màu xám xanh, quần dài màu xám đậm, áo mưa dài màu cam đã phai, mũ trùm, tay áo rách, giày ngắn chống trượt màu đen.
- Trạng thái trong phim: EP001-SC004 mặc từ khi ra ngoài đến SC006; áo mưa bên phải vai của SC005 bị ướt do mưa lớn và chuyển sang màu tối.

## Địa điểm · Phòng trực tại ga Cổ Lễ

- Đặc điểm ngoại cảnh: Phòng trong một ngôi nhà dài, hẹp; cửa phía bắc dẫn đến khu vực chờ thuyền, tường phía đông có một cửa sổ ngang nhìn ra sông, phía tây có một dãy tủ gỗ cũ cao khoảng 90 cm (tương đương vòng thắt lưng người lớn), mặt tủ có vết ố nhỏ do lau thường xuyên, hộp điện màu sắt gắn vào tường phía sau tủ, gần cửa phía bắc.
- Trạng thái trong phim: Đèn huỳnh quang trắng sáng trong phòng (SC001–SC004); đèn tắt hoàn toàn sau khi hộp điện bị ngắt (SC005), chỉ có ánh sáng xanh lạnh từ cửa sổ ngang nhìn ra sông (tầm nhìn từ phía bắc, nhìn từ bên trong tủ về phía cửa).

## Đồ dùng · Hộp biển số bằng kim loại

- Đặc điểm ngoại cảnh: Hộp kim loại nhỏ, dài, màu đen, có bản lề kim loại và khóa đồng, góc phía trước bên phải của hộp có một vết lõm cũ; mặt trong của nắp hộp có chữ viết tay màu trắng "Mực nước 7" (chữ rõ ràng).
- Trạng thái trong phim: Hộp biển số bằng gốm trắng bị rách nằm trong hộp (SC001–SC003), đặt trên kệ bên dưới tủ gỗ; sau khi Hạo mở hộp và lấy ra biển số, hộp trở thành một hộp trống, chữ "Mực nước 7" lộ ra, biển số gốm trắng được Hạo mang theo.
```
