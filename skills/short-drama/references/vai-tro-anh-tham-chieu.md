# Chọn vai trò cho ảnh tham chiếu

Với mỗi ảnh, mô tả phần model cần giữ và phần được phép thay đổi ở cú hiện tại. Bức ảnh dùng để giữ hình dáng tay có thể cung cấp rất ít thông tin về tư thế, hướng máy hay bối cảnh.

```markdown
- Ảnh tham chiếu đầu vào: REF-TAY (Thứ tự: 1) · Đầu vào/ban-tay.png[Bàn tay An] (Vai trò: Ngoại hình; Chi phối: vết chai trên ngón cái; Không được chi phối: góc máy, ánh đèn).
```

Mã `REF-*` chỉ ảnh thật có thể đọc trong dự án. Mã `PLAN-*` giữ chỗ cho một mục `IMG-*` hoặc khung `SHOT-*` đã biết. Để sản xuất qua Flow2API, thay kế hoạch bằng ảnh thật và đúng thứ tự trước khi duyệt phiếu. Trường **Tham chiếu** của **Prompt ảnh.md** chỉ nhận ảnh thật hoặc **Không có tham chiếu ngoài**. Đánh số ảnh liên tục từ 1.

| Giá trị `Vai trò` | Phần thường được chi phối | Phần nên để cho cú hiện tại |
|---|---|---|
| `Ngoại hình` | Khuôn mặt, vóc dáng, dấu nhận dạng; hình dạng và vết cũ của đạo cụ | Động tác, bố cục, bối cảnh, chữ cần đọc |
| `Chủ thể` | Nhân vật hoặc vật thể chính trong chế độ model hỗ trợ ảnh chủ thể | Chuyển động, góc nhìn và diễn biến của cảnh |
| `Trạng thái tạo hình` | Quần áo của thời điểm cụ thể, vết băng, mức độ ướt, rách, đóng hoặc mở | Gương mặt cố định và cách bố trí vật xung quanh |
| `Bố trí không gian` | Vị trí cửa, lối đi, bàn ghế, quan hệ trước/sau | Ai đi qua và họ làm gì tại thời điểm này |
| `Bố cục` | Vị trí và kích thước chủ thể trong hình, khoảng trống, phía đặt máy | Nhận dạng, trang phục và chữ trên đạo cụ |
| `Tỷ lệ` | Kích thước tương đối giữa người, vật và bối cảnh | Phong cách, số người, kết quả hành động |
| `Hiệu ứng` | Hình dạng, chất liệu, vùng bao phủ của ánh sáng hoặc hiệu ứng | Hình dáng nhân vật và sự hiện diện của vật khác |
| `Khung hình đầu` | Vị trí, trạng thái và bố cục đúng lúc bắt đầu cú | Diễn biến còn chưa xảy ra |
| `Khung hình cuối` | Trạng thái đã chỉ rõ ở điểm kết của cú | Chi tiết không xuất hiện trong kịch bản hoặc phân cảnh |
| `Phong cách` | Bảng màu, vật liệu, nét cọ, độ cứng bóng, độ sâu trường ảnh | Nhận dạng người, sơ đồ phòng, động tác, nội dung chữ |

Một ảnh có thể giúp nhiều việc nhưng trường `Vai trò` chỉ nhận **một** giá trị. Ghi mục đích phụ ở `Chi phối`. Một đường dẫn hoặc một mục dự kiến chỉ chiếm một vị trí trong cùng khai báo. Ngoại lệ là cú lặp về đúng hình ban đầu, trong đó cùng một ảnh có thể dùng một lần cho `Khung hình đầu` và một lần cho `Khung hình cuối`. Dùng khung cuối thì phải có cả khung đầu. Kiểm tra thêm số lượng và kiểu ảnh mà model đang chọn nhận được.

Nếu trang phục giữ nguyên cả tập, một ảnh ngoại hình có thể khóa luôn chiếc áo. Khi áo ướt ở cảnh sau, tạo tham chiếu `Trạng thái tạo hình` cho thay đổi đó. Với điện thoại, viền vỏ sứt là đặc điểm ngoại hình còn màn hình đang sáng là trạng thái. Kiểm tra chữ, hình chìm, khung cắt và những vật thừa ngay trên tệp gốc trước khi gắn. [Chọn lúc hé lộ thông tin](tiet-lo-thong-tin.md) · [Bản chính và cú quay bổ sung](quay-bo-sung-va-phuong-an-thay.md)
