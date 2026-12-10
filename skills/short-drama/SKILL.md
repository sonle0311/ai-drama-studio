---
name: short-drama
description: Tạo và tiếp tục dự án phim ngắn hoặc truyện tranh động. Điều phối các kỹ năng theo yêu cầu, cấu hình ngôn ngữ, định dạng, phong cách, mở Dashboard và xuất gói bàn giao.
license: MIT
---

# Điều phối dự án phim ngắn

Hỏi người làm phim muốn nhận sản phẩm nào trong lần này. Khi đã có bản thảo, mở đúng tập và tiếp tục từ bản thảo đó. Nếu chỉ có một ý tưởng, **bắt buộc đi qua cổng biên kịch Ba Hồi & AVC (`three-act-script-writer` tích hợp trong `short-drama-develop` và `short-drama-write`) rồi để người dùng duyệt kịch bản và Báo cáo QA trước khi sản xuất hình ảnh/video**. Ghi văn bản sáng tác bằng tiếng Việt và giữ mã liên kết giữa các tài liệu.

## Tạo dự án hoặc tiếp tục tập cũ

Trong các lệnh dưới đây, `<SKILL_DIR>` là thư mục chứa tệp này, `<PYTHON>` là Python 3.9+ (`python3` trên macOS/Linux hoặc `py -3` trên Windows).

```sh
<PYTHON> "<SKILL_DIR>/scripts/project_tool.py" init "./phim" --title "Chuyến phà cuối" --language vi-VN --prompt-language vi-VN --aspect-ratio 16:9 --compact
<PYTHON> "<SKILL_DIR>/scripts/project_tool.py" lock-channel "./phim" --genre "<Thể loại người dùng chọn>" --channel-name "Tên kênh" --dialogue-mode direct_film --min-seconds 600 --max-seconds 1800
<PYTHON> "<SKILL_DIR>/scripts/project_tool.py" configure "./phim" --episode-count 8 --target-seconds 720
<PYTHON> "<SKILL_DIR>/scripts/project_tool.py" status "./phim"
<PYTHON> "<SKILL_DIR>/scripts/project_tool.py" scaffold-episode "./phim" EP001 --media-dirs
```

Ở lần thiết lập đầu tiên cho một kênh mới, ưu tiên dùng `--compact` (chỉ tạo đúng 4 thư mục cốt lõi tinh gọn: `Quyết định sáng tác/`, `Phát triển dự án/`, `Tập phim/`, `Thẩm định/`) và **không tự bịa thể loại** — phải hỏi người dùng cung cấp thể loại, tên kênh, phong cách hình ảnh và khóa bằng `lock-channel` (ghi `short-drama.json#channel_profile` và `Quyết định sáng tác/HO-SO-KENH.md`, giữ khung thời lượng `10–30 phút` linh hoạt theo kịch bản và mặc định video 0 credit `veo-3.1-lite-lower-priority`). Lệnh `scaffold-episode --media-dirs` tạo những đề mục còn thiếu cùng cây thư mục media rõ ràng (`Ảnh/the`, `Ảnh/khung-hinh`, `Video`, `Âm thanh`, `Phim hoàn chỉnh`). Chốt ngôn ngữ, khung hình, thời lượng, nhịp và các lựa chọn sản xuất trong `short-drama.json`. Có thể đưa cấu hình phức tạp qua `configure --json-file`. Hãy đọc lại tệp có thay đổi từ bên ngoài trước khi lưu.

## Chọn kỹ năng theo sản phẩm

| Đầu vào hoặc mục tiêu | Kỹ năng chịu trách nhiệm |
|---|---|
| Tiểu thuyết cần đánh giá, chia chương và chọn tập | `short-drama-novel-analyze` |
| Phim mẫu cần đo nhịp, phân tích hoặc dựng lại kịch bản | `short-drama-breakdown` |
| Ý tưởng, đề cương, chất liệu chuyển thể, kịch bản nhiều tập | `short-drama-develop` |
| Cổng biên kịch Ba Hồi, Khung AVC & tự QA/QC 5 cổng | `three-act-script-writer` |
| Kịch bản của một tập | `short-drama-write` |
| Diện mạo, bối cảnh, đạo cụ và giọng nhân vật | `short-drama-assets` |
| Prompt ảnh thiết kế hoặc ảnh tham chiếu | `short-drama-image-prompts` |
| Cú máy, bố trí cảnh, khung hình đầu hoặc cuối | `short-drama-storyboard` |
| Prompt chuyển động dùng cho Flow2API | `short-drama-video-prompts` |
| Tạo ảnh hoặc video qua Flow2API sau khi duyệt | `short-drama-produce` |
| Nhập giọng đọc/nhạc, giữ âm thanh clip, dựng và xuất phim | `short-drama-edit` |
| Đánh giá một phiên bản cụ thể và nêu bằng chứng | `short-drama-review` |

Danh tính nhân vật, đạo cụ và điều kiện đầu/cuối một cú máy cần thống nhất từ hồ sơ thiết kế đến prompt. Tách quyết định của người viết khỏi kết luận của người duyệt. Tên tệp và trường chuẩn nằm trong [hướng dẫn tài liệu từng tập](references/tai-lieu-sang-tac.md).

## Kiểm tra, xem và bàn giao

```sh
<PYTHON> "<SKILL_DIR>/scripts/creator_markdown_check.py" "./phim/Tập phim/EP001" --project-root "./phim" --partial
<PYTHON> "<SKILL_DIR>/scripts/dashboard_server.py" --workspace "./phim" --port 0 --detach --open
<PYTHON> "<SKILL_DIR>/scripts/project_tool.py" export "./phim" --out "./ban-giao" --manifest
<PYTHON> "<SKILL_DIR>/scripts/project_tool.py" verify "./ban-giao"
```

Bỏ `--partial` khi năm tài liệu đã đủ. Lỗi như mã cảnh không tồn tại hoặc thời lượng hai tài liệu mâu thuẫn cần được sửa trước khi bàn giao. Các nhận xét về diễn xuất, nhịp thoại hay cách dùng từ cần người đọc thẩm định. Mở lại máy chủ với `--status` để xem địa chỉ hoặc `--stop` để đóng. Đặt thư mục bàn giao bên ngoài dự án. Thêm `--no-media` khi chỉ giao tài liệu.

## Tài liệu nghiệp vụ

- [Phân công theo giai đoạn và mức độ ràng buộc](references/tra-cuu-kinh-nghiem.md)
- [Hình thức sản xuất và thử phong cách](references/hinh-thuc-the-hien.md)
- [Ảnh tham chiếu và phạm vi chi phối](references/vai-tro-anh-tham-chieu.md)
- [Điều khán giả được biết ở mỗi thời điểm](references/tiet-lo-thong-tin.md)
- [Quay bổ sung và các bản thay thế](references/quay-bo-sung-va-phuong-an-thay.md)
