# Báo cáo QC/QA Video Đối chiếu Kịch bản · <EP>

- Dự án: **<Tên kênh / dự án>**
- Tỷ lệ khung chuẩn: `16:9` · Hình thức thoại kênh: `direct_film`
- Quy tắc cổng: **Mọi cú máy phải đạt `PASS`, `TRIM_PASS` hoặc `WAIVED` mới được sang `short-drama-edit` dựng phim.**
- Giá trị `- Kết luận:` hợp lệ: `PASS` | `TRIM_PASS` | `WAIVED` | `REGEN_PROMPT` | `FIX_ASSET` | `PENDING`.

## SHOT-<EP>-001 · <Tên cú máy>
- Cảnh nguồn: `<EP>-SC001`
- Trích kịch bản: <Tóm tắt hành động & thoại chính từ Kịch bản.md>
- Diễn xuất (Bên trong → Bên ngoài): <Trích trực tiếp từ Kịch bản.md>
- Trong khung (Blocking): <Danh sách thực thể thực sự lọt vào góc máy>
- Tệp video: `Tập phim/<EP>/Kết quả sản xuất/Video/SHOT-<EP>-001.mp4`
- Thông số kỹ thuật: `1280x720` (`16:9`), `6.0s` (dự kiến: `4.0s`), FPS `24`, Audio: `Có`
- Bảng 4 khung duyệt mắt: `Thẩm định/frames/<EP>/SHOT-<EP>-001.contact.jpg`
- Cảnh báo kỹ thuật tự động: Không có
- Kiểm tra đối chiếu kịch bản (V1–V7):
  - [ ] **V1 Hành động kịch bản:** Đúng chuỗi Mở đầu → Hành động → Kết thúc của cảnh nguồn
  - [ ] **V2 Diễn xuất Nội → Ngoại:** Biểu cảm, cử chỉ khớp `Bên trong / Bên ngoài`, không đơ
  - [ ] **V3 Đồng nhất nhân vật & áo:** Đúng mặt, tuổi, trang phục đã khóa; không biến dạng tay/mặt
  - [ ] **V4 Blocking & Trong khung:** Đúng trái/phải, trục nhìn 180°, không chèn vật/người ngoài khung
  - [ ] **V5 Ánh sáng & Liên tục cảnh:** Khớp tông màu và hướng sáng với cú liền kề
  - [ ] **V6 Âm thanh & Sạch chữ:** Đúng thoại/SFX nổi bật, không dính chữ lỗi/watermark rác
  - [ ] **V7 Đệm cắt dựng mượt:** Có đoạn sạch dùng được sau khi cắt bỏ 0.3–0.6s đầu/đuôi bị đơ
- Kết luận: PENDING
- Điểm cắt sạch gợi ý: 0.40 – 4.40
- Ghi chú sửa: Không
