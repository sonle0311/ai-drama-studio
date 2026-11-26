# Cấu trúc tệp Prompt video.md

Lưu bản hoàn chỉnh tại `Tập phim/<EP>/Prompt video.md`. Ví dụ, mỗi cú máy trong `Tập phim/EP001/Phân cảnh.md` có một mục chuyển động tương ứng trong `Tập phim/EP001/Prompt video.md`. Có thể viết một prompt nháp riêng trước khi đưa vào cấu trúc này.

## Mỗi cú máy có một mục MOTION

Dùng tiêu đề cấp hai theo mẫu `## MOTION-EP001-001 · Tên cú máy`. Giữ mã duy nhất trong tập, dùng chữ in hoa không dấu, số và gạch nối cho phần mã. Tên sau dấu `·` viết tự nhiên bằng tiếng Việt.

| Trường | Nội dung cần ghi |
| --- | --- |
| `Phân cảnh` | Mã `SHOT-*` hiện có trong bản phân cảnh của tập. |
| `Thời lượng` | Thời lượng đã chốt của đúng cú máy đó, chẳng hạn `6s`. |
| `Cách tạo` | Ghi `Văn bản thành video` khi tạo từ prompt thuần. Ghi `Ảnh thành video` khi mục có ảnh thật hoặc kế hoạch đính kèm ảnh. |
| `Ảnh tham chiếu đầu vào` | Ghi `Không` khi tạo từ văn bản. Với ảnh, liệt kê các mục `REF-*` hoặc `PLAN-*` theo thứ tự đính kèm. |
| `Hình ảnh mở đầu` | Với chế độ văn bản thành video, ghi rõ người, trang phục, vị trí, bố cục và ánh sáng của khung đầu. Có thể lược trường này khi đã dùng ảnh làm khung đầu. |
| `Khung hình đầu`, `Diễn biến hành động`, `Điểm cuối` | Ba trường mô tả giúp đối chiếu động tác, hướng nhìn và vị trí cuối với cú máy kế tiếp. |
| `### Prompt có thể sao chép` | Mỗi mục có đúng một tiểu mục này. Mỗi dòng nội dung bắt đầu bằng `>` sát lề trái. Đặt giải thích, mã và đường dẫn bên ngoài khối trích dẫn. |

Ví dụ cho một cú máy dài sáu giây, với tiếng Việt là ngôn ngữ prompt của dự án.

```markdown
## MOTION-EP001-001 · Lá thư dưới cửa

- Phân cảnh: SHOT-EP001-001
- Thời lượng: 6s
- Cách tạo: Văn bản thành video
- Ảnh tham chiếu đầu vào: Không
- Hình ảnh mở đầu: An ngồi trên sàn hành lang, bên trái khung hình. Một phong bì trắng vừa lọt qua khe cửa bên phải. Ánh sáng chiều rọi sát mặt sàn.
- Khung hình đầu: Phong bì dừng cách đầu gối An một gang tay.
- Diễn biến hành động: An đưa tay phải nhặt phong bì, chợt nghe tiếng chìa khóa và ngẩng lên.
- Điểm cuối: An nhìn tay nắm cửa, phong bì còn trong tay phải.

### Prompt có thể sao chép
> Khung dọc, máy cố định sát sàn. An ngồi bên trái, phong bì trắng nằm cạnh cửa bên phải trong vệt nắng chiều. An dùng tay phải nhặt phong bì. Tiếng chìa khóa lách cách sau cánh cửa. An dừng tay, ngẩng nhìn tay nắm cửa. Giữ hình ở ánh mắt An, phong bì vẫn trong tay phải.
```

## Khai báo ảnh và chi tiết cần giữ giữa các cú máy

Mỗi ảnh có một mã, một số thứ tự bắt đầu từ 1 và một vai trò chính. Trong cùng trường, nối nhiều khai báo bằng dấu chấm phẩy. Có thể dùng ngoặc thường và dấu hai chấm trên bàn phím. Hai dòng sau minh họa hai lựa chọn riêng cho cùng khung đầu.

```text
- Ảnh tham chiếu đầu vào: REF-AN (Thứ tự: 1) · Đầu vào/Ảnh/an.png [An] (Vai trò: Khung hình đầu; Chi phối: hướng nhìn và vị trí tay; Không được chi phối: diễn biến hành động)
- Ảnh tham chiếu đầu vào: PLAN-AN (Thứ tự: 1) · IMG-AN [An] (Vai trò: Khung hình đầu; Chi phối: hướng nhìn và vị trí tay; Không được chi phối: diễn biến hành động)
```

`REF-*` trỏ tới ảnh PNG, JPEG hoặc WebP thật, tính đường dẫn từ gốc dự án. `PLAN-*` trỏ tới một mục `IMG-*` hoặc `SHOT-*` có tên tương ứng trong tập và dành chỗ cho ảnh sẽ bổ sung. Trước khi giao tạo video, thay `PLAN-*` bằng `REF-*` của ảnh thực và đồng bộ trường **Ảnh tham chiếu đầu vào** ở cú máy liên quan trong bản phân cảnh.

Chọn vai trò trong các giá trị **Ngoại hình**, **Trạng thái tạo hình**, **Bố trí không gian**, **Bố cục**, **Tỷ lệ**, **Hiệu ứng**, **Khung hình đầu**, **Khung hình cuối**, **Chủ thể**, **Phong cách**. Khi gửi cả hai khung, đặt khung đầu ở vị trí 1 và khung cuối ở vị trí 2. Ghi phần ảnh được phép quyết định vào **Chi phối** và phần cần giữ độc lập vào **Không được chi phối**.

Đọc các mục `LOCK-*` đang áp dụng trong `Thiết kế hình ảnh.md`. Giữ đúng cụm từ cố định trong prompt khi hình được tạo từ văn bản hoặc ảnh chỉ cung cấp phong cách, bố cục. Nếu khung đầu đã mang đầy đủ đặc điểm đã khóa, hoặc ảnh chủ thể hay trạng thái tạo hình xác định đúng mục thiết kế, dành phần prompt cho diễn biến mới. Tên ảnh, phạm vi chi phối hoặc đường dẫn đã đăng ký giúp đối chiếu ảnh với đúng đặc điểm.

## Gộp các cú liên tiếp thành một clip

Giữ các mục `MOTION-*` để đối chiếu từng cú. Thêm mục `GROUP-*` phía sau nếu muốn gửi các cú liền nhau trong cùng cảnh thành một lần tạo. Liệt kê thành viên theo thứ tự phân cảnh, mỗi mục chỉ thuộc một nhóm. Thời lượng nhóm bằng tổng thời lượng các thành viên. Ví dụ dưới đây giả định hai cú liên tiếp, mỗi cú dài ba giây.

```markdown
## GROUP-EP001-01 · An nhặt thư rồi nhìn lên

- Thành viên: MOTION-EP001-002, MOTION-EP001-003
- Thời lượng: 6s
- Lý do: Hai cú nối nhau bằng tiếng chìa khóa và chuyển động ngẩng đầu.

### Prompt có thể sao chép
> Ba giây đầu, cận bàn tay phải của An nhặt phong bì trắng khỏi sàn hành lang. Tiếng chìa khóa vang lên bên phải. Cắt sang cận mặt trong ba giây tiếp theo, An ngẩng nhìn tay nắm cửa, cùng hướng ánh sáng chiều.
```

Nếu nhóm có ảnh đầu vào, thêm trường **Ảnh tham chiếu đầu vào** ở cấp nhóm. Khi bàn giao cho `short-drama-produce`, dùng `source` là đường dẫn tới **Prompt video.md** và `source_entry` là mã `MOTION-*` hoặc `GROUP-*` cần tạo. Người duyệt nhìn thấy prompt, tệp ảnh, thời lượng, model và tệp MP4 đích trước khi gửi.

## Chọn cấu hình Flow2API và bàn giao âm thanh

Với Omni 1.2, `auto` nhận văn bản cùng tối đa 10 ảnh trong 3–15 giây. `i2v` dùng khung đầu, cho phép thêm khung cuối ở thời lượng 3–10 giây. Với Veo 3.1, `t2v` tạo clip 4, 6 hoặc 8 giây và `i2v` tạo clip 4 hoặc 6 giây. Nếu một cú ngắn hơn mức model hỗ trợ, có thể quay dài hơn để cắt trong bản dựng hoặc gộp các cú thích hợp. Ghi thời lượng dựng đã chốt trong phân cảnh và chọn thời lượng tạo hợp lệ trong phiếu sản xuất. Xem thêm các chế độ ảnh tham chiếu, nối và chỉnh video trong [hồ sơ Flow2API](flow2api.md).

Đưa tiếng động tại hiện trường hoặc câu thoại cần có cùng hình vào chính prompt video. Với giọng đọc, thoại thu riêng hoặc nhạc nền, ghi mốc vào danh sách dựng và nhập tệp âm thanh bằng `short-drama-edit`. Bộ kết nối Flow2API của dự án nhận ảnh tham chiếu cho tác vụ video. Một bản thu mẫu của nhân vật có thể lưu làm tài liệu cho người thu âm hoặc biên tập. Tệp âm thanh đi vào bản dựng ở bước nhập tư liệu.
