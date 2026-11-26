# Định dạng tệp Prompt ảnh.md

Trong một dự án sản xuất, lưu các prompt tạo ảnh dùng chung vào `Tập phim/EP001/Prompt ảnh.md`, đổi mã tập cho phù hợp. Người làm phân cảnh có thể dẫn đến từng mục bằng mã `IMG-*`. Mã này xác định một yêu cầu tạo ảnh. Muốn biết đã có ảnh để đính kèm hay chưa, hãy kiểm tra tệp ảnh thực tế. Khi người dùng chỉ cần một vài prompt rời, có thể đưa ngay phần prompt và hướng dẫn đính kèm ảnh.

## Một mục ảnh

Đặt tiêu đề cấp hai theo mẫu `## IMG-AN-TAY · Bàn tay An`. Phần sau `IMG-` hoặc `REF-` dùng chữ cái Latin in hoa, chữ số và dấu gạch nối. Giữ nguyên mã và tên khi dẫn mục này từ tài liệu khác.

| Thành phần | Cách điền |
|---|---|
| `Vai trò` | Nên ghi ngắn gọn đặc điểm sẽ dùng lại, chẳng hạn vết chai, phom áo, bề mặt vật liệu hoặc hướng nhìn qua một căn phòng. |
| `Tham chiếu` | Bắt buộc. Ghi rõ tạo từ văn bản hay dùng một hoặc nhiều ảnh thật. |
| `### Prompt có thể sao chép` | Bắt buộc. Mỗi dòng nội dung trong mục bắt đầu bằng `>` ở đầu dòng. Viết phần có thể gửi trực tiếp tới model. Đặt mã tệp, đường dẫn, ghi chú công việc và danh sách kiểm tra ngoài khối này. |

Người làm phim đọc các trường tiếng Việt. Phần gửi model dùng ngôn ngữ ở `format.prompt_language` trong `short-drama.json`. Khi làm riêng lẻ, dùng ngôn ngữ prompt đã có của dự án hoặc ngôn ngữ người dùng yêu cầu.

```markdown
## IMG-AN-TAY · Bàn tay An

- Vai trò: Giữ đúng vết chai ở đốt ngón cái và đường gấp của bàn tay phải.
- Tham chiếu: Không có tham chiếu ngoài

### Prompt có thể sao chép

> Cận bàn tay phải của An, da rám nắng, một vết chai màu sáng ở đốt ngón cái. Lòng bàn tay nghiêng về phía máy, các ngón thả lỏng trên mặt ghế gỗ. Ánh đèn vàng chiếu từ trái, nền xám trung tính.
```

## Gắn một ảnh có sẵn

Dùng `REF-*` khi đã có tệp PNG, JPG, JPEG hoặc WebP trong dự án. Đường dẫn tính từ thư mục gốc dự án. Cho mỗi ảnh một mã, một số thứ tự, một vai trò chính, phần được phép chi phối và phần cần giữ độc lập với ảnh. Ví dụ dưới đây dùng một tệp do người làm phim cung cấp.

```markdown
- Tham chiếu: REF-BAN-TAY (Thứ tự: 1) · Đầu vào/ban-tay.png[Bàn tay mẫu] (Vai trò: Ngoại hình; Chi phối: vị trí vết chai; Không được chi phối: ánh sáng, tư thế).
```

Nối nhiều khai báo bằng dấu chấm phẩy rồi đánh số `Thứ tự` liên tục từ 1 theo thứ tự đính kèm. Mỗi ảnh chỉ chiếm một vị trí trong cùng một mục. Chọn một trong mười giá trị cho `Vai trò`.

`Ngoại hình`, `Chủ thể`, `Trạng thái tạo hình`, `Bố trí không gian`, `Bố cục`, `Tỷ lệ`, `Hiệu ứng`, `Khung hình đầu`, `Khung hình cuối`, `Phong cách`.

Dùng trường `Chi phối` để ghi tác dụng phụ nếu một ảnh giúp giữ được nhiều chi tiết. Dành phương án `PLAN-*` cho tệp phân cảnh khi người dùng sẽ gắn ảnh ở công cụ ngoài. Trong tệp prompt ảnh, khai báo ảnh có sẵn hoặc ghi `Không`, `Không có tham chiếu ngoài` hay `Không (tạo ảnh từ văn bản)`.

Xem cách chọn góc chụp và cấu trúc một bảng tham chiếu trong [hướng dẫn viết prompt ảnh](viet-prompt-anh-thiet-ke.md). Khi chỉnh một ảnh đã tạo hoặc tách nhiều phiên bản, xem [biến thể và chỉnh sửa](bien-the-va-chinh-sua.md).
