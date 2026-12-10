# Định dạng Thẻ Thiết kế Chuẩn & Ảnh Rep Khung hình

Để model video giữ mặt, trang phục và bối cảnh nhất quán xuyên suốt tập phim 10–30 phút, mỗi thực thể quan trọng phải có **thẻ thiết kế sạch (Sheet)** được duyệt bằng mắt trước khi gen video.

## 1. Quy tắc tách thẻ & Ảnh tham chiếu đầu vào

- **Tách riêng theo trang phục và độ tuổi:** Cùng một nhân vật xuất hiện ở 2 bộ trang phục hoặc 2 giai đoạn tuổi khác nhau → tạo **2 thẻ riêng** (ví dụ `C1a – Minh (áo khoác mưa đêm)`, `C1b – Minh (sơ mi tòa soạn)`).
- **Làm sạch ảnh thật (nếu dùng):** Cắt bỏ hoàn toàn logo, thẻ tên, chữ in trên áo và watermark trước khi nạp làm ảnh tham chiếu. Nếu ảnh thật khác tuổi nhân vật, ghi rõ chỉ giữ nét giống gương mặt và không sao chép độ tuổi cũ.
- **Tránh tên thương hiệu / thuật ngữ bản quyền trong prompt:** Thay tên kiểu dáng gắn thương hiệu bằng mô tả vật lý trung tính (ví dụ đổi *"Peter Pan collar"* thành *"rounded flat collar"*, không viết tên bệnh viện/nhãn hàng thật lên biển hiệu trong prompt ảnh).

## 2. Ba khuôn mẫu thẻ sản xuất (giữ nguyên cấu trúc bố cục)

Cấu trúc prompt sinh thẻ luôn gồm 3 phần: **`[Phong cách khóa của kênh]` + `[Mô tả đặc điểm cố định từ Thiết kế hình ảnh.md]` + `[Khối FORMAT chuẩn dưới đây]`**.

### A. Thẻ Nhân vật — Character Sheet (5 ô, nền trắng trung tính)

```text
Format: Professional character design sheet, clean five-panel layout on a pure white background.
- Left panel (~35% width): A large, highly detailed chest-up FRONT portrait looking directly at the camera (primary facial identity).
- Second panel (~35% width): A highly detailed chest-up three-quarter portrait preserving identical facial identity.
- Remaining three panels (equal width): Three full-body turnaround views in a relaxed A-pose (Front, Three-quarter, Back) showing the complete figure from top of head to bottom of shoes without cropping.
Lighting: Neutral soft studio lighting with consistent illumination across all five panels, no dramatic mood shadows, no text, no labels, no logos, no watermarks.
```

*(Ngoại lệ: với nhân vật không đứng A-pose được như trẻ sơ sinh hoặc người nằm viện, đổi 3 ô toàn thân thành 3 góc nằm từ trên/chéo/nghiêng và ghi rõ phần thay đổi trong `Thiết kế hình ảnh.md`.)*

### B. Thẻ Bối cảnh — Location Sheet (4 ô, tỷ lệ 16:9, không người, không chữ)

```text
Format: Location concept design sheet, 16:9 landscape, clean 4-panel multi-angle layout showing the exact same environment from four angles: wide establishing view, reverse angle, high/overhead view, and key detail view.
Rules: Environment only, zero characters or people. Keep every fixed landmark, wall color, furniture layout, and light source identical across all panels. No text, letters, numbers, labels, arrows, floor-plan notations, or watermarks.
```

### C. Thẻ Đạo cụ / Trang phục quan trọng — Prop / Costume Sheet (2 góc phẳng)

```text
Format: Production prop/costume design sheet of a single item shown alone with no person, no mannequin, and no hanger. Two views side by side on a pure white background: front view and back view laid flat. Neutral even studio lighting, entire item visible without cropping. No text, no labels, no watermarks.
```

## 3. Moodboard & Ảnh Rep Khung hình (Keyframe Reference)

- **Moodboard kênh:** Chốt 1 bảng tông màu & hướng sáng đặc trưng của kênh ngay sau khi chạy `lock-channel` để toàn bộ tập phim đồng nhất không khí.
- **Ảnh Rep khung hình (`KEY-*`):** Với các cảnh có ánh sáng khó (đêm mưa, đèn neon, ngược sáng, nội thất nhiều nguồn sáng), tạo sẵn **1 ảnh khung đầu đúng bố cục Blocking và ánh sáng** trước khi gen video (`i2v`/`r2v`). Khi đã có Ảnh Rep, trong `Prompt video.md` **không cần tả lại ánh sáng hay màu sắc**, chỉ tập trung điều khiển diễn xuất và chuyển động máy.
