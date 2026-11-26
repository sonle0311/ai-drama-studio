# Máy quay, âm hiện trường và điểm nối giữa hai cú

## Mô tả đường máy

Trước hết xác định ai hoặc vật gì phải nằm trong khung ở đầu và cuối cú. Với máy cố định, chỉ ra chủ thể đi vào, ra khỏi khung hoặc đến gần máy thế nào. Với máy di chuyển, nêu vị trí đầu, hướng, tốc độ tương đối và điểm dừng. Giữ các lệnh vận động tương thích trong cùng một khoảng thời gian (`VID-06`). Khi cần đổi từ tĩnh sang động, cho biết tín hiệu bắt đầu chuyển động. Ví dụ, “máy giữ ở ngang quầy. Khi ngón tay An nhấc khỏi con số, máy tiến chậm tới mép vé rồi dừng”.

Hình ảnh nên cho người xem đọc được ai đang nhìn gì và khoảng cách giữa họ đổi ra sao. Ở khung dọc, hai gương mặt có thể nằm ở hai lớp sâu để vẫn nhìn được tay đang đưa đồ. Khi phải đổi trục nhìn, dùng một khung giới thiệu vị trí mới trước khi cắt gần.

## Lời nói, giọng ngoài hình và âm nền

Chỉ ghi những âm người xem sẽ nghe được. Xác định người nói, người nghe, lúc người nói mở miệng và phản ứng ngay sau câu. Nếu một người nói còn những người khác im, nêu ai tiếp tục làm gì trong lúc nghe. Chép lời thoại nguyên văn. Với một tiếng ngoài cửa, hướng nhìn của nhân vật và khoảng lặng sau tiếng ấy có thể quan trọng hơn độ lớn của âm.

Tiếng đã có trong clip đi theo video đến bước dựng. Người dựng nghe cả hai phía của điểm cắt để phát hiện một tiếng còi lặp hoặc nền gió đổi đột ngột. Ghi rõ chỗ cần lấy giọng đọc và nhạc từ tệp riêng. Giọng kể ngoài hình có thể đặt vào lúc miệng của nhân vật đã ra khỏi khung. Khi chủ ý để câu thoại nối sang hình kế tiếp, ghi điểm bắt và điểm dừng ở danh sách dựng.

## Chọn khung đầu, khung cuối và nối tiếp

- Khi sinh từ ảnh, khung đầu mang theo vị trí và nhận dạng đã chốt. Mô tả hành động bắt đầu từ tư thế đó. Ghi phạm vi sử dụng riêng cho ảnh khung cuối nếu chế độ có nhận hai khung.
- Hai cú kế nhau có thể đổi cỡ cảnh hoặc góc nhìn. Giữ hướng di chuyển, người cầm vật, độ mở của cửa và nhịp hành động giữa điểm ra của cú trước và điểm vào của cú sau (`CON-01`). Gắn đúng ảnh của từng cú.
- Muốn nối dài *chính clip* hiện có, dùng chức năng nối tiếp khi gateway và model hỗ trợ. Flow2API cần định danh phương tiện của clip nguồn. Tệp MP4 trên máy và ảnh tách ra từ cuối clip có cách sử dụng khác nhau. [Thông số theo chế độ](flow2api.md)
- Nếu phải đổi thiết kế, lời thoại hoặc kết quả hành động, sửa ở tài liệu chịu trách nhiệm rồi cập nhật prompt (`VID-01`, `VID-29`). Một thay đổi nhỏ về phía mở cửa hoặc tay cầm chìa khóa có thể ảnh hưởng tới nhiều cú liên tiếp.
