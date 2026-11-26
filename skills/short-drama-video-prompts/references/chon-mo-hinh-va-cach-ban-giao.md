# Chọn cấu hình và bàn giao prompt

Nếu chủ dự án chưa chọn model, viết bản mô tả chuyển động dùng được độc lập. Khi cần tạo clip thật, chốt model Omni hoặc Veo và chế độ tương ứng trên Flow2API. Ghi thông tin này trong hồ sơ dự án để các tập kế tiếp dùng cùng cách gắn tham chiếu. [Khả năng theo loại đầu vào](flow2api.md)

Xác định hình thức bàn giao trước khi viết prompt. Với tệp nằm trong dự án, ghi đường dẫn tương đối và vai trò của từng tệp. Với ảnh được gắn ở máy khác, ghi thứ tự ảnh và hướng dẫn gắn bên ngoài khối prompt. Với văn bản thành video, mô tả đủ chủ thể và bố cục để mở cảnh. Khi mất kết nối sau lúc xác nhận, lấy lại job theo mã đã ghi.

Với nhiều cú liên tiếp, một clip duy nhất cần nhịp chuyển cảnh và thời lượng được model chấp nhận. Dựng từng cú riêng sẽ cho phép thay một phản ứng hoặc thay đoạn cuối mà giữ các cú còn lại. Để nhạc hoặc một câu lồng tiếng chạy qua nhiều cú, nhập bản âm thanh một lần và đặt vào danh sách dựng.
