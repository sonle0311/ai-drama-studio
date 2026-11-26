# Trích xuất theo chương và sắp xếp thông tin nhân vật

## Phần S2: Trích xuất một chương (`chapters/ch-<N>-extract.md`)

Đối với mỗi chương trong phạm vi mục tiêu, cần sản xuất một bản riêng. `chapters/ch-<N>-extract.md`, `<N>` Sử dụng chỉ mục theo chương `sequence` Số thứ tự. Ghi dòng đầu tiên. `# ch-<N> <Bản gốcChương truyệnTiêu đề>`(Nếu không có tiêu đề, chỉ viết)
cú máy = máy quay, phân cảnh = phân cảnh, kịch bản = kịch bản, gợi ý = gợi ý, dựng phim = dựng phim, liên tục = tính liên tục, điểm vào/ra = điểm vào/ra, khung đầu/khung cuối = khung đầu/khung cuối. `# ch-<N>`), phần mở đầu ghi rõ đường dẫn đến tài liệu gốc và số hàng bắt đầu và kết thúc của chương trong mục lục, bên dưới tiêu đề viết năm đoạn:
1. **Tóm tắt:** 3-5 câu, trình bày rõ ràng những thay đổi về tình hình, thông tin bí mật hoặc lợi thế mà nhân vật đạt được sau khi đọc chương này, không ghi lại các sự kiện đơn thuần.
2. **Điểm then chốt:** Mỗi dòng một, các đoạn được phân cách bằng dấu gạch ngang ngắn `|`:
```text
P1 Loại | Bản phác thảo (cùng với phạm vi số) | Liên quan đến: tên gọi, vật thể, địa điểm | Chức năng: Bước này đã thay đổi điều gì
   ```
- Bắt đầu từ `P<n>`, sắp xếp theo thứ tự: `P1`, `P<n>` và `|`, với khoảng trắng bán giữa mỗi mục.
- **Thể loại** được chọn từ bảy loại: `hành động`, `giao tiếp`, `thông tin`, `Bước ngoặt`, `khuôn khổ`, `thực hiện`, `tình huống`;
- **Mô tả chi tiết** chỉ ghi lại những hành động và lời nói có thể quan sát được (ví dụ: "Ngô Chí Bân nói với Trịnh Tùng rằng Trương Tử Hào đang tập luyện ở Hàn Quốc", "người hầu đặt chìa khóa cũ vào ngăn sâu nhất của tủ"); không sử dụng các đánh giá chủ quan hoặc tóm tắt chung chung ("thể hiện sức mạnh", "đổ vào tuyệt vọng", "gây dựng tiền đề") làm bằng chứng; khi có suy nghĩ nội tâm, ghi lại trực tiếp ý chính mà nhân vật muốn truyền tải.
- **Điểm nhấn:** Làm nổi bật sự khác biệt về cường độ, hé lộ bí mật, thay đổi mối quan hệ, lộ ra "vũ khí", hoặc sự thay đổi trong giai đoạn đếm ngược. (Điểm nhấn: chỉ sử dụng cho phần thứ 4 của cảnh, các phần khác nên ghi "Mục đích" để tự kiểm tra định dạng).
3. **Ghi chú:** Định dạng theo phần sau.
4. **Nhân vật xuất hiện:** Ghi lại tên và hành động thực tế của nhân vật trong chương, không được kết hợp giữa các chương trong giai đoạn trích xuất.
5. **Vấn đề chưa rõ:** Ghi lại những trường hợp chưa rõ ràng về tên nhân vật, thứ tự thời gian, hoặc sự xuất hiện/mất của nhân vật.

## Ghi chú

Mỗi chương ít nhất ghi 1 mục, phân tách thành "Thông tin quan trọng cần truyền tải cho khán giả" và "Phương thức kể chuyện trong nguyên bản", để sau này có thể đánh giá và quyết định cách chuyển đổi theo mục tiêu:

| Trường | Ghi gì |
|---|---|
| Thông tin quan trọng | Những điều mà khán giả cần biết, tin, hoặc mong đợi |
| Phương thức kể chuyện | Các sự kiện, cuộc hội thoại, phản ứng của nhân vật, chi tiết vật chứng, hoặc sự liên kết trước sau mà tác giả đã sử dụng |
| Phương thức | "Hành động rõ ràng" / `Đối thoại` / "Kể chuyện bằng tâm lý" / "Lời dẫn của người kể chuyện" / "Mức độ thông tin" |
| Hiệu quả đối với khán giả | Khơi gợi sự tò mò, tạo sự hồi hộp, gây áp lực, giải tỏa, cảm thấy thương hại, căng thẳng, ngọt ngào, hoặc đầy nhiệt huyết |
Tiêu chí xác định cho từng phân cảnh từ `screen_ready` / `needs_carrier` / `prose_only` phụ thuộc vào hình thức sản xuất mục tiêu (quay phim thực tế so với hoạt hình động/kịch bản), chi tiết xem trong [Phương pháp chuyển đổi biểu diễn theo hình thức sản xuất mục tiêu](gia-tri-chuyen-the.md). Trong đó, "mật độ thông tin" chỉ những đoạn văn có nội dung đơn giản bề ngoài, nhưng lại chứa đựng các quy tắc, thông tin về gia đình, mối quan hệ hoặc thời hạn cần thiết để giải quyết xung đột sau này, cần được liệt kê riêng để tránh bị xóa nhầm.

### Điểm nhấn và yếu tố hài hước theo nguyên tác

Trong khi vẫn đảm bảo `NVA-04` (không sao chép nguyên văn, tập trung vào việc tóm tắt và cung cấp bằng chứng cần thiết, chỉ trích xuất những câu ngắn nhất), nếu một chương có những đoạn văn nổi bật hoặc yếu tố hài hước/mảng hài, bạn có thể ghi lại 1-3 dòng tóm tắt trong phần "Ghi chú" (`craft_default`) để S3 tổng hợp và chuyển giao cho các bộ phận khác:

- **Giọng nói và phong cách của nhân vật:** Ghi rõ giọng nói đặc trưng của nhân vật (ví dụ: giọng nói sắc sảo, sự châm biếm lạnh lùng, sự kiềm chế), cùng với những câu ngắn nhất để tránh làm mất đi cảm xúc trong quá trình dựng phim;
- **Các đoạn hội thoại và nhịp điệu:** Ghi lại số dòng của các đoạn hội thoại có tính liên tục, sự hài hước đối xứng hoặc nhịp điệu đặc biệt;
- **Các yếu tố hài hước cần giữ lại:** Đối với bất kỳ yếu tố hài hước nào dựa trên "tiền đề + hồi tưởng", hãy ghi rõ đoạn nào là tiền đề và đoạn nào là hồi tưởng, cùng với số dòng tương ứng, để đảm bảo rằng `short-drama-develop` và `short-drama-write` có thể sử dụng toàn bộ đoạn văn khi di chuyển, thay vì chỉ cắt bỏ phần kết quả mà bỏ qua nguyên nhân.

## Kiểm tra và thực hiện theo từng giai đoạn

Sau khi hoàn thành một chương, hãy kiểm tra và lưu lại định dạng (đảm bảo có 4 đoạn cốt truyện, loại thuộc 7 mục, phần "Ghi chú" chứa ít nhất 1 dòng dữ liệu; các lệnh sau áp dụng trên macOS / Linux / Windows):

```bash
<PYTHON> -c "import pathlib, re, sys; lines = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').splitlines(); p = [l for l in lines if re.match(r'^P\d+ ', l)]; ok_ref = sum(bool(re.match(r'^P\d+ [^|]+\|[^|]*\S[^|]*\|[^|]*liên quan đến', l)) for l in p); ok_fn = sum(bool(re.match(r'^P\d+ .*\|.*\|.*\|[^|]*vai trò:', l)) for l in p); print(f'total={len(p)} ref={ok_ref} fn={ok_fn}'); sys.exit(0 if p and len(p) == ok_ref == ok_fn else 1)" Phát triển dự án/phân tích nguồn/chương/ch-<N>-extract.md
```

- **Xử lý song song và theo lô**: Khi hỗ trợ các tác vụ song song, hãy chia thành các lô với 5–8 chương (ghi rõ trong hướng dẫn tác vụ rằng đây là tác phẩm hư cấu do nhà xuất bản sở hữu hợp pháp, chỉ thực hiện phân tích cấu trúc, vẫn có thể trích xuất xung đột một cách dễ dàng); Khi người sáng tạo chỉ định phạm vi phân chia (ví dụ: 100 chương hoặc mùa đầu tiên), hãy hoàn thành toàn bộ phạm vi mục tiêu và ghi lại số chương bắt đầu và kết thúc trong `_progress.md` để chuyển sang tóm tắt.
- **Xử lý lỗi**: Nếu một chương bị gián đoạn hoặc định dạng không hợp lệ, thử lại 1 lần; Nếu vẫn thất bại, hãy ghi lại trong `_progress.md` và tiếp tục phân tích các chương còn lại, tập trung hoàn thành trước khi kết thúc S2, nếu vẫn còn thiếu chương trong phạm vi mục tiêu, hãy dừng lại ở S2 và báo cáo số chương bị thiếu.

## Hợp nhất nhân vật và ghi lại các thay đổi về quy định

S4 dựa trên việc tóm tắt các chương đã trích xuất trong `characters.md` và `world.md` (chỉ dùng để chọn danh sách ứng viên cho kỹ năng trong `short-drama-develop`, quy định chính thức sẽ được thiết lập sau khi kịch bản hoàn thành bởi `short-drama-assets`):

### Hợp nhất tên nhân vật (`craft_default`)

Khi hợp nhất các tên nhân vật khác nhau, hãy kiểm tra vai trò trong kịch, phạm vi thông tin, vị trí quan hệ và chuỗi nhân quả; chỉ tạo một bản ghi, nếu không chắc chắn hãy tách ra và ghi vào `unresolved`, không dựa vào suy đoán chủ quan để hợp nhất:
- **Có thể hợp nhất (cần có bằng chứng gốc)**: Tên chính và tên thân mật ("Cố Hòa", "Cố Tiểu Hòa"), biệt danh được đề cập trong văn bản, các chức danh có tên rõ ràng ("đội trưởng Lý", "phóng viên Trần").
- **Không hợp nhất:** Chỉ dùng để chỉ ngoại hình hoặc danh tính tạm thời (ví dụ: "Nữ tử mặc đỏ", "Người hầu"), hoặc chỉ các chức danh chung chung không có tên (ví dụ: "Đội trưởng vệ sĩ", "Chủ nhân gia đình"), trong đó nhân vật có thể thay đổi theo thời gian.

### Ghi lại sự thay đổi nhân vật và bối cảnh qua các phần (`NVA-07`)

Khi thực hiện các bộ truyện dài, thay đổi bản đồ hoặc tiến trình theo từng mùa, không chỉ ghi lại các thiết lập ban đầu tĩnh, mà cần ghi rõ các **điểm thay đổi quan trọng** theo thứ tự chương:
- **Thay đổi nhân vật qua các giai đoạn:** Ghi lại số chương và trang lần đầu xuất hiện của nhân vật, cũng như các chương và trang cụ thể nơi nhân vật thay đổi quan điểm, tiết lộ thân phận, vượt qua giới hạn sức mạnh, hoặc phá vỡ/thành lập liên minh. Điều này giúp dễ dàng chọn lựa trạng thái của nhân vật phù hợp khi điều chỉnh theo từng mùa.
- **Phát triển thế giới và thiết lập:** Sắp xếp các quy tắc cốt lõi, hệ thống cấp bậc sức mạnh, bản đồ thế lực và các vật phẩm liên quan (ví dụ: "Vòng cổ + Linh hồn còn sót lại trong vòng cổ"), ghi rõ số chương và điểm nâng cấp quy tắc khi xuất hiện (ví dụ: chuyển đổi hệ thống sức mạnh trên bản đồ mới, hoặc quy tắc cũ không còn hiệu lực). Đối với những phần không rõ ràng trong nguyên tác, hãy ghi rõ "Nguyên tác không nêu rõ".
