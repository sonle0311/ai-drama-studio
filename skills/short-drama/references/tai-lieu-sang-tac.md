# Năm tài liệu sáng tác của mỗi tập

Mỗi công đoạn có một tài liệu do một kỹ năng chịu trách nhiệm. Các mã cảnh và cú máy là điểm nối giữa tài liệu. Giữ mã ổn định khi sửa câu chữ hoặc đổi tên cảnh. Tệp dùng UTF-8, trường Markdown viết bằng tiếng Việt. Chọn riêng ngôn ngữ của lời thoại và ngôn ngữ của prompt gửi model.

| Tài liệu | Kỹ năng viết | Nội dung chính |
|---|---|---|
| `Kịch bản.md` | `short-drama-write` | Hành động, lời thoại và âm thanh của cảnh |
| `Thiết kế hình ảnh.md` | `short-drama-assets` | Nhân vật, trang phục, bối cảnh, đạo cụ và tính liên tục |
| `Prompt ảnh.md` | `short-drama-image-prompts` | Hình tham chiếu dùng chung |
| `Phân cảnh.md` | `short-drama-storyboard` | Chuỗi cú máy, trạng thái đầu/cuối và khung hình đầu |
| `Prompt video.md` | `short-drama-video-prompts` | Chuyển động của một hoặc nhiều cú máy |
| `Danh sách dựng.md` | `short-drama-edit` | Tài liệu bổ sung khi dựng, ghi điểm vào/ra và nguồn âm |

## Cảnh và nhân vật

Đặt các tệp vào `Tập phim/EP001/`. Tiêu đề cảnh dùng `Nội`, `Ngoại` hoặc `Nội/Ngoại`, tiếp theo là địa điểm và thời gian. Ghi một người nói trên mỗi dòng, dùng đúng tên trong hồ sơ. Chép nguyên lời thoại khi làm phụ đề.

```markdown
## EP001-SC001 Ngoại · Bến phà · Chạng vạng

An đưa tấm vé về phía đèn. Ngón tay cô dừng ngay chỗ mực lem.

An: Khoan đã.
```

Trong hồ sơ thiết kế, tạo mục như `## Nhân vật · An` hoặc `## Bối cảnh · Bến phà`. Mô tả những đặc điểm nhìn thấy được. Nêu chất giọng khi nhân vật có thoại. Nếu một chi tiết buộc phải giữ giữa các cú, ghi cụm từ cố định và phạm vi cú máy cần áp dụng.

## Ảnh tham chiếu

Một mục ảnh bắt đầu bằng mã `IMG-*`. Ghi rõ ảnh dùng để giữ khuôn mặt, trang phục, vật liệu hay bố cục. Nếu chưa có ảnh gốc, có thể viết:

```markdown
## IMG-AN-TAY · Bàn tay An

- Vai trò: Tham chiếu vết chai trên ngón cái.
- Tham chiếu: Không có tham chiếu ngoài

### Prompt có thể sao chép

> Cận bàn tay rám nắng của An, vết chai sáng màu trên đốt ngón cái. Ánh đèn bến chiếu từ trái.
```

## Phân cảnh và prompt chuyển động

Dùng `SHOT-EP001-001` để đánh số cú, `Nguồn: EP001-SC001` để chỉ cảnh gốc. Viết trường thời lượng, cỡ cảnh/vị trí máy, chuyển động máy, điểm đầu, hành động và điểm cuối. Liệt kê các mục thiết kế thực sự xuất hiện. Với một mục ảnh đã mô tả, dùng cấu trúc `IMG-AN-TAY[Bàn tay An](Chi phối: vết chai trên ngón cái)`. Tiêu đề mục trong ngoặc vuông phải khớp hồ sơ. Viết prompt tĩnh ở mục `### Prompt khung đầu`.

Ở `Prompt video.md`, dùng mã `MOTION-EP001-001`, trường `Phân cảnh: SHOT-EP001-001` và cùng thời lượng. Trong `### Prompt có thể sao chép`, mô tả chuyển động từ trạng thái đầu tới trạng thái cuối. Lời thoại giữ đúng ngôn ngữ của kịch bản ngay cả khi phần miêu tả gửi model dùng tiếng Anh. Cấu hình `language` áp dụng cho người làm phim, `format.prompt_language` cho prompt. Có thể đặt `video_prompt_language` riêng cho video trong hồ sơ sản xuất.

Khi có nhiều ảnh, đánh số theo đúng thứ tự câu lệnh sẽ gửi. [Vai trò và thứ tự tham chiếu](vai-tro-anh-tham-chieu.md) giải thích phạm vi của từng ảnh. Nếu dùng nhóm `GROUP-*`, liệt kê rõ các cú thành viên và kiểm tra tổng thời lượng. Với Flow2API, giọng thuyết minh và nhạc riêng được nhập khi dựng; âm thanh của clip có thể giữ nguyên.

### Một cú máy từ phân cảnh đến prompt video

Ví dụ sau gắn cùng mã cú máy và thời lượng sáu giây vào hai tài liệu. Người viết đã mô tả một mẫu ảnh bàn tay và chọn tạo video từ văn bản.

```markdown
## SHOT-EP001-001 · Đưa vé lên sáng

- Nguồn: EP001-SC001
- Thời lượng: 6s
- Mục đích: Chuyển sự chú ý từ tiếng còi báo phà rời bến sang nét mực trên tấm vé.
- Cỡ cảnh/Vị trí máy: Cận cảnh bàn tay phải ngang mép ghế, nhìn hơi chếch từ bên trái.
- Chuyển động máy: Cố định.
- Điểm đầu: Vé nằm ngang trên ngón trỏ, bàn tay sát mép ghế.
- Hành động: Khi còi vang lên, An xoay cổ tay về phía đèn.
- Điểm cuối: Tấm vé nghiêng bắt ánh hổ phách. Ngón tay giữ nguyên.
- Mục prompt ảnh: IMG-AN-TAY[Bàn tay An](Chi phối: vết chai trên ngón cái)
- Ảnh tham chiếu đầu vào: Không (Văn bản thành video)
- Thiết kế xuất hiện: [Thiết kế hình ảnh.md]·Nhân vật "An"(Chi phối: bàn tay); Bối cảnh "Bến phà"(Chi phối: đèn và ghế)
- Âm thanh: Còi phà xa và nước vỗ. Không thoại.

### Prompt khung đầu

> Khung hình dọc. Bàn tay An giữ tấm vé ướt ngang mép ghế gỗ ở bến phà. Ánh hổ phách hắt từ trái lên đốt ngón cái. Lan can xanh mờ ở hậu cảnh.
```

```markdown
## MOTION-EP001-001 · Đưa vé lên sáng

- Phân cảnh: SHOT-EP001-001
- Thời lượng: 6s
- Cách tạo: Văn bản thành video
- Ảnh tham chiếu đầu vào: Không (Văn bản thành video)
- Hình ảnh mở đầu: Bàn tay An giữ tấm vé ướt ngang mép ghế.
- Khung hình đầu: Ngón cái giữ góc vé. Ánh đèn hắt từ trái.
- Diễn biến hành động: Còi phà vang. An xoay cổ tay về phía đèn, giấy thấm nước khẽ rung.
- Điểm cuối: Tấm vé nghiêng đứng yên trong ánh hổ phách.

### Prompt có thể sao chép

> Một cú máy dọc cố định, dài sáu giây. Bến phà miền Tây sau mưa, cận bàn tay phải của An cầm tấm vé ngang ghế gỗ. Còi phà xa vang lên. Cô từ từ xoay cổ tay về bên trái, để ánh hổ phách xuyên qua tờ giấy ướt. Nét mực hiện lên trước khi bàn tay dừng. Giữ tiếng nước vỗ mạn, không lời thoại, không chèn chữ.
```

### Khai báo ảnh có sẵn

Khi dùng văn bản để tạo video và chưa viết prompt ảnh riêng, giữ tên những mục thiết kế xuất hiện trong khung.

```markdown
- Mục prompt ảnh: Không
- Ảnh tham chiếu đầu vào: Không (Văn bản thành video)
- Thiết kế xuất hiện: [Thiết kế hình ảnh.md] · Nhân vật "An" (Chi phối: bàn tay).
```

Khi đã có ảnh chụp riêng và không cần viết prompt để tạo lại ảnh đó, khai báo đường dẫn tương đối tính từ thư mục dự án, thứ tự đính kèm và phạm vi kiểm soát. Các đường dẫn dưới đây minh họa tên tệp bạn cần cung cấp.

```markdown
- Mục prompt ảnh: Không
- Ảnh tham chiếu đầu vào: REF-TAY (Thứ tự: 1) · Đầu vào/ban-tay.png[Bàn tay An] (Vai trò: Ngoại hình; Chi phối: vết chai trên ngón cái; Không được chi phối: góc máy).
```

Khi ảnh sinh từ một prompt đã được lưu về máy, giữ cả mã prompt và đường dẫn ảnh thực tế.

```markdown
- Mục prompt ảnh: IMG-AN-TAY[Bàn tay An] (Chi phối: vết chai trên ngón cái)
- Ảnh tham chiếu đầu vào: REF-TAY (Thứ tự: 1) · Đầu vào/ban-tay.png[Bàn tay An] (Vai trò: Ngoại hình; Chi phối: vết chai trên ngón cái; Không được chi phối: góc máy).
```

## Kiểm tra

Chạy `creator_markdown_check.py` trên thư mục tập. Thêm `--partial` khi đang soạn dở. Lỗi cấu trúc có thể tái hiện, như tham chiếu không tồn tại hoặc thời lượng hai tài liệu lệch nhau, sẽ chặn bản bàn giao. Cảnh báo về nhịp thoại hay cách dùng tên cần đối chiếu lại với nguyên tác, nội dung và ý đồ của người viết.
