# Viết kịch bản phim ngắn bằng Markdown

Kịch bản của một tập ghi ai có mặt, ai làm gì, ai nói gì và điều gì thay đổi trong cảnh. Trong Drama Skills, lưu bản này ở `Tập phim/EP001/Kịch bản.md`. Mã cảnh sẽ được người làm phân cảnh trích dẫn, vì thế giữ nguyên `EP001-SC001` khi chỉ sửa nội dung hoặc đổi tên địa điểm.

## Mẫu một cảnh

```markdown
# EP001 · Biên nhận cuối ngày

Nhân vật: Mai, Chú Phúc

## EP001-SC001 Nội · Quầy tiếp nhận · Chạng vạng

Mai đặt hai liên biên nhận lên quầy, xoay bản màu hồng về phía chú Phúc. Trên hai bản, một chữ số cuối khác nhau.

[Chữ trên hình] Liên hồng: Nhận lúc 17:04

Mai: Chú giữ giúp cháu cả hai bản.
Chú Phúc (chặn tay lên ngăn kéo): Giờ đóng sổ là năm giờ.
Mai: Vậy ai ghi bốn phút này?

[SFX] Con dấu nện xuống quầy bên cạnh.

Chú Phúc nhấc tay khỏi ngăn kéo. Mai giữ nguyên liên hồng dưới ngón trỏ.
```

Đầu cảnh ghi `Nội`, `Ngoại` hoặc `Nội/Ngoại`, tiếp đến là địa điểm và thời gian. Xuống đoạn khi trọng tâm chuyển từ hành động sang lời thoại hoặc sang người khác. Dùng dấu hai chấm sau tên nhân vật. Chỉ thêm chỉ dẫn trong ngoặc khi diễn viên cần một thay đổi cụ thể, như hạ giọng để người đứng sau khỏi nghe. Một cảnh sau phải có mã mới, chẳng hạn `EP001-SC002`.

## Hành động và lời không nhìn thấy

Thay câu “Mai biết chú đang giấu chuyện” bằng việc có thể quay, chẳng hạn Mai che bản gốc, chỉ đưa liên hồng rồi chờ chú tự nói ra giờ. Viết rõ ai đưa, ai nhận và món đồ đang ở tay ai khi cắt. Để phần lựa chọn cỡ cảnh, ống kính, vị trí máy hoặc model cho tài liệu phân cảnh.

| Dòng trong kịch bản | Khi nên dùng |
|---|---|
| `Mai: …` | Lời trực tiếp của người đang tham gia cuộc đối thoại, kể cả khi hình chuyển sang phản ứng của người nghe. |
| `[OS] Nhân viên (qua loa): …` | Giọng từ bên kia cửa, qua điện thoại, qua loa hoặc từ một vị trí ngoài phần cảnh đang thấy. |
| `[VO] Mai: …` | Lời nội tâm, người dẫn hoặc giọng kể đặt chồng lên hình. |
| `[SFX] Chuông hết giờ vang một lần.` | Âm thanh người xem cần nghe vào đúng nhịp. |
| `[Chữ trên hình] Biên nhận: Nhận lúc 17:04` | Nội dung phải đọc được và có thể cần chèn ở hậu kỳ. |

Nếu nhóm quay dùng bản có dấu △/▲ để tách mô tả và lời hoặc dùng chữ “OS” với nghĩa khác, đối chiếu quy ước của bản nguồn trước khi đổi sang Markdown. [Các quy ước kịch bản sản xuất](../skills/short-drama-write/references/quy-uoc-doan-quay.md)

## Chuyển một bản cũ vào dự án

Có thể giao `short-drama-write` việc sắp xếp nội dung đã có. Một yêu cầu cụ thể là “Giữ nội dung thoại và thứ tự hành động. Chia cảnh, chuẩn hóa tên nhân vật và tách các chữ cần nhìn rõ trên hình. Đánh dấu chỗ chưa biết ai nói để tôi đối chiếu bản thu.” Kiểm tra lại lời có bị đổi sắc thái, vật có tự đổi tay, người mới có bị thêm hoặc cảnh có bị đảo thời gian. Khi câu thoại cần dài, đọc thử theo chất giọng dự kiến trước khi rút ngắn vì mục tiêu thời lượng.

Sau khi tác giả chốt kịch bản, dùng mã cảnh và hành động đã chốt để viết từng cú. [Định dạng kịch bản](../skills/short-drama-write/references/dinh-dang-kich-ban.md) · [Từ cảnh đến phân cảnh](mau-phan-canh.md)
