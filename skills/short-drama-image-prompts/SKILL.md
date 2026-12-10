---
name: short-drama-image-prompts
description: Soạn prompt hình tham chiếu cho nhân vật, bối cảnh và đạo cụ.
license: MIT
---

# Viết prompt ảnh

Mỗi ảnh phải giải quyết một nhu cầu cụ thể: giữ khuôn mặt, xác định phục trang, bố trí căn phòng, trạng thái của đạo cụ hoặc thử phong cách. Dùng tên và đặc điểm đã chốt trong `Thiết kế hình ảnh.md`. Lưu sản phẩm ở `Prompt ảnh.md`. Với một bức tranh thử độc lập, có thể chỉ giao prompt và điều kiện sử dụng.

1. Chọn vai trò ảnh và những chi tiết cần nhìn rõ ở kích thước thực tế của tập phim. Một ảnh nhân vật toàn thân và một ảnh cận tay có thể phục vụ hai mục đích riêng.
2. Khi có nhiều góc của một nhân vật, giữ đường mắt, tỉ lệ người, trang phục và nguồn sáng thống nhất giữa các góc. Với bối cảnh, nêu hướng cửa, vị trí vật cố định và khoảng trống để đặt diễn viên.
3. Ghi rõ tệp tham chiếu và ranh giới của nó. Chẳng hạn ảnh vải chỉ chi phối chất liệu, còn ảnh nhận diện nhân vật mới quyết định gương mặt.
4. Trong `### Prompt có thể sao chép`, đặt câu mô tả hoàn chỉnh theo `short-drama.json#/format/prompt_language`. Phần hướng dẫn người dùng, mã mục, đường dẫn và trạng thái chờ duyệt để bên ngoài khối.
5. Khi cần sửa ảnh, mô tả chính xác vùng và chi tiết cần đổi cũng như phần phải giữ. Khi người dùng yêu cầu tạo ảnh, chuyển mục `IMG-*` đã chốt cho `short-drama-produce` để duyệt tác vụ Flow2API.

## Tra cứu theo công việc

- [Định dạng thẻ chuẩn (5-panel / 4-panel / 2-view) & Ảnh Rep khung hình](references/dinh-dang-the-chuan.md)
- [Cấu trúc tài liệu và ví dụ](references/quy-cach-tai-lieu.md)
- [Ảnh mẫu nhiều góc nhìn](references/viet-prompt-anh-thiet-ke.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)
- [Biến thể và sửa vùng ảnh](references/bien-the-va-chinh-sua.md)
