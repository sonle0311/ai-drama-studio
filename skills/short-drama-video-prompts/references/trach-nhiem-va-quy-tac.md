# Trách nhiệm và quy tắc của bước viết prompt video

`short-drama-video-prompts` chịu trách nhiệm về từng mục `MOTION-*` và nhóm `GROUP-*` trong `Tập phim/<EP>/Prompt video.md`. Lấy khung đầu, điểm cuối, lời thoại và thời lượng từ bản phân cảnh đã chốt. Nếu cần thay đổi những thông tin này hoặc xác nhận ảnh mới, quay lại đúng mục của `short-drama-storyboard`. [Định dạng tài liệu](quy-cach-tai-lieu.md)

Script kiểm tra các ràng buộc có thể xác định từ dữ liệu (`structural_invariant`). Người duyệt xem hình, nghe tiếng và đối chiếu kịch bản cho các mục `reviewed_invariant`. Về cách làm, xem [viết prompt chuyển động](viet-prompt-video.md), [chọn model và cách bàn giao](chon-mo-hinh-va-cach-ban-giao.md), [diễn xuất và thời điểm hành động](nhip-dien-xuat-va-hanh-dong.md) và [máy quay, âm thanh, tính liên tục](may-quay-am-thanh-va-tinh-lien-tuc.md).

## Quy tắc cho video

| Mã | Loại | Nội dung |
| --- | --- | --- |
| VID-01 | structural_invariant | Mỗi `MOTION-*` trỏ đến một `SHOT-*` có thật trong **Phân cảnh.md** và ghi đúng **Thời lượng** của cú máy đó. |
| VID-03 | structural_invariant | Khi có `REF-*` hoặc `PLAN-*`, ghi **Cách tạo** là **Ảnh thành video**. Mỗi ảnh có thứ tự và một trong mười vai trò được chấp nhận. Mỗi mục có tối đa một ảnh **Khung hình đầu** và một ảnh **Khung hình cuối**. Có khung cuối thì phải có khung đầu. Khi ảnh đầu vào là **Không**, ghi **Văn bản thành video** và mô tả người, trang phục, không gian, bố cục, ánh sáng ở **Hình ảnh mở đầu**. |
| VID-04 | reviewed_invariant | Khi prompt viết rõ từng khoảng giây, các hành động liên tiếp phải phủ đủ thời lượng. Nếu hai hành động diễn ra đồng thời, chỉ tính phần thời gian chồng lên nhau một lần. |
| VID-05 | reviewed_invariant | Khi không ghi mốc giây, xem nhân vật có đủ thời gian thực hiện hành động, nói câu thoại và phản ứng trong khoảng đã chốt hay không. |
| VID-06 | reviewed_invariant | Nếu máy đang đứng yên rồi chuyển sang di chuyển, mô tả thời điểm đổi trạng thái để hai chỉ dẫn có thể thực hiện nối tiếp. |
| VID-11 | reviewed_invariant | Với biến dạng, nứt vỡ hoặc biến mất cục bộ, nói rõ tín hiệu khởi phát, phần thay đổi và kết quả. Nêu các chi tiết xung quanh cần giữ nguyên như khuôn mặt, đạo cụ, vật có chữ và mốc không gian. |
| VID-12 | reviewed_invariant | Khi viết bản quay bổ sung hay phương án khác, giữ mã `MOTION-*` của cú máy. Ghi bản nào cung cấp động tác, phản ứng, thoại, thời điểm hé lộ và điểm cuối. Nếu đổi diễn biến, trả về bước phân cảnh. |
| VID-13 | structural_invariant | Mọi cú máy vẫn có mục `MOTION-*`. Nhóm `GROUP-*` liệt kê thành viên đã tồn tại, trong cùng cảnh và liền nhau theo thứ tự phân cảnh. Thời lượng nhóm bằng tổng thành viên. Ảnh khai báo ở cấp nhóm dùng cùng cú pháp như ảnh ở từng cú. |
| VID-15 | structural_invariant | Một mục `MOTION-*` chỉ thuộc tối đa một nhóm và chỉ xuất hiện một lần trong nhóm đó. Các nhóm cùng những cú tạo riêng phải bao phủ toàn tập. |
| VID-17 | reviewed_invariant | Khi dùng nhiều ảnh, đánh số nhất quán và đối chiếu từng lần gọi ảnh trong prompt với đúng người, vật hoặc không gian của ảnh. |
| VID-19 | reviewed_invariant | Khi hồ sơ dự án quy định cụm từ kích hoạt cố định cho một cách tạo cụ thể, đặt cụm từ nguyên văn bên ngoài phần thoại của nhân vật. |
| VID-20 | reviewed_invariant | Các cú trong nhóm giữ cùng bối cảnh, thiết kế nhân vật và đạo cụ, cùng điểm đầu và cuối đã duyệt của từng cú. Muốn nối tiếp cử động, xem clip trước rồi chọn khung cuối thực tế làm ảnh đầu, hoặc nối bằng `extend` với `source_media_id` của clip Flow2API trước đó. |
| VID-22 | reviewed_invariant | Prompt có thể sao chép chỉ mô tả những gì cần quay và nghe, cùng giới hạn hình ảnh thật sự cần thiết. Mã nội bộ, đường dẫn, ghi chú giao việc nằm ở metadata. Khi tránh phụ đề ngoài ý muốn, vẫn giữ chữ trong khung đã được kịch bản duyệt. |
| VID-24 | reviewed_invariant | Có thể điều chỉnh bộ ảnh từ phân cảnh theo hạn mức đầu vào của model. Mỗi ảnh có vai trò rõ. Chọn cấu hình đúng cho khung đầu, đầu và cuối, hoặc bộ ảnh nhân vật và bối cảnh. |
| VID-25 | reviewed_invariant | Lời thoại được dẫn trực tiếp ở từng cú hoặc ở nhóm phải đúng với lời đã chốt trong kịch bản hay tài liệu thiết kế. Xác định đúng người đang nói và phân biệt thoại trong hình, thoại ngoài hình và lời dẫn. |
| VID-27 | structural_invariant | Khi đọc hồ sơ có dòng **Âm thanh tham chiếu**, kiểm tra đường dẫn trỏ tới **Giọng tham chiếu** đã đăng ký cho nhân vật, vai trò **Âm sắc**, một tệp cho mỗi nhân vật trong mục. Mã ảnh và âm thanh phải riêng biệt, thứ tự của mỗi loại bắt đầu từ 1, phạm vi chi phối phải rõ. Dùng bản thu này để đối chiếu tại máy. Tác vụ video Flow2API hiện nhận ảnh làm đầu vào, nên giữ bản thu riêng ở khâu dựng. |
| VID-29 | reviewed_invariant | Giữ điểm đầu, điểm cuối, thoại và hình nối tiếp từ bản phân cảnh. Khi cần đổi, trả lại đúng kỹ năng sở hữu tài liệu để sửa trước khi chốt prompt. |

## Tính liên tục

| Mã | Loại | Nội dung |
| --- | --- | --- |
| CON-01 | reviewed_invariant | Giữa hai cú hoặc hai cảnh nối nhau, điểm cuối của cú trước và điểm đầu của cú sau phải khớp về vị trí, hướng nhìn, vật đang cầm và môi trường. Nếu cố ý nhảy thời gian hoặc cắt gián đoạn, ghi rõ lý do. |
| CON-02 | reviewed_invariant | Giữ nhất quán những gì nhân vật biết, vết thương, vết bẩn, người giữ đạo cụ, trạng thái đóng/mở, thời tiết, ánh sáng và không gian. Mỗi thay đổi qua điểm cắt cần có căn cứ trong kịch bản. |
| CON-07 | reviewed_invariant | Mỗi khóa liên tục trong `Thiết kế hình ảnh.md` có mã `LOCK-*` duy nhất, phạm vi cú máy/mục ảnh và cụm từ cố định. Kiểm tra cấu trúc và mã tham chiếu bằng script. Người duyệt đối chiếu cụm từ trong prompt khung đầu và prompt video. Ảnh khung đầu hoặc tham chiếu chủ thể/trang phục đã khóa đúng chi tiết có thể thay mô tả lặp lại. Tham chiếu chỉ chi phối phong cách hoặc bố cục vẫn cần mô tả chi tiết đó. |
