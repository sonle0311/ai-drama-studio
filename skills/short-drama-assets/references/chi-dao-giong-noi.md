# Chất giọng nhân vật và chỉ đạo thu thoại

Khi cần giữ giọng nhất quán qua nhiều cảnh hoặc tập, ghi **Chất giọng nhân vật** trong mục nhân vật ở `Thiết kế hình ảnh.md`. Có thể bỏ phần này cho cả tập. Khi đã dùng, điền cho từng nhân vật có lời trong `Kịch bản.md`, kể cả giọng ngoài hình `[OS]` và lời dẫn `[VO]`. Nhân vật chỉ xuất hiện trong hình có thể để trống.

Với vai chính, chọn vài đặc điểm đủ để đạo diễn và diễn viên nhận ra người nói bằng tai. Với vai phụ chỉ có một câu, một dòng là đủ. Chẳng hạn, “Giọng người đàn ông trung niên hơi khàn, nói ngắn, có thói quen thúc người nghe trả lời”.

## Giọng thường ngày và cách diễn của một cảnh

`AST-07` yêu cầu giữ riêng giọng nền và chỉ dẫn diễn xuất. Khi diễn viên được phép thay đổi cách nói, họ biết đặc điểm nào vẫn giúp người nghe nhận ra nhân vật.

| Ghi trong hồ sơ nhân vật | Ghi ở lời thoại, phân cảnh hoặc prompt của cảnh |
| --- | --- |
| Âm vực so với nhân vật khác, độ dày, độ ráp, độ tuổi nghe được | Hụt hơi sau lúc chạy, hơi thở nông vì đau |
| Tốc độ nói bình thường, chỗ hay ngắt, cách dứt âm cuối | Nhấn một từ để dò hỏi, hạ giọng trong cảnh có người nghe lén |
| Giọng vùng miền và cách đọc tên riêng đã duyệt | Giọng vỡ ra khi mất bình tĩnh, tiếng nhỏ dần khi nhận ra nhầm lẫn |

Một thay đổi kéo dài qua nhiều cảnh cần có nguyên nhân và mốc bắt đầu, kết thúc. Chẳng hạn, nhân vật giả giọng qua điện thoại, khàn giọng sau ca mổ hoặc già đi mười năm. Ghi biến thể ấy bên cạnh giọng gốc. [Hướng dẫn thiết kế nhân vật](huong-dan-thiet-ke-hinh-anh.md)

## Ghi nhận và nghe đối chiếu một bản thu mẫu

Lưu bản thu do người làm phim cung cấp trong dự án, rồi ghi đường dẫn ở trường **Giọng tham chiếu** của đúng nhân vật. Biên tập viên dùng tệp này để chọn diễn viên, hướng dẫn thu và nghe đối chiếu giữa các lần thu. Ví dụ với tệp đã có trong dự án.

```text
- Chất giọng nhân vật: Nữ trung, âm cuối gọn, ngừng nhẹ trước tên người đối diện.
- Giọng tham chiếu: Đầu vào/Âm thanh/Thu-An.wav (Vai trò: Âm sắc; Chi phối: độ dày giọng, cách dứt âm; Không được chi phối: tiếng quạt, độ vang, cảm xúc riêng của đoạn mẫu; Trạng thái: đã nghe đối chiếu)
```

`AST-08` yêu cầu ghi phạm vi sử dụng của bản mẫu. Một tệp có thể cho biết nhiều đặc điểm, ghi chúng vào cùng một mục để tránh dùng nhầm phiên bản.

| Mục đích nghe | Có thể đối chiếu | Những gì cần tách riêng |
| --- | --- | --- |
| Âm sắc | Chất giọng, độ dày, vị trí cộng hưởng, độ tuổi nghe được | Tốc độ và cảm xúc riêng của lượt thu |
| Giọng vùng miền | Mức độ đậm, cách nhả âm, cách đọc địa danh | Cao độ và âm sắc cá nhân của người đọc mẫu |
| Nhịp nói | Tốc độ thường ngày, nơi lấy hơi, cách ngắt cụm | Trạng thái hoảng, mệt hoặc giận trong cảnh thu |
| Tuổi giọng | Khoảng tuổi mà người nghe cảm nhận | Các dấu hiệu khác như giọng vùng miền |

Đưa tiếng quạt, nhạc nền, người nói chen, khoảng cách micro và tiếng vang phòng vào **Không được chi phối**. Một tệp thoại lẫn tiếng phòng vẫn có thể giúp chọn âm sắc, nhưng người dựng cần cân nhắc chất lượng khi dùng làm tiếng chính thức.

`AST-09` yêu cầu ghi căn cứ của nhận xét. Nếu người cung cấp mô tả, ghi rõ đó là mô tả của họ. Nếu đã nghe thật, ghi những chi tiết đã đối chiếu. Nếu mới nhận đường dẫn, ghi **chưa nghe đối chiếu**.

## Chọn giọng, thống nhất cách đọc và chuyển sang dựng

Nghe hai nhân vật thường đối đáp cạnh nhau. Ví dụ, An thường dứt câu ngay ở trọng âm cuối, còn Phúc chậm lại và thở nhẹ cuối câu. Sự khác biệt này có ích cho diễn viên hơn một con số cao độ. Theo `AST-10`, thống nhất một cách đọc tên người, địa danh hoặc thuật ngữ xuyên suốt hồ sơ và các tập.

Khi dựng, nhập bản thu thoại hoặc lời dẫn của tập bằng `short-drama-edit` với loại `giong-doc`. Nhạc nền có tệp riêng và dùng loại `nhac`. Prompt video có thể hướng dẫn câu thoại, tiếng động và không khí cần nghe trong clip Flow2API. Bản thu đối chiếu dùng cho người làm âm thanh và biên tập ở máy cục bộ.
