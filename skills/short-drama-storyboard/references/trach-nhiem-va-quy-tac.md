# Trách nhiệm của người lập phân cảnh

Lập các mục SHOT trong `Tập phim/<EP>/Phân cảnh.md` từ kịch bản và thiết kế đã chốt. Ghi nguồn, mục đích, thời lượng, diễn biến, âm thanh, ảnh tham chiếu và trạng thái hai đầu của cú. [Quy cách phân cảnh](quy-cach-tai-lieu.md)

## Quy tắc theo mã

| Mã | Cấp | Điều cần kiểm tra |
|---|---|---|
| SHT-01 | structural_invariant | Mỗi cảnh trong `Kịch bản.md` có ít nhất một cú máy lấy cảnh đó làm nguồn hoặc được ghi rõ lý do trong danh sách cảnh chủ ý không quay. Mã nguồn ở từng cú phải tồn tại. |
| SHT-02 | reviewed_invariant | Mỗi cú có mục đích kể chuyện rõ, giữ đúng ý của đoạn kịch bản được dẫn. |
| SHT-05 | structural_invariant | Nếu khai báo mục prompt ảnh, mã và tên phải khớp mục có thật trong `Prompt ảnh.md`. Khi chưa có, ghi `Không` hoặc bỏ trường tùy chọn này. |
| SHT-06 | reviewed_invariant | Prompt ảnh đầu hoặc cuối chỉ mô tả những gì có thể nằm trong một khung hình tĩnh. |
| SHT-08 | reviewed_invariant | Thể hiện rõ mỗi thay đổi trạng thái ở một cú chính. Có thể gối nhẹ động tác qua điểm cắt hoặc phát lại cùng khoảnh khắc cao trào từ góc khác nếu ghi rõ quan hệ với cú gốc. |
| SHT-09 | reviewed_invariant | Đặt góc nhìn và các vật cố định trong bối cảnh nhất quán với phía đặt máy. |
| SHT-10 | reviewed_invariant | Khung đầu cho thấy đúng trạng thái lúc bắt đầu. Khung cuối cho thấy kết quả cuối cú. Cả hai phải phù hợp với thiết kế xuất hiện. |
| SHT-12 | reviewed_invariant | Khống chế thời điểm khán giả nhìn thấy vật chứng, gương mặt hoặc bí mật theo đúng tiến trình tiết lộ của kịch bản. |
| SHT-13 | reviewed_invariant | Khi có nhiều người, thể hiện ai bảo vệ, hỗ trợ, gây áp lực hoặc đứng nhìn qua vị trí, khoảng cách và hướng nhìn có căn cứ trong kịch bản. |
| SHT-14 | reviewed_invariant | Giữ liên tục người đang giữ vật, hướng di chuyển và vị trí vật dừng ở hai phía của điểm cắt. Nếu lược bỏ một khoảng thời gian, cho người xem dấu hiệu. |
| SHT-15 | reviewed_invariant | Khi dự án đã nêu vùng giao diện che hình, đặt mặt người, thao tác tay và chữ phải đọc ở phần còn thấy được. Dựa vào đúng giao diện đã chọn. |
| SHT-16 | reviewed_invariant | Tính thời lượng tập bằng tổng các cú có thời lượng. Nêu rõ cú chưa chốt và chênh lệch với mục tiêu để người làm phim quyết định. |
| SHT-17 | structural_invariant | Mỗi cú có mục `### Prompt khung đầu`. Thêm `### Prompt khung cuối` khi cần chốt hình kết. Trong hai mục, từng dòng nội dung bắt đầu bằng dấu trích dẫn `>`. |
| SHT-19 | reviewed_invariant | Khi được yêu cầu so các phương án, chọn phương án thật sự khác nhau về thông tin khán giả biết, góc nhìn, không gian hoặc điểm rơi của cảnh. |
| SHT-20 | reviewed_invariant | Đổi thứ tự hoặc chỉnh chi tiết của một cú thì giữ mã. Khi tách cú, phần giữ khung đầu đã chốt có thể giữ mã, các phần mới nhận mã mới. Khi gộp hoặc thay hẳn cú, cấp mã mới và cập nhật tham chiếu. |
| SHT-21 | reviewed_invariant | Trong prompt ảnh chỉ ghi chi tiết có thể nhìn thấy. Ghi mã nội bộ, đường dẫn, vị trí của máy trên sơ đồ và ghi chú bàn giao ở ngoài phần prompt. |
| SHT-22 | structural_invariant | Trường `Thiết kế xuất hiện` dẫn đến nhân vật, tạo hình, địa điểm và đạo cụ thực sự vào hình trong hai khung, dùng đúng tên mục có trong `Thiết kế hình ảnh.md`. |
| SHT-23 | structural_invariant | Kiểm tra ảnh hiện có trước khi chọn chế độ. Ghi `REF-*` khi có tệp thật hoặc `PLAN-*` khi người dùng sẽ đính kèm bên ngoài. Dùng `Không (Ảnh tham chiếu cần bổ sung: …)` khi đang chờ ảnh hoặc `Không (Văn bản thành video)` khi đã chọn tạo từ văn bản. |
| SHT-24 | reviewed_invariant | Trong danh sách thiết kế, phân biệt người thực sự xuất hiện với người chỉ được nghe hoặc được nhắc tới. Chỉ ghi trang phục khi nó thấy được trong khung. |
| SHT-25 | structural_invariant | Mỗi ảnh nhận một trong mười vai trò ghi trong quy cách. Một cú dùng tối đa một khung đầu và một khung cuối. Khi có khung cuối, phải kèm khung đầu. |
| SHT-26 | reviewed_invariant | Kiểm tra mọi mục thiết kế nhìn thấy trong prompt khung đầu hoặc cuối đều có trong trường `Thiết kế xuất hiện`. Có thể ghi riêng phần `Ngoài hình` nếu người hoặc vật chỉ được nhắc tên. |
| CON-01 | reviewed_invariant | Giữa hai cú hoặc hai cảnh nối nhau, điểm cuối của cú trước và điểm đầu của cú sau phải khớp về vị trí, hướng nhìn, vật đang cầm và môi trường. Nếu cố ý nhảy thời gian hoặc cắt gián đoạn, ghi rõ lý do. |
| CON-02 | reviewed_invariant | Giữ nhất quán những gì nhân vật biết, vết thương, vết bẩn, người giữ đạo cụ, trạng thái đóng/mở, thời tiết, ánh sáng và không gian. Mỗi thay đổi qua điểm cắt cần có căn cứ trong kịch bản. |
| CON-07 | reviewed_invariant | Mỗi khóa liên tục trong `Thiết kế hình ảnh.md` có mã `LOCK-*` duy nhất, phạm vi cú máy/mục ảnh và cụm từ cố định. Kiểm tra cấu trúc và mã tham chiếu bằng script. Người duyệt đối chiếu cụm từ trong prompt khung đầu và prompt video. Ảnh khung đầu hoặc tham chiếu chủ thể/trang phục đã khóa đúng chi tiết có thể thay mô tả lặp lại. Tham chiếu chỉ chi phối phong cách hoặc bố cục vẫn cần mô tả chi tiết đó. |

Tham khảo [thiết kế cú máy](thiet-ke-cu-may.md), [cách chọn khung đầu và cuối](thiet-ke-khung-dau-cuoi.md), [bố trí không gian](bo-tri-khong-gian.md) và [cảnh hành động dàn dựng](phan-canh-hanh-dong.md).
