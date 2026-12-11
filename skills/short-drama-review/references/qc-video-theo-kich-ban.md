# Cổng QC/QA Video Đối chiếu Kịch bản (`V1–V7`)

**Cấm tuyệt đối** đưa clip AI vừa tạo thẳng vào `short-drama-edit` để ghép phim khi chưa vượt qua cổng QC/QA đối chiếu kịch bản. Mọi clip phải đi qua 2 lớp kiểm tra: **lớp kỹ thuật tự động bằng code** (`video_qa_tool.py`) và **lớp kiểm tra bằng mắt trên dải 4 khung hình** đối chiếu với `Kịch bản.md` & `Phân cảnh.md`.

## 1. Quy trình 3 bước bắt buộc sau khi gen clip

```sh
# Bước 1: Đo kỹ thuật FFprobe, trích contact sheet 4 khung/clip và tạo phiếu QA-video-EP001.md
python3 "<SKILL_DIR>/scripts/video_qa_tool.py" audit "./kenh-phim" --episode EP001 --extract-frames --write-report

# Bước 2: Mở từng ảnh trong Thẩm định/frames/EP001/<SHOT-ID>.contact.jpg đối chiếu 7 tiêu chí V1–V7
#         và điền "- Kết luận:" + "- Điểm cắt sạch gợi ý:" vào Thẩm định/QA-video-EP001.md

# Bước 3: Chốt cổng trước khi sang short-drama-edit (chỉ PASS khi mọi cú đạt PASS / TRIM_PASS / WAIVED)
python3 "<SKILL_DIR>/scripts/video_qa_tool.py" verify-gate "./kenh-phim/Thẩm định/QA-video-EP001.md"
```

## 2. Danh mục mã kiểm tra tự động (Lớp 1 — Code)

| Mã lỗi | Mức độ | Ý nghĩa & Hành động |
|---|---|---|
| `MISSING_CLIP` | `blocker` | Cú máy trong `Phân cảnh.md` chưa có tệp video trong `Kết quả sản xuất/Video/`. Cần gen bù hoặc ghi rõ lý do bỏ cú. |
| `MEDIA_INVALID` | `blocker` | Tệp hỏng, không có luồng video hoặc `ffprobe` không đọc được. Cần tải lại / gen lại. |
| `ASPECT_RATIO_MISMATCH` | `blocker` | Tỷ lệ khung hình thực tế lệch chuẩn `short-drama.json` (ví dụ kênh `16:9` nhưng clip ra `9:16`). Bắt buộc gen lại đúng khung hình. |
| `DURATION_DRIFT` | `major` / `minor` | Thời lượng thực tế ngắn hơn thời lượng cú trong `Phân cảnh.md` (thiếu hình để dựng) hoặc dài bất thường. |
| `AUDIO_MISSING` | `major` | Phân cảnh yêu cầu thoại/SFX nhưng clip không có luồng audio. Kiểm tra lại chế độ audio hoặc nhập lồng tiếng riêng ở `short-drama-edit`. |
| `TRIM_BUFFER_SHORT` | `minor` | Clip chỉ vừa khít thời lượng dự kiến, ít đệm cắt `0.3–0.6s` đầu/đuôi AI bị đơ. Kiểm tra kỹ 2 khung bìa trên contact sheet. |
| `QA_PENDING` | `blocker` | Cú máy trong `QA-video-<EP>.md` vẫn còn `PENDING` (chưa duyệt bằng mắt). |
| `QA_FAILED` | `blocker` | Cú máy bị đánh dấu `REGEN_PROMPT`, `FIX_ASSET` hoặc giá trị kết luận không hợp lệ — chưa được phép dựng. |

## 3. Bảy tiêu chí duyệt bằng mắt đối chiếu kịch bản (Lớp 2 — `V1–V7`)

Xem bảng 4 khung (`0.2s` đầu · `35%` · `65%` · `cuối-0.2s`) của từng `SHOT-*` cạnh `Kịch bản.md` và chấm:

| Mã | Tiêu chí | Đạt (PASS) khi |
|---|---|---|
| **V1** | **Đúng hành động kịch bản, nhân-quả & vật lý thực** | Diễn biến thực tế trong clip khớp đúng chuỗi `Mở đầu → Hành động chính → Kết thúc` của cảnh nguồn; **khán giả chưa đọc kịch bản vẫn hiểu ngay nguồn gốc đạo cụ và ngữ cảnh chữ trên đạo cụ (`Cold-Viewer Test`)**; không thiếu nhịp, không tự bịa sự kiện, và **không có lỗi vật lý vô lý** (đạo cụ tự mở nắp, tự lăn/trượt trên mặt phẳng khi không có tay chạm hay trọng lực). |
| **V2** | **Đúng diễn xuất `Bên trong → Bên ngoài`** | Ánh mắt, tư thế, cử động tay chân truyền tải đúng tâm lý đã ghi trong `Kịch bản.md`, không đơ cứng hoặc cười/nhăn lạc tông. |
| **V3** | **Đồng nhất nhân vật & trang phục** | Đúng gương mặt, độ tuổi, kiểu tóc, màu áo và phụ kiện của thẻ trong `Thiết kế hình ảnh.md`; không biến dạng bàn tay/khuôn mặt. |
| **V4** | **Đúng Blocking, Trục nhìn & `Trong khung`** | Đúng vị trí trái/phải, đúng hướng nhìn (180°), đạo cụ cầm đúng tay, không tự nhét người hoặc đồ vật ngoài khung hình. |
| **V5** | **Đúng ánh sáng, bối cảnh & liên tục cảnh** | Tông màu, hướng sáng, thời điểm ngày/đêm và đồ vật cố định khớp liền mạch với cú ngay trước và sau nó. |
| **V6** | **Đúng âm thanh, giọng vùng miền & sạch rác hình** | Không dính chữ vô nghĩa, phụ đề rác hay watermark lỗi trên hình; **nghe trực tiếp các cú thoại** xác nhận đúng ngôn ngữ kịch bản (không tự nói tiếng Anh), đúng giọng vùng miền, không lọt nhạc đệm lạ và khớp khẩu hình. Nếu hình + khẩu hình + vùng miền đã đạt nhưng chỉ hơi lệch màu giọng giữa các cú, chấp nhận `TRIM_PASS` và ghi chú chuyển sang khóa giọng Tầng 2 (`voice_lock_tool.py`) thay vì gen lại video tốn thời gian. |
| **V7** | **Đủ đoạn sạch để cắt dựng mượt** | Sau khi cắt bỏ `0.3–0.6s` đầu/đuôi AI bị đơ hoặc rung, đoạn còn lại vẫn đủ thông tin kịch bản và sẵn sàng đặt `Điểm vào`/`Điểm ra`. |

## 4. Quy tắc ra quyết định & Điều hướng sửa đúng gốc (tối đa 2 vòng)

- **`PASS`**: Đạt trọn `V1–V7`, giữ nguyên sang `short-drama-edit`.
- **`TRIM_PASS`**: Chỉ lỗi nhẹ ở rìa đầu/đuôi clip (giật khung cuối, đứng hình đầu) — ghi rõ `- Điểm cắt sạch gợi ý: 0.40 – 4.80` để `short-drama-edit` cắt sạch mà **không tốn lượt gen lại**.
- **`REGEN_PROMPT`**: Ảnh thiết kế vẫn đúng nhưng clip sai hành động, sai blocking, sai góc máy hoặc diễn đơ → sửa `Phân cảnh.md` / `Prompt video.md` (rút gọn câu lặp asset, siết `Trong khung`, làm rõ `Bên trong → Bên ngoài`) rồi gen lại (tối đa 2 lần).
- **`FIX_ASSET`**: Sai gương mặt, sai tuổi, sai màu áo hoặc nền bẩn do thẻ gốc lỗi → quay về `Thiết kế hình ảnh.md` / `Prompt ảnh.md` sửa thẻ trước rồi mới gen lại clip.
- **`WAIVED`**: Người làm phim chủ động chấp nhận lỗi nhỏ hoặc cắt bỏ cú này khỏi tập (ghi rõ lý do).
