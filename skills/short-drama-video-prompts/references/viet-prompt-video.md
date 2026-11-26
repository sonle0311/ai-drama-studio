# Viết prompt cho một cú máy

Đọc mục tương ứng trong `Phân cảnh.md`. Ghi mã liên kết, nguồn và thời lượng trong phần dành cho người làm phim. Phần `### Prompt có thể sao chép` là lời mô tả thực sự gửi cho model. Giữ nguyên hành động đã chốt, người nói, lời thoại, trạng thái đầu và cuối của cú (`VID-01`, `VID-29`). [Quy cách mục MOTION và GROUP](quy-cach-tai-lieu.md)

## Bắt đầu từ thứ có trong hình

- **Từ văn bản.** Đặt nhân vật ở một vị trí cụ thể, tương quan với một vật trong cảnh. Cho biết cỡ cảnh, nguồn sáng và trạng thái đạo cụ ở khung đầu. Chọn những nét nhận diện giúp người xem theo được hành động trong cú.
- **Từ ảnh.** Ghi ảnh đầu vào thực và vai trò của nó. Ảnh khung đầu có thể mang vị trí, trang phục và bố cục. Ảnh nhận diện chỉ chi phối nhân vật đã chỉ định. Viết diễn biến tiếp theo trong phạm vi ảnh được giao. Những chi tiết bắt buộc mà ảnh không mang vẫn phải thể hiện trong prompt (`VID-03`, `CON-07`).
- **Nhiều ảnh.** Đánh số theo thứ tự đính kèm. Giữ cách gọi một nhân vật nhất quán từ đầu đến cuối. Tách vai trò về nhận dạng, trang phục, bối cảnh, khung đầu và khung cuối khi các ảnh khác nhau phụ trách từng phần (`VID-17`). Ví dụ ảnh nhận diện không cho phép đổi ánh sáng bến phà thành ánh sáng trong studio. [Chọn chế độ Flow2API](flow2api.md)

## Viết diễn biến mà máy quay có thể ghi nhận

Chỉ ra tình thế trước khi chuyển động, thay đổi chính và kết quả thấy được. Nếu hai người trao một vật nhỏ, một góc nhìn qua vai có thể giữ bàn tay và vật trong khung. Sau khi vật đổi chủ, cho người xem thấy bàn tay của người nhận giữ nó. Tách chuyển động máy khỏi chuyển động nhân vật. Khi có nhiều động tác phụ, để chúng dẫn mắt về cùng trọng tâm.

Với cảnh hành động dàn dựng, dùng góc máy, che khuất, phản ứng và tiếng ngoài hình để làm rõ diễn biến. Với cảnh có chữ, ghi phần chữ nào sẽ được thêm ở bước dựng. Người dùng càng cần đọc chính xác mã vé hoặc ngày tháng, càng cần dành một khung ổn định và vùng chữ có thể sử dụng được. Khi có phương án thay đổi bố cục, ghi nó ở phần bàn giao để người xem trước có thể chọn.

## Lời thoại và nội dung gửi đi

Chép đúng lời đã chốt trong nguồn (`VID-25`), xác định ai nói trong hình và ai chỉ có tiếng. Không đặt đường dẫn, mã quy tắc, mã cảnh hay ghi chú sửa bản nháp vào phần prompt gửi model (`VID-22`). Giữ tiếng gốc của clip nếu phù hợp. Nếu có giọng kể hay nhạc cung cấp riêng, chỉ dẫn người dựng trong `Danh sách dựng.md`. [Chỉ dẫn máy quay và âm thanh](may-quay-am-thanh-va-tinh-lien-tuc.md)

**Ví dụ từ một ảnh khung đầu đã chốt**

> Khung dọc tại quầy vé bến phà lúc chạng vạng. An đang giữ mép tấm vé ướt dưới ngọn đèn. Khi còi phà vọng lên từ bên trái, cô xoay nhẹ cổ tay đưa vé về phía ánh sáng. Nét mực hằn dần hiện ra. Mắt cô dừng lại ở một điểm trên vé, bàn tay cũng khựng lại. Máy giữ nguyên cỡ cận để thấy ánh nhìn và mép giấy. Nghe tiếng nước vỗ mạn sau hồi còi.

Ảnh đã cung cấp nhận diện của An. Sự thay đổi cần kiểm ở bản xem trước là động tác xoay tay, phản ứng khi thấy mực và tư thế cuối. Nếu clip bỏ mất phản ứng, xác định xem phải sửa prompt, đổi khung đầu hay tách cú. [Ước lượng nhịp diễn xuất](nhip-dien-xuat-va-hanh-dong.md)
