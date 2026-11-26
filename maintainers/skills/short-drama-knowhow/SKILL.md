---
name: short-drama-knowhow
description: Dành cho người bảo trì chủ động gọi để đúc kết kinh nghiệm từ tư liệu có quyền đọc, kiểm chứng quy tắc và cập nhật hướng dẫn công khai.
license: MIT
---

# Tổng hợp kinh nghiệm và duy trì quy tắc sáng tác phim ngắn

> **Chỉ dành cho người quản lý (chỉ sử dụng rõ ràng)**: Kỹ năng này chỉ dành cho người quản lý chủ động yêu cầu, **cấm** bất kỳ môi trường nào tự động kích hoạt hoặc định tuyến trong quá trình sáng tạo phim ngắn thông thường, viết kịch bản hoặc yêu cầu xem xét. Để sáng tạo phim ngắn hàng ngày, hãy sử dụng các kỹ năng sáng tạo có sẵn trong thư mục `skills/`.

Tìm hiểu và phân tích cách nhà biên kịch, nhóm làm phim và đạo diễn biến ý tưởng thành kịch bản và phim hoàn chỉnh, sau đó tổng hợp kinh nghiệm sáng tạo có thể tái sử dụng thành hướng dẫn công khai, đồng thời loại bỏ các quy tắc cũ không còn hiệu quả.

## Quyền hạn và giới hạn phạm vi

- Chỉ đọc tài liệu không công khai khi người quản lý chủ động yêu cầu kỹ năng này và phiên làm việc hiện tại đã được cấp quyền truy cập chỉ đọc rõ ràng; kết nối, thông tin đăng nhập, tên nguồn và ghi chú nghiên cứu nội bộ chỉ được giữ trong khu vực làm việc được chỉ định của người quản lý, tuyệt đối không được ghi vào thư mục kỹ năng, thư viện kỹ năng công khai, bản nháp chưa được công bố hoặc mẫu thử. Ngừng đọc ngay lập tức nếu không có quyền hoặc không chắc chắn về quyền truy cập chỉ đọc; chỉ sử dụng các ví dụ giả để thực hành.
- Trong phiên làm việc chỉ đọc được ủy quyền rõ ràng của người quản lý, ngoài việc đọc các tài liệu như đề xuất dự án, dàn ý, kịch bản, thiết kế hình ảnh, hướng dẫn, phân cảnh, dựng phim và chỉnh sửa, bạn có thể xem hình ảnh, âm thanh, video để xác minh tính chính xác của nội dung; quy trình này không được sử dụng để khởi tạo các nhiệm vụ tạo nội dung truyền thông bên ngoài, tuyệt đối không kết nối bất kỳ nguồn nào không công khai trong môi trường công khai, và không được sao chép bất kỳ nội dung, tên tệp gốc, thuật ngữ độc quyền của dự án hoặc cụm từ từ văn bản từ khu vực được bảo vệ.

## Nguyên tắc cốt lõi và xác thực theo cấp

- **Ưu tiên đánh giá định tính (cửa chặn cứng vs cửa chặn mềm)**: Bối cảnh chủ đề, động cơ nhân vật, sự khác biệt thông tin, chi tiết diễn xuất, ý định của máy quay và hiệu suất thị giác được Agent đánh giá dựa trên bối cảnh và thực tế của phim; kịch bản chỉ đặt các kiểm tra cơ học/an toàn 100% (phân tích ID, đường dẫn và ranh giới an toàn, tính toán thời gian, trường hợp bắt buộc, quét quyền riêng tư và thông tin đăng nhập) làm cửa chặn `ERROR` (`structural_invariant`), trong khi các gợi ý và độ chính xác ngữ nghĩa khác được thực hiện dưới dạng cửa chặn mềm (`WARNING` nhắc kiểm tra hoặc `reviewed_invariant` xem xét), không sử dụng tần suất hoặc biểu thức chính quy dễ bị tấn công làm cửa chặn.
- **Xác thực theo cấp theo quy tắc**: Kiểm tra theo bản chất thay đổi và mức độ của quy tắc:
- **Thêm hoặc siết chặt quy tắc phân loại:** (`structural_invariant` / `reviewed_invariant`): Cần hoàn thành kiểm tra loại bỏ thông tin, xác định ranh giới giữa các trường hợp đúng và sai, và thực hiện đánh giá ẩn danh so sánh với mẫu đối chứng độc lập theo [blind-forward-eval.md](references/blind-forward-eval.md); đồng thời ghi lại các quyết định về việc thêm hoặc xóa quyền truy cập vào kho `.agents/notes/`.
- **Thêm hoặc sửa đổi các gợi ý và tùy chọn phong cách:** (`craft_default` / `taste_option`): Cần hoàn thành kiểm tra loại bỏ thông tin, ghi rõ điều kiện áp dụng và giải thích về ranh giới của các trường hợp sai, và có thể đưa vào hướng dẫn tham khảo cho giai đoạn tương ứng chỉ bằng cách thực hiện kiểm thử trong kho; mặc định không thêm điểm trừ khi xem xét.
- **Giảm cấp, thu hẹp hoặc loại bỏ các quy tắc quá nghiêm hoặc không còn hiệu lực:** Có thể sửa đổi trực tiếp và thực hiện kiểm thử hiện có dựa trên các ví dụ cụ thể, bằng chứng thực tế từ các bộ phim hoàn chỉnh hoặc tiến trình phát triển của mô hình, mà không cần thực hiện đánh giá ẩn danh.

## Quy trình làm việc
1. **Xác nhận quyền truy cập và khu vực chỉ đọc:** Ghi nhớ mục tiêu của vòng lặp hiện tại (ví dụ: áp dụng phương pháp mới hoặc loại bỏ quy tắc cũ), phạm vi có thể đọc và vị trí đầu ra; khi liên quan đến các dự án không được tiết lộ, hãy xác nhận trước tiên về ranh giới bảo mật chỉ đọc.
2. **Nghiên cứu tài liệu dự án và đối chiếu thực tế:** Theo trình tự từ mục tiêu, phác thảo phân cảnh, kịch bản, thiết kế hình ảnh và ghi chú về tính liên tục, sử dụng từ khóa gợi ý, phân cảnh, ghi chú video, chỉnh sửa và ghi lại quá trình, sau đó đối chiếu và xác minh các hình ảnh, âm thanh hoặc cảnh phim hoàn chỉnh trong khu vực được ủy quyền, đồng thời ghi lại năm yếu tố nghiên cứu nhẹ theo [cards-and-coverage.md](references/cards-and-coverage.md).
3. **Thu hẹp phạm vi và chỉnh sửa:** Chủ động kiểm tra các trường hợp ngoại lệ, các ví dụ không hiệu quả và sự thay đổi khả năng của mô hình, sử dụng [synthesis-and-promotion.md](references/synthesis-and-promotion.md) để loại bỏ các đặc điểm gốc, thay thế bằng chủ đề và nhân vật mới, và tạo ra các ví dụ hư cấu với các điều kiện và giới hạn áp dụng.
4. **Xác minh theo cấp và duy trì:** Hoàn thành việc xác minh và đối chiếu theo yêu cầu phân cấp ở phần trước, thực hiện đánh giá ẩn danh cần thiết theo [blind-forward-eval.md](references/blind-forward-eval.md), kiểm tra lại trong kho và sau đó tích hợp, đồng thời ghi lại các thay đổi quan trọng về quyền truy cập và hợp đồng trong `.agents/notes/`.
