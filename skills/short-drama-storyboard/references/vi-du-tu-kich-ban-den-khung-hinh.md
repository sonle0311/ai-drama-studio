# Từ một cảnh kịch bản đến ba cú máy

Em trai của Hà mặc bộ đồ thợ máy xanh sẫm đến tiệm giặt rồi mất liên lạc. Cô Hoài, chủ tiệm, bảo cậu đã ra bằng cửa trước. Sáng nay, Hà nhặt được thẻ lấy đồ số 17 bên miệng cống sau tiệm. Mặt sau thẻ có sợi chỉ xanh sẫm mắc trong rãnh cao su. Hà trở lại quầy với chiếc thẻ trong tay.

## Đoạn kịch bản

Trong **Kịch bản.md**, khán giả nghe lời dò hỏi trước khi nhìn rõ sợi chỉ. Tiếng máy dừng là điểm chuyển từ đối thoại sang quan sát.

```markdown
## EP004-SC002 Nội · Tiệm giặt · Sáng sớm

Máy sấy chạy đều sau quầy. Hà nắm thẻ lấy đồ số 17 trong tay phải, nhìn cô Hoài qua mặt quầy gỗ. Cô vẫn chưa chìa thẻ ra.

Cô Hoài: Đồ khô từ tối rồi. Cháu đến tìm em chứ gì?

[SFX] Máy sấy kêu tách rồi dừng.

Hà ngửa bàn tay phải. Trong rãnh cao su mặt sau chiếc thẻ có một sợi chỉ xanh sẫm dính vệt máu khô.
```

| Cú máy | Khán giả nhận được gì? | Vì sao cắt ở đây? |
| --- | --- | --- |
| `SHOT-EP004-001` | Hai người đứng hai phía quầy. Hà còn nắm thẻ khi chủ tiệm mở lời. | Giữ cùng khuôn hình để thấy cô Hoài chủ động dò hỏi, còn Hà không đáp. |
| `SHOT-EP004-002` | Tiếng máy tắt. Hà mở tay và cô Hoài hạ mắt xuống. | Khoảng lặng đưa sự chú ý từ gương mặt sang bàn tay. |
| `SHOT-EP004-003` | Sợi chỉ và vệt khô trong rãnh thẻ hiện rõ. | Cắt cận khi vật chứng đã lộ, giữ ánh mắt cô Hoài ở hậu cảnh. |

## Ba mục trong Phân cảnh.md

Ví dụ dùng prompt tiếng Việt. Trong **Thiết kế hình ảnh.md** đã có các mục nhân vật **Hà**, **Cô Hoài**, bối cảnh **Tiệm giặt** và đạo cụ **Thẻ lấy đồ**. Trong **Prompt ảnh.md** đã có mục `IMG-THE-GIAT · Thẻ lấy đồ`. Hai cú đầu xác định tạo từ văn bản. Cú cuối có kế hoạch dùng ảnh thẻ. Khi có ảnh thật trong dự án, thay khai báo `PLAN-THE` bằng `REF-THE` với đường dẫn tệp trước khi gửi sản xuất.

```markdown
## SHOT-EP004-001 · Hai người bên quầy

- Nguồn: EP004-SC002
- Thời lượng: 6s
- Mục đích: Để cô Hoài đoán trúng lý do Hà quay lại trước khi Hà đưa bằng chứng.
- Cỡ cảnh/Vị trí máy: Trung cảnh dọc từ phía cửa tiệm, ngang mặt quầy.
- Chuyển động máy: Cố định.
- Điểm đầu: Hà đứng bên trái phía ngoài quầy, tay phải khép chặt. Cô Hoài ở bên phải sau quầy, hai tay đặt trên mặt gỗ.
- Hành động: Hà tì nắm tay xuống mép quầy. Cô Hoài giữ hai tay tại chỗ và nói: “Đồ khô từ tối rồi. Cháu đến tìm em chứ gì?”
- Điểm cuối: Hà vẫn nắm thẻ, hai người nhìn nhau.
- Âm thanh: Máy sấy ù đều sau quầy. Giọng cô Hoài rõ, không nhạc.
- Ảnh tham chiếu đầu vào: Không
- Thiết kế xuất hiện: [Thiết kế hình ảnh.md] · Nhân vật "Hà" (Chi phối: gương mặt và tay áo khoác); Nhân vật "Cô Hoài" (Chi phối: gương mặt và vị trí sau quầy); Bối cảnh "Tiệm giặt" (Chi phối: mặt quầy gỗ và dãy máy phía sau)

### Prompt khung đầu

> Khung dọc, trung cảnh hai người từ phía cửa tiệm giặt. Mép quầy gỗ chạy ngang phần dưới hình. Hà đứng bên trái phía gần máy, bàn tay phải nắm chặt ngang hông áo khoác. Cô Hoài đứng bên phải sau quầy, hai tay đặt trên mặt gỗ, nhìn thẳng Hà. Dãy máy sấy ở bức tường sau lưng cô. Ánh đèn trắng lạnh từ trần, vân gỗ trên quầy còn thấy rõ.

## SHOT-EP004-002 · Một tiếng tách

- Nguồn: EP004-SC002
- Thời lượng: 3s
- Mục đích: Dùng tiếng máy dừng để đưa mắt người xem đến bàn tay.
- Cỡ cảnh/Vị trí máy: Trung cận từ cùng phía quầy.
- Chuyển động máy: Nghiêng nhẹ xuống theo bàn tay mở.
- Điểm đầu: Nắm tay phải của Hà tì lên mép quầy. Cô Hoài nhìn Hà từ bên kia.
- Hành động: Máy sấy ngừng. Hà từ từ mở tay, lòng bàn tay ngửa. Cô Hoài hạ mắt theo.
- Điểm cuối: Thẻ nằm yên trên lòng bàn tay phải, mặt sau hướng lên.
- Âm thanh: Một tiếng tách và tiếng ù dứt hẳn. Không thoại.
- Ảnh tham chiếu đầu vào: Không
- Thiết kế xuất hiện: [Thiết kế hình ảnh.md] · Nhân vật "Hà" (Chi phối: bàn tay phải và tay áo); Nhân vật "Cô Hoài" (Chi phối: gương mặt phía bên kia quầy); Bối cảnh "Tiệm giặt" (Chi phối: mặt quầy); Đạo cụ "Thẻ lấy đồ" (Chi phối: thẻ nằm trong lòng bàn tay)

### Prompt khung đầu

> Khung dọc nhìn ngang mặt quầy gỗ. Nắm tay phải của Hà tựa lên mép quầy ở phần trái tiền cảnh, ngón cái đè chặt các ngón còn lại, mép thẻ nằm khuất. Phía bên kia, cô Hoài vẫn nhìn vào mặt Hà. Đèn trần trắng lạnh, bóng tay đổ sát cổ tay áo.

## SHOT-EP004-003 · Sợi chỉ trong rãnh thẻ

- Nguồn: EP004-SC002
- Thời lượng: 3s
- Mục đích: Giữ hình đủ lâu để nhận ra sợi chỉ và vết máu khô.
- Cỡ cảnh/Vị trí máy: Cực cận tay và thẻ, nhìn chếch xuống. Mặt cô Hoài chỉ còn mờ trong nền.
- Chuyển động máy: Cố định.
- Điểm đầu: Hà đỡ chiếc thẻ bằng tay phải, lòng bàn tay và mặt sau thẻ cùng hướng lên. Cô Hoài nhìn xuống.
- Hành động: Hà giữ nguyên tay. Ánh mắt cô Hoài dừng ở mặt sau thẻ.
- Điểm cuối: Sợi chỉ vẫn mắc trong rãnh. Mặt có số 17 áp vào da tay.
- Âm thanh: Tiếng phòng rất nhỏ, máy sấy đã tắt. Không thoại.
- Mục prompt ảnh: IMG-THE-GIAT[Thẻ lấy đồ] (Chi phối: viền nhựa cũ và rãnh cao su)
- Ảnh tham chiếu đầu vào: PLAN-THE (Thứ tự: 1) · IMG-THE-GIAT [Thẻ lấy đồ] (Vai trò: Trạng thái tạo hình; Chi phối: rãnh cao su và sợi chỉ xanh sẫm; Không được chi phối: tư thế tay và ánh sáng)
- Thiết kế xuất hiện: [Thiết kế hình ảnh.md] · Nhân vật "Hà" (Chi phối: bàn tay phải và cổ tay áo); Nhân vật "Cô Hoài" (Chi phối: đường nét mờ ở hậu cảnh); Đạo cụ "Thẻ lấy đồ" (Chi phối: rãnh cao su và sợi chỉ); Bối cảnh "Tiệm giặt" (Chi phối: mép quầy gỗ và đèn trần)

### Prompt khung đầu

> Khung dọc, cực cận chếch xuống mép quầy gỗ cũ. Lòng bàn tay phải của Hà ngửa và phẳng ở tiền cảnh. Thẻ nhựa chữ nhật nằm úp mặt có số vào da tay. Mặt sau thẻ nét rõ, một sợi chỉ vải xanh sẫm vướng trong rãnh cao su và dính một vệt nâu đỏ đã khô. Phía bên kia quầy, cô Hoài hiện thành bóng người mờ, đầu cúi về phía bàn tay. Đèn trần trắng lạnh tách sợi chỉ khỏi mặt cao su.
```

## Soát lại ba điểm nối

| Chi tiết phải giữ | Hết cú 001 | Cú 002 | Đầu cú 003 |
| --- | --- | --- | --- |
| Tay phải của Hà và thẻ | Tay còn nắm, tì mép quầy | Lòng bàn tay mở dần, mặt sau thẻ hướng lên | Tay giữ nguyên, số 17 nằm ở mặt khuất |
| Hướng nhìn của cô Hoài | Nhìn mặt Hà | Hạ mắt theo bàn tay | Nhìn xuống thẻ, hậu cảnh mờ |
| Máy sấy | Tiếng ù còn đều | Kêu tách rồi dừng | Máy yên, chỉ còn tiếng phòng |

Cú cuối dài ba giây trong bản dựng. Nếu cần tạo bằng một chế độ có thời lượng tối thiểu dài hơn, giữ nguyên điểm cắt đã thiết kế và ghi phần thời gian sẽ lấy trong danh sách dựng. [Quy tắc cấu trúc của bản phân cảnh](quy-cach-tai-lieu.md) · [Khung đầu và khung cuối](thiet-ke-khung-dau-cuoi.md)
