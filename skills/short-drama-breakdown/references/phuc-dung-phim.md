# Khôi phục kịch bản và phân cảnh từ một hoặc nhiều tập phim

Khôi phục một tập phim bắt đầu bằng việc xem và đo bản phát hành. Từng câu thoại, nhịp cắt và chi tiết nhìn thấy phải có chỗ để người khác tìm lại trên phim. Ghi phần đã xác nhận vào tài liệu sáng tác và phần còn nghi ngờ vào sổ đối chiếu.

## Quyền sử dụng và nơi lưu hồ sơ

Trước khi đo, gán một mã như `REF-01`. Trong `Đầu vào/So sánh/REF-01/Đăng ký đối chiếu.md`, ghi đường dẫn bản phim, phạm vi sử dụng và việc có được tải tệp lên dịch vụ bên ngoài hay không. Dùng `study` khi nghiên cứu tham khảo, `owned` cho tác phẩm do người dùng sở hữu, `licensed` khi có căn cứ cho phép sử dụng. Với `licensed`, ghi cả phạm vi và căn cứ. Nếu chưa có xác nhận cho phép đưa tệp lên dịch vụ ngoài, dùng công cụ đo cục bộ. Xem các quy tắc BRK-01, BRK-02, BRK-11 và BRK-12 trong [trách nhiệm của giai đoạn](trach-nhiem-va-quy-tac.md).

Chạy `measure` trước để lấy tỷ lệ khung và thời lượng thật. Sau đó lập dự án con, chẳng hạn `Đầu vào/So sánh/REF-01/Phục dựng/`, với tiêu đề “Phục dựng REF-01”. Nếu đã cài `short-drama`, có thể giao khâu khởi tạo cho kỹ năng đó và truyền tỷ lệ khung vừa đo. Khi chạy độc lập, tạo thư mục theo nhu cầu.

```text
Phục dựng/
  Tập phim/
    EP001/Kịch bản.md
    EP002/Kịch bản.md
  Thẩm định/
    Đối chiếu bản phục dựng.md
```

Một tập phục dựng trọn bộ còn có `Thiết kế hình ảnh.md`, `Phân cảnh.md`, `Prompt ảnh.md` và `Prompt video.md` ngay cạnh kịch bản. Hồ sơ từng tập, bảng nhân vật xuyên tập và lỗi của phim gốc có nơi lưu riêng. Khi đã xác nhận quyền `owned` hoặc `licensed` phù hợp với việc dựng lại, có thể chuyển cả dự án con thành dự án độc lập. Giữ phần sáng tác của dự án chính ở thư mục tập riêng của nó.

## Chọn mức độ phân tích

| Sản phẩm cần giao | Thao tác |
|---|---|
| Kịch bản có thể diễn lại | Chạy `measure`, `subtitle-sheet` và `subtitles`. Xem cả hình lẫn tiếng, đối chiếu ảnh phụ đề căn theo thời gian. Trích thêm khung ở đoạn khó như chớp trắng hoặc cảnh cuối có nghi vấn. |
| Đủ năm tài liệu để phân tích dàn cảnh hoặc dựng lại | Làm các bước trên và chạy `shots` ở tập cần phân tích. Xem clip cùng khung đầu, giữa và cuối của từng cú. Ghi cỡ cảnh, vị trí máy, chuyển động, hướng nhìn và vị trí nhân vật. |

Với nhiều tập, xem riêng từng tập rồi mới hợp nhất tên nhân vật. Nếu bà chủ bến đã xuất hiện ở EP001 nhưng bảng tên ở EP002 mới xác nhận bà tên “Hạnh”, có thể dùng “Hạnh” xuyên suốt kịch bản sau khi đối chiếu khuôn mặt và vai trò. Chỉ ghi chữ trên màn hình ở tập thực sự có bảng tên. Sổ đối chiếu ghi tập và giây đầu tiên tên này được xác nhận. Hoàn thành theo thứ tự tập, kể cả phần nối giữa hai tập.

## Đo hình, dò phụ đề và nghe bản phim

Chạy từ thư mục kỹ năng, với Python 3.9 trở lên, FFmpeg và FFprobe trên `PATH`. Ví dụ dưới đây dùng hai tập đặt trong cùng thư mục. Thay đường dẫn mẫu bằng vị trí thực tế.

```bash
TOOL="scripts/breakdown_tool.py"
REF="/duong/dan/du-an/Đầu vào/So sánh/REF-01"
python3 "$TOOL" measure "$REF/EP001.mp4" "$REF/EP002.mp4" --out "$REF/measure"
python3 "$TOOL" subtitle-sheet "$REF/EP001.mp4" --out "$REF/subtitles"
```

Đọc trường `suggested_band` trong `subtitle-rows.json`, rồi kiểm tra lại trên ảnh lưới `subtitle-sheet.jpg`. Bốn giá trị `--band` lần lượt là **trái, trên, phải, dưới**, theo tỷ lệ cạnh khung hình. Chọn vùng vừa chứa các dòng xuống hàng và hai đầu câu dài. Tránh nhãn tên dọc, biển góc hoặc bảng hệ thống giữa màn hình. Nếu tập sau dời vị trí phụ đề, dùng vùng riêng cho tập đó. Vùng trong lệnh sau là ví dụ cần đo lại theo phim.

```bash
python3 "$TOOL" subtitles "$REF/EP001.mp4" "$REF/EP002.mp4" --out "$REF/subtitles" --band 0.08,0.68,0.92,0.93
python3 "$TOOL" audio "$REF/EP001.mp4" "$REF/EP002.mp4" --out "$REF/audio"
python3 "$TOOL" shots "$REF/EP001.mp4" "$REF/measure/EP001.measure.json" --out "$REF/shots/EP001"
```

- **Đọc chữ trên ảnh gốc.** `subtitles` mặc định lấy 10 khung mỗi giây để tìm lúc dải chữ thay đổi và lưu ảnh từng sự kiện. Mốc vào/ra có độ phân giải tương ứng với tần suất lấy mẫu. Trên `EP001.subtitles.sheet*.jpg`, mã như `T001` đi kèm giờ vào và ra. Mỗi trang có tối đa 40 sự kiện. Người xem vẫn cần đọc hoặc so lại câu chữ. Với chữ vàng, có thể thêm `--color FFD400`. Nếu một tiếng ngắn như “Ừ” bị bỏ sót, kiểm tra âm thanh và thử giảm `--min-share`.
- **Kiểm tra các điểm cắt yếu.** `EP001.sheet.jpg` ghi thời gian của từng cú. Đối chiếu hình mở đầu, hình cuối (nhãn `OPEN`, `END` khi được xuất), ba giây cuối tập và các cú dài hơn khoảng bốn giây. Trong `EP001.measure.json`, `tail_candidate_cuts` gợi ý điểm cắt cuối có thể nằm dưới ngưỡng dò. Chớp sáng có thể làm nhiễu số cú. Mở lại đoạn tương ứng trước khi sửa.
- **Đọc vật chứng nhỏ ở độ phân giải gốc.** Ví dụ, để đọc số ở góc tờ vé tại 00:14.20, dùng `ffmpeg -ss 00:00:14.20 -i "$REF/EP001.mp4" -frames:v 1 "$REF/ve-14s20.png"`. Xem lại vài khung lân cận nếu chuyển động làm nhòe nét.
- **Kiểm tra khả năng nghe của công cụ.** Nếu dùng một model đa phương thức mới, thử đoạn hội thoại ngắn đã che hoặc cắt dải phụ đề và đối chiếu nội dung nó nghe được. Tần suất lấy khung và chất lượng nén khác nhau giữa các công cụ. Bản xem mẫu có thể bỏ qua chi tiết xuất hiện chưa đầy một giây.
- **Khi chỉ đọc được ảnh và chữ**, ghép bảng khung hình với SRT, WebVTT hoặc bản nhận dạng tiếng nói cục bộ. `audio` đo đoạn có âm và khoảng lặng trên toàn bản trộn. Có nhạc phủ suốt tập, `voiced_share` có thể gần 1.0 dù không ai nói. Ghi rõ những phần chưa xác nhận được như chủ giọng, giọng ngoài hình, lời bị tắt tiếng hay tiếng thở không phụ đề. Chỉ chốt các phần đó sau khi nghe được âm thanh hoặc có tài liệu khác xác nhận.

Có thể xem thêm cách diễn giải các chỉ số trong [đo và đọc số liệu](do-va-doc-ket-qua.md).

## Viết lại cảnh, lời thoại và chữ trên hình

**Đối chiếu câu chữ.** Gộp nhiều màn phụ đề nếu chỉ là một câu bị ngắt dòng. Tách lời khi hai người nói trong cùng một màn. Giữ số chính xác trên chứng từ, chẳng hạn “18.500 đồng”, và viết lời đếm tự nhiên như “Ba, hai, một”. Nếu phụ đề hiện “bến Phà Thạnh” nhưng bảng tên chính thức ghi “Bến phà Thạnh”, thống nhất cách viết theo nguồn xác nhận rồi ghi dị bản vào sổ. Đối chiếu thẻ nhân viên, con dấu và hợp đồng khi tên người hoặc tổ chức bị nhận dạng sai.

Khi chữ bị thay để né kiểm duyệt nhưng âm thanh rõ, lấy từ nghe được và ghi chữ hiển thị gốc vào sổ. Khi cả tiếng lẫn chữ bị che, đánh dấu phần không nghe được, lưu riêng các khả năng suy đoán. Nếu cần lời diễn cho bản dựng lại, ghi rõ câu thay thế là lời biên tập. Tương tự, ghi nhận chữ rơi hoặc chữ lặp ngoài ý muốn của giọng tổng hợp. Giữ những chỗ vấp, nói lắp, đảo lời hay mỉa mai có tác dụng diễn xuất.

**Xác định ai đang nói.** Lời nói trực tiếp cùng cảnh vẫn là thoại thường khi máy cắt sang phản ứng của người nghe. Ghi `[OS]` cho giọng qua điện thoại, loa hoặc người gọi từ bên kia cửa. Ghi `[VO]` cho tiếng nghĩ thầm, người dẫn hoặc tiếng hệ thống chỉ nhân vật nghe thấy. Khi tiếng kéo qua điểm cắt, nghe chất giọng và theo ngôi xưng. Khi chưa phân định được, ghi mốc thời gian cần xác nhận.

```markdown
# EP001 · Tấm vé

Nhân vật: An, Bà Hạnh, Người soát vé

## EP001-SC001 Ngoại · Bến phà · Chạng vạng

An giơ tấm vé lên trước đèn. Bà Hạnh vừa cất xấp vé thì dừng tay.

An: Khoan đã.
[OS] Người soát vé (qua loa): Mời khách chuyến cuối xuống phà.
[Chữ trên hình] Mặt sau tấm vé: Chuyến 18:45
[SFX] Còi phà dội lại từ bờ đối diện.
```

**Ghi những gì diễn viên có thể làm.** Thêm tiếng hít gấp, cười khẽ hay tiếng nấc thật sự làm đổi cảm xúc vào chỉ dẫn diễn. Một tiếng thở bị phụ đề nhận nhầm thành “Hừ” cần đối chiếu với hình và tiếng. Lời ca nền, mẫu giọng trong bản nhạc và âm nhận diện nhà phát hành có nguồn riêng. Nếu lời kể chỉ đọc lại động tác đang thấy, có thể đưa động tác vào phần hành động của bản kịch diễn và ghi quyết định này. Giữ lời nội tâm tiết lộ điều nhân vật giấu hoặc làm rõ quá khứ.

**Liệt kê người và vật đúng lần xuất hiện.** Ở đầu tập, ghi cả người không có thoại nhưng giữ vai trò trong cảnh. Người chưa có tên dùng danh xưng như “Người soát vé”. Nếu chữ tên duy nhất bị nhòe, ghi điều chưa chắc trong sổ. Chép các giấy tờ, tin nhắn, bảng nhiệm vụ hay bình luận ảnh hưởng đến cốt truyện vào dòng `[Chữ trên hình]` và nêu vật mang chữ. Bảng tên có thể viết `[Chữ trên hình] Bảng tên: Hạnh | Chủ bến`. Địa điểm, thời gian thông thường đưa vào tiêu đề cảnh. Đồng hồ đếm ngược ảnh hưởng đến câu chuyện nên có dòng chữ riêng.

Biểu tượng ngạc nhiên trong phim tranh có thể chuyển thành phản ứng hình thể hoặc `[SFX]`. Bỏ logo nền tảng, thông báo miễn trừ hay dòng “còn tiếp” khỏi nội dung diễn. Khi màn hình chuyển tiền mâu thuẫn với câu thoại, ghi **cả hai** cùng thời điểm trong sổ. Nếu bản phục dựng dùng một con số đã sửa, nêu căn cứ. Áp dụng cùng cách xử lý cho áo khoác xuất hiện rồi biến mất, tay cầm đạo cụ thay đổi hoặc nhân vật nền đứng sai vị trí.

## Phân cảnh, nhịp nối tập và bốn tài liệu tiếp theo

Tách một hồi ức hoàn chỉnh thành cảnh riêng có thời điểm rõ ràng. Với thoáng hồi tưởng vài giây, dùng `[Chuyển cảnh]` để giữ liền mạch suy nghĩ. Một đoạn giao tiếp liên tục đan giữa hai phía cửa hay trong/ngoài xe có thể dùng cảnh `Nội/Ngoại`, miễn người đọc biết ai đang ở đâu.

Với hai tập liền nhau, ghi câu và khung cuối tập trước, câu và khung đầu tập sau, đoạn có phát lại hay không, tay đang cầm vật gì, dấu thương và hướng nhìn. Nếu hai tập cắt đôi một cuộc gọi, ráp lại để xác định bên nào đang nói rồi đặt ranh giới tập trở lại đúng mốc. Ghi phần tiếp nối trong `Đối chiếu bản phục dựng.md`.

Khi cần đủ năm tài liệu, so clip do `shots` xuất với ba khung đại diện. Đọc `candidate_cuts` của từng cú và xem lại đoạn gốc. Biến thiên nhiều khung có thể là chớp trắng, hạt sáng hoặc hiệu ứng. Một khung đổi đột ngột có thể là điểm cắt thật. Ghi bất đồng giữa phép đo và quan sát vào sổ để người thẩm định quyết định.

Đối với bản dựng lại đã có quyền, giao chi tiết nhân vật, trang phục và không gian cho `short-drama-assets`, diễn biến từng cú cho `short-drama-storyboard`, rồi viết `Prompt ảnh.md` và `Prompt video.md`. Tách thành cú riêng cả những cận cảnh mắt, tay hay vật chứng chỉ kéo dài khoảng một giây khi đó thực sự là một lần cắt. Với hình ảnh cách điệu, có thể dùng khung đầu hoặc ảnh chủ thể làm tham chiếu. Ưu tiên đủ lời và đúng nhịp hành động khi tái dựng. Ghi rõ chỗ đã sửa lỗi liên tục của bản gốc.

## Gắn lời vào trục thời gian và kiểm tra độ chính xác

Tạo `EP001.cues.txt` bằng các mã `Txxx` của **chính tập đang đo**. Mỗi dòng là một câu đã đối chiếu. Một dải mã nối từ lúc vào của màn đầu tới lúc ra của màn cuối. Bỏ qua sự kiện chỉ có bảng tên hoặc vật chứng.

```text
T001 Khoan đã.
T005-T007 Mời khách chuyến cuối xuống phà.
```

```bash
python3 "$TOOL" transcript "$REF/measure/EP001.measure.json" "$REF/subtitles/EP001.cues.txt" --subtitles "$REF/subtitles/EP001.subtitles.json"
python3 "$TOOL" profile "REF-01=$REF/measure" --opening 3
```

Cũng có thể điền `text` vào từng phần tử `events` trong bản sao `*.subtitles.json` rồi dùng tệp đó làm đối số bản chép lời cho `transcript`. Với phụ đề rời có thời gian sẵn, ví dụ `EP001.srt`, dùng nó trực tiếp làm đối số này. Khi đã có hồ sơ dự án, có thể giao việc kiểm tra định dạng cho `short-drama` và ước lượng thời lượng cho `short-drama-write`. Cấu hình `format.pacing` và `seconds_per_action_paragraph` theo cách làm phim trước khi so sánh. Ước tính trên giấy cộng hành động với thoại nối tiếp. Nó dễ thấp hơn thực tế ở cảnh im lặng kéo dài và cao hơn thực tế khi giọng kể phủ trên hành động.

Trong `Thẩm định/Đối chiếu bản phục dựng.md`, ghi số tập, số câu/cú đã kiểm tra, vị trí chưa chắc và cách xử lý. Có thể lấy mẫu như sau, rồi điều chỉnh theo độ dài và mục đích sử dụng của phim.

| Cần kiểm tra | Cách đối chiếu |
|---|---|
| Sai chữ và sai người nói | Lấy khoảng 40 câu hoặc toàn tập ngắn. So ảnh phụ đề, âm thanh và kịch bản. Ghi riêng lỗi nhận dạng, chữ sửa theo nguồn chính thức, lời bị che và phần đã biên tập. |
| Thiếu câu | Với loạt phim, kiểm tra ít nhất hai tập khi đủ dữ liệu. Đếm câu thực tế sau khi gộp màn, bỏ bản phát lại, xác nhận thán từ, tiếng thở và giọng nền. |
| Nhịp | Dùng `profile` sau khi gắn lời để xem thời điểm câu đầu, tốc độ nói và tỷ lệ có tiếng. Đặt cạnh thời lượng kịch bản hoặc cú máy, rồi giải thích chỗ chênh. Trùng số cú sau khi sao chép mốc cắt không chứng minh lời hay hình đã được phục dựng đúng. |
| Hình ảnh và mối nối | Xem lại khoảng 15 nhịp quan trọng khi có đủ, gồm khung mở, khung cuối, cú dài, chớp trắng, lần đầu thấy tên thật và hình nối sang tập kế. Mỗi nhận xét ghi tập và mốc để có thể kiểm tra lại. |
