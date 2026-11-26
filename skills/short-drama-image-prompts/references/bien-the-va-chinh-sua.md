# Hướng dẫn về sơ đồ trang phục và chỉnh sửa chi tiết
## 1. Thay đồ, phân cảnh và sơ đồ trạng thái đạo cụ (`IMG-01` ~ `IMG-05`)

Đối với `Thiết kế hình ảnh.md` Các tạo hình, góc quay hoặc trạng thái của đạo cụ đã được xác nhận và có thể tái sử dụng, phân cảnh, kịch bản, hướng dẫn, dựng phim, tính liên tục, điểm vào/ra, khung đầu/khung cuối. (Ví dụ: biểu cảm một lần trong một cảnh cụ thể được xử lý riêng cho từng góc quay; số lần bắt đầu và kết thúc của một chuỗi cảnh và cách gọi từ góc quay cụ thể được xác định bởi...) `Thiết kế hình ảnh.md` và `Phân cảnh.md` Bảo trì, không áp dụng `Prompt ảnh.md` Liệt kê số lần lặp lại hoặc danh sách các cảnh quay cụ thể. `SHOT-...` Số máy quay:
- **Điểm trọng tâm:** Mục tiêu là làm rõ mối liên hệ giữa nhân vật/địa điểm/đồ vật cơ bản và trạng thái hiện tại; sử dụng cụm từ chính xác để xác định các đặc điểm cốt lõi không thay đổi (ví dụ: `### Prompt có thể sao chép`), tập trung vào các thay đổi trực quan mới, tránh lặp lại toàn bộ thông tin cơ bản và chỉ ghi lại sự khác biệt thực tế ở cuối câu.
- **Ba loại biểu đồ trạng thái:**
  - **Biểu đồ nhân vật mặc quần áo và bị thương:** Ghi rõ các lớp quần áo, kiểu tóc rối hoặc gọn, phạm vi nước mưa, vị trí vết máu hoặc băng bó, đồng thời xác định các đặc điểm xương mặt và phụ kiện không thay đổi (có thể tham khảo `Vai trò:Ngoại hình`).
  - **Biểu đồ phân cảnh và trạng thái môi trường:** Giữ nguyên vị trí cửa ra vào, khu vực chức năng và đồ vật cố định, chỉ thay đổi hướng nhìn, thời tiết (ngày/đêm, nắng/mưa), ánh sáng (mở/tắt công tắc, mất điện) hoặc các vật dụng tạm thời bị vứt ra (tham khảo `Vai trò:Bố trí không gian`).
- **Biểu đồ thay đổi trạng thái của đạo cụ**: Duy trì hình dạng và vật liệu gốc, ghi rõ góc mở/đóng, vết nứt, mức độ lộ của nội thất và vị trí in (chỉ cần thay đổi người cầm đạo cụ mà không cần phải dựng lại đạo cụ).
- **Biểu đồ trạng thái mới vs. chỉnh sửa cục bộ**: Ưu tiên biểu đồ trạng thái mới hoàn chỉnh sau khi lặp lại nhiều lần, đặc biệt là khi đã có biểu đồ ưng ý; nếu chỉ cần chỉnh sửa nhỏ, hãy sử dụng chỉnh sửa cục bộ.

## 2. Quy trình chỉnh sửa và biểu đồ chỉnh sửa (`craft_default`)

### Cách viết ngắn gọn về biểu đồ chỉnh sửa

Sau khi có biểu đồ gốc, hãy tải lên `REF-...` vào `- Tham chiếu:` (chia các thay đổi lớn thành các phần riêng; nếu thay đổi toàn bộ bố cục hoặc cấu trúc không gian, hãy dựng lại biểu đồ mới). Nội dung hướng dẫn tập trung vào ba việc, không cần liệt kê chi tiết các thay đổi:

1. **Khu vực mục tiêu và thay đổi cụ thể**: Chỉ rõ khu vực nào trên biểu đồ gốc được thay đổi, cũng như hình dạng, vật liệu, màu sắc và mức độ của biểu đồ sau khi thay đổi (ví dụ: `change the right sleeve below the elbow to rain-soaked dark forest-green fabric clinging to the forearm`);
2. **Các đặc điểm liền kề dễ bị thay đổi**: Chỉ ra các chi tiết liền kề khu vực thay đổi, những chi tiết dễ bị mô hình làm sai hoặc thay đổi (ví dụ: vết rỉ sét màu nâu nhạt ở cổ áo và tư thế da tay).
3. **Các yếu tố khác vẫn giữ nguyên:** Duy trì nguyên trạng các nhân vật, bố cục, ánh sáng và các chi tiết khác trong hình ảnh gốc (ví dụ: `keep the scorch mark at the right cuff and hand pose intact, keep everything else unchanged`).

### Sửa đổi trực tiếp và cập nhật file

Khi nhận được yêu cầu sửa đổi file `IMG-...` từ người sáng tạo:

1. **Đọc file mới nhất trên ổ đĩa:** Đọc lại file hiện tại `Thiết kế hình ảnh.md` Các mục tương ứng với `Prompt ảnh.md` Mục tiêu `IMG-...`, giữ lại các chỉnh sửa thủ công mà nhà sáng tạo có thể đã thực hiện, không sử dụng bản nháp cũ từ ngữ cảnh hội thoại để ghi đè lên tệp.
2. **Cung cấp hướng dẫn rõ ràng để cập nhật trực tiếp tệp, đồng thời đưa ra các lựa chọn:**
- Khi hướng dẫn cụ thể từ người sáng tạo được đưa ra (ví dụ: "Thay đổi bộ đồ thành màu xanh đậm, giữ lại vết hàn trên ống tay phải", "Thay đổi cảnh quay thành ánh sáng lạnh do mất điện"), hãy cập nhật trực tiếp mục tương ứng trong `Tập phim/<EP>/Prompt ảnh.md`, không cần phải lấy ý kiến trước;
- Chỉ khi yêu cầu mang tính rộng và trừu tượng (ví dụ: "Thêm chút yếu tố điện ảnh", "Tạo cảm giác áp lực hơn"), hãy đưa ra 2-3 hướng cụ thể về độ tương phản, bố cục hoặc tông màu để lựa chọn;
- Nếu việc sửa đổi liên quan đến ngoại hình nhân vật, bố trí cửa sổ và cửa cố định trong phòng, hoặc các thuật ngữ liên quan đến việc khóa/mở liên tục, hãy nhắc nhở đồng thời cập nhật kỹ năng trong `short-drama-assets` sang `Thiết kế hình ảnh.md`.
