# AI Drama Studio (`ai-drama-studio`)

Plugin & bộ **13 kỹ năng** sản xuất **phim ngắn nhiều tập YouTube dài 10–30 phút (đối thoại trực diện kiểu phim)** bằng tiếng Việt cho **Antigravity**, **Claude Code** và **Codex**. Dự án hợp nhất lõi biên kịch Ba Hồi & AVC 5 cổng (`three-act-script-writer`), chuẩn thể hiện kịch bản → Blocking → Prompt 5 khối (chắt lọc từ `ai-film-workflow`), cổng **QC/QA video đối chiếu kịch bản (`V1–V7` + trích 4 khung hình/clip)**, sinh ảnh khóa nhân vật và sinh video **0 credit (`veo-3.1-lite-lower-priority`)** qua gateway **Flow2API / Media2API**.

## Sáu chốt chặn chất lượng của AI Drama Studio

1. **Khóa thể loại kênh ở lần dùng đầu (`lock-channel`):** Không bao giờ tự bịa thể loại. Kênh mới bắt buộc hỏi người dùng chốt thể loại, tên kênh, phong cách hình ảnh, hình thức thoại và khóa vào `short-drama.json#channel_profile` + `Quyết định sáng tác/HO-SO-KENH.md`.
2. **Thời lượng 10–30 phút & 5 cổng kịch bản Ba Hồi (`three-act-script-writer`):** Mọi tập chính nằm trong khung **10–30 phút (`600–1800 giây`)**, tỷ lệ `16:9`, đối thoại trực diện (`direct_film`, VO ≤ 15%), đo bằng `duration_estimate.py --three-act-qc` trước khi duyệt kịch bản.
3. **Thể hiện kịch bản quay được → Blocking → Prompt 5 khối đúng ý:**
   - Kịch bản dùng thì hiện tại, `TÊN (tuổi)`, tiếng động VIẾT HOA, `(O.S.)`, và cặp diễn xuất **`Bên trong:` → `Bên ngoài:`** để video không bị đơ mặt.
   - Tách thẻ thiết kế theo từng bộ trang phục/độ tuổi (5-panel Character Sheet, 4-panel Location Sheet, 2-view Prop Sheet) + Ảnh Rep khung hình cho cảnh ánh sáng khó.
   - Lập sơ đồ **Blocking nhìn từ trên xuống (`10×10`)** và khóa danh sách **`Trong khung` (`In-Frame Only`)** — prompt video 5 khối **không lặp lại thứ Asset đã mang** và không nhắc vật ngoài khung.
4. **Cổng QC/QA Video đối chiếu kịch bản (`video_qa_tool.py` + `V1–V7`):** Sau khi gen clip, bắt buộc chạy `video_qa_tool.py audit --extract-frames --write-report` để kiểm kỹ thuật bằng code (`MISSING_CLIP`, `ASPECT_RATIO_MISMATCH`, `DURATION_DRIFT`, `AUDIO_MISSING`, `TRIM_BUFFER_SHORT`), trích **dải 4 khung/clip** vào `Thẩm định/frames/<EP>/`, duyệt mắt + nghe thoại chấm `V1–V7` tại `Thẩm định/QA-video-<EP>.md` và xác nhận `verify-gate` PASS rồi mới được sang dựng phim.
5. **Khóa Giọng Nhân Vật 2 Tầng (`Voice-DNA` + `voice_lock_tool.py` Seed-VC local):**
   - **Tầng 1 (Prompt Veo 3):** Chép nguyên văn chuỗi `Voice-DNA` 4 trục cho từng nhân vật, chia thoại gọn `≤ 16–22 âm tiết / clip 6s`, gài từ vùng miền tự nhiên và mô tả âm trường khô theo thể khẳng định.
   - **Tầng 2 (Speech-to-Speech local 0 đồng):** Dùng `voice_lock_tool.py extract-master` trích 1 giọng mẫu gốc (`Master Voice`) cho mỗi nhân vật rồi chạy `voice_lock_tool.py lock` (Seed-VC local, `--length-adjust 1.0`) để đồng nhất 100% âm sắc xuyên suốt tập 10–30 phút mà **giữ nguyên khẩu hình khớp miệng từng mili-giây** và khử sạch tạp âm/nhạc lọt nền.
6. **Dựng mượt chống nhịp đều & video 0 credit:** Ảnh tạo thoải mái (`gemini-3.1-flash-image`, `gemini-nano-banana-3`), video mặc định **0 credit (`veo-3.1-lite-lower-priority`)**, xen kẽ độ dài cú `2–6s`, cắt bỏ `0.3–0.6s` đầu/đuôi clip AI theo điểm cắt sạch từ báo cáo QA, và dựng cầu nối âm thanh **J-cut / L-cut**.

## Cài đặt một lệnh (Antigravity + Codex + Claude Code)

```sh
git clone https://github.com/sonle0311/ai-drama-studio.git
cd ai-drama-studio
./install.sh
```

- **Antigravity:** Tự động liên kết thành plugin tại `~/.gemini/config/plugins/ai-drama-studio` (13 kỹ năng + `plugin.json` + `rules/AGENTS.md`).
- **Codex / Agent Skills:** Tự động liên kết 13 kỹ năng vào `~/.agents/skills/`.
- **Claude Code:** Tự động liên kết vào `~/.claude/skills/` nếu máy có `~/.claude` (hoặc `./install.sh --claude`). Gỡ bằng `./install.sh --uninstall`.

## Tổ chức thư mục kênh tinh gọn (`--compact` + `--media-dirs`)

Mỗi kênh mới chỉ có đúng **4 thư mục cốt lõi** rõ ràng, không đẻ thừa thư mục trống:

```text
<kenh-phim>/
├── short-drama.json                     # Cấu hình kênh & channel_profile đã khóa
├── Quyết định sáng tác/
│   └── HO-SO-KENH.md                    # Thể loại, phong cách, thoại, khung 10–30p, sơ đồ dự án
├── Phát triển dự án/
│   └── AVC-va-QA-EP001.md               # Cổng 0–4 + Báo cáo QA kịch bản Tập 1
├── Tập phim/
│   └── EP001/
│       ├── Kịch bản.md                  # Ba hồi + Bên trong/Bên ngoài + Đối thoại trực diện
│       ├── Thiết kế hình ảnh.md         # Nhân vật (tách theo áo/tuổi), bối cảnh, đạo cụ, blocking
│       ├── Prompt ảnh.md                # Thẻ 5-panel / 4-panel / 2-view & ảnh rep khung hình
│       ├── Phân cảnh.md                 # Cú máy 2–6s + Blocking + Trong khung (In-Frame Only)
│       ├── Prompt video.md              # Prompt 5 khối (không lặp thứ asset đã mang)
│       ├── Danh sách dựng.md            # Cắt đầu/đuôi AI + J-cut/L-cut + âm thanh + phụ đề
│       └── Kết quả sản xuất/
│           ├── Ảnh/the/                 # Thẻ thiết kế nhân vật / bối cảnh / đạo cụ
│           ├── Ảnh/khung-hinh/          # Ảnh rep khung hình / keyframe đầu–cuối
│           ├── Video/                   # Clip AI theo mã SHOT-EP001-xxx.mp4
│           ├── Âm thanh/                # Giọng đọc, nhạc nền, SFX
│           └── Phim hoàn chỉnh/         # Thành phẩm EP001.mp4
└── Thẩm định/
    ├── QA-video-EP001.md                # Phiếu QC/QA từng clip đối chiếu kịch bản (V1–V7)
    └── frames/EP001/                    # Bảng 4 khung hình/clip để duyệt mắt
```

*(Thư mục `Đầu vào/` chỉ tạo thêm khi có tiểu thuyết nguồn/ảnh thật; gói bàn giao `export` luôn xuất ra ngoài thư mục dự án.)*

## Quy trình lệnh đầu–cuối cho một tập mới

```sh
# 1. Khởi tạo kênh YouTube 16:9 với bố cục 4 thư mục tinh gọn
python3 skills/short-drama/scripts/project_tool.py init ../kenh-phim --title "Hồ Sơ Đêm" --aspect-ratio 16:9 --compact

# 2. Khóa hồ sơ kênh ở lần dùng đầu (người dùng tự cung cấp --genre)
python3 skills/short-drama/scripts/project_tool.py lock-channel ../kenh-phim \
  --genre "Trinh thám tâm lý đô thị" \
  --channel-name "Hồ Sơ Đêm" \
  --visual-style "Hoạt hình 3D điện ảnh neo-noir" \
  --dialogue-mode direct_film \
  --min-seconds 600 --max-seconds 1800

# 3. Đặt mục tiêu thời lượng tập 1 (ví dụ 15 phút = 900s) và tạo khung tập kèm thư mục media sạch
python3 skills/short-drama/scripts/project_tool.py configure ../kenh-phim --episode-count 10 --target-seconds 900
python3 skills/short-drama/scripts/project_tool.py scaffold-episode ../kenh-phim EP001 --media-dirs

# 4. Cổng QC kịch bản 3 hồi bằng code (Cổng 2/3)
python3 skills/short-drama-write/scripts/duration_estimate.py \
  --script "../kenh-phim/Tập phim/EP001/Kịch bản.md" \
  --project "../kenh-phim/short-drama.json" \
  --three-act-qc

# 5. Sau khi gen clip: Cổng QC/QA video đối chiếu kịch bản (trích 4 khung/clip + phiếu V1–V7)
python3 skills/short-drama-review/scripts/video_qa_tool.py audit ../kenh-phim --episode EP001 --extract-frames --write-report
#    (Mở ảnh trong Thẩm định/frames/EP001/ duyệt mắt + nghe thoại V1–V7, điền Kết luận rồi chốt cổng:)
python3 skills/short-drama-review/scripts/video_qa_tool.py verify-gate "../kenh-phim/Thẩm định/QA-video-EP001.md"

# 6. Khóa giọng nhân vật Tầng 2 (tùy chọn khi nhiều cú thoại Veo 3 lệch màu giọng, 0đ local qua Seed-VC)
python3 skills/short-drama-edit/scripts/voice_lock_tool.py check-env
python3 skills/short-drama-edit/scripts/voice_lock_tool.py extract-master \
  --clip "../kenh-phim/Tập phim/EP001/Kết quả sản xuất/Video/SHOT-EP001-003.mp4" \
  --start 0.35 --end 5.10 --character "Khai" \
  --output "../kenh-phim/Tập phim/EP001/Kết quả sản xuất/Âm thanh/giong-doc/khai_master.wav"
python3 skills/short-drama-edit/scripts/voice_lock_tool.py lock \
  --source "../kenh-phim/Tập phim/EP001/Kết quả sản xuất/Video/SHOT-EP001-006.mp4" \
  --master "../kenh-phim/Tập phim/EP001/Kết quả sản xuất/Âm thanh/giong-doc/khai_master.wav" \
  --start 0.25 --end 5.55 --onset-gate 0.38 \
  --output "../kenh-phim/Tập phim/EP001/Kết quả sản xuất/Âm thanh/giong-doc/SHOT-EP001-006-locked.wav"

# 7. Mở Dashboard cục bộ theo dõi & sửa tài liệu
python3 skills/short-drama/scripts/dashboard_server.py --workspace ../kenh-phim --port 0 --detach --open
```

![Dashboard mở phân cảnh của Chuyến phà cuối](docs/assets/dashboard-vi.png)

## Danh sách 13 kỹ năng

| Kỹ năng | Vai trò trong dây chuyền |
|---|---|
| `short-drama` | Tạo dự án (`--compact`), khóa kênh (`lock-channel`), cấu hình, Dashboard, bàn giao |
| `three-act-script-writer` | Động cơ biên kịch Ba Hồi, Khung AVC và 5 cổng tự QA/QC trước sản xuất |
| `short-drama-novel-analyze` | Đọc tiểu thuyết, lập chỉ mục chương và chọn arc chuyển thể |
| `short-drama-breakdown` | Đo nhịp hoặc phân tích phim tham chiếu |
| `short-drama-develop` | Phát triển xung đột toàn mùa, công thức nội dung và dàn ý từng tập |
| `short-drama-write` | Viết kịch bản 3 hồi quay được (`Bên trong → Bên ngoài`) và chạy `--three-act-qc` |
| `short-drama-assets` | Chốt nhân vật (tách theo áo/tuổi), bối cảnh, đạo cụ, blocking và giọng nói |
| `short-drama-image-prompts` | Soạn prompt thẻ 5-panel / 4-panel / 2-view & Ảnh Rep khung hình |
| `short-drama-storyboard` | Lập sơ đồ Blocking, khóa `Trong khung` và chia cú máy biến thiên `2–6s` |
| `short-drama-video-prompts` | Soạn prompt video 5 khối (không lặp thứ asset đã mang) cho Flow2API / Veo |
| `short-drama-produce` | Xem trước chi phí, duyệt, gửi và truy vấn tác vụ ảnh/video |
| `short-drama-review` | Chạy `video_qa_tool.py`, duyệt mắt 4 khung hình `V1–V7` và chốt cổng trước khi dựng |
| `short-drama-edit` | Nhập âm thanh, cắt đầu/đuôi clip AI, J-cut/L-cut, đặt phụ đề và xuất phim |

## Tạo ảnh & video 0 credit bằng Flow2API / Media2API

Bộ kết nối tự động đọc cấu hình theo thứ tự ưu tiên: biến môi trường tiến trình (`MEDIA2API_BASE_URL` / `MEDIA2API_API_KEY` rồi tới `FLOW2API_BASE_URL` / `FLOW2API_API_KEY`), tiếp đến `~/.config/media2api/env` và `~/.config/flow2api/env`. Giữ khóa ngoài thư mục phim.

- **Ảnh:** `gemini-3.1-flash-image`, `gemini-nano-banana-3`, `gemini-3.0-pro-image`, `gemini-3.1-flash-lite-image`.
- **Video mặc định (0 credit):** `veo-3.1-lite-lower-priority` (`4s`, `6s`, `8s` ở `t2v`, `i2v`, `r2v`).

Xem [hướng dẫn sản xuất](skills/short-drama-produce/SKILL.md) và [mã nguồn gateway](https://github.com/sonle0311/flow2api).

## Giọng đọc, nhạc, dựng phim & lưu ý macOS

```sh
python3 skills/short-drama-edit/scripts/import_audio.py ../kenh-phim EP001 giong-doc ~/Music/loi-doc.wav
python3 skills/short-drama-edit/scripts/import_audio.py ../kenh-phim EP001 nhac ~/Music/nhac-nen.mp3
python3 skills/short-drama-edit/scripts/edit_tool.py check "../kenh-phim/Tập phim/EP001" --project-root ../kenh-phim --plan-only
```

- Các script yêu cầu **Python 3.9 trở lên**. Dựng phim, trích khung hình QA (`video_qa_tool.py`), đo clip và nhập âm thanh cần `ffmpeg` / `ffprobe`.
- **Lưu ý `libass` trên macOS:** Bản `ffmpeg` mặc định của Homebrew đôi khi biên dịch thiếu bộ lọc `ass`/`subtitles`. Để đốt phụ đề trực tiếp qua FFmpeg hãy cài `brew install ffmpeg-full`, hoặc dùng `--no-subtitles` / `--subtitles remotion`. Xem [hướng dẫn dựng](skills/short-drama-edit/SKILL.md).

## Bàn giao & Kiểm thử

```sh
python3 skills/short-drama/scripts/project_tool.py export ../kenh-phim --out ../ban-giao --manifest
python3 skills/short-drama/scripts/project_tool.py verify ../ban-giao
NO_PROXY=127.0.0.1,localhost python3 -m unittest discover -s tests
```

Đọc [giấy phép MIT](LICENSE) để biết điều kiện sử dụng và phân phối. Bộ skill kế thừa nền tảng Drama Skills của ZenStory AI, tích hợp `three-act-script-writer` và các quy chuẩn thể hiện kịch bản / Blocking / thẻ thiết kế từ `ai-film-workflow`.
