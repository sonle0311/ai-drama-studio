# Sơ đồ Blocking & Quy tắc `Trong khung` (In-Frame Only)

Lý do phổ biến nhất khiến video AI sai bố cục, nhảy vị trí trái/phải hoặc tự chèn người/đồ vật lạ là **thiếu sơ đồ Blocking** và **nhắc đồ vật nằm ngoài góc máy trong prompt**.

## 1. Sơ đồ Blocking nhìn từ trên xuống (Lưới 10×10)

Bắt buộc lập sơ đồ Blocking cho **mọi bối cảnh có từ 2 nhân vật trở lên hoặc có di chuyển / đổi vật cầm tay** (có thể bỏ qua với cú cận đặc tả tĩnh 1 người). Ghi ngay trong `Thiết kế hình ảnh.md` (phần bối cảnh) hoặc đầu cảnh trong `Phân cảnh.md`:

- **Hệ trục:** Lưới `10 × 10` nhìn từ trên xuống (góc nhìn thượng đế); gốc `[0,0]` ở góc trên bên trái, `x` tăng sang phải, `y` tăng xuống dưới.
- **Đánh dấu cố định:** Cửa ra vào, cửa sổ, bàn/ghế chính, nguồn sáng lớn (đèn trần, cửa sổ đêm).
- **Đánh dấu theo từng cú máy (`SHOT-*`):**
  - Vị trí đầu cú của từng nhân vật (`pos`), ví dụ: `Minh [3,5]`, `Lan [7,5]`.
  - Đường di chuyển trong cú (`moves`), ví dụ: `Lan [7,5] → [5,2]`.
  - Vị trí máy quay (`camera.pos`), điểm nhìn (`look`), tiêu cự (`wide` / `normal` / `tele` / `macro`) và độ cao máy (`low` / `eye` / `high` / `top`).

Ví dụ bảng Blocking gọn trong `Phân cảnh.md`:

```text
Blocking EP001-SC001 (Phòng trực 10x10 · cửa [5,0], bàn [4,5]-[6,5], cửa sổ [9,5]):
- SHOT-EP001-001: Minh [3,5] nhìn [7,5]; Lan [7,5] nhìn [3,5]; Máy [5,9] → [5,5] (wide, eye).
- SHOT-EP001-002: Minh [3,5] giữ nguyên; Máy [6,6] → [3,5] (over-shoulder tele, eye).
```

## 2. Quy tắc vàng `Trong khung` (`In-Frame Only`)

Từ vị trí máy quay và tiêu cự trong sơ đồ Blocking, liệt kê rõ trường **`Trong khung:`** cho từng `SHOT-*` (chỉ những nhân vật, đạo cụ và mảng bối cảnh thực sự nằm trong hình nón góc nhìn của ống kính).

- **Tuyệt đối chỉ tả những thứ có trong danh sách `Trong khung` khi viết `Prompt khung đầu` và `Prompt video.md`.**
- Nếu đồng hồ treo tường hoặc cái bàn nằm sau lưng máy quay mà bạn vẫn nhắc trong prompt, model AI sẽ cố nhét nó vào khung hình — gây méo phối cảnh hoặc sinh thêm người thừa như ma-nơ-canh.

## 3. Khóa mốc chuyển động, chừa khoảng tự nhiên (Anti-Robot)

- Với cảnh nhiều chuyển động, chỉ khóa **khung đầu (keyframe bắt đầu)** và **trạng thái đích (khung cuối hoặc mốc giữa)** bằng ảnh tham chiếu; không nhồi 3–4 động tác phức tạp trong cùng một cú 4–6 giây.
- Luôn kiểm tra trục 180° giữa 2 cú liền kề từ chính sơ đồ Blocking: khi máy đổi góc (reverse shot), nhân vật A vẫn giữ phía màn hình nhất quán so với B để khán giả không bị lộn không gian.
