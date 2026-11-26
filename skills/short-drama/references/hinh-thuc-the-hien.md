# Từ định hướng hình ảnh đến cách sản xuất

Trong `short-drama.json`, `creator_authority.visual_direction` lưu định hướng hình ảnh và `creator_authority.production_profile` lưu các lựa chọn sản xuất. Để nhóm thiết kế, phân cảnh và viết prompt áp dụng được, hãy biến các lựa chọn này thành những gì nhìn thấy trong khung. Ví dụ, với phim vẽ nét mực, xác định cạnh nào giữ nét cứng, bóng nào được loang và lớp nào có chuyển động.

| Hình thức | Chi tiết cần giữ qua các cú | Quyết định khi làm chuyển động |
|---|---|---|
| [Phim người đóng](hinh-thuc/phim-nguoi-dong.md) | Vị trí vết bẩn, vết thương, đường cài áo và hướng sáng tại hiện trường | Theo bàn tay lúc cầm và buông vật. Để diễn viên hoàn thành động tác chính trong thời gian quay. |
| [Truyện tranh động 2D](hinh-thuc/truyen-tranh-dong-2d.md) | Dáng ngoài, độ dày nét viền, mảng màu và ranh giới vùng bóng | Tách nhân vật khỏi nền, chọn phần cử động và độ lệch giữa các lớp khi di máy. |
| [Hoạt hình 3D cách điệu](hinh-thuc/hoat-hinh-3d-cach-dieu.md) | Tỷ lệ đầu/thân, khối vật liệu, dáng đứng và điểm tay chân tiếp xúc với bề mặt | Cho thấy trọng lượng khi đặt chân hoặc nhấc một vật. Giữ đặc trưng cách điệu qua các góc. |
| [Tranh thủy mặc](hinh-thuc/tranh-thuy-mac.md) | Nét vào và ra của đầu bút, biên mực khô, khoảng giấy để trắng | Chọn vùng mực được loang và vùng phải đứng yên để còn đọc được hình. |
| [Chibi](hinh-thuc/chibi.md) | Tỷ lệ đầu/thân, dấu hiệu nhận dạng phóng đại và các mảng màu lớn | Tập trung vào một thay đổi dễ đọc trong hình, như tay buông đồ rồi hai má phồng lên. |
| [Hoạt hình Á Đông](hinh-thuc/hoat-hinh-a-dong.md) | Cấu trúc mặt, mắt và tóc của từng người, phản quang trong mắt, phụ kiện | Đối thoại nhẹ có thể dùng hình giữ với chuyển động miệng, tóc. Ở bước ngoặt cảm xúc, để nhân vật hoàn thành động tác. |

Với hình thức kết hợp, chỉ rõ phần nào thuộc cách nào. Một nhân vật 3D đứng trên nền 2D vẫn phải có đường viền, bóng đổ, độ sâu và hướng chuyển động hòa hợp. Chọn đặc điểm nhận diện còn thấy được ở cỡ cảnh dự kiến. Với cơ thể phi nhân, đổi thân xác, cảnh dưới nước hoặc không trọng lực, ghi trước trong `Thiết kế hình ảnh.md` cách cơ thể tạo lực và vật thể phản ứng. Người đi dưới nước có nhịp bước, tóc và quần áo khác người đang chạy trên bờ.

## Khi nào cần thử phong cách

Nếu người làm phim đã chốt cách thể hiện và có ảnh đối chiếu rõ, có thể bắt đầu viết thiết kế. Khi chỉ có yêu cầu trừu tượng như “hoài cổ”, chọn một đến ba loại khung đại diện theo điểm còn phân vân.

- Chân dung giúp so độ dễ nhận ra của khuôn mặt, nét vẽ và biểu cảm nhỏ.
- Bối cảnh chính giúp so hướng sáng, bảng màu và khoảng cách giữa tiền cảnh, trung cảnh và hậu cảnh.
- Một khoảnh khắc xung đột giúp kiểm tra tiền cảnh có che mất hành động, hay hiệu ứng sáng có kéo mắt ra khỏi nhân vật.

Với mỗi phương án, ghi chi tiết cố định như viền, vật liệu, màu chủ đạo, rồi ghi chi tiết có thể đổi theo cảnh như độ ấm, tương phản và khoảng trống. Nêu tác dụng kể chuyện và dấu hiệu cho thấy hình đã lệch phong cách. Sau khi chọn, chép các quyết định vào đầu `Thiết kế hình ảnh.md` và giao `short-drama-image-prompts` lập mục ảnh đại diện. Đây là hướng dẫn `craft_default`. [Các mức độ ràng buộc](tra-cuu-kinh-nghiem.md)
