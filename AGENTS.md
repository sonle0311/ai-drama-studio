# Làm việc trong kho Drama Skills Việt

Bộ kỹ năng chuyển ý tưởng hoặc tác phẩm nguồn thành phim ngắn, từ đọc nguyên tác, viết kịch bản, thiết kế, phân cảnh và soạn prompt đến sản xuất, dựng, thẩm định và quản lý trên Dashboard cục bộ. Đọc [hướng dẫn đóng góp](CONTRIBUTING.md) trước khi sửa. Khi thay Dashboard trong `skills/short-drama/assets/dashboard/` hoặc `skills/short-drama/scripts/dashboard_server.py`, đọc thêm [quy ước thiết kế](DESIGN.md).

## Bố cục

- Mỗi thư mục trong `skills/` là một gói cài độc lập. `short-drama` khởi tạo dự án, điều phối giữa các giai đoạn và mở Dashboard.
- `src/_shared/` chứa mã nguồn dùng chung. `tools/sync_shared.py` đồng bộ các vùng có đánh dấu vào script để từng kỹ năng chạy độc lập.
- Kỹ năng dành riêng cho người bảo trì ở `maintainers/skills/short-drama-knowhow/`. Giữ nó ngoài danh sách kỹ năng của người làm phim.
- `tests/` chứa unittest và bộ kiểm tra kiểu Remotion TypeScript độc lập. `evaluations/` chứa bài đánh giá và hướng dẫn chạy thủ công. `examples/` chứa ví dụ hư cấu.
- Xem cấu hình Ruff/Python trong `pyproject.toml`, quy tắc phát hành trong `.release/policy.json` và thông tin đóng gói ClawHub trong [.clawhub/README.md](.clawhub/README.md).

## Hợp đồng cần giữ

1. Đặt tài nguyên của từng kỹ năng trong chính thư mục kỹ năng đó. Liên kết Markdown tương đối phải ở trong phạm vi gói sau khi phân giải. Điều phối sang kỹ năng khác bằng tên, chẳng hạn `short-drama-review`.
2. Viết kiến thức và cách làm trong `SKILL.md` hoặc `references/`. Chỉ chặn bằng lỗi khi điều kiện có thể xác định chắc chắn, như mã trùng, đường dẫn vượt phạm vi, liên kết tượng trưng, sai phép cộng thời lượng, thiếu trường bắt buộc hoặc thiếu xác nhận gửi tác vụ. Kiểm tra nội dung, tên gọi ở nhiều ngôn ngữ và sắc thái diễn xuất cần cảnh báo hoặc đọc theo ngữ cảnh.
3. Phân biệt `structural_invariant` (điều kiện cấu trúc bắt buộc), `reviewed_invariant` (điều kiện người duyệt phải thẩm định), `craft_default` (cách làm mặc định) và `taste_option` (lựa chọn thẩm mỹ). Số chữ và tỷ lệ phân cảnh là công cụ sáng tác tùy ngữ cảnh.
4. Mỗi loại tài liệu có một kỹ năng chịu trách nhiệm. Ghi rõ khi tác giả tự kiểm. Kết luận thẩm định phải do bước thẩm định đưa ra.
5. Chỉ đưa dữ liệu tổng hợp vào ví dụ. Tài liệu riêng, định danh nội bộ, URL riêng, mã tác vụ, phương tiện do nhà cung cấp trả về, danh sách từ khóa riêng, kết quả quét và dấu nhận diện nguồn thuộc về môi trường riêng của người sáng tác hoặc bảo trì.
6. Kiểm thử hành vi qua đầu vào và đầu ra. Tránh kiểm thử mới chỉ khẳng định tài liệu hoặc mã nguồn chứa một chuỗi.
7. Script phân phối trong `skills/*/scripts/` dùng thư viện chuẩn tương thích Python 3.9. Giữ `MINIMUM_PYTHON` đồng bộ với cả hai README.
8. Dashboard dùng máy chủ thư viện chuẩn Python và HTML/CSS/JS thuần. Giữ truy cập loopback, kiểm tra Host/Origin, ràng buộc đường dẫn, từ chối symlink, lưu nguyên tử và phát hiện sửa đồng thời. Hiển thị dữ liệu dự án như văn bản. Mỗi thao tác máy chủ cần kiểm thử hàm và HTTP.

## Kiểm tra

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s tests -v
ruff check --no-cache .
python3 tools/sync_shared.py --check
```

Khi sửa mã dùng chung, chạy `python3 tools/sync_shared.py --write` trước. Khi sửa script dùng cho người sáng tác, chạy lại trên Python 3.9 theo [hướng dẫn đóng góp](CONTRIBUTING.md). CI phân loại thay đổi theo đường dẫn, gom kết quả vào `ci-gate`; nhánh kiểm tra mã chạy Python 3.9 và 3.14, media với `FFMPEG_REQUIRED=1`, Ruff/mypy, TypeScript, Chromium/Playwright và hồi quy Windows. Ứng viên phát hành cần chạy `python3 -m unittest tests.test_workflow_evaluation` và làm một lượt thủ công trên commit cố định theo [hướng dẫn đánh giá](evaluations/README.md). Cổng phát hành dùng danh sách từ riêng nằm ngoài kho. Chỉ ghi nhận đã qua cổng khi thực sự chạy bộ kiểm tra riêng.

## Phiên bản và ghi chú quyết định

- Áp dụng phiên bản ngữ nghĩa. `VERSION` là nguồn duy nhất cho phiên bản kho. Từng kỹ năng trong danh mục ClawHub có phiên bản phân phối riêng tại `.clawhub/publish.json`.
- Thay đổi chờ phát hành nằm trong `## [Unreleased]` của `CHANGELOG.md`. Mục phát hành dùng `## [X.Y.Z] - YYYY-MM-DD`. Các nhóm là `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`. Theo quy ước lịch sử của dự án, ghi nội dung nhật ký và mô tả commit bằng tiếng Trung. Bổ sung đường dẫn so sánh cho từng phiên bản và giữ nguyên phần lịch sử.
- Phát hành qua PR đặt tên `release: vX.Y.Z — chủ đề`. Đổi `VERSION` và nhật ký trong PR. Chỉ tạo tag `vX.Y.Z` trên main khi người duy trì yêu cầu rõ. Commit dùng kiểu `feat(edit): …`, `fix: …`, `docs(readme): …`.
- Trước khi đổi hành vi, kiến trúc, hợp đồng liên tệp, định dạng lưu, kiểm thử hoặc công cụ, tìm ghi chú bằng `rg --hidden .agents/notes/`. Cập nhật sự kiện trong ghi chú hiện có nếu cùng quyết định. Với quyết định mới, tạo ghi chú trong `proposed/` rồi chuyển sang `implemented/` cùng thay đổi. Nếu đảo ngược một quyết định, lập ghi chú mới và liên kết hai chiều. Chỉnh sửa cơ học thông thường không cần ghi chú.
- Lưu theo `.agents/notes/{proposed,implemented,rejected}/{feature,bug-fix,simplification,architecture,process,testing}/yyyy-mm-dd-topic.md`. Tiêu đề bắt đầu bằng `# Agent Note: …`, sau dòng trống là `Status: …`. Giữ các đề mục `Problem`, `Decision` hoặc `Proposal`, `Alternatives considered` và `Consequences` bằng tiếng Anh, nội dung bằng tiếng Trung theo quy ước của kho. Mô tả đúng quyết định đã thực hiện, lợi ích lẫn chi phí. Ghi lý do thực tế cho những phương án đã cân nhắc. Tìm ghi chú theo cây thư mục. [Phương pháp ghi chép gốc](https://github.com/czm15053/write-notes-like-deepseek)
