# Viết cho Omni và Veo

Flow2API nhận một tác vụ tạo video và trả về mã job. Chọn model và tỷ lệ khung theo đúng quyền được cấp trên gateway. Mỗi lần tạo trả về một tệp. Các lựa chọn dùng trong phiếu đã duyệt gồm `model`, `aspect`, `duration`, `mode` và, khi có tác vụ nối hoặc sửa, `source_media_id`.

| Chất liệu | Cách viết |
|---|---|
| Chỉ có văn bản | Với Omni, dùng `auto`. Với Veo, dùng `t2v`. Nêu chủ thể, bố cục lúc mở cảnh, một hành động chính, hướng máy và điểm kết. |
| Có khung đầu hoặc khung đầu và cuối | Dùng `i2v`. Ảnh đầu và cuối có thứ tự. Mô tả diễn biến giữa hai trạng thái, giữ hướng nhìn và hoạt động của bàn tay. |
| Có bộ ảnh nhân vật, trang phục hoặc không gian | Omni nhận ảnh ở chế độ `auto`. Một số model Veo nhận `r2v`. Nêu rõ mỗi ảnh chi phối điều gì, để ảnh phục trang không vô tình đổi khuôn mặt hay bối cảnh. |
| Tiếp tục một clip Flow đã tạo | Chọn chế độ nối hoặc sửa của model có hỗ trợ và truyền `source_media_id` mà Flow đã cấp cho clip gốc. Mã job phục vụ truy vấn tiến độ; mã media mới xác định clip nguồn. |

Nếu clip có thoại, nêu rõ người nói và viết nguyên văn câu thoại trong dấu ngoặc kép. Ví dụ: “Máy cố định ngang mặt bàn. Khi tờ vé bắt ánh đèn, An nhìn ra bến và nói khẽ bằng tiếng Việt: ‘Khoan đã.’ Giữ tiếng nước vỗ.” Khi overdub bằng tệp riêng, ghi quyết định ấy trong danh sách dựng, tránh yêu cầu model tạo một câu thoại thứ hai.

Đọc kết quả xem trước của tác vụ trước khi gửi. Công cụ kiểm tra tổ hợp cụ thể của model, chế độ, số ảnh và thời lượng. Nếu độ dài yêu cầu vượt khả năng của một lần tạo, chia cảnh tại một hành động có thể nối hình hoặc dựng từ nhiều clip.
