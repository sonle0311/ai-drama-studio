# Định dạng tệp Phân cảnh.md

Trong dự án sản xuất, ghi các cú máy của mỗi tập vào `Tập phim/EP001/Phân cảnh.md`. Kịch bản cung cấp mã cảnh. Tệp này quyết định cách quay từng cú, chốt khung hình đầu và cung cấp dữ liệu cho người viết prompt video. Khi người dùng chỉ cần phác thảo vài góc máy, có thể mô tả trực tiếp nhịp hình và chuyển động.

## Bố cục của tập

Mỗi cú bắt đầu bằng tiêu đề cấp hai, chẳng hạn `## SHOT-EP001-001 · Đưa vé lên sáng`. Đuôi mã `SHOT-`, `REF-` và `PLAN-` chỉ chứa chữ cái Latin in hoa, chữ số và dấu gạch nối. Nếu chủ ý bỏ hẳn một cảnh trong kịch bản, khai báo trước cú máy đầu tiên. Có thể nối nhiều cảnh bỏ bằng dấu chấm phẩy.

```markdown
- Cảnh không quay: EP001-SC003 (Lý do: cuộc điện thoại đã được nghe trọn qua cảnh trước)
```

Ghi chú tổng thời lượng và những việc cần đạo diễn quyết định có thể để trong phần phản hồi hoặc dưới một tiêu đề cấp hai riêng ở cuối tệp. Đặt ghi chú sau tiêu đề này để bộ đọc phân biệt với prompt khung hình cuối cùng.

## Một cú máy

Các trường có thể đổi thứ tự. Có thể viết tên trường dạng thường hoặc in đậm. Giữ nguyên các tên dưới đây để bàn làm phim và bộ kiểm tra đọc được cùng một cú.

```markdown
## SHOT-EP001-001 · Đưa vé lên sáng

- Nguồn: EP001-SC001
- Thời lượng: 6s
- Mục đích: Cho khán giả nhận ra nét mực sau khi nghe còi phà.
- Cỡ cảnh/Vị trí máy: Cận cảnh bàn tay phải ngang mép ghế, nhìn chếch từ trái.
- Chuyển động máy: Cố định.
- Điểm đầu: Vé ướt nằm ngang trên ngón trỏ, bàn tay sát mép ghế.
- Hành động: Khi còi vang, An xoay cổ tay về phía đèn.
- Điểm cuối: Tấm vé nghiêng bắt ánh sáng. Ngón tay dừng.
- Âm thanh: Một tiếng còi phà từ xa, nước vỗ nhẹ bên mạn. Không thoại.
- Mục prompt ảnh: IMG-AN-TAY[Bàn tay An] (Chi phối: vết chai ở đốt ngón cái)
- Ảnh tham chiếu đầu vào: Không (Văn bản thành video)
- Thiết kế xuất hiện: [Thiết kế hình ảnh.md] · Nhân vật "An" (Chi phối: bàn tay); Bối cảnh "Bến phà" (Chi phối: mép ghế và hướng đèn)

### Prompt khung đầu

> Khung dọc, cận bàn tay phải của An đang giữ tấm vé ướt ngang mép ghế gỗ. Vết chai sáng màu trên đốt ngón cái. Ánh đèn vàng rọi từ trái, nét mực vẫn chìm trong giấy.
```

- **Bộ kiểm tra đọc** `Nguồn`, `Thời lượng`, `Ảnh tham chiếu đầu vào`, `Thiết kế xuất hiện` và mục `### Prompt khung đầu`. Mở đầu trường nguồn bằng đúng mã cảnh trong `Kịch bản.md`. Ghi thời lượng bằng giây khi đã chốt và đánh dấu rõ phần còn chờ quyết định ở bản nháp.
- **Để dựng được cú**, ghi việc khán giả cần nhìn thấy, cỡ cảnh, vị trí máy, chuyển động, trạng thái đầu và cuối, hành động cùng âm thanh. Nếu có chữ xuất hiện trong hình, thêm `Chữ trên hình` và đối chiếu với dòng `[Chữ trên hình]` trong kịch bản.
- **Khi dùng một mục ảnh**, ghi `Mục prompt ảnh` với mã `IMG-*` và tên đúng như tiêu đề trong `Prompt ảnh.md`. Có thể ghi `Không` hoặc bỏ trường nếu cú này không dùng mục ảnh nào.
- **Khi cần cố định cả bố cục kết**, thêm `### Prompt khung cuối`. Mỗi phần prompt chỉ chứa các dòng trích dẫn bắt đầu bằng `>` ngay đầu dòng. Viết một khoảnh khắc đứng yên ở đúng đầu hoặc cuối cú. Ngôn ngữ prompt theo `format.prompt_language` trong `short-drama.json` hoặc theo ngôn ngữ đã dùng trong dự án.

## Ai và vật gì có mặt trong khung

Trong `Thiết kế xuất hiện`, dùng đúng loại `Nhân vật`, `Tạo hình`, `Bối cảnh` hoặc `Đạo cụ` và chép nguyên tên mục từ `Thiết kế hình ảnh.md`. Mỗi mục ghi phần nhìn thấy trong cỡ cảnh hiện tại. Khi trang phục có hồ sơ `Tạo hình` và lên hình, liệt kê cả trang phục để áp dụng đúng khóa liên tục. Nếu chỉ thấy đôi mắt và trang phục nằm ngoài khung, ghi phần mắt của nhân vật. Một người xuất hiện ở xa vẫn cần ghi tên khi khán giả phải nhận ra họ.

Để phân biệt người được nhắc tới với người thực sự lên hình, có thể thêm `; Ngoài hình: Nhân vật "Mai"` sau các mục trong khung. Ghi `Không` nếu không có mục thiết kế nào xuất hiện. Nếu đạo cụ cần giữ qua nhiều cú nhưng chưa có hồ sơ, giữ nhất quán miêu tả và nêu rõ mục cần bổ sung cho `short-drama-assets`.

## Ảnh thật, ảnh dự kiến và ảnh còn thiếu

Trước khi ghi, kiểm tra tệp người dùng cung cấp, `Tập phim/EP001/Kết quả sản xuất/` và các đường dẫn đã có. Với ảnh thật, dùng `REF-*` và đường dẫn tương đối từ gốc dự án (PNG, JPG, JPEG hoặc WebP). Khi người dùng sẽ tự gắn ảnh trong công cụ ngoài, dùng `PLAN-*` cùng mã của một mục `IMG-*` hoặc khung đầu của cú `SHOT-*` đã có. Đối với `IMG-*`, tên trong ngoặc vuông phải khớp tiêu đề của mục ảnh.

```markdown
- Ảnh tham chiếu đầu vào: REF-TAY (Thứ tự: 1) · Đầu vào/ban-tay.png[Bàn tay An] (Vai trò: Ngoại hình; Chi phối: vết chai; Không được chi phối: góc máy); PLAN-BEN (Thứ tự: 2) · IMG-BEN-PHA[Bến phà đêm] (Vai trò: Bố trí không gian; Chi phối: vị trí đèn và ghế; Không được chi phối: tay người).
```

Mỗi ảnh chỉ chiếm một vị trí, trừ cú lặp cố ý dùng cùng một ảnh cho cả khung đầu và khung cuối. Đánh số liên tục từ 1 theo thứ tự gắn thực tế. Mỗi vị trí có đúng một `Vai trò`, một phạm vi `Chi phối` và một phạm vi `Không được chi phối`. Những giá trị vai trò được chấp nhận là `Ngoại hình`, `Chủ thể`, `Trạng thái tạo hình`, `Bố trí không gian`, `Bố cục`, `Tỷ lệ`, `Hiệu ứng`, `Khung hình đầu`, `Khung hình cuối` và `Phong cách`.

Một cú dùng tối đa một ảnh khung đầu, một ảnh khung cuối. Nếu gắn khung cuối, phải có khung đầu. Khi công cụ giới hạn số ảnh, ưu tiên khung đầu và chủ thể thực hiện hành động, tiếp đến đạo cụ hoặc bối cảnh cần nhận ra. Quyết định theo nội dung thực sự nhìn thấy trong cỡ cảnh.

| Tình huống | Giá trị của `Ảnh tham chiếu đầu vào` |
|---|---|
| Đã quyết định tạo từ văn bản | `Không (Văn bản thành video)` hoặc `Không` |
| Đang chờ một ảnh | `Không (Ảnh tham chiếu cần bổ sung: bàn tay An)` |
| Có một số ảnh, còn thiếu ảnh khác | Giữ các khai báo hiện có, nối thêm `; Ảnh tham chiếu cần bổ sung: vé ướt`. |
| Gửi ảnh thật để sản xuất | Khai báo `REF-*` tới tệp có thể đọc. Kiểm tra đúng thứ tự trước khi gửi. |
| Người dùng tự gắn ở công cụ ngoài | Ghi `PLAN-*`. Để sản xuất trong dự án, đưa ảnh về máy rồi cập nhật thành `REF-*`. |

Các nguyên tắc về trục, vị trí người và hướng nhìn được minh họa trong [bố trí cảnh](bo-tri-khong-gian.md). Xem [một cảnh từ kịch bản đến khung hình đầu](vi-du-tu-kich-ban-den-khung-hinh.md) để đối chiếu quyết định quay với kết quả.
