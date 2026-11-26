# Thiết kế bàn làm phim

## Mục đích

Dashboard giúp người viết, đạo diễn và người dựng biết mình đang ở tập nào, công đoạn nào cần xử lý tiếp. Nguồn dữ liệu là các tệp thật của dự án. Thay đổi trong trình soạn Markdown phải có thể nhìn thấy ở Dashboard và ngược lại.

## Điều hướng và nội dung

Trang tổng quan tập hợp các tập. Mỗi tập có các trang kịch bản, thiết kế, phân cảnh, prompt, phim và thẩm định. Dải nhịp phân cảnh thể hiện thời lượng tương đối của các cú máy. Chọn một cú để xem nguồn, thiết kế xuất hiện, mô tả hình và đường dẫn liên quan. Bộ lọc và tìm kiếm phải dùng được với tên tiếng Việt có dấu và hỗ trợ thao tác bằng bàn phím.

Mỗi thẻ hiển thị nhãn tiếng Việt. Mã như `SHOT-EP001-001` và `MOTION-EP001-001` cho phép người dùng truy từ phim về đúng dòng tư liệu ban đầu. Các trường trống thể hiện tài liệu chưa hoàn thành. Khi cần viết tiếp bằng AI, giao diện cung cấp yêu cầu có thể sao chép vào cuộc trò chuyện với agent.

## Sửa và lưu

Trang đọc dùng dữ liệu đã phân tích; lệnh sửa mở Markdown gốc. Người dùng lưu chủ động. Hệ thống kiểm tra phiên bản của tệp trước khi ghi, xử lý xung đột khi một tiến trình khác đã sửa và dùng thao tác thay thế nguyên tử. Văn bản từ dự án hiển thị bằng API văn bản của DOM để giữ nguyên các ký tự và tránh thực thi HTML.

## Ranh giới thực thi

Máy chủ Python chỉ lắng nghe trên loopback, kiểm tra Host và Origin, ràng buộc đường dẫn trong workspace và từ chối liên kết tượng trưng tới nội dung ngoài phạm vi. Mọi thao tác mới của máy chủ cần kiểm thử trực tiếp và qua HTTP. Xử lý ảnh/video có tính phí thuộc kỹ năng sản xuất Flow2API và có bước duyệt riêng. Tệp giọng đọc, nhạc và tiếng trong clip thuộc công đoạn dựng.

## Kiểm thử giao diện

Kiểm tra bằng trình duyệt thật ở cả màn hình hẹp và rộng. Kiểm tra nhãn dài tiếng Việt, dấu thanh, điều hướng bằng bàn phím, lưu khi có xung đột, chuyển tập và truy từ thẻ đến tài liệu nguồn. [Tập mẫu](examples/chuyen-pha-cuoi/README.md)
