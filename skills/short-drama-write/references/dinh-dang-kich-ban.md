# Định dạng Kịch bản.md

Người viết sửa lời thoại, hành động và chỉ dẫn sản xuất tại `Tập phim/EP001/Kịch bản.md`. Phân cảnh, hồ sơ thiết kế, prompt và kết luận thẩm định có tài liệu riêng. [Trách nhiệm và quy tắc kịch bản](trach-nhiem-va-quy-tac.md)

## Tập, cảnh và nhân vật

Dòng đầu gọi tên tập. Mỗi cảnh có một mã riêng, sau đó là nội/ngoại, địa điểm và thời gian hoặc thời tiết. Đổi tên địa điểm vẫn giữ mã cảnh. Dùng `EP001-SC001` đến `EP001-SC999`, rồi `EP001-SC1000` nếu cần. Một mã đã được tài liệu khác tham chiếu phải tiếp tục chỉ đúng cảnh đó.

```md
# EP001 · Vé qua phà

## EP001-SC001 Nội · Quầy vé bến phà · Chạng vạng

Nhân vật: An, Bình

An đặt tấm vé ướt xuống dưới ngọn đèn. Bình lấy tay che mất con dấu.

An (hạ giọng): Anh nhấc tay lên được không?

Bình: Để làm gì?

[SFX] Còi phà vọng qua cửa kính.

An xoay tấm vé về phía cửa sổ.

[Chữ trên hình] Dòng chữ ở góc vé: Chuyến 18 giờ.

[Tính liên tục] Đến cuối cảnh, vé còn ướt và nằm dưới tay phải của Bình.
```

Viết hành động ở thì hiện tại. Đổi đoạn khi trọng tâm hành động hoặc người quan sát thay đổi. Để một dòng trống giữa lời thoại với hành động. Viết tên người nói trước dấu hai chấm. Phần trong ngoặc là chỉ dẫn ngắn có thể diễn đồng thời với câu nói. Khai báo ở dòng `Nhân vật:` khi nhân vật chỉ nói một lần hoặc tên dễ nhầm với lời chú giải. Công cụ ước lượng cũng chấp nhận tên khai báo bằng `--speaker`. Chọn cách viết tên thống nhất, tối đa 40 ký tự cho nhãn người nói.

## Nhãn có ý nghĩa đối với bước dựng

| Nhãn | Khi dùng |
|---|---|
| `[VO] An: …` | Lời dẫn hoặc ý nghĩ nghe thấy trong phim. |
| `[OS] Bình: …` | Nhân vật có mặt trong cùng không gian, đang nói ngoài khung hình. |
| `[SFX]` | Âm thanh mà người dựng cần đặt đúng nhịp. |
| `[Chữ trên hình]` | Chữ khán giả phải đọc được. Ghi nguyên văn và nêu vật mang chữ. |
| `[Tính liên tục]` | Trạng thái vừa hình thành và cần giữ qua cảnh sau. |
| `[Chuyển cảnh]` | Cú chuyển có dụng ý kể chuyện, như nối tiếng còi ở hai thời điểm. |

Một đoạn mở bằng cụm từ ngắn và dấu hai chấm có thể bị đọc nhầm thành thoại. Viết thẳng chủ ngữ và động từ khi mô tả hành động. Ghi chú biên tập có thể đặt trong `<!-- … -->`. Đưa thông tin mà diễn viên hoặc người dựng cần biết vào phần văn bản họ sẽ đọc.

## Ước lượng và tiếp nhận bản thảo

```sh
<PYTHON> "<SKILL_DIR>/scripts/duration_estimate.py" --script "Tập phim/EP001/Kịch bản.md"
```

Lệnh đọc kịch bản, đếm các đoạn và ước tính được những phần đã có tốc độ đọc hoặc quy ước thời gian. Đọc kết quả cùng danh sách phần chưa đo. Thử đọc thoại thành tiếng trước khi chốt nhịp. Với bản thảo viết theo quy ước đoàn quay, đối chiếu cách chuyển nhãn trong [quy cách kịch bản sản xuất](quy-uoc-doan-quay.md).
