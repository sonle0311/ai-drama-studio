# Cấu trúc Prompt Video 5 Khối & Quy tắc Không Lặp Asset

Prompt video dài lê thê, nhồi lại đủ thứ mô tả style và ngoại hình đã có trong ảnh tham chiếu là nguyên nhân trực tiếp khiến clip AI biến dạng, mất tự nhiên và sai diễn biến kịch bản.

## 1. Cấu trúc 5 khối chuẩn cho mỗi `MOTION-*`

Dù dùng **Veo 3.1 Lite 0 credit (`veo-3.1-lite-lower-priority`)** hay Omni qua Flow2API, mọi prompt video trong `Prompt video.md` đều tổ chức theo đủ 5 khối gọn rõ:

1. **【Mục tiêu cảnh】** — 1 câu nêu rõ ai làm gì ở đâu và kết quả cần đạt trong cú máy này (lấy trực tiếp từ `Kịch bản.md` & `Phân cảnh.md`).
2. **【Vai trò tham chiếu】** — Gắn đúng **1 vai trò duy nhất** cho từng ảnh tham chiếu đính kèm (ví dụ: *"Ảnh 1 là khung đầu cố định; Ảnh 2 giữ gương mặt và áo khoác của Minh — không dùng nền trắng hay bố cục chia ô; Ảnh 3 giữ không gian phòng trực — không dùng bố cục chia 4 ô"*).
3. **【Diễn biến (Nội tâm → Hành động)】** — Diễn xuất theo mạch lấy từ `Kịch bản.md`: mở bằng trạng thái **Bên trong** ngắn gọn, rồi mô tả chuỗi động tác **Bên ngoài** hữu hình theo đúng thứ tự thời gian (`Mở đầu → Biến cố/Chuyển động chính → Phản ứng → Trạng thái kết`).
4. **【Camera】** — Cỡ cảnh, độ cao máy, hướng chuyển động máy mượt và điểm dừng; bám sát sơ đồ Blocking.
5. **【Âm thanh & Nhất quán】** — Liệt kê tiếng động nổi bật cần nghe rõ (`<tiếng mưa rơi trên kính>`, `<cửa sắt khép lại>`), giữ nguyên văn câu thoại nếu là cảnh có thoại trực diện (hoặc ghi rõ không thoại/không nhạc nền nếu là cảnh tĩnh), và chốt 1 dòng **Giữ nhất quán** (số lượng nhân vật trong khung, đạo cụ trên tay trái/phải, không tự sinh chữ/phụ đề trên hình).

## 2. Ba điều TUYỆT ĐỐI KHÔNG viết trong Prompt Video

1. **Không tả lại thứ Asset đã mang:** Không lặp lại phong cách hội họa/3D, bảng màu, chi tiết khuôn mặt, hay từng lớp trang phục nếu đã đính kèm thẻ nhân vật / bối cảnh / Ảnh Rep khung hình. Chỉ nhắc tên trang phục khi cần phân biệt 2 bộ khác nhau trong cùng cảnh.
2. **Không nhắc vật thể ngoài khung (`In-Frame Only`):** Chỉ gọi tên nhân vật và đạo cụ nằm trong danh sách `Trong khung` của `Phân cảnh.md`.
3. **Không ghi thông số kỹ thuật vào câu prompt:** Không nhét tỷ lệ `16:9`, độ phân giải `4K`, số giây `6s` hay câu sáo rỗng *"ultra realistic masterpiece best quality"* vào thân prompt (các tham số này đã truyền qua cờ API).

## 3. Đồng bộ Nguồn Sự Thật Duy Nhất

Khi kiểm duyệt clip phát hiện sai hành động hoặc sai đạo cụ, luôn đối chiếu ngược xem lỗi ở `Kịch bản.md`, `Thiết kế hình ảnh.md`, `Phân cảnh.md` hay chỉ ở câu chữ `Prompt video.md` — sửa ở đúng tầng nguồn trước rồi mới sinh lại clip, tránh vá chắp rời rạc làm lệch liên tục sang cú kế tiếp.
