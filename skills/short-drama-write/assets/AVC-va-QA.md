# Hồ sơ Biên kịch Ba Hồi, Khung AVC & Báo cáo QA · <EP>

> Tệp này khóa đủ 5 cổng của `three-act-script-writer` trước khi mở sang `short-drama-assets` / `short-drama-storyboard` / `short-drama-produce`.

## Cổng 0 · BRIEF (Kế thừa từ `Quyết định sáng tác/HO-SO-KENH.md`)

- Vai trò: Biên kịch phim ngắn nhiều tập YouTube
- Kênh & Thể loại đã khóa: `<Tên kênh>` · `<Thể loại đã khóa ở lần dùng đầu>`
- Loại sản phẩm: Tập phim dài `10–30 phút` (`600–1800 giây`, mục tiêu tập này: `<X> phút / <Y> giây`)
- Hình thức thoại: Đối thoại trực diện kiểu phim (VO `<= 15%`)
- Phong cách hình ảnh: `<Đã khóa ở hồ sơ kênh>`
- Công cụ sản xuất: Ảnh khóa thiết kế + Video `veo-3.1-lite-lower-priority` (0 credit, 4s/6s/8s)

## Cổng 1 · Khung AVC (Bắt buộc người dùng duyệt trước khi viết nháp 3 hồi)

### AVC cấp Series
- **A (Nhân vật trục):** `<1 đặc điểm cụ thể, không chung chung>`
- **V (Vấn đề toàn mùa):** `<Xung đột gắn với nội tâm & mong muốn của A>`
- **C (Chuyển biến toàn mùa):** `<Hành động/lựa chọn quan sát được khác trạng thái đầu>`

### AVC riêng cho tập `<EP>`
- **A:** `<Trạng thái & điểm nổi bật của nhân vật ở đầu tập>`
- **V:** `<Áp lực/lựa chọn cụ thể buộc nhân vật phải hành động ngay trong tập>`
- **C:** `<Chuyển biến quan sát được ở cuối Hồi 3 + móc nối sang tập kế tiếp>`

- [ ] Người dùng đã duyệt Khung AVC (`CHỜ DUYỆT` / `ĐÃ DUYỆT`)

## Cổng 2 · QA Cấu trúc (8/8 tiêu chí)

- [ ] **S1:** Hồi 1 đủ Nhân vật, Bối cảnh, Vấn đề trước khi vào Hồi 2
- [ ] **S2:** Hồi 2 dài nhất (xác nhận bằng `duration_estimate.py --three-act-qc`)
- [ ] **S3:** Có ít nhất 2 nỗ lực / trở ngại leo thang trong Hồi 2
- [ ] **S4:** Có khoảnh khắc lựa chọn "tiếp tục hay bỏ cuộc" rõ ràng cuối Hồi 2
- [ ] **S5:** Hồi 3 thể hiện chuyển biến C bằng hành động / hình ảnh cụ thể
- [ ] **S6:** Nhân quả chặt chẽ, không giải pháp rơi từ trên trời
- [ ] **S7:** Mọi cảnh đều đẩy câu chuyện tiến lên (không cảnh thừa)
- [ ] **S8:** Nhất quán tên, tính cách, ngoại hình và thông tin đã biết

## Cổng 3 · QC Ràng buộc bằng Code (7/7 tiêu chí)

- [ ] **C1:** Thời lượng nằm trong khung `10–30 phút` (`600–1800s`) và lệch `<= 10%` mục tiêu tập
- [ ] **C2:** Tốc độ lời tiếng Việt `2.0–2.5 từ/giây` (`~130–150 từ/phút`)
- [ ] **C3:** Khớp hình thức đối thoại trực diện (VO `<= 15%`)
- [ ] **C4:** Giọng điệu, từ ngữ khớp thể loại đã khóa của kênh
- [ ] **C5:** Mở màn giữ chân khán giả YouTube trong 30 giây đầu; kết tập có sức kéo xem tập kế
- [ ] **C6:** Khả thi sản xuất với clip AI `4s/6s/8s`, cắt nhịp biến thiên `2–6s`
- [ ] **C7:** `Tập phim/<EP>/Kịch bản.md` vượt qua `creator_markdown_check.py --partial`

## Cổng 4 · Chống rập khuôn & Điểm cá nhân hóa

- [ ] Ít nhất 1 chi tiết đời sống / đạo cụ bất ngờ không thể đoán trước
- [ ] Không mở đầu bằng sáo ngữ
- [ ] Không thoại giải thích cảm xúc thay vì diễn bằng hành động
- [ ] Không thuyết giảng đạo lý ở kết
- [ ] Có `1–3` điểm `[GỢI Ý CHỈNH]` đã liệt kê để người làm phim cá nhân hóa:
  1. `[GỢI Ý CHỈNH]` ...

## BÁO CÁO QA TỔNG HỢP

```text
BÁO CÁO QA · <EP>
Cổng 1 (AVC):        CHỜ DUYỆT
Cổng 2 (Cấu trúc):   0/8
Cổng 3 (Ràng buộc):  0/7 — tổng 00:00 / khung kênh 10:00–30:00
Cổng 4 (Rập khuôn):  CHỜ KIỂM
Số vòng sửa: 0
Trạng thái duyệt kịch bản: CHỜ NGƯỜI DÙNG DUYỆT
```
