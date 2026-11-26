---
name: short-drama-produce
description: Tạo ảnh và video từ prompt đã duyệt qua Flow2API của người dùng, từng tác vụ hoặc theo lô có xác nhận chi phí. Dùng khi cần tạo hình nhân vật, khung đầu/cuối, tạo hoặc nối clip, xem tiến độ, lấy lại tác vụ gián đoạn. Hỗ trợ Gemini Image, Omni và Veo.
license: MIT
---

# Sản xuất qua Flow2API

Dùng [công cụ sản xuất](scripts/production_tool.py) để lập phiếu, gắn một prompt đã chốt với các ảnh tham chiếu, mô hình và đường dẫn thành phẩm. Mỗi phiếu tạo một ảnh hoặc một clip. Với lời thoại, âm thanh môi trường và nhạc nền, chuyển tệp thu âm hoặc tệp nhạc mà người dùng cung cấp sang bước dựng bằng `short-drama-edit`. Clip có âm thanh sẵn dùng được trực tiếp trên bàn dựng.

## Chuẩn bị đầu vào

1. Chọn mục `IMG-*` trong **Prompt ảnh.md** để sản xuất thiết kế, `SHOT-*` trong **Phân cảnh.md** để tạo khung đầu, hoặc `MOTION-*` / `GROUP-*` trong **Prompt video.md** để tạo clip. Ghi cả `source` và `source_entry` để lấy đúng prompt và ảnh tham chiếu trong mục đã chọn. Rà lại tệp ảnh thật, thứ tự, nhân vật nào cần giữ và phần bố cục được phép thay đổi.
2. Xem [các mô hình và chế độ](references/mo-hinh-flow2api.md), chọn cấu hình cho từng đầu ra. Nếu một cảnh cần nhiều biến thể, đặt mỗi biến thể thành một phiếu có tên và đường dẫn riêng. Đặt ảnh trong `Tập phim/<EP>/Kết quả sản xuất/Ảnh/` và clip trong `Tập phim/<EP>/Kết quả sản xuất/Video/`.
3. Kiểm tra kết nối bằng lệnh miễn phí `check` của skill Flow2API nếu đã cài. Đặt khóa trong `FLOW2API_API_KEY` và địa chỉ gateway trong `FLOW2API_BASE_URL` hoặc cấu hình cá nhân `~/.config/flow2api/env`. Chỉ gửi phần nội dung và ảnh tham chiếu trong phiếu đã hiển thị.
4. Theo [hợp đồng phiếu và ví dụ JSON](references/dac-ta-ket-noi.md) để tạo phiếu ngoài năm tài liệu sáng tác. Các tham số, đoạn nguồn, ảnh tham chiếu và đích đến là một phần của bản xem trước. Kiểm tra preview của từng mục trước khi yêu cầu xác nhận. Chỉnh sửa phiếu thì chuẩn bị và duyệt lại.

## Xem trước, xác nhận, gửi

`<PYTHON>` là Python 3.9 trở lên (`python3` trên macOS/Linux, `py -3` trên Windows). `<SKILL_DIR>` là thư mục chứa SKILL.md. Gõ đường dẫn trong dấu ngoặc kép nếu chứa khoảng trắng.

```text
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" prepare <dự-án> --job <phiếu.json>
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" confirm <dự-án> --job-id <id> --confirmation "CONFIRM <id> <mã>"
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" run <dự-án> --job-id <id>
```

Với nhiều ảnh hoặc clip, dùng phiếu theo lô. Xem cả số đầu ra, mô hình, thời lượng, các tệp chuyển ra ngoài và tên đích. Chỉ ghi nhận mã xác nhận khi người dùng đã xem danh sách và đồng ý gửi chính lô đó. Lệnh `prepare` và `prepare-batch` chạy cục bộ. `run` và `run-batch` mới sử dụng hạn mức của gateway.

```text
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" prepare-batch <dự-án> --jobs <phiếu-1.json> <phiếu-2.json>
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" confirm-batch <dự-án> --batch-id <lô> --confirmation "CONFIRM BATCH <lô> <mã>"
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" run-batch <dự-án> --batch-id <lô>
```

Công cụ chạy lô theo thứ tự và bỏ qua đầu ra đã thành công nếu dấu kiểm của tệp vẫn khớp. Có thể dùng `--continue-on-error` để tiếp tục các phiếu còn lại khi một phiếu thất bại. Kiểm tra lỗi trước khi yêu cầu duyệt lại.

## Theo dõi và lấy lại kết quả

```text
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" status <dự-án> --job-id <id>
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" status <dự-án> --batch-id <lô>
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" audit <dự-án>
<PYTHON> "<SKILL_DIR>/scripts/production_tool.py" collect <dự-án> --job-id <id>
```

Khi mất kết nối, chạy `audit` rồi `collect` trên chính phiếu cũ. Công cụ lưu mã chống gửi trùng trước khi gửi yêu cầu và ghi mã tác vụ Flow2API ngay khi nhận phản hồi. Nếu mất phản hồi đầu tiên, công cụ kiểm tra lại đúng gateway, khóa, nội dung và thời hạn trước khi phát lại yêu cầu với cùng mã. Nếu mã đã quá thời hạn an toàn, tra tác vụ ở gateway trước khi tạo phiếu mới. Trạng thái cấp quyền, hết hạn mức và lỗi mô hình cần được xử lý trước khi thử lại.

Báo đường dẫn tệp đã tạo và mã media của video nếu có. Chuyển clip đã duyệt sang `short-drama-edit` và chuyển tác phẩm cần đánh giá sang `short-drama-review`.
