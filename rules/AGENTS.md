# AI Drama Studio — Quy tắc Vận hành Bắt buộc

Bộ quy tắc này áp dụng mỗi khi xây dựng hoặc vận hành kênh phim ngắn nhiều tập YouTube bằng plugin `ai-drama-studio`.

## 1. Khóa Hồ sơ Kênh ở Lần Dùng Đầu & Thư mục Tinh gọn

- Khi khởi tạo dự án kênh mới, ưu tiên dùng bố cục tinh gọn 4 thư mục cốt lõi (`project_tool.py init --compact`) và phân tách media sạch khi tạo tập (`scaffold-episode --media-dirs`):
  - `Quyết định sáng tác/HO-SO-KENH.md` (hồ sơ kênh khóa thể loại)
  - `Phát triển dự án/AVC-va-QA-<EP>.md` (BRIEF, AVC, Báo cáo QA kịch bản)
  - `Tập phim/<EP>/` (tài liệu sáng tác + `Kết quả sản xuất/{Ảnh/the, Ảnh/khung-hinh, Video, Âm thanh, Phim hoàn chỉnh}`)
  - `Thẩm định/` (`QA-video-<EP>.md` + `frames/<EP>/` chứa bảng 4 khung hình/clip)
- Luôn kiểm tra `project_tool.py status` trước khi phát triển ý tưởng hoặc tạo `EP001`. Nếu `channel_profile.locked` là `false` (`onboarding_required: true`), **dừng ngay và hỏi người dùng** đủ 5 thông tin trong một lượt ngắn gọn (tuyệt đối không tự bịa thể loại):
  1. **Thể loại khóa cho kênh** (người dùng tự quyết).
  2. **Tên kênh & đối tượng khán giả** mục tiêu trên YouTube.
  3. **Phong cách hình ảnh cố định** (ví dụ: hoạt hình 3D điện ảnh Á Đông, anime neo-noir, bán tả thực…).
  4. **Hình thức thoại** (mặc định: `direct_film` — đối thoại trực diện kiểu phim, tỷ lệ VO ≤ 15%).
  5. **Chính sách sản xuất media** (mặc định: sinh ảnh tự do bằng `gemini-3.1-flash-image` / `gemini-nano-banana-3`; sinh video mặc định dùng model 0 credit `veo-3.1-lite-lower-priority`).
- Sau khi người dùng xác nhận, chạy `project_tool.py lock-channel`. Không được ghi đè khóa thể loại khi chưa có xác nhận `--force-unlock`.

## 2. Khung Thời lượng Tập 10–30 Phút (Linh hoạt theo Kịch bản)

- Mỗi tập chính của kênh dài từ **10 đến 30 phút (`600–1800 giây`)**, chọn thời lượng cụ thể tùy độ dày kịch bản (ví dụ 12 phút, 18 phút, 25 phút), khung hình mặc định `16:9` cho YouTube.
- Không tự ý cắt ngắn tập chính xuống clip 45–90 giây trừ khi người dùng yêu cầu riêng trailer hoặc Shorts cắt từ tập đã duyệt.

## 3. Cổng Biên kịch Ba Hồi, AVC 5 Cổng & Thể hiện Kịch bản Quay được

- **Cấm tuyệt đối** tạo ảnh, tạo video, hoặc viết prompt sản xuất trước khi kịch bản vượt qua đủ 5 cổng của `three-act-script-writer` và được người dùng duyệt:
  1. **Cổng 0 (BRIEF):** Kế thừa thông số đã khóa trong `Quyết định sáng tác/HO-SO-KENH.md` vào `Phát triển dự án/AVC-va-QA-<EP>.md`.
  2. **Cổng 1 (Khung AVC):** Lập AVC cấp Series và AVC cấp Tập (`A` đúng 1 đặc điểm nổi bật cụ thể; `V` gắn nội tâm/lựa chọn; `C` chuyển biến quan sát được bằng hành động). **DỪNG và trình người dùng duyệt Khung AVC trước khi viết kịch bản dài.**
  3. **Viết nháp Ba Hồi quay được (`Tập phim/<EP>/Kịch bản.md`):**
     - Đặt mốc `<!-- HỒI 1 -->`, `<!-- HỒI 2 -->`, `<!-- HỒI 3 -->` theo phong cách **đối thoại trực diện kiểu phim**.
     - Viết hành động ở **thì hiện tại**, giới thiệu lần đầu bằng `TÊN (tuổi)` + nét nhận diện cố định, viết HOA tiếng động nổi bật (`PHẬP.`, `CẠCH.`), đánh dấu `(O.S.)` cho âm thanh ngoài khung.
     - Tại mọi khoảnh khắc cảm xúc chủ chốt, ghi cặp **`Bên trong:` → `Bên ngoài:`** (biến nội tâm thành cử chỉ, ánh mắt, hành động máy quay ghi được để prompt video diễn đúng ý thay vì đơ).
  4. **Cổng 2 (QA cấu trúc S1–S8), Cổng 3 (QC ràng buộc C1–C7 bằng code), Cổng 4 (Chống rập khuôn + `1–3` điểm `[GỢI Ý CHỈNH]`):** Bắt buộc chạy `duration_estimate.py --three-act-qc --project short-drama.json` xác nhận `S2_act2_longest = PASS`, `C1_channel_duration_band = PASS`, `C3_dialogue_mode = PASS`.
  5. **Sửa tối đa 2 vòng** rồi giao `Kịch bản.md` kèm **Báo cáo QA** trong `Phát triển dự án/AVC-va-QA-<EP>.md`. **DỪNG để người dùng duyệt kịch bản** trước khi sang thiết kế/sản xuất.

## 4. Từ Kịch bản → Thiết kế, Blocking, Prompt 5 Khối & Video 0 Credit

- **Thẻ thiết kế sạch & tách theo trang phục/tuổi:** Mỗi bộ trang phục hoặc giai đoạn tuổi của cùng một nhân vật là 1 thẻ riêng lưu tại `Kết quả sản xuất/Ảnh/the/`. Dùng khuôn mẫu chuẩn: **Character Sheet 5-panel A-pose nền trắng**, **Location Sheet 4-panel 16:9 không người/chữ**, **Prop/Costume Sheet 2-view phẳng**. Ảnh thật phải cắt sạch logo/thẻ tên; không dùng tên thương hiệu bản quyền trong prompt. Với cảnh ánh sáng khó, tạo trước **Ảnh Rep khung hình** tại `Kết quả sản xuất/Ảnh/khung-hinh/`.
- **Blocking, Quy tắc `Trong khung` (`In-Frame Only`) & Luật Vật Lý `i2v` (Chống Đạo Cụ Tự Di Chuyển):**
  - Với bối cảnh nhiều người hoặc có di chuyển, lập sơ đồ **Blocking nhìn từ trên xuống** (`10×10`: đồ cố định, vị trí + đường đi nhân vật, vị trí & hướng nhìn máy quay), rồi suy ra danh sách **`Trong khung`**. Prompt chỉ được nhắc những thứ nằm trong khung — cấm nhắc vật ngoài khung làm AI chèn thừa.
  - **Luật Tác Nhân Vật Lý (`i2v` Anti-Poltergeist) & Kiểm tra Khán giả Mù Kịch bản (`Cold-Viewer Test`):**
    - Trong `Image-to-Video`, **tuyệt đối cấm ra lệnh cho đồ vật đang nằm tĩnh trên bàn/sàn tự mở nắp, tự nảy hay tự trượt** khi không có bàn tay chạm trực tiếp trong khung hình! Muốn quay hành động *mở/đập/rơi*, **Khung đầu (`Start Keyframe`) phải ở trạng thái TRƯỚC khi kết thúc lực** (bàn tay đang cầm/dốc vật, hoặc vật đang rơi lưng chừng giữa không trung); ngược lại nếu Khung đầu đã đặt vật nằm yên trên bàn/sàn thì bắt buộc **khóa cứng vật đó đứng im 100%** và chỉ di chuyển máy quay / bụi / ánh sáng / nhân vật.
    - **Cold-Viewer Cause-Effect Test:** Rà `Phân cảnh.md` như người **chưa từng đọc kịch bản**: (a) mọi đạo cụ rơi/xuất hiện bất ngờ bắt buộc có **cú nguyên nhân (`Origin Beat`)** chỉ rõ nó trượt ra từ cặp/túi/tay ai trước khi cắt sang cú chạm sàn (*cut on action*); (b) mọi mẩu giấy hay nhãn đạo cụ lên hình phải **tự giải nghĩa được trong 1 giây** (ví dụ nhãn `QUỸ TỔ 3` + giấy `Quỹ tổ 3: 45.000đ`, không viết trơ trọi con số gây khó hiểu).
- **Prompt video 5 khối, KHÔNG lặp Asset & Khóa Giọng Tầng 1 (Veo 3):** Viết `Prompt video.md` theo 5 khối (`【Mục tiêu】` → `【Vai trò tham chiếu】` mỗi ảnh đúng 1 vai trò → `【Diễn biến (Bên trong → Bên ngoài)】` → `【Camera】` → `【Âm thanh <SFX> & Thoại / Nhất quán】`). **Không tả lại style, ánh sáng hay chi tiết trang phục đã có trong thẻ/Ảnh Rep.** Với các cú có thoại trực tiếp trên Veo 3:
  - Đóng băng 1 chuỗi **`Voice-DNA` cố định** trong `Thiết kế hình ảnh.md` (tuổi/giới/giọng vùng miền, dải âm tách biệt giữa các nhân vật, nhịp nói, không gian vang) và chép nguyên văn vào mọi cú thoại của nhân vật đó.
  - Chia thoại gọn **≤ 16–22 âm tiết tiếng Việt cho mỗi clip `6s`**, gài từ vựng mang dấu ấn vùng miền rõ (ví dụ *tớ/cậu/rồi/nhé* cho giọng Bắc), và mô tả âm trường khô theo thể **khẳng định** (*"thu âm hiện trường mộc, chỉ có giọng nói khô và tiếng phòng học yên tĩnh"*) — **tránh ghi từ phủ định "không có nhạc nền" trong thân prompt** dễ kích hoạt nhạc đệm ngoài ý muốn.
- **Video mặc định 0 credit:** Ưu tiên `veo-3.1-lite-lower-priority` (`4s` / `6s` / `8s`) qua Flow2API/Media2API. Luôn trình bảng dự kiến (model, prompt, ảnh đính kèm, thời lượng, ước tính chi phí) để người dùng xác nhận trước khi gửi lô.
- **Nguồn sự thật duy nhất (Single Source of Truth):** Khi đổi chi tiết kịch bản, màu áo, đạo cụ hay blocking, sửa ngược ở `Kịch bản.md` / `Thiết kế hình ảnh.md` / `Phân cảnh.md` trước rồi đồng bộ lại prompt — không vá chắp tay rời rạc.

## 5. Cổng QC/QA Video Đối chiếu Kịch bản (Bắt buộc trước khi Dựng phim)

- **Cấm tuyệt đối** đưa clip AI vừa tạo thẳng sang `short-drama-edit` khi chưa kiểm tra đối chiếu kịch bản:
  1. Chạy `video_qa_tool.py audit <dự-án> --episode <EP> --extract-frames --write-report` để kiểm tra kỹ thuật bằng code (`MISSING_CLIP`, `MEDIA_INVALID`, `ASPECT_RATIO_MISMATCH`, `DURATION_DRIFT`, `AUDIO_MISSING`, `TRIM_BUFFER_SHORT`), trích **dải 4 khung hình/clip** vào `Thẩm định/frames/<EP>/` và sinh phiếu `Thẩm định/QA-video-<EP>.md`.
  2. Xem trực tiếp từng bảng 4 khung hình **và nghe trực tiếp âm thanh các cú có thoại** đối chiếu `Kịch bản.md` & `Phân cảnh.md` theo **7 tiêu chí `V1–V7`** (hành động kịch bản, diễn xuất nội→ngoại, đồng nhất nhân vật/áo, blocking & trong khung, ánh sáng/liên tục, âm thanh thoại/vùng miền/không lọt tiếng Anh hay nhạc lạ & sạch chữ rác, đệm cắt mượt đầu/đuôi).
  3. Chốt `- Kết luận:` cho từng cú (`PASS` | `TRIM_PASS` kèm điểm cắt sạch | `REGEN_PROMPT` sửa prompt/blocking gen lại tối đa 2 lần | `FIX_ASSET` sửa thẻ gốc | `WAIVED`). Nêu rõ phần đã kiểm và phần chưa nghe/chưa kiểm.
  4. Chạy `video_qa_tool.py verify-gate Thẩm định/QA-video-<EP>.md` xác nhận `gate_passed: true` rồi mới được sang `short-drama-edit`.

## 6. Dựng phim Mượt & Chống Nhịp đều (Anti-Metronome)

- Không nối nguyên xi các clip 6 giây liên tiếp. Xen kẽ nhịp cú `2–6s` theo cảm xúc (phản xạ thoại `2–3.5s`, cận cảnh hành động/phản ứng `1.5–3s`, toàn cảnh thiết lập `4–6s`).
- Trong `Danh sách dựng.md`, lấy đúng `- Điểm cắt sạch gợi ý:` từ báo cáo QA để cắt bỏ `0.3–0.6s` đầu/đuôi bị đơ hoặc giật ở clip AI bằng `Điểm vào` / `Điểm ra`.
- **Khóa Giọng Nhân Vật Tầng 2 (`voice_lock_tool.py` · Speech-to-Speech giữ khớp miệng 100%):** Vì Veo 3 không có `Voice ID` giữa các clip rời, khi nhân vật có nhiều cú thoại xuyên suốt tập 10–30 phút bị lệch âm sắc:
  1. Trích 1 tệp **Giọng Mẫu Gốc (`Master Voice`)** tốt nhất của từng nhân vật bằng `voice_lock_tool.py extract-master` lưu vào `Kết quả sản xuất/Âm thanh/giong-doc/<nhan-vat>_master.wav`.
  2. Chạy `voice_lock_tool.py lock` (Seed-VC Speech-to-Speech local, `--length-adjust 1.0`, kèm `--onset-gate` khử nhiễu đầu câu) để chuyển màu giọng các cú thoại còn lại về đúng 100% `Master Voice` mà **giữ nguyên khớp miệng từng mili-giây** và khử sạch tạp âm/nhạc lọt nền.
- Ưu tiên cắt theo động tác (*cut on action*), giữ trục nhìn (180° / eyeline match), và dùng cầu nối âm thanh **J-cut / L-cut** (`0.25–0.8s`) thay cho cắt thẳng im bặt giữa các cảnh.
