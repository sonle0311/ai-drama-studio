# Quy trình Biên kịch Ba Hồi & AVC (Tích hợp `three-act-script-writer`)

Tài liệu tích hợp trực tiếp skill **`three-act-script-writer`** vào lõi biên kịch của Drama Studio (`short-drama-develop` → `short-drama-write` → `short-drama-review`). **Tuyệt đối không bước sang `short-drama-assets`, `short-drama-storyboard` hay `short-drama-produce` trước khi kịch bản vượt qua đủ 5 cổng và được người dùng duyệt.**

Nguyên tắc gốc: khán giả nhớ một bộ phim vì **câu chuyện và nhân vật**, không phải vì kỹ xảo. Không có **chuyển biến quan sát được (C)** thì chưa phải câu chuyện.

---

## Luồng 5 cổng bắt buộc trước khi sản xuất hình ảnh/video

```text
Cổng 0: BRIEF (vai trò, định dạng, thời lượng, thoại, phong cách, công cụ AI)
   ↓
Cổng 1: Khung AVC (Cấp Series + Cấp Tập) ──→ [DỪNG ĐỂ NGƯỜI DÙNG DUYỆT AVC]
   ↓
Viết nháp 3 Hồi vào `Tập phim/<EP>/Kịch bản.md` (đánh dấu `<!-- HỒI 1 -->`, `<!-- HỒI 2 -->`, `<!-- HỒI 3 -->`)
   ↓
Cổng 2: QA cấu trúc (8 tiêu chí S1–S8)
   ↓
Cổng 3: QC ràng buộc bằng code (`duration_estimate.py --three-act-qc`, 7 tiêu chí C1–C7)
   ↓
Cổng 4: Chống rập khuôn + 1–3 điểm `[GỢI Ý CHỈNH]`
   ↓
Sửa (tối đa 2 vòng) → Giao `Kịch bản.md` + `Phát triển dự án/AVC-va-QA-<EP>.md` (Báo cáo QA)
   ↓
[DỪNG ĐỂ NGƯỜI DÙNG DUYỆT KỊCH BẢN] → Mới sang Assets / Storyboard / Produce / Edit
```

---

## Cổng 0 — Khối BRIEF (Không để AI tự đoán)

Chốt đủ 3 nhóm thông tin vào `Phát triển dự án/AVC-va-QA-<EP>.md` (kế thừa từ `Quyết định sáng tác/HO-SO-KENH.md` sau khi người dùng đã khóa thể loại kênh bằng `project_tool.py lock-channel`):
1. **Vai trò:** Biên kịch phim hoạt hình / phim ngắn nhiều tập YouTube.
2. **Loại sản phẩm:** Phim ngắn nhiều tập **10–30 phút (`600–1800 giây`) linh hoạt theo độ dày kịch bản**, tỷ lệ `16:9` (YouTube) hoặc `9:16`.
3. **Giới hạn:** Thời lượng mục tiêu trong khung 10–30 phút, hình thức thoại (**đối thoại trực diện kiểu phim**, hạn chế VO giải thích `<= 15%`), phong cách, thể loại đã khóa cho kênh, đối tượng khán giả, và công cụ sản xuất (ảnh khóa thiết kế + video 0 credit `veo-3.1-lite-lower-priority` 4s/6s/8s).

## Cổng 1 — Khung AVC (Bắt buộc duyệt trước khi viết kịch bản dài 10–30 phút)

Với **series nhiều tập**, lập **AVC cấp Series** (cung toàn mùa) và **AVC riêng cho từng tập**:
- **A — Nhân vật:** Đúng **một** đặc điểm nổi bật, cụ thể (cấm tính từ chung chung như "tốt bụng", "bình thường").
- **V — Vấn đề:** Gắn với nội tâm, nỗi sợ hoặc mong muốn cụ thể của A, không chỉ là sự kiện khách quan bên ngoài.
- **C — Chuyển biến:** Thay đổi **quan sát được** bằng hành động, quyết định hoặc ánh nhìn ở cuối tập; trạng thái cuối tập phải khác rõ trạng thái đầu tập.

## Ánh xạ Ba Hồi cho phim ngắn YouTube 10–30 phút (`Kịch bản.md`)

Giữ nguyên chuẩn tiêu đề cảnh của `ai-drama-studio` (`## EP001-SC001 Nội · Bối cảnh · Thời gian`) và đặt comment ẩn `<!-- HỒI 1 -->`, `<!-- HỒI 2 -->`, `<!-- HỒI 3 -->` trước mỗi hồi để công cụ đo tự động tính tỷ lệ:

| Hồi | Tỷ lệ chuẩn (tập 10–30 phút) | Nhiệm vụ bắt buộc | Nguồn AVC |
| --- | --- | --- | --- |
| **Hồi 1 — Mở đầu** | `20–25%` (`~2–7 phút`) | Mở thẳng vào tình thế có áp lực (30s đầu giữ chân YouTube), lộ rõ A là ai, đang ở đâu và vấn đề V bắt đầu siết cổ. | A + V |
| **Hồi 2 — Đối đầu** | `~50%` (`~5–15 phút`) | Dài nhất. Ít nhất **2 vòng thử – vướng – đổi cách** giữa các nhân vật đối đầu trực diện; đẩy tới **điểm "tiếp tục hay bỏ cuộc"** ở cuối Hồi 2. | V leo thang |
| **Hồi 3 — Giải quyết & Móc tập sau** | `25–30%` (`~3–8 phút`) | Quyết định trả giá cao của A giải quyết vấn đề tập này bằng **chuyển biến C quan sát được**, đồng thời mở câu hỏi lớn cho Tập kế tiếp. | C + Hook tập sau |

**Quy tắc đối thoại trực diện kiểu phim:**
- Mỗi cảnh là một cuộc **trao đổi lợi thế hoặc ép chọn** giữa ít nhất 2 lực đối kháng.
- Cấm nhân vật tự đọc thông tin mà hình ảnh đã cho thấy hoặc nói hộ tâm lý ("Tôi đang rất sợ vì...").
- Tỷ lệ lời dẫn `[VO]` nên giữ thấp (`<= 10–15%` tổng lời nói) trừ khi thể loại chủ đích dùng giọng kể.

## Cổng 2, 3, 4 — Tự kiểm tra & Đo bằng code trước khi trình duyệt

1. **Cổng 2 (QA cấu trúc — 8/8 PASS):**
   - `S1` Hồi 1 đủ A, bối cảnh, V · `S2` Hồi 2 dài nhất · `S3` ≥ 2 nỗ lực/trở ngại · `S4` Điểm lựa chọn "tiếp tục hay bỏ cuộc" cuối Hồi 2 · `S5` Hồi 3 thể hiện C bằng hành động cụ thể · `S6` Nhân quả chặt · `S7` Không cảnh thừa · `S8` Nhất quán nhân vật.
2. **Cổng 3 (QC ràng buộc — 7/7 PASS, chạy bằng code):**
   ```sh
   python3 "<SKILL_DIR>/scripts/duration_estimate.py" --script "./Tập phim/EP001/Kịch bản.md" --three-act-qc --target-seconds 720
   ```
   - `C1` Tổng thời lượng ước tính lệch `<= 10%` so với BRIEF.
   - `C2` Tốc độ đọc tiếng Việt chuẩn `2.0 – 2.5 từ/giây` (`~130–150 từ/phút`).
   - `C3` Khớp chế độ thoại/không thoại · `C4` Khớp phong cách · `C5` Phù hợp nền tảng YouTube · `C6` Khả thi với clip AI `4s/6s/8s` · `C7` Đúng cấu trúc cảnh của `creator_markdown_check.py`.
3. **Cổng 4 (Chống rập khuôn):**
   - Có ít nhất 1 chi tiết đời sống/đạo cụ bất ngờ, không sáo ngữ mở đầu, không thoại giảng đạo lý ở kết, và chèn `1–3` điểm `[GỢI Ý CHỈNH]` trong hồ sơ `AVC-va-QA-<EP>.md` để người làm phim đưa góc nhìn cá nhân vào trước khi khóa kịch bản.
