# Đóng góp cho Drama Skills Việt

Mỗi thư mục trong `skills/` là một kỹ năng có thể cài độc lập. Hướng dẫn sử dụng tên kỹ năng trung lập như `short-drama-write`. Quy ước biến `<SKILL_DIR>` chỉ thư mục của chính kỹ năng đang chạy, `<PYTHON>` là trình Python 3.9+. Giữ nguyên giấy phép MIT và ghi nhận tác giả gốc khi phân phối.

## Khi sửa quy trình

- Ghi kinh nghiệm sáng tác trong `SKILL.md` hoặc `references/`. Đưa việc có thể lặp lại một cách xác định vào script, chẳng hạn tính tổng thời lượng, kiểm tra mã trùng, đường dẫn không hợp lệ hoặc xác nhận gửi tác vụ.
- Lỗi chắc chắn về cấu trúc hoặc an toàn thuộc `structural_invariant`. Những vấn đề phải đọc theo ngữ cảnh thuộc `reviewed_invariant`. Dùng `craft_default` cho cách làm có thể thay đổi và `taste_option` cho lựa chọn thẩm mỹ.
- Mỗi tài liệu có một kỹ năng chịu trách nhiệm. Khi tự thẩm định một phiên bản, ghi rõ giới hạn của việc tự kiểm tra.
- Giữ nguyên các mã tham chiếu giữa kịch bản, thiết kế, phân cảnh, prompt và dựng. Nếu thay một trường tiếng Việt, kiểm tra tất cả bộ đọc trường ấy. Dùng mã nguồn dùng chung trong `src/_shared/` và đồng bộ bằng `tools/sync_shared.py` khi cần, tránh thêm phụ thuộc thời gian chạy giữa các kỹ năng.
- Với Dashboard, đọc [tài liệu thiết kế](DESIGN.md). Giữ kiểm tra đường dẫn, Host/Origin, khóa phiên, lưu nguyên tử và phát hiện sửa đồng thời. Mỗi thao tác máy chủ cần kiểm thử hàm và HTTP.
- Dùng dữ liệu tổng hợp cho ví dụ. Khóa, địa chỉ dịch vụ riêng, kết quả tác vụ đã trả phí, tài liệu khách hàng và dấu vết nguồn riêng tư thuộc về workspace của người làm phim.
- Với thay đổi đáng kể, tra ghi chú có sẵn trong `.agents/notes/`. Nếu quyết định thay đổi, ghi rõ vấn đề, phương án, lựa chọn khác và hệ quả. Phần ghi chú lịch sử được giữ để có thể đối chiếu với bản nguồn.

## Kiểm tra

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
ruff check --no-cache .
python3 tools/sync_shared.py --check
```

Nếu sửa mã dùng chung, chạy `python3 tools/sync_shared.py --write` trước. Khi sửa script phân phối, chạy trên Python 3.9. Cài FFmpeg/FFprobe với bộ lọc libass cho bộ kiểm tra media đầy đủ; đặt `FFMPEG_REQUIRED=1` để phát hiện môi trường kiểm thử thiếu công cụ. Kiểm thử giao diện sử dụng Chromium qua Playwright. Kiểm tra kiểu của mã Remotion bằng `npm ci --prefix tests/remotion-typecheck` rồi `npm run typecheck --prefix tests/remotion-typecheck`.

Bộ kiểm thử Flow2API dùng gateway giả lập. Để kiểm tra hợp đồng mà không tạo ảnh hoặc video, chạy `python3 -B -m unittest tests.test_provider_adapters tests.test_confirmed_production`. Chạy một tác vụ thật cần quyền sử dụng gateway và xác nhận cụ thể từ người làm phim.

## Phiên bản và phát hành

Phiên bản nguồn ở `VERSION`. Ghi thay đổi trong mục `Unreleased` của `CHANGELOG.md`. Thư mục đánh giá chứa cả tình huống tiếng Việt và các bản ghi lịch sử gắn với mã phiên bản nguồn. Không viết đè bản ghi đã chấp nhận rồi trình bày như kết quả kiểm thử mới.

Bộ quét từ khóa riêng cần tệp nằm ngoài kho và biến `DRAMA_REQUIRE_PRIVATE_RELEASE_GATE=1`, `DRAMA_PRIVATE_TERMS_FILE`. Chỉ báo cáo đã hoàn tất bước này khi thực sự có và đã chạy với dữ liệu của người quản lý phát hành.
