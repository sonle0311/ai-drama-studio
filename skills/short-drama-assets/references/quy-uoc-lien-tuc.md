# Hướng dẫn về liên kết cảnh và khóa liên kết cảnh

## 1. Ghi lại trạng thái liên kết cảnh (`CON-01` / `CON-02`)

`Thiết kế hình ảnh.md` chỉ tập trung vào việc chuyển tiếp trạng thái giữa các cảnh, không ghi lại ngược lại thông tin từ `SHOT-...`, `IMG-...` hoặc `MOTION-...`:

- **Kết nối và thay đổi hợp lý (`CON-01`, `CON-02`)**: Trạng thái kết thúc và mở đầu của các cảnh liền kề phải tự nhiên tiếp nối; tình trạng thể chất của nhân vật, đồ vật, dụng cụ, thời tiết, ánh sáng trong nhà và các chuyển cảnh khác phải được hỗ trợ bởi hành động trong kịch bản hoặc chuyển cảnh (ví dụ: nếu nhân vật bị thương ở cuối tập nhưng chưa hồi phục ở tập tiếp theo, mặc định vẫn giữ tình trạng bị thương hoặc để nhà biên kịch quyết định, không tự ý phục hồi).
- **Chỉ ghi lại những thay đổi ảnh hưởng đến việc tiếp nối (`craft_default`)**: Chỉ ghi lại những thay đổi trạng thái ảnh hưởng đến các cảnh tiếp theo, từ, hoặc chuyển giao giữa các tập, ghi rõ "trạng thái trước và sau thay đổi + ID của cảnh kích hoạt + phạm vi hiệu lực (nếu liên kết giữa các tập, ghi rõ trạng thái kết thúc của tập này)" trong mục tương ứng `Trạng thái trong tập`, không cần phải ghi lại lại các đặc điểm không đổi cho từng cảnh, cũng không ghi lại ngược lại thông tin từ các cảnh khác.
- **Trường hợp kể chuyện phi tuyến tính (`taste_option`)**: Các cảnh ghép nối, bỏ qua thời gian, ảo giác, hồi tưởng hoặc hình ảnh chủ quan có thể phá vỡ quy tắc liên kết theo ý muốn sáng tạo, chỉ rõ hình dạng, trạng thái chủ quan và điểm vào/ra tương ứng, không ảnh hưởng đến trạng thái hiện tại trên dòng thời gian chính.

Ví dụ (Cách viết khi kết thúc cảnh và tập):

```markdown
- Trạng thái của tập: SC004 mở đầu, thẻ sứ trắng đặt trên mặt bàn; SC004, Gỗ Hè lấy thẻ và giữ mở (tập này vẫn để mở, thẻ sứ được Gỗ Hè mang đi).
```

## 2. Khóa liên kết cảnh và phạm vi áp dụng (`CON-07`)

`- Khóa liên tục:` được sử dụng để khóa các cảnh hoặc hình ảnh lặp lại, đặc biệt là những cảnh tĩnh quan trọng (ví dụ: màu sắc và kiểu dáng trang phục chính, vật phẩm quan trọng). Chỉ cần chọn một vài cảnh quan trọng trong toàn bộ tập, không cần khóa tất cả các cảnh `Đặc điểm ngoại hình`.

### Giới hạn áp dụng

- **Phải đưa vào `Cụm từ cố định` những từ ngữ đã được chỉ định**:
  1. Từ ngữ prompt ảnh tĩnh được chỉ định trong khóa liên kết cảnh (ví dụ: `Prompt ảnh.md` tương ứng với `IMG-...` của `### Prompt có thể sao chép`);
  2. Từ ngữ gợi ý khung đầu của các cảnh được khóa (ví dụ: `Phân cảnh.md` tương ứng với `### Prompt khung đầu`);
  3. Các từ ngữ prompt video không được khóa (ví dụ: video tự động tạo (`Prompt video.md`) hoặc video tự động tạo từ hình ảnh (`Bố trí không gian`, `Phong cách`) nhưng không được khóa).
- **Tự động miễn cảnh quay đã khóa:** Nếu `Ảnh tham chiếu đầu vào` đã được gắn với máy quay `Khung hình đầu` (bao gồm `REF-...`, hoặc liên kết đến máy quay và khung đầu đã có từ `PLAN-...`), hoặc nếu `Chủ thể`/`Trạng thái tạo hình` đã được gắn với các mục cài đặt tương ứng (ví dụ: `PLAN-...` trỏ đến `IMG-...` trong khóa `Mục prompt ảnh:`, hoặc vị trí `[<Tên>]`/`Chi phối:` chứa tên mục "Visual Setting.md", hoặc `REF-...` trỏ đến đường dẫn đến hình ảnh tham khảo đã đăng ký), thì tự động miễn cảnh quay tĩnh `LOCK-...`, chỉ cần tập trung vào hướng dẫn diễn xuất và chuyển động, không cần lặp lại mô tả chi tiết về trang phục.

### Về cú pháp và vị trí gắn mục

Ghi vào mục tương ứng `Thiết kế hình ảnh.md` (không cần ghi lại danh sách các máy quay `SHOT-...` ở phía sau, nên sử dụng trực tiếp `Cú máy:Trong hình`):

```markdown
## Trang phục · Jiang Chensong - Trang phục thường màu xanh lá cây
- Đặc điểm ngoại hình: Áo sơ mi màu xanh lá cây, áo sơ mi màu xanh nhạt kết hợp với cà vạt màu xanh đậm, quần dài ống đứng và giày da đen.
- Liên kết cảnh: LOCK-JIANGCHEN-DRESS "Áo sơ mi màu xanh lá cây của Giang Thần" (Cảnh: Vào khung; Mô tả hình ảnh: IMG-JIANGCHEN-SHEET) · Từ khóa: áo sơ mi màu xanh lá cây, cổ áo
```
- `LOCK-...`: Mã định danh duy nhất cho tập này; `[<Tên>]` ghi rõ tên của đối tượng cần khóa (dùng đúng tên đã khai báo, kể cả tên tiếng Việt có dấu).
- `Cú máy:`: Điền mặc định là `Trong hình` (diễn ý rằng chỉ áp dụng cho các cảnh phim thực tế được đưa vào trong phân cảnh `Thiết kế xuất hiện`), cũng có thể điền `Toàn tập` hoặc sử dụng `, ` để phân tách các `SHOT-...` đã chỉ định (ba mục này không được trùng lặp). `creator_markdown_check.py` chỉ kiểm tra cú pháp của tuyên bố khóa liên tục, `LOCK-...` đảm bảo tính duy nhất và sự tồn tại của ID `SHOT-...` / `IMG-...` đã được chỉ định rõ ràng; **Khi khóa liên tục cho trang phục, phải ghi vào mục `Tạo hình` và điền `Trong hình`**, trong tệp "phân cảnh.md" ở phía sau, danh sách các cảnh phim thực tế liên quan đến trang phục này (`- Thiết kế xuất hiện:`) phải liệt kê rõ ràng `Tạo hình“<Tên>”` để xác định phạm vi áp dụng, nếu không nhìn thấy trang phục qua cận cảnh tay hoặc mắt, chỉ cần liệt kê `Nhân vật“…”`, không liệt kê `Tạo hình“…”`, để bộ phận kiểm duyệt có thể xác định xem có nên giữ lại từ khóa liên quan đến trang phục hay không.
- `Mục prompt ảnh:`: Tùy chọn, cần phải đồng bộ với `IMG-...` (có thể tách bằng `, `), bỏ qua toàn bộ nếu không cần thiết.

### Cách viết và kiểm tra các từ khóa để khóa
- **Sử dụng cụm từ ngắn gọn và chính xác:** Viết bằng ngôn ngữ phù hợp với các từ khóa hướng dẫn, ví dụ: "màu + chất liệu/kiểu dáng + vật", (ví dụ: `pale blue chunky knit wool sweater`, `chipped white enamel mug`), không sử dụng dấu chấm, trạng thái động, vị trí tạm thời (ví dụ: `in her hand`, `on the desk`) hoặc các từ mô tả hình ảnh chung chung. Khi ngôn ngữ của hình ảnh tĩnh/khung đầu (`short-drama.json#/format/prompt_language`) và video (`video_prompt_language`) không khớp, ưu tiên sử dụng tên gọi chung hoặc mô tả trực quan thay vì sử dụng các từ khóa đa ngôn ngữ.
- **Kiểm tra và xác minh ý nghĩa (`CON-07 · reviewed_invariant`)**: `creator_markdown_check.py` không thực hiện quét chữ theo nội dung từ khóa, mà chỉ kiểm tra định dạng tuyên bố liên tục và sự tồn tại của ID `SHOT-...` / `IMG-...`. Quyết định về việc giữ nguyên các từ trong phạm vi hiệu lực (không thêm, bớt hoặc thay đổi tùy ý, không sử dụng các từ đối lập hoặc phủ định để thay thế), cũng như ngoại lệ cho các video hình ảnh đã khóa, sẽ được xác nhận bởi `short-drama-review` dựa trên ngữ cảnh theo `CON-07 · reviewed_invariant`.
