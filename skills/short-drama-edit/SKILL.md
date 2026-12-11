---
name: short-drama-edit
description: Chọn điểm cắt, nhập âm thanh, kiểm tra phụ đề và xuất phim.
license: MIT
---

# Dựng một tập phim

Đọc `Kịch bản.md`, `Phân cảnh.md`, `Prompt video.md`, phiếu duyệt clip `Thẩm định/QA-video-<EP>.md` và tư liệu có thật. **Chỉ dựng bản cuối sau khi mọi cú máy đã vượt qua cổng QC/QA video đối chiếu kịch bản (`short-drama-review` → `video_qa_tool.py verify-gate` báo `PASS`)** và áp dụng trực tiếp các điểm cắt sạch (`TRIM_PASS`) vào `Danh sách dựng.md`. Mỗi mục `CUT-*` trỏ tới clip nguồn `MOTION-*` hoặc `GROUP-*`. Với truyện tranh ảnh tĩnh, có thể dùng `SHOT-*` hoặc `IMG-*` cùng ảnh và bản thu.

1. Xem tư liệu với tiếng. Tìm trước những chỗ nhân vật đổi mặt, lệch hướng nhìn, sai khẩu hình hoặc mất một phần hành động. Ghi thời gian cụ thể của phần còn dùng được; nếu bỏ hẳn một cú, ghi lý do.
2. Lập điểm vào/ra và tính độ dài đoạn. Với clip video AI, chủ động cắt bỏ phần đầu (`0.25–0.5s`) hoặc phần đuôi (`0.3–0.6s`) dễ bị đơ/chậm tốc độ, cắt ngay trên nhịp động tác (*cut on action*), và dùng âm thanh gối cảnh (J-cut/L-cut) để nối mượt thay vì cắt cứng cả hình lẫn tiếng cùng lúc theo nhịp đều chằn chặn. Đối chiếu hành động, ánh sáng, trục máy và hướng chuyển động ở hai phía điểm cắt. Chừa đủ khoảng cho người xem nghe hết một câu hoặc nhận ra một chi tiết.
3. Giữ tiếng nguyên bản của clip khi phù hợp. Giọng đọc và nhạc riêng dùng tệp do người dùng cung cấp. Chép phụ đề nguyên văn từ kịch bản, đo lại thời điểm xuất hiện và biến mất trên bản phim.
4. Chạy kiểm tra, dựng và đo bản xuất. Đưa lỗi nội dung về đúng kỹ năng sở hữu tài liệu. Tự nghe lại độ rõ của thoại ở đoạn có nhạc; kết quả đo âm lượng không thay được lượt nghe.

## Chạy công cụ dựng

`<PYTHON>` là Python 3.9+, `<SKILL_DIR>` là thư mục kỹ năng. Cần FFmpeg/FFprobe để đọc tư liệu và dựng. Với bản vẽ trên giấy, dùng `check --plan-only`. Khi đã có tư liệu, bỏ `--plan-only` để kiểm tra trước khi xuất.

```sh
<PYTHON> "<SKILL_DIR>/scripts/edit_tool.py" check "./phim/Tập phim/EP001" --project-root "./phim" --plan-only
<PYTHON> "<SKILL_DIR>/scripts/edit_tool.py" render "./phim/Tập phim/EP001" --project-root "./phim"
<PYTHON> "<SKILL_DIR>/scripts/edit_tool.py" verify "./phim/Tập phim/EP001" --project-root "./phim"
```

Phụ đề FFmpeg được ghi trực tiếp lên hình và cần libass. Để xuất bản sạch dùng `--no-subtitles`, hoặc chọn `--subtitles remotion` cho lớp phụ đề động. `--screen-text-mode` điều khiển lớp chữ trên hình. [Mẫu danh sách dựng](assets/Danh%20sách%20dựng.md) · [Công cụ dựng](scripts/edit_tool.py) · [Lớp chữ Remotion](assets/remotion/README.md)

## Tra cứu theo công việc

- [Chọn điểm cắt, nhịp và âm thanh](references/huong-dan-dung-phim.md)
- [Cấu trúc tài liệu và ví dụ](references/quy-cach-tai-lieu.md)
- [Trách nhiệm và quy tắc của giai đoạn](references/trach-nhiem-va-quy-tac.md)


## Nhập giọng đọc và nhạc

Dùng [công cụ nhập âm thanh](scripts/import_audio.py) với một tập đã tạo. Giữ tiếng của clip gốc. Để thêm bản thu riêng, chọn `giong-doc`; để thêm nhạc, chọn `nhac`.

```sh
<PYTHON> "<SKILL_DIR>/scripts/import_audio.py" "./phim" EP001 giong-doc "./ban-thu.wav"
<PYTHON> "<SKILL_DIR>/scripts/import_audio.py" "./phim" EP001 nhac "./nhac-nen.mp3"
```

Tệp được kiểm tra bằng FFprobe, sao chép vào thư mục kết quả của tập và được đưa vào gói bàn giao có media. Dán dòng mà công cụ in ra vào đoạn `CUT-*` trong `Danh sách dựng.md`. Với nhạc, đặt thời điểm bắt đầu và mức âm lượng, nghe lại khi có lời thoại. Nhập lại cùng tệp sẽ dùng bản đã lưu. Nếu hai tệp cùng tên có nội dung khác nhau, chọn tên mới trước khi nhập.

## Khóa giọng nhân vật Tầng 2 (Speech-to-Speech giữ khớp miệng 100%)

Khi nhiều clip Veo 3 cùng một nhân vật bị lệch màu giọng giữa các cú máy, dùng [công cụ khóa giọng Speech-to-Speech](scripts/voice_lock_tool.py) (chạy Seed-VC local miễn phí trên máy, giữ `--length-adjust 1.0` để bảo toàn tuyệt đối khẩu hình khớp miệng và khử sạch tạp âm/nhạc lọt nền):

```sh
# 1. Kiểm tra FFmpeg & Seed-VC cục bộ (~/.local/share/seed-vc hoặc biến SEED_VC_DIR)
<PYTHON> "<SKILL_DIR>/scripts/voice_lock_tool.py" check-env

# 2. Trích 1 tệp Giọng Mẫu Gốc (Master Voice) từ cú thoại đạt nhất của nhân vật
<PYTHON> "<SKILL_DIR>/scripts/voice_lock_tool.py" extract-master \
  --clip "./phim/Tập phim/EP001/Kết quả sản xuất/Video/SHOT-EP001-003.mp4" \
  --start 0.35 --end 5.10 --character "Khai" \
  --output "./phim/Tập phim/EP001/Kết quả sản xuất/Âm thanh/giong-doc/khai_master.wav"

# 3. Khóa màu giọng các cú thoại còn lại của cùng nhân vật về đúng Master Voice
<PYTHON> "<SKILL_DIR>/scripts/voice_lock_tool.py" lock \
  --source "./phim/Tập phim/EP001/Kết quả sản xuất/Video/SHOT-EP001-006.mp4" \
  --master "./phim/Tập phim/EP001/Kết quả sản xuất/Âm thanh/giong-doc/khai_master.wav" \
  --start 0.25 --end 5.55 --onset-gate 0.38 \
  --output "./phim/Tập phim/EP001/Kết quả sản xuất/Âm thanh/giong-doc/SHOT-EP001-006-locked.wav"
```
