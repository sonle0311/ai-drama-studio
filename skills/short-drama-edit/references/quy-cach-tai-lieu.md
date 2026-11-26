# Định dạng Danh sách dựng.md

Lưu bản dựng của tập tại `Tập phim/EP001/Danh sách dựng.md`. Công cụ `edit_tool.py` đọc thứ tự các đoạn từ trên xuống, cắt hình theo điểm vào và điểm ra, sau đó ghép tiếng, phụ đề và chữ trên hình theo các trường đã khai báo. Dùng tên trường tiếng Việt. Cả `- Phụ đề: …`, `- **Phụ đề**: …` và `- **Phụ đề:** …` đều hợp lệ.

## Thông số bàn giao và một đoạn cắt

Bốn trường đầu mô tả toàn tập. Kích thước xuất viết theo thứ tự rộng × cao. Mỗi đoạn bắt đầu bằng một mã `CUT-*` riêng. Khi sửa một đoạn khác, giữ nguyên mã các đoạn còn lại.

```markdown
# EP001 · Danh sách dựng

- Thời lượng phim mục tiêu: 6.00 giây
- Tỷ lệ khung và tốc độ khung: 9:16 · 360×640 · 24fps
- Độ lớn âm thanh bàn giao: -16 LUFS
- Phụ đề: Không

## CUT-EP001-001 · Đưa vé lên sáng

- Nguồn: MOTION-EP001-001 · Kết quả sản xuất/Video/tam-ve.mp4
- Điểm vào: 0.00
- Điểm ra: 6.00
- Thời lượng: 6.00
- Lý do lựa chọn: Điểm vào=ngón cái vừa giữ được góc vé; Điểm ra=nét mực đã hiện và tờ vé đứng yên
- Âm thanh: Giữ tiếng còi và tiếng nước từ clip.
- Phụ đề: Không
```

Trước đoạn đầu tiên, có thể ghi `Khớp nối cảnh: Không` để tắt cân màu tự động giữa các đoạn cùng cảnh, hoặc `Hạt phim: 6` để thêm hạt cho toàn tập (từ 0 đến 20, `Không` để bỏ). Ghi rõ những cú không dùng khi bàn giao toàn tập, ví dụ `- Cú máy không dùng: MOTION-EP001-003 (Lý do: cảnh sau đã thể hiện đủ phản ứng của An)`. Nối nhiều khai báo bằng dấu chấm phẩy. Nêu nguyên nhân cụ thể, như tệp hỏng, thiếu tư liệu hoặc chủ ý kể chuyện.

## Nguồn, điểm cắt và xử lý hình

| Trường | Cách dùng |
|---|---|
| `Nguồn` | Clip dùng `MOTION-*` hoặc `GROUP-*` có trong `Prompt video.md`. Ảnh tĩnh dùng `SHOT-*` hoặc `IMG-*`, định dạng PNG, JPG, JPEG hoặc WebP. Sau mã là ` · ` rồi đường dẫn tư liệu. Công cụ tìm lần lượt từ thư mục tập và thư mục gốc dự án. |
| `Điểm vào`, `Điểm ra`, `Thời lượng` | Ghi số giây với hai chữ số thập phân. Điểm ra trừ điểm vào phải bằng thời lượng. Với ảnh tĩnh, dùng điểm vào 0.00 và điểm ra bằng thời lượng. Ảnh phải giữ ít nhất hai khung hình. Nếu ngắn hơn 0,50 giây, công cụ nhắc kiểm tra hiệu ứng chớp hình. |
| `Lý do lựa chọn` | Nêu hành động ở hai mép cắt, thông tin khán giả đã kịp nhận ra và lý do chuyển sang cú tiếp theo. |
| `Phát lại` | Nếu hai đoạn dùng khoảng thời gian chồng nhau từ cùng một clip, ghi lý do kể chuyện ở đoạn phát lại. Có thể dùng lại cùng một ảnh tĩnh qua nhiều đoạn. |
| `Hình ảnh` | Dùng `Không` để áp dụng cân màu mặc định, `Giữ màu gốc` để bỏ cân tự động cho đoạn, hoặc chỉnh tay, ví dụ `Độ sáng +0.06; Nhiệt màu -6`. Độ sáng từ −0.25 đến +0.25, độ bão hòa từ 0 đến 2, nhiệt màu từ −30 đến +30. |
| `Chuyển động máy` | Dùng cho đoạn ảnh tĩnh. Ghi `Cố định`, hoặc chọn `Tiến máy`, `Lùi máy`, `Trượt trái`, `Trượt phải`, `Trượt lên`, `Trượt xuống`. Ví dụ `Tiến máy 8%` hoặc `Tiến máy 2.5%/giây`. Biên độ là số nguyên 1–30%, tốc độ 0.1–10%/giây. |

## Lời thoại, phụ đề và tiếng nền

Chép nguyên câu thoại cùng dấu câu từ `Kịch bản.md`. Dùng bản ghi âm để xác định lúc bắt đầu và kết thúc. Trường `Âm thanh` diễn giải ý đồ. Các trường có đường dẫn bên dưới mới chỉ định tệp và thời điểm để công cụ trộn tiếng.

- **Một câu phụ đề** có thể phủ cả đoạn (`- Phụ đề: Khoan đã.`), có giờ trên cùng dòng (`- Phụ đề: 0.20-1.50 Khoan đã.`) hoặc dùng riêng dòng `- Thời gian phụ đề: 0.20-1.50`. Chỉ chọn một cách ghi thời gian. Đoạn không có thoại dùng `- Phụ đề: Không`.
- **Nhiều câu trong một đoạn** dùng `Phụ đề 1`, `Phụ đề 2`… liên tục, mỗi dòng có khoảng thời gian riêng tính từ đầu đoạn. Tránh hai câu cùng hiển thị. Một câu có thể kết thúc sau điểm cắt sang hình kế tiếp. Nếu muốn tô vàng từ khóa, thêm `(Từ nhấn: Khoan|đã)`. Thoại thường hiện màu trắng, `[VO] Hệ thống` màu xanh lơ, giọng `[VO]` khác màu xanh nhạt.
- **Hiệu ứng âm thanh** dùng khoảng phát nằm trong đoạn. Ví dụ `- Hiệu ứng âm thanh 1: 0.30-0.90 Kết quả sản xuất/Am-thanh/coi.wav (Điểm đầu: 0.10; Độ lợi: -3dB)`. Trong ngoặc, `Điểm đầu` là vị trí bắt đầu đọc trong tệp tiếng. `Độ lợi` nhận từ −40 đến +6 dB. Có thể bỏ ngoặc để dùng mặc định.
- **Lồng tiếng** có một mốc vào, ví dụ `- Lồng tiếng 1: -0.20 Kết quả sản xuất/Am-thanh/an.wav (Độ lợi: -2dB)`. Mốc âm cho tiếng vào từ cuối đoạn trước. Đuôi câu có thể tiếp tục chạy qua hình tiếp theo. Khi chủ ý cho hai người nói đè, thêm `Chồng âm` trong ngoặc. Trường hợp hai tiếng đè ngắn dưới 0,50 giây hoặc đã khai báo chồng âm sẽ được nhắc để nghe lại.
- **Âm thanh môi trường** lặp đến khai báo tiếp theo. Ví dụ `- Âm thanh môi trường: 0.50 Kết quả sản xuất/Am-thanh/nuoc.wav (Điểm đầu: 1.00; Độ lợi: -12dB)`. Viết `- Âm thanh môi trường: 0.50 Không` để ngừng từ mốc đó. Bỏ mốc đầu dòng để bắt đầu từ đầu đoạn.

## Chữ trên hình

Dùng trường `Chữ trên hình` khi cần ghép chữ chính xác ở hậu kỳ. Ghi nội dung gốc trong dòng `[Chữ trên hình]` của kịch bản. Riêng kiểu `Thẻ chữ` còn có thể lấy đúng cụm thời gian, địa điểm hoặc bối cảnh từ tiêu đề cảnh. Đánh số nếu có nhiều lớp. Hai lớp cùng vị trí trên màn hình cần có thời gian hiển thị riêng.

```markdown
- Chữ trên hình 1: 0.00-1.40 Thẻ chữ Bến phà|Chạng vạng
- Chữ trên hình 2: 1.70-2.80 Nhãn góc Chuyến cuối
```

| Kiểu | Nội dung từng mục |
|---|---|
| `Thẻ chữ` | Một hoặc nhiều dòng chữ không có khung, thường dùng cho địa danh, thời gian hoặc chức danh. |
| `Thẻ` | Mỗi mục là một dòng dữ liệu. Từ đầu là tên, từ cuối là giá trị, phần giữa là đơn vị, chẳng hạn `Vé lượt 128`. |
| `Nhãn góc` | Một dòng ở góc trên bên phải. Hai đoạn nối sát nhau dùng cùng nhãn sẽ giữ nhãn liên tục. |
| `Bảng hệ thống` | Mục đầu là dòng trạng thái hiện dần theo kiểu gõ chữ, các mục sau là phần thưởng. Thành phần dựng tự thêm đầu bảng. |
| `Bảng nhiệm vụ` | Hai mục đầu là tiêu đề và mục tiêu. Mục dạng `3 / 5` thành thanh tiến độ, các mục còn lại là phần thưởng. |

Phân cách các mục bằng `|` hoặc `｜`. Với `Bảng nhiệm vụ` và `Nhãn góc`, cuối dòng có thể thêm `(Đếm ngược: 30)` hoặc `(Đếm ngược: Nối tiếp)` để dùng đồng hồ từ đoạn trước. Hai kiểu bảng cho phép ghi độ hiếm cuối từng phần thưởng bằng `(Huyền thoại)`, `(Sử thi)` hoặc `(Hiếm)`. Mặc định là `Hiếm`. Các chỉ dẫn trình bày này đứng ngoài nội dung cần đối chiếu với kịch bản.

## Kiểm tra và kết xuất

Từ thư mục kỹ năng, dùng `python3 scripts/edit_tool.py check "/đường/dẫn/Tập phim/EP001" --plan-only` khi mới lập phương án. Lệnh vẫn kiểm tra số học, mã nguồn, lời thoại và an toàn đường dẫn. Ở chế độ này, tệp tư liệu chưa được tạo chỉ sinh nhắc nhở. Bỏ `--plan-only` để kiểm tra trên tệp có thật. Dùng `--partial` khi chủ ý chỉ dựng thử một phần.

Các lỗi xác định được về tệp, đường dẫn, cú pháp, thời gian và tỷ lệ khung được liệt kê trong `findings` và chặn kết xuất. Những khác biệt cần nghe hoặc nhìn lại, như chuyển âm gắt, hình nháy, phụ đề quá ngắn hoặc thời lượng xa mục tiêu, được đưa vào phần nhắc nhở. Lệnh `verify` hỗ trợ đối chiếu hình và tiếng của phim đã xuất.

`render --screen-text-mode auto` chọn Remotion cho lớp phức tạp, hoặc khi Remotion đã cài hay được cấu hình rõ. Với phim chỉ có `Thẻ chữ`, có thể dùng FFmpeg để ghi lớp chữ qua bộ lọc ASS. FFmpeg cần hỗ trợ `libass` khi in phụ đề hoặc thẻ chữ trực tiếp lên hình. `--screen-text-mode ffmpeg` chọn cách này cho thẻ chữ. `--screen-text-mode off` xuất phim để ghép chữ bằng phần mềm khác, giữ nguyên nội dung danh sách dựng.

Để dùng bộ dựng lớp phủ bên ngoài, truyền `--overlay-renderer <lệnh>`. Công cụ ghi `Lớp phủ.props.json` với `width`, `height`, `fps`, `durationInSeconds`, `cues`, `layers` và trường tương thích `screenTexts`. Lệnh ngoài nhận `--props <tệp JSON> --output <tệp WebM>`, hoặc dùng trực tiếp hai chỗ điền `{props}` và `{output}`. Công cụ ngoài xuất video có kênh alpha để FFmpeg ghép lên phim.

Xem [danh sách dựng mẫu](../assets/Danh%20sách%20dựng.md), [hướng dẫn chọn điểm cắt](huong-dan-dung-phim.md) và [cấu hình Remotion](../assets/remotion/README.md).
