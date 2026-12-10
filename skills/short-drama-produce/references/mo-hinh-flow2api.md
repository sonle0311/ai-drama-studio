# Mô hình Flow2API

Kiểm tra danh sách mô hình được phép bằng lệnh `check` trong skill Flow2API của người dùng. Danh sách tại gateway có thể bị giới hạn theo khóa. Bộ kết nối này dùng `POST /v1/jobs`, lưu mã đã nhận và chờ bằng `GET /v1/jobs/<id>`. Một yêu cầu gửi đi tạo đúng một sản phẩm.

| Sản phẩm | Mô hình | Đầu vào và tham số |
| --- | --- | --- |
| Ảnh | `gemini-3.1-flash-image` (mặc định), `gemini-3.1-flash-lite-image`, `gemini-3.0-pro-image`, `gemini-nano-banana-3` | Prompt thuần hoặc kèm ảnh. `size` chọn 1K, 2K hoặc 4K. `aspect` chọn 9:16, 16:9, 1:1, 3:4 hoặc 4:3. |
| Video | `omni-1.2-flash` (mặc định) | `auto` nhận 0–10 ảnh, 3–15 giây. `i2v` nhận khung đầu và tùy chọn khung cuối tới 10 giây, chỉ khung đầu ở mức 11–15 giây. `draft: true` dùng biến thể 360p cho auto hoặc i2v. |
| Nối hoặc chỉnh video đã tạo | `omni-1.2-flash` | `extend` thêm 3–10 giây. `edit` khai báo đúng thời lượng clip nguồn (3–15 giây). Cả hai dùng `source_media_id` từ bản ghi thành công trong `status`; dùng chính tài khoản/gateway của clip gốc. |
| Video (Veo / 0 credit) | `veo-3.1-lite`, **`veo-3.1-lite-lower-priority` (0 credit)** | `t2v` chỉ có văn bản ở 4/6/8 giây. `i2v` dùng 1–2 khung tại 4/6 giây. `r2v` dùng 1–3 ảnh ở 8 giây. Bản `lower-priority` tốn **0 credit** (yêu cầu tài khoản Ultra được đánh dấu "Chủ gói" trong trang Token của gateway; hàng đợi thấp nên có thể chờ 50–150 giây/clip). |

> **Lưu ý:** Các mô hình `veo-3.1-fast`, `veo-3.1-quality` và `omni-1.1-flash` đã bị Flow gỡ từ 05/12/2026 và bị bộ kết nối từ chối trước khi gửi. Bộ kết nối tự đọc cấu hình theo thứ tự ưu tiên `MEDIA2API_*` (`~/.config/media2api/env`) rồi tới `FLOW2API_*` (`~/.config/flow2api/env`).

Tỷ lệ video là 9:16 hoặc 16:9. Mặc định của bộ kỹ năng là 9:16, ảnh 1K, video 8 giây (Veo i2v mặc định 4 giây). Bản xem trước hiển thị các giá trị sẽ gửi. Bộ kết nối chấp nhận tệp ảnh PNG/JPEG/WebP, mỗi tệp tối đa 20 MiB và tổng tối đa 60 MiB. Phiếu có nhiều biến thể được chia thành các tác vụ riêng để theo dõi số lần tạo.

Gateway hiện có hai đầu ra là ảnh và video. Nghe âm thanh đi kèm clip trước khi quyết định thu lời thoại hoặc nhập nhạc vào bản dựng. Nếu cần âm thanh độc lập, lưu tệp vào dự án để kỹ năng dựng phim sử dụng.

Ghi đường dẫn đích của từng tập vào phiếu, chẳng hạn `Tập phim/EP001/Kết quả sản xuất/Ảnh/nhan-vat.jpg` cho ảnh và `Tập phim/EP001/Kết quả sản xuất/Video/canh-01.mp4` cho video. Khi gateway trả liên kết tải, công cụ dùng cùng địa chỉ gateway hoặc một máy chủ HTTPS công khai. Khóa Flow2API chỉ đi tới gateway đã cấu hình. Gateway chọn định dạng ảnh trả về. Nếu cần đổi định dạng để khớp đường dẫn đã duyệt, bộ kết nối dùng FFmpeg tại máy. Khi thiếu FFmpeg, có thể cài công cụ rồi chạy `collect` trên chính mã đã gửi.

## Phục hồi

Mỗi lần gửi đã duyệt có một khóa chống trùng. Ở bước nhận mã tác vụ, công cụ ghi cả biên nhận cục bộ để có thể `collect` sau khi tiến trình bị đóng. Khi biết mã, `collect` chỉ đọc trạng thái và tải kết quả. Khi chưa kịp nhận phản hồi đầu tiên, công cụ chỉ phát lại trong cửa sổ sáu ngày với đúng khóa, cùng gateway và cùng nội dung. Không đưa khóa API vào tệp dự án, log hoặc cuộc trò chuyện.
