# Làm một tập phim tranh từ ý tưởng đến bản dựng

Ở tập mẫu “Chuyến phà cuối”, một tiếng còi khiến An xoay tấm vé về phía đèn. Kịch bản quyết định việc cô làm. Thiết kế hình ảnh xác định bàn tay, tấm vé và bến phà trông ra sao. Phân cảnh chọn góc nhìn đủ gần để khán giả thấy mực hiện lên. Prompt video mô tả đúng phần chuyển động đó. Người dựng chọn sáu giây từ clip và giữ tiếng nước. Có thể mở các tệp cạnh nhau để theo dõi cùng một cú. [Dự án mẫu tiếng Việt](../examples/chuyen-pha-cuoi/README.md)

| Đã có gì | Công đoạn kế tiếp | Kết quả dùng ngay |
|---|---|---|
| Tiểu thuyết dài hoặc một ý tưởng | `short-drama-novel-analyze` để tìm tuyến nhân vật, chương cần đọc. `short-drama-develop` để chốt xung đột và đề cương tập. | Nguồn và hướng chuyển thể đã chọn. Có kịch bản sẵn thì bắt đầu ngay ở bước tương ứng. |
| Phim cần tham chiếu | `short-drama-breakdown` đo nhịp, độ dài cú và thời điểm đưa thông tin. | Ghi chỉ số cùng đoạn phim làm căn cứ, rồi chọn thủ pháp phù hợp với câu chuyện riêng. |
| Dự án mới | `short-drama` khởi tạo tiếng Việt, tỷ lệ khung và mục tiêu thời lượng. | `short-drama.json`, bộ thư mục và bàn làm phim cục bộ. |
| Đề cương tập | `short-drama-write` viết hành động nhìn thấy, lời nói, âm thanh và thay đổi cuối mỗi cảnh. | `Kịch bản.md` với các cảnh như `EP001-SC001`. |
| Kịch bản | `short-drama-assets` tách ngoại hình, trang phục, địa điểm, đạo cụ, giọng và trạng thái nối giữa các cú. | `Thiết kế hình ảnh.md`. |
| Thiết kế đã chốt | `short-drama-image-prompts` viết prompt ảnh dùng chung. `short-drama-storyboard` chia cú và khóa hình đầu. | `Prompt ảnh.md` và `Phân cảnh.md`. Hai tài liệu nối qua mã `IMG-*` khi cần. |
| Phân cảnh động | `short-drama-video-prompts` viết diễn biến từ đầu đến cuối, khớp thời lượng và thoại. | `Prompt video.md` với mã `MOTION-*` cùng số với `SHOT-*`. |
| Prompt sẵn sàng gửi | `short-drama-produce` lập phiếu cho từng kết quả, xem trước tệp đính kèm, model và đích lưu rồi xác nhận tác vụ. | Ảnh hoặc clip thực tế của từng phiếu trong `Kết quả sản xuất/`. |
| Ảnh, clip và bản thu | `short-drama-edit` nhập âm thanh, lập và kiểm tra các đoạn cắt, dựng và kiểm tra lại đầu ra. | `Danh sách dựng.md` và bản xuất có thể xem, nghe. |
| Cần thẩm định hoặc bàn giao | `short-drama-review` chỉ ra lỗi hình, tiếng, nhịp hoặc nội dung; `short-drama` kiểm tra hồ sơ bàn giao. | Nhận xét có vị trí cụ thể, sửa tại công đoạn phụ trách rồi đóng gói kết quả. |

Các tài liệu sáng tác của EP001 cùng nằm ở `Tập phim/EP001/`. Một tập phim tranh tĩnh có thể dựng từ ảnh khung đầu và giọng đọc. Một tập cần diễn xuất, di máy hoặc biến đổi theo thời gian cần thêm prompt chuyển động và clip tương ứng. Hoàn thành tới đâu tạo tài liệu tới đó.

## Có thể yêu cầu trợ lý như thế nào?

- “Dùng `short-drama-write` viết EP001 từ cảnh ở bến phà. Chỉ để khán giả nhìn rõ nét mực sau tiếng còi.”
- “Dùng `short-drama-assets` xác định tay cầm, hướng đèn và tình trạng ướt của tấm vé. Sau đó phân cảnh EP001 và viết khung hình đầu cho mỗi cú.”
- “Cho tôi xem trước phiếu tạo ảnh tay An và clip `MOTION-EP001-001` qua Flow2API. Giữ mỗi kết quả ở một đường dẫn riêng.”
- “Lập danh sách dựng từ các tệp đã tạo. Giữ tiếng nước, chèn chữ đúng trên kịch bản và cho biết điểm vào/ra của cú cuối.”

Trong Codex, có thể gọi kỹ năng bằng dạng `$short-drama-write`. Đưa vào yêu cầu tập cần làm, đầu ra mong muốn và những lựa chọn đã chốt. Các thông tin như tên tập, thời lượng, tỷ lệ khung và ngôn ngữ prompt có thể kiểm tra trong cấu hình dự án.

## Ảnh, clip và âm thanh

`IMG-*` là một prompt ảnh. Mã `PLAN-*` dành cho ảnh sẽ gắn trong công cụ ngoài. Khi gửi một tác vụ dùng ảnh thật, chỉ định ảnh dự án tương ứng bằng `REF-*`, đúng thứ tự sẽ gửi. Kiểm tra tệp ảnh đã mở được, phần ảnh được phép chi phối và model có nhận đúng chế độ. Đối với video dùng khung cuối, khai báo cả khung đầu.

Flow2API trong dự án này nhận các phiếu tạo **ảnh và video**. Trước khi gửi, kiểm tra model, tỷ lệ, thời lượng, số đầu ra và tệp đích trên bản xem trước. Việc gửi sử dụng xác nhận gắn với nội dung phiếu. Sửa prompt hoặc ảnh đính kèm thì xem trước lại. Nhạc và giọng thu riêng được nhập từ tệp ở khâu dựng. Một mục `MUSIC-*` có thể mô tả nhạc mong muốn và cung cấp prompt cho người làm nhạc. [Cách chuẩn bị phiếu](../skills/short-drama-produce/references/dac-ta-ket-noi.md) · [Flow2API trong dự án](prompt-flow2api.md)

## Kiểm tra trước khi xuất

Từ thư mục gốc của bộ kỹ năng, có thể chạy hai lệnh dưới đây trên ví dụ đi kèm. Lệnh sau kiểm tra phương án dựng trên giấy trong khi clip chưa được tạo.

```bash
python3 skills/short-drama/scripts/creator_markdown_check.py "examples/chuyen-pha-cuoi/Tập phim/EP001"
python3 skills/short-drama-edit/scripts/edit_tool.py check "examples/chuyen-pha-cuoi/Tập phim/EP001" --project-root "examples/chuyen-pha-cuoi" --plan-only
```

Khi đã thay bằng tư liệu thật, chạy lại kiểm tra dựng không có `--plan-only`. Chép đúng đường dẫn vào từng `CUT-*`, đối chiếu tổng thời lượng, nghe thử chỗ thoại gặp nhạc và xem hai phía mỗi điểm cắt. Nếu cùng một mặt hay chiếc áo bị đổi giữa hai cú, quay về hồ sơ thiết kế và ảnh tham chiếu. Nếu thiếu nhịp hành động, kiểm tra kịch bản cùng phân cảnh trước khi thử lại model. [Định dạng dựng và kiểm tra phim](../skills/short-drama-edit/references/quy-cach-tai-lieu.md)
