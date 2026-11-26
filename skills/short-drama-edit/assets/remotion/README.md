# Lớp đồ họa và phụ đề Remotion

Trình dựng Python có thể ghép trực tiếp phụ đề bằng FFmpeg với bộ lọc `ass`. Dùng Remotion khi cần lớp chữ động, thẻ thông tin hoặc bảng đồ họa theo thời gian. Tệp đầu vào là danh sách dựng đã kiểm tra. Lớp đồ họa có nền trong suốt được chồng lên phim.

## Chuẩn bị và dựng

Chạy `edit_tool.py render` với `--subtitles remotion` hoặc `--screen-text-mode remotion`. Trình dựng đồng bộ mã của thư mục này vào workspace Remotion bên ngoài dự án phim. Mặc định là `~/.cache/short-drama-edit/remotion`. Khi công cụ báo thiếu phụ thuộc, mở workspace đó và chạy `npm install`, sau đó thực hiện lại lệnh dựng. Cần Node.js, npm và npx cho đường dựng này.

Dùng `--remotion-workspace` để chọn nơi lưu riêng. `--remotion-concurrency` đặt số tiến trình dựng đồng thời. Giữ mức mặc định nếu chưa đo dung lượng bộ nhớ. Nếu dùng công cụ tạo lớp phủ riêng, cấu hình `--overlay-renderer` theo hướng dẫn của kỹ năng dựng.

## Các thành phần

| Tệp | Trách nhiệm |
|---|---|
| `src/schema.ts` | Kiểu dữ liệu của phụ đề, chữ trên hình, kích thước khung, tốc độ khung |
| `src/Overlay.tsx`, `src/Root.tsx` | Kết hợp các lớp, kiểm tra phông và đăng ký bố cục |
| `src/Subtitles.tsx` | Dàn phụ đề theo kích thước hình |
| `src/screen/` | Thẻ chữ, nhãn góc, bảng tiến độ và các lớp đồ họa tùy chọn |
| `src/rules.mjs`, `src/font.ts` | Quy tắc đếm khung, hiển thị chữ và nạp phông |
| `remotion.config.ts` | Xuất lớp hình có kênh alpha |

Quyền sử dụng Remotion phụ thuộc điều khoản của chính công cụ. [Giấy phép Remotion](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md)
