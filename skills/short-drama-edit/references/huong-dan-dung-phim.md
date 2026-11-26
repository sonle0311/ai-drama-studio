# Hướng dẫn dựng một tập phim ngắn

Mở `Kịch bản.md`, `Phân cảnh.md` và `Prompt video.md` cùng các tư liệu của tập. Ghi quyết định dựng vào `Danh sách dựng.md`. Với mỗi đoạn, người khác cần biết bạn dùng tệp nào, lấy từ giây nào đến giây nào và vì sao cắt ở đó. [Xem cú pháp và ví dụ đầy đủ](quy-cach-tai-lieu.md).

## Xem tư liệu và chọn điểm cắt

1. Xem lần đầu ở tốc độ thật để nhận ra câu thoại, hành động và phản ứng mà cú máy phải chuyển tải. Sau đó rà cách khoảng 0,25–0,5 giây. Xem từng khung quanh động tác bị bật ngược, khựng hình, sai đạo cụ, chớp sáng hoặc lệch môi.
2. Nghe âm tiết đầu và cuối thật sự của câu thoại. Có thể thử vào trước tiếng đầu khoảng 0,25 giây, ra sau tiếng cuối khoảng 0,4 giây. Khi đổi cỡ cảnh mạnh, chờ thêm một nhịp cho ánh mắt ổn định. Đây là điểm thử thuộc `craft_default`. Cú đã vào diễn ngay khung đầu có thể lấy từ `0.00`.
3. Nếu phần tốt ngắn hơn dự kiến mà thông tin đã rõ, cắt ngắn. Khi lời thoại tốt còn hình bị hỏng, thử giữ tiếng và chuyển sang phản ứng của người nghe. Nếu toàn bộ tư liệu thiếu hành động hoặc câu thoại thiết yếu, ghi cú chưa dùng cùng lý do và gửi yêu cầu quay hoặc tạo lại.

`Điểm vào` và `Điểm ra` tính trên tệp nguồn. `Thời lượng` bằng hiệu hai điểm đó. Mốc phụ đề, giọng đọc và hiệu ứng được ghi tương đối so với đầu đoạn đặt chúng. Một đoạn dùng `MOTION-*` hoặc `GROUP-*` để chỉ clip, `SHOT-*` hoặc `IMG-*` để chỉ ảnh. Đường dẫn tương đối có thể tính từ thư mục tập hoặc từ thư mục dự án.

## Thứ tự và độ phủ của các cú máy

**EDT-06.** Khi đổi thứ tự, đối chiếu hướng quay người, hướng nhìn, vị trí trong không gian và thời điểm nhân vật biết tin. Cắt lúc bàn tay chạm vật, khi người nghe vừa hiểu ý hoặc trước khi hai chuyển động trái chiều gây cảm giác giật. Nếu hai đoạn dùng lại cùng khoảng khung hình của một tệp để hồi tưởng hoặc nhấn mạnh, khai báo lý do ngay trong đoạn, chẳng hạn `- Phát lại: Nhắc lại khoảnh khắc tờ vé tuột khỏi tay.` Nhịp nhanh chậm và chủ ý lặp hình thuộc `taste_option`.

**EDT-11.** Trước khi giao toàn tập, đối chiếu mọi cú trong phân cảnh với phim hoặc danh sách `Cú máy không dùng`. Một nhóm `GROUP-*` được dùng hoặc được giải trình sẽ bao phủ các `MOTION-*` thành viên và `SHOT-*` tương ứng. Ảnh thiết kế `IMG-*` dùng làm hình chèn không thay thế việc giải trình một cú quay. Trong bản thử, `--partial` chuyển những cú chưa dùng thành nhắc nhở.

Với cảnh hành động, cắt khi động tác đã có hướng rõ ràng. Có thể giữ khoảng 0,3–0,5 giây quanh tiếp xúc rồi thử đồng bộ hiệu ứng tiếng ở đúng khung. Sau nhịp quyết định, giữ hình đủ lâu để thấy ai đứng ở đâu và tình thế đã đổi thế nào. Thời gian tiết kiệm được ở một cú chỉ nên dùng ở cú khác khi phản ứng, chữ hoặc động tác cần thêm thời gian để đọc.

## Nối màu, ảnh tĩnh và chuyển động máy

**EDT-16.** Với các đoạn liền nhau có cùng mã cảnh, chế độ tự khớp màu kéo thông số màu của từng đoạn khoảng 70% về trung vị nhóm. Xem lại da, trang phục và mặt tường sau khi dựng. Khi trong cú có thay đèn theo chủ ý, dùng `- Hình ảnh: Giữ màu gốc`. Có thể ghi chỉnh riêng như `- Hình ảnh: Độ sáng +0.06; Nhiệt màu -6` hoặc tắt khớp màu toàn tập bằng `- Khớp nối cảnh: Không`. `- Hạt phim: 6` là hiệu ứng tùy chọn cho toàn phim, nhận giá trị từ 0 đến 20.

Ảnh tĩnh phù hợp cho bản phân cảnh thử, ảnh chứng cứ hay một khung dừng ở điểm kết tập. Với ảnh, dùng điểm vào `0.00` và khai báo kích thước khung cùng tốc độ khung. Trong `Chuyển động máy`, có thể giữ `Cố định` hoặc dùng `Tiến máy`, `Lùi máy`, `Trượt trái`, `Trượt phải`, `Trượt lên`, `Trượt xuống`. Biên độ nhận 1–30% hoặc tốc độ 0,1–10% mỗi giây, viết số thập phân bằng dấu chấm trong tài liệu. Khi các đoạn cùng cảnh đổi hướng đột ngột hoặc tốc độ chênh từ 30%, nghe và xem lại nhịp chuyển. Các chuyển cảnh mềm và thay đổi tốc độ clip cần thực hiện bằng phần mềm dựng ngoài.

## Tiếng hiện trường, lời đọc và nhạc

**EDT-10.** Bản dựng giữ tiếng gốc của clip và trộn thêm các tệp đã khai báo. Dùng tiếng của câu trước kéo qua hình mới (**L-cut**) hoặc cho câu sau vang lên khi còn nhìn người đang nghe (**J-cut**). Đặt phần lồng tiếng băng qua điểm cắt trong trường `Lồng tiếng` của đoạn nơi giọng bắt đầu. Phụ đề gắn vào đoạn mà nhân vật mở miệng. Đánh dấu `Chồng âm` khi hai lời thoại cố ý chồng lên nhau.

Chạy ví dụ sau tại thư mục dự án. Biến `SKILL_DIR` trỏ đến thư mục đã cài của `short-drama-edit`. Hai đường dẫn cuối là các tệp thật mà người dựng đã có quyền sử dụng.

```sh
python3 "$SKILL_DIR/scripts/import_audio.py" . EP001 giong-doc "Đầu vào/Lời Mai.wav"
python3 "$SKILL_DIR/scripts/import_audio.py" . EP001 nhac "Đầu vào/Nhạc cuối.mp3"
```

Lệnh nhập đưa tệp vào thư mục của tập và trả dòng Markdown để chèn vào đoạn dựng. Giọng đọc dùng trường `Lồng tiếng` và phát đến hết tệp. Nhạc nhập qua trường `Âm thanh môi trường`, lặp đến khai báo tiếp theo hoặc hết phim. Có thể dùng `- Âm thanh môi trường: 0.50 Không` để ngắt nền ở giây 0,50 của đoạn. Hiệu ứng ngắn dùng `Hiệu ứng âm thanh` kèm khoảng phát. Cả nhạc lẫn lời đọc đều có thể chỉnh `Độ lợi`. Khi cần nhạc nhỏ dần theo lời nói, lọc giọng điện thoại hay thay hẳn tiếng gốc của nhân vật, chuẩn bị bản phối riêng bằng phần mềm âm thanh.

**EDT-17.** Nghe lại đầu và cuối câu sau mỗi lần thay clip hoặc thu lại. Công cụ dùng ngưỡng thấp hơn đỉnh khoảng 40 dB để ước lượng phần có tiếng. Nếu tệp mới hơn danh sách dựng, `check` nhắc người dựng đo lại. Kiểm riêng nguyên âm kéo dài, tiếng thở và tiếng của người sắp nói để tránh cắt mất chữ.

## Phụ đề và chữ xuất hiện trong hình

**EDT-05.** Khi bật phụ đề, chép nguyên văn câu nói trong `Kịch bản.md` vào danh sách dựng, giữ dấu câu và dấu tiếng Việt. Ghi một câu có thời gian như `- Phụ đề: 0.20-1.50 Khoan đã.` Nếu đoạn chứa nhiều câu, dùng `Phụ đề 1`, `Phụ đề 2`… và đặt khoảng riêng cho từng câu. Một câu có thể tiếp tục qua điểm cắt nếu vẫn nằm trong thời lượng phim.

Lúc kết xuất, lớp hiển thị xử lý dấu câu và ngắt dòng. Câu tiếng Việt dài được tách tại khoảng trắng, thường quanh 40 ký tự mỗi dòng. Mốc khoảng 12 ký tự áp dụng cho chữ Đông Á. Khổ chữ cơ sở khoảng 4,3% chiều cao khung. Với cách dựng FFmpeg, lề dưới mặc định khoảng 24% chiều cao phim dọc và 9% phim ngang. Xem lại dấu tiếng Việt, độ tương phản và vị trí trên màn hình thật.

Lời thoại dùng `Phụ đề`. Chữ nhân vật đọc trên tờ vé, bảng giờ hay điện thoại thuộc `Chữ trên hình`, đối chiếu với dòng `[Chữ trên hình]` trong kịch bản. FFmpeg có bộ lọc `libass` có thể ghi phụ đề và thẻ chữ đơn giản trực tiếp lên hình. Dùng `--subtitles remotion` để dựng phụ đề bằng Remotion. `--screen-text-mode auto` chọn cách dựng lớp chữ phù hợp, các bảng phức tạp cần Remotion hoặc bộ kết xuất lớp phủ ngoài đã cấu hình. [Cài đặt và chạy Remotion](../assets/remotion/README.md).

## Kiểm tra, kết xuất và nghiệm thu

```sh
episode="Tập phim/EP001"
editor="$SKILL_DIR/scripts/edit_tool.py"
python3 "$editor" check "$episode" --project-root . --plan-only
python3 "$editor" check "$episode" --project-root .
python3 "$editor" render "$episode" --project-root .
python3 "$editor" verify "$episode" --project-root .
```

`--plan-only` dành cho bước kiểm tra trước khi có đủ tư liệu. Khi đã có clip và tiếng thật, chạy lại `check` ở chế độ thường. `render` xuất phim trong `Kết quả sản xuất/Phim hoàn chỉnh/` của tập. `verify` đo bản thành phẩm. So sánh thời lượng, kích thước khung, tốc độ khung và phần chênh so với yêu cầu bàn giao. Nếu đã khai báo độ lớn âm thanh, đối chiếu LUFS tích hợp và đỉnh thực. Có thể dùng sai số khoảng ±1 LU để nghe lại, với giới hạn đỉnh thực mặc định −1,5 dBTP.

Xem từng khung khi báo cáo chỉ ra độ sáng nhảy mạnh ở điểm cắt hoặc một khung lạc giữa hai khung tương tự. Nghe lại hai phía điểm cắt khi mức RMS chênh trên 10 dB. Phép đo lấy khoảng 0,4 giây mỗi phía, chừa khoảng 30 ms ngay sát mối cắt. Người dựng xác định đó là chủ ý hay lỗi, rồi ghi kết quả cùng danh sách cú chưa dùng và các thay đổi còn cần duyệt.
