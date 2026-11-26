# Drama Skills Việt

Bộ 12 kỹ năng cho người viết và dựng phim ngắn bằng Codex, Claude Code hoặc một agent hỗ trợ Agent Skills. Bạn có thể bắt đầu từ một ý tưởng, một tiểu thuyết hoặc một kịch bản nhiều tập. Tác phẩm nằm trong những tệp Markdown trên máy. Ảnh và video được tạo qua gateway **Flow2API của bạn** khi bạn duyệt tác vụ.

## Bắt đầu với một tập

1. Mở thư mục `drama-skills-vi` trong Codex. Thư mục `.agents/skills` trỏ tới cả 12 kỹ năng trong bản sao này. Để dùng các kỹ năng từ một thư mục phim riêng, mở terminal ở thư mục phim đó và chạy `npx skills add ../drama-skills-vi` nếu thư mục phim và bộ skill nằm cạnh nhau. Với cách bố trí khác, dùng đường dẫn tới bản sao của bạn. Thêm `-g` nếu muốn dùng ở mọi dự án. Khi đã cài bản gốc có cùng tên skill, hãy chọn **một** bản cho mỗi phạm vi cài đặt.
2. Mở một cuộc trò chuyện trong thư mục phim và nhập **“Dùng short-drama tạo phim dọc 9:16 tên Chuyến phà cuối. Viết tập 1 dài 60 giây bằng tiếng Việt. Dừng sau phân cảnh.”**
3. Trong Codex, dùng `$short-drama dashboard` để đọc, sửa và theo dõi tập. Tài liệu chỉ lưu khi bạn chọn lưu. Để viết tiếp, mở lại cùng thư mục trong agent.

Bạn cũng có thể tạo thư mục và khung tập trực tiếp. Chạy từ bản sao của bộ skill:

```sh
python3 skills/short-drama/scripts/project_tool.py init ../chuyen-pha-cuoi --title "Chuyến phà cuối" --language vi-VN --prompt-language vi-VN --aspect-ratio 9:16 --target-seconds 60
python3 skills/short-drama/scripts/project_tool.py scaffold-episode ../chuyen-pha-cuoi EP001
python3 skills/short-drama/scripts/dashboard_server.py --workspace ../chuyen-pha-cuoi --port 0 --detach --open
```

Dashboard chạy trên máy của bạn. Dùng cùng lệnh máy chủ với `--status` để lấy lại địa chỉ hoặc `--stop` để đóng. Khung mới chỉ có đề mục. Hãy đưa ý tưởng cho agent để viết nội dung. Dự án mới mặc định dùng tiếng Việt cho cả kịch bản và prompt. Có thể chọn `--prompt-language en` nếu muốn mô tả gửi model bằng tiếng Anh và giữ nguyên lời thoại tiếng Việt.

![Dashboard mở phân cảnh của Chuyến phà cuối](docs/assets/dashboard-vi.png)

## Một tập lưu những gì?

| Tệp trong `Tập phim/EP001/` | Nội dung |
|---|---|
| `Kịch bản.md` | Cảnh, hành động, lời thoại, giọng ngoài hình |
| `Thiết kế hình ảnh.md` | Nhân vật, phục trang, địa điểm, đạo cụ, chi tiết cần giữ nhất quán |
| `Prompt ảnh.md` | Prompt ảnh thiết kế và ảnh tham chiếu |
| `Phân cảnh.md` | Mã cú máy, nguồn, thời lượng, khung đầu/cuối và động tác |
| `Prompt video.md` | Chuyển động, tham chiếu và prompt cho từng cú máy hoặc nhóm cú máy |
| `Danh sách dựng.md` | Tư liệu được chọn, điểm vào/ra, lời thoại, nhạc và phụ đề |
| `Kết quả sản xuất/` | Ảnh, video, âm thanh đã nhập và phim xuất ra |

Những mã như `EP001-SC001`, `SHOT-EP001-001` và `MOTION-EP001-001` nối cùng một cảnh qua nhiều tài liệu. Để chỉ soạn vài cảnh, hãy tạo những tài liệu cần dùng rồi chạy trình kiểm tra với `--partial`. Khi đã có đủ năm tài liệu sáng tác, bỏ cờ đó để kiểm tra trọn tập.

```sh
python3 skills/short-drama/scripts/creator_markdown_check.py "../chuyen-pha-cuoi/Tập phim/EP001" --partial
```

Bạn có thể mở [tập mẫu Chuyến phà cuối](examples/chuyen-pha-cuoi/README.md) để xem sáu tệp này cùng mô tả một cú máy như thế nào.

## Chọn đúng kỹ năng

| Kỹ năng | Khi nào dùng |
|---|---|
| `short-drama` | Tạo dự án, chọn định dạng, mở Dashboard, xuất bàn giao |
| `short-drama-novel-analyze` | Đọc mẫu, lập chỉ mục chương và chọn phần nên chuyển thể |
| `short-drama-breakdown` | Đo nhịp hoặc phân tích một phim tham chiếu |
| `short-drama-develop` | Phát triển xung đột, nhân vật và dàn ý từng tập |
| `short-drama-write` | Viết lời thoại và hành động có thể quay |
| `short-drama-assets` | Chốt thiết kế nhân vật, bối cảnh, đạo cụ và giọng nhân vật |
| `short-drama-image-prompts` | Soạn prompt ảnh tham chiếu |
| `short-drama-storyboard` | Chia kịch bản thành cú máy, viết khung đầu và khung cuối |
| `short-drama-video-prompts` | Soạn chuyển động và hướng dẫn tham chiếu cho Flow2API |
| `short-drama-produce` | Xem trước, duyệt, gửi hoặc lấy lại tác vụ ảnh/video |
| `short-drama-edit` | Nhập âm thanh, chọn đoạn dùng, đặt phụ đề và dựng phim |
| `short-drama-review` | Rà soát kịch bản, tính liên tục và bản phim |

## Tạo ảnh và video bằng Flow2API

Bạn cần một gateway Flow2API đang chạy và khóa có quyền dùng model tương ứng. Khai báo `FLOW2API_BASE_URL` và `FLOW2API_API_KEY` trong môi trường tiến trình chạy skill. URL là địa chỉ dịch vụ đã triển khai, ví dụ `http://127.0.0.1:8000`; liên kết kho GitHub dùng để lấy mã nguồn. Nếu bạn đã cấu hình client Flow2API ở `~/.config/flow2api/env`, bộ kết nối đọc được cấu hình đó. Giữ khóa ngoài thư mục phim.

Hãy yêu cầu agent **“Chuẩn bị một ảnh tham chiếu và một clip cho cú máy đầu. Cho tôi xem model, prompt, ảnh đính kèm và đường dẫn đầu ra trước.”** Xem bản dự kiến, rồi xác nhận tác vụ bạn muốn chạy. Nếu mất kết nối, dùng mã job đã ghi để truy vấn và lấy kết quả. Xem [hướng dẫn sản xuất](skills/short-drama-produce/SKILL.md) và [mã nguồn gateway](https://github.com/sonle0311/flow2api).

## Giọng đọc, nhạc và dựng phim

Giữ tiếng hiện trường hoặc lời thoại đã có trong clip. Để thêm bản thu hay nhạc riêng, nhập một tệp âm thanh thật vào tập. Lệnh trả về một dòng để dán vào đoạn tương ứng của `Danh sách dựng.md`. Thời điểm trên dòng ấy tính bằng giây từ đầu đoạn dựng.

```sh
python3 skills/short-drama-edit/scripts/import_audio.py ../chuyen-pha-cuoi EP001 giong-doc ~/Music/loi-doc.wav
python3 skills/short-drama-edit/scripts/import_audio.py ../chuyen-pha-cuoi EP001 nhac ~/Music/nhac-nen.mp3
python3 skills/short-drama-edit/scripts/edit_tool.py check "../chuyen-pha-cuoi/Tập phim/EP001" --project-root ../chuyen-pha-cuoi --plan-only
```

Khi đã có đủ tư liệu, chạy `check` để kiểm tra các tệp thật, `render` để dựng và `verify` để đo bản xuất. Các script dùng **Python 3.9 trở lên**. Dựng, đo video và nhập âm thanh cần FFmpeg/FFprobe. Để ghi phụ đề trực tiếp lên hình bằng FFmpeg, bản cài cần bộ lọc `ass` (libass). Các lớp đồ họa Remotion là tùy chọn. [Hướng dẫn dựng](skills/short-drama-edit/SKILL.md)

## Bàn giao

```sh
python3 skills/short-drama/scripts/project_tool.py export ../chuyen-pha-cuoi --out ../ban-giao-pha --manifest
python3 skills/short-drama/scripts/project_tool.py verify ../ban-giao-pha
```

Thêm `--no-media` để chỉ bàn giao văn bản. Đọc [giấy phép MIT](LICENSE) để biết điều kiện sử dụng và phân phối. Bộ skill kế thừa dự án Drama Skills của ZenStory AI.
