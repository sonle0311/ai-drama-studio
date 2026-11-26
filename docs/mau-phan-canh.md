# Chuyển kịch bản thành từng cú máy

Lập phân cảnh bằng cách tìm lúc khán giả cần chuyển sự chú ý. Chẳng hạn, đầu cảnh cần thấy cả hai người để hiểu ai đưa chìa khóa cho ai. Sau lời từ chối, một quãng im và bàn tay lơ lửng trên chìa khóa có thể kể được nhiều hơn một góc toàn khác. Trước khi chia cú, đọc lại từng hành động, câu thoại, âm thanh và chữ bắt buộc ở bản kịch đã chốt.

## Mẫu phác thảo để bàn với đạo diễn

| Phần cần quyết định | Câu hỏi |
|---|---|
| Cảnh gốc, hành động, lời thoại | Cú này nhận đoạn nào trong `EP001-SC001`? Ai nói, nói với ai, hành động nào xảy ra cùng lúc? |
| Mục đích và góc nhìn | Khán giả cần nhận ra điều gì mới, biết trước hay biết cùng nhân vật? |
| Cỡ cảnh, vị trí máy, hướng nhìn | Chi tiết quan trọng có đủ to để đọc? Hai người còn nhìn về nhau sau khi cắt? |
| Điểm đầu, hành động, điểm cuối | Tay, vật và cơ thể bắt đầu ở đâu, sau động tác còn ở đâu? |
| Tiếng và thời lượng | Toàn bộ câu thoại, tiếng va, khoảng im và phản ứng cần bao lâu? Đang dùng ước lượng hay bản thu đã đo? |

Trong tệp `Tập phim/EP001/Phân cảnh.md`, chuyển mỗi cú thành một tiêu đề cấp hai với mã ổn định. Bảng phác thảo giúp thử nhịp trước khi ghi định dạng chính thức. [Định dạng đầy đủ của từng cú máy](../skills/short-drama-storyboard/references/quy-cach-tai-lieu.md)

## Một cảnh phòng tập qua bốn cú

Sau buổi tập cuối, Linh muốn gửi chìa khóa phòng cho Duy để anh giải tán nhóm thay cô. Duy nhận khóa cửa nhưng từ chối nói hộ. Linh quyết định ở lại. Cả hai ngồi hai phía bàn. Máy giữ cùng phía trục, Linh bên trái và Duy bên phải ở góc hai người.

| Cú | Nội dung nhìn và nghe |
|---|---|
| `SHOT-EP001-001` | Trung cảnh hai người. Linh cầm chìa khóa tay phải. “Tớ về trước. Cậu cầm chìa khóa nhé.” Cô đặt chìa giữa bàn, buông tay. Duy vẫn để tay trên gối. Khoảng 6 giây để thấy anh chưa nhận. |
| `SHOT-EP001-002` | Trung cận Duy, nhìn sang trái. “Cửa thì tớ khóa được. Còn chuyện nghỉ nhóm, cậu tự nói với mọi người đi.” Anh nhìn Linh suốt câu. Chìa vẫn nằm giữa bàn. Dự kiến khoảng 9 giây, đo lại khi đọc thử. |
| `SHOT-EP001-003` | Trung cận Linh ở góc đối diện, mắt nhìn sang phải. Tay cô đưa về phía chìa, dừng ngay trước khi chạm. Giữ im một nhịp, để thấy cô nhìn Duy rồi đổi ý. |
| `SHOT-EP001-004` | Trở lại góc hai người. “Thế thì tớ chờ.” Linh lấy chìa bằng tay phải, tay trái kéo ghế và ngồi. Duy vẫn chưa chạm vào chìa. Hình kết phải có chỗ cho cả chiếc ghế và động tác ngồi. |

Chìa chỉ đổi vị trí hai lần, ở cú đầu và cú cuối. Cú ba giữ bàn tay treo trên mặt bàn đến khi cắt. Dù đổi cỡ cảnh, người xem vẫn biết cái ghế ở phía nào và vì sao nhân vật phải kéo nó lại. Nếu lời Duy dài hơn dự kiến, có thể để cuối câu chạy trên hình phản ứng của Linh rồi mới cho tay cô di chuyển.

## Một cú ở dạng có thể đọc bằng công cụ

Ví dụ sau dùng các hồ sơ `Nhân vật · Linh` và `Đạo cụ · Chìa khóa phòng tập` đã có trong `Thiết kế hình ảnh.md`. Dự án này chọn tạo video từ văn bản.

```markdown
## SHOT-EP001-003 · Bàn tay dừng lại

- Nguồn: EP001-SC001
- Thời lượng: 4s
- Mục đích: Giữ một nhịp để thấy Linh do dự.
- Cỡ cảnh/Vị trí máy: Trung cận Linh. Tay phải và chìa khóa còn trong phần dưới khung.
- Chuyển động máy: Cố định.
- Điểm đầu: Chìa khóa nằm giữa bàn, tay phải Linh còn ở mép bàn.
- Hành động: Linh đưa tay về phía chìa, dừng lại rồi ngước lên.
- Điểm cuối: Đầu ngón tay dừng phía trên chìa, ánh mắt hướng về Duy ngoài khung.
- Âm thanh: Giữ tiếng quạt phòng tập, không thoại.
- Mục prompt ảnh: Không
- Ảnh tham chiếu đầu vào: Không (Văn bản thành video)
- Thiết kế xuất hiện: [Thiết kế hình ảnh.md] · Nhân vật "Linh" (Chi phối: gương mặt và tay phải); Đạo cụ "Chìa khóa phòng tập" (Chi phối: chìa đồng dẹt)

### Prompt khung đầu

> Khung dọc từ phía cửa sổ, trung cận Linh ngồi bên bàn gỗ, mặt nghiêng sang phải. Tay phải đặt sát mép bàn, cách chiếc chìa đồng dẹt một gang tay. Ánh chiều dịu, phần dưới khung thấy rõ cả bàn tay lẫn chìa khóa.
```

Nếu hình đầu đã cho thấy tay cầm chìa, cú ba mất hành động và cú bốn không còn gì để nhận lại. Khi rà phân cảnh, xem cả câu mở và hình kết của hai cú đứng cạnh. Với một đoạn thoại, đọc đủ lời rồi thử nhiều vị trí cắt trên cùng bản tiếng. Một cú cần bao lâu phụ thuộc vào hành động thật, nhịp đã chọn và giới hạn của model khi sản xuất. [Viết kịch bản gốc](mau-kich-ban-phim-ngan.md) · [Quyết định cỡ cảnh và điểm cắt](../skills/short-drama-storyboard/references/thiet-ke-cu-may.md)
