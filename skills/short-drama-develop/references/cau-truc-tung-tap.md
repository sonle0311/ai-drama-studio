# Cấu trúc tập, nút thắt và thiết kế nhịp điệu cho kịch bản ngắn

Sử dụng tài liệu này khi lập dàn ý cho các tập phim liên tục (`Dàn ý từng tập.jsonl`), phân chia nhịp điệu cho từng tập, thiết kế các nút thắt và kết thúc tập, hoặc xác định mục tiêu nhịp điệu của dự án. Thông tin về cốt truyện, động cơ xung đột và phát triển nhân vật có trong [Cốt truyện và phát triển nhân vật](phat-trien-truyen-va-nhan-vat.md); quy tắc phân cấp và bảng quy tắc `STY-*` có trong [Trách nhiệm và quy tắc trong giai đoạn phát triển](trach-nhiem-va-quy-tac.md).

## 1. Cấu trúc tập và bản ghi trạng thái ngắn gọn (`Dàn ý từng tập.jsonl`)

Mỗi tập phải thể hiện rõ kết quả của tập trước, đồng thời đẩy câu chuyện chính của toàn bộ phim một bước tiến:

```text
Tình huống mở đầu rõ ràng (tiếp nối từ tập trước)
→ Khủng hoảng xuất hiện buộc nhân vật hành động để đạt được mục tiêu của tập → Nhân vật tấn công và đối phương phản công, dẫn đến hậu quả
→ Kết quả của tập đạt được → Quyết định, tình huống hoặc nghi ngờ mới được đưa ra cho tập tiếp theo → Kết thúc tập rõ ràng
```

`Dàn ý từng tập.jsonl` Đặt mục tiêu là **bản ghi trạng thái ngắn gọn cho dự án nhiều tập**, (tập ngắn hoặc truyện ngắn trực tiếp được ghi trong `Đề cương sáng tác.md`). Mỗi tập chỉ có một bản ghi đơn giản, chỉ lưu giữ các yếu tố cốt lõi và chuyển giao cho tập tiếp theo (`trạng_thái_bàn_giao`), không lặp lại thông tin từ tập trước, không đưa ra toàn bộ bảng phát triển nhân vật, và không tự khoe khoang:

- **Các trường đơn giản chính:** `episode_id`, `title`, `goal` (mục tiêu cụ thể mà nhân vật chính muốn đạt được), `hook` (mồi câu mở đầu), `conflict` (hậu quả và khả năng phản công của đối phương), `turn` (hành động cụ thể để thay đổi tình hình), `climax` (điểm cao trào và kết quả đạt được của tập), `kết_tập` (mồi câu hoặc kết thúc tập), `trạng_thái_bàn_giao` (thực tế tại điểm mở đầu của tập tiếp theo: thông tin, quyền lực, mối quan hệ, vị trí vật lý và hành động chưa hoàn thành), `gieo_và_gặt` (số hiệu và giải thích cho các yếu tố được gieo hoặc thu hồi trong tập này, đáp ứng `STY-05`), `locations`, `characters`.
- Thông tin đặc biệt như thời lượng tập mở đầu hoặc tiến độ tiết lộ ý tưởng lớn, chỉ thêm vào khi cần thiết, không thêm khi không cần.

## 2. Điểm nhập cảnh và mồi câu mở đầu

### 2.1 Xác định điểm nhập cảnh cho tập mở đầu (`craft_default`)

Ưu tiên chọn thời điểm đáp ứng nhiều điều kiện sau: Khủng hoảng đã đạt đến đỉnh điểm; Nhân vật chính sắp sử dụng kỹ năng để gây ra tai họa; Chỉ cần nhìn vào hành động, vật thể và đối thoại có thể suy luận ra nguyên nhân; Tập 1 có thể kết thúc một trận chiến rõ ràng; Trước đó là những sự kiện không liên quan, hoặc sẽ bỏ sót các quyết định quan trọng.
- Sử dụng mở đầu đã được thiết lập trong nguyên tác trực tiếp; nếu không chắc chắn, hãy chọn một trong ba phương pháp (sửa chữa mối quan hệ và xung đột bằng cách sắp xếp lại cảnh, như được đề cập trong [Sửa đổi và sắp xếp lại](nghe-chuyen-the.md#cần-ghi-lại-các-thay-đổi)):
    - **Mở đầu theo trình tự thời gian**: Có thể thiết lập các mâu thuẫn và mối quan hệ một cách rõ ràng theo trình tự của các sự kiện;
    - **Mở đầu trực tiếp**: Vào thẳng từ điểm xung đột hoặc điểm hấp dẫn nhất, đồng thời làm nổi bật nhân vật, tình huống và mục tiêu;
    - **Mở đầu bằng cảnh cắt**: Trước tiên cắt cảnh, sau đó sử dụng cao trào trong đoạn văn, hoặc tiết lộ một khoảnh khắc trước đó, sau đó quay lại nguồn gốc, đảm bảo sự gắn kết giữa các nhân vật, vật dụng hoặc địa điểm; trong phần giữa, một đoạn hồi tưởng ngắn (thường chỉ vài giây) khi khán giả đặt câu hỏi "Tại sao" thường hiệu quả hơn việc mở rộng dài dòng ở đầu phim.

### 2.2 Các phương pháp mở đầu

Phương pháp mở đầu phải phù hợp với tính chất của chủ đề (xem [Mở đầu đa dạng và ngữ pháp giữ dấu](the-loai-va-diem-thu-hut.md)) và dẫn trực tiếp đến điểm chính của tập, đồng thời cho phép các tập liền kề sử dụng các phương pháp tương tự dọc theo cùng một chuỗi khủng hoảng, không phải thay đổi lịch diễn một cách máy móc:

- **Phương pháp hành động** (hành động dẫn đến thảm họa), **Phương pháp hậu quả** (hậu quả của tập trước), **Phương pháp va chạm** (mâu thuẫn giữa lời nói và bằng chứng), **Phương pháp biến hóa** (nhân vật thay đổi), **Phương pháp lựa chọn** (lựa chọn giữa hai), **Phương pháp hé lộ** (khán giả nhìn thấy chi tiết gây sốc).

Tính chất của mở đầu, hình thức của phương pháp, số lượng tập và vị trí của cao trào phải tuân theo thể loại đã chọn bởi người sáng tạo (`taste_option`).
## 3. Phơi bày, đảo ngược, thực hiện và kết thúc bằng một cú lật

### 3.1 Nhận diện bốn loại hành động kịch tính dễ gây nhầm lẫn

- **Phơi bày bí mật:** Bày tỏ ra những bí mật đã tồn tại (không phải là đảo ngược tình huống khi chỉ đơn thuần tiết lộ bí mật mà không khiến ai thay đổi ý định);
- **Đảo ngược tình hình:** Sự thật được phơi bày khiến các kế hoạch, lý do hoặc vị thế ban đầu trở nên vô dụng;
- **Thực hiện cảm xúc và điểm nhấn:** Những điều khán giả mong đợi như trừng phạt, ngọt ngào, đáng sợ hoặc ấm áp trở thành kết quả cụ thể;
- **Kết thúc bằng một cú lật:** Tạo ra những quyết định mới, nguy hiểm hoặc câu hỏi chết người để thúc đẩy diễn biến (không phải là cắt bớt một câu nói một cách tùy tiện để tạo hiệu ứng đen tối);

Ví dụ: "Tìm kiếm tiền từ việc phá dỡ nhà cũ của mẹ": Việc tiết lộ thông tin về dòng tiền ngân hàng trước mặt được mẹ kế coi thường và không gây ra bất kỳ thay đổi nào, đây chỉ là **phơi bày bí mật**. Thay vào đó, khi mẹ kế tuyên bố trên hội đồng tộc, sau đó công khai trình bày dòng tiền để chứng minh rằng bà đã trả tiền cho con trai mình, khiến các trưởng lão thay đổi thái độ và ép buộc mẹ kế, mới tạo ra **đảo ngược tình hình**. Sự im lặng của bố, sự xuất hiện của các trưởng lão với hợp đồng và hộp gỗ của mẹ, cùng với việc phơi bày nội dung bên trong (thực hiện **điểm nhấn**). Khi mở hộp gỗ, mọi người thấy bên trong trống rỗng, chỉ còn một thông báo từ cửa hàng cầm đồ về việc đền bù thiệt hại do lò nung bị phá hủy, đồng thời tạo ra một **cú lật** bằng cách tung ra thông tin này.

### 3.2 Phơi bày năm loại và sáu loại kết quả đảo ngược (`STY-09 · reviewed_invariant`)
**Phơi bày bí mật quan trọng:** Có đủ bằng chứng (ví dụ: đã đề cập đến chi tiết về việc đóng sách trước, sau đó nhận thấy lỗ kim khóa đảo ngược, biết rằng trang trung gian bị loại bỏ) từ phần trước? Ai đã tiếp cận sự thật? Tại sao lại tìm ra bằng chứng ngay lúc này? Bằng chứng này đã bác bỏ lý do cũ nào? Ai không còn có thể thực hiện kế hoạch ban đầu?

**Sự đảo ngược nhân quả (`STY-09`):** Việc phơi bày và đảo ngược phải xuất phát từ những sự thật đã được đề cập trước đó, đồng thời phải đưa ra một trong các kết quả sau: lật đổ kế hoạch ban đầu, thay đổi nhận thức cũ, đảo ngược mối quan hệ hoặc buộc đưa ra quyết định khó khăn. 6 cách tiếp cận khả thi:

1. **"Thắng" bằng cách khai thác quy tắc:** (Đưa ra bằng chứng để buộc đối phương phải rút lui, đối phương phản ứng bằng cách "rò rỉ thông tin nội bộ" để tuân thủ quy tắc);
2. **Tìm ra sự thật "đau đớn" bằng bằng chứng:** (Tìm ra sai phạm của người điều khiển, nhưng chữ ký trên giấy tờ lại chỉ ra rằng người cha đã mất là người chịu trách nhiệm);
3. **Người được bảo vệ không thừa nhận:** (Người thầy đang che chở không muốn chịu trách nhiệm, đứng lên phản đối công khai);
4. **"Chiêu" bằng cách khai thác lỗ hổng:** (Bỏ cuộc để tránh bị cáo buộc đạo văn, đối phương quay lại quay video sai vị trí sau đó);
5. **"Đòi nợ" ngay sau khi giúp đỡ:** (Nhờ người thân đứng ra bảo vệ, người thân phản ứng bằng cách quay video về việc chuyển nhượng nhà);
6. **"Lật ngược tình thế" bằng cách khai thác lỗ hổng quy tắc:** (Đối phương khóa cửa, nhân vật chính đưa ra bằng chứng cũ để bác bỏ và giải quyết vụ hôn nhân).
### 3.3 Tạo tiền đề và điểm nhấn với thẻ trả phí (`craft_default`)

- **"Đưa ra kết quả trước, sau đó tạo điểm nhấn"**: Trong các tập truyện liên tục, trước khi tạo điểm nhấn để tiếp tục, cần đảm bảo rằng tập hiện tại đã đạt được một kết quả rõ ràng (ví dụ: cứu ai, giành lại lợi thế, phá vỡ mối quan hệ), sau đó từ kết quả này, tạo ra một "điểm nhấn" cho tập tiếp theo – "gây khó khăn cho ai, lộ ra điểm yếu của ai, tạo ra một khoản nợ mới" (Các bộ phim tình cảm có thể kết thúc một cách nhẹ nhàng khi đạt đến đỉnh điểm cảm xúc).
- **Thẻ trả phí (chỉ khi nhà sáng tạo chỉ định)**: Việc thiết lập thẻ trả phí và tập nào sẽ có thẻ, đều do nhà sáng tạo quyết định (nếu cần tham khảo, thường là tập 8-16 hoặc 25-30, tùy thuộc vào nội dung). Thẻ trả phí cần đảm bảo ba yếu tố: trước tiên, tập hiện tại phải đạt được một kết quả rõ ràng, sau đó chia nhỏ "cú sốc" lớn cho tập tiếp theo và đặt nó ở thời điểm trước khi tiết lộ (có thể là lời thoại hoặc hình ảnh); sự chú trọng phải tập trung vào những nhân vật và cược mà khán giả đã quen thuộc (`STY-09`); mỗi tập đều cần có một kết quả rõ ràng để tránh khiến khán giả bỏ cuộc.

## 4. Nhịp điệu và sự "thực tế" của câu chuyện

- **"Một cú sốc dẫn đến một phản ứng"**: Nguyên nhân (bắt đầu từ điều gì) → Mong muốn của nhân vật → Phản ứng ngay lập tức (lợi thế và phản công của đối phương) → Hành động/bằng chứng/lời thoại rõ ràng → Thay đổi tình huống (so sánh với cú sốc trước, `STY-03`) → Tạo cảm giác cấp bách để dẫn đến cú sốc tiếp theo.
- **"Vì vậy / Nhưng"**: Cần đảm bảo rằng câu chuyện có thể được diễn giải một cách trôi chảy bằng cách sử dụng các cụm từ như "Vì A → **Vì vậy** thực hiện B → **Nhưng** bị phản công C → **Vì vậy** phải trả giá và thay đổi chiến thuật D"; nếu chỉ sử dụng từ "và" một cách đơn thuần, cần bổ sung các lựa chọn, phản công hoặc hậu quả còn thiếu.
- **"Viết về những hành động cụ thể, đừng viết những tóm tắt chung" (`craft_default`)**:
| Tóm tắt tổng quan (không đạt) | Đoạn hành động có thể thấy (đạt) |
|---|---|
| Anh ta không còn cố gắng biện minh, mà dựa vào uy tín để đảm bảo | Người đòi nợ công khai đòi nợ, anh ta không còn cầu xin, mà đặt giấy tờ quyền sở hữu nhà lên bàn |
| Dân làng dần thay đổi quan điểm dựa trên bằng chứng | Người làng trước đó đã la hét báo cảnh sát, nhưng khi nhìn thấy chữ ký thế chấp trên giấy tờ quyền sở hữu nhà, anh ta đã thu tay lại |
| Các thành viên trong gia đình cùng đưa ra một ý kiến | Anh trai đã đến chặn tại cổng nhà và ép ký giấy thế chấp |

- **Sự tương tác giữa tình huống bên ngoài và cảm xúc của nhân vật (`craft_default`)**:
  - **Căng thẳng cao, nội tâm ổn định (cả hai cao)**: Đối đầu công khai để giải quyết mâu thuẫn;
  - **Căng thẳng cao, nội tâm ổn định (bên ngoài cao, bên trong thấp)**: Thu hẹp phạm vi, bắt giữ và phản công;
  - **Căng thẳng thấp, nội tâm căng thẳng (bên ngoài thấp, bên trong cao)**: Cô đơn trước khi chiến tranh hoặc những rung động sau khi sự thật được phơi bày;
  - **Căng thẳng thấp, nội tâm ổn định (cả hai thấp)**: Chuyển đổi nhanh chóng, tạo ra một tình huống bất thường.

## 5. Cấu trúc và điều chỉnh toàn bộ tập phim

- **Tăng cường độ tập phim (không làm mất đi các tập phim)**: ① Phương pháp cũ vẫn hiệu quả nhưng gây ra rủi ro → ② Đối phương hiểu rõ và phản ứng, sau đó sử dụng phương pháp cũ để tấn công những người quan trọng → ③ Đặt vấn đề về chi phí lên bàn cờ và phải đưa ra lựa chọn → ④ Hoàn toàn giải quyết hoặc thay đổi hướng. Sau khi hoàn thành mỗi tập, hãy hỏi: "Nếu bỏ tập này, thì bước tiến tiếp theo trong toàn bộ tập phim sẽ bị ảnh hưởng như thế nào?"
- **Xác định rõ ràng các chuyển giao trên trường quay (`trạng_thái_bàn_giao`), tránh sử dụng các thuật ngữ chung chung**: Thay vì viết "Hai bên căng thẳng, tình hình leo thang", hãy viết "Lê Cường trao chìa khóa cửa và tủ đựng đồ lạnh cho Tống Minh, che giấu sự thật về việc Tống Minh thay thế người làm; Tống Minh đã định sẵn thời gian vào lúc 8 giờ sáng để nhân viên kiểm kê". Nếu có sự khác biệt, cần điều chỉnh hoặc bổ sung thông tin để đảm bảo tính nhất quán.
- **Điều chỉnh, tóm tắt và sắp xếp lại, đồng thời ngăn chặn việc lặp lại**:
  - *Cần bổ sung*: Điền vào những quyết định quan trọng bị bỏ qua, cách lấy được bằng chứng, chi phí và phản ứng của các bên liên quan (không được thêm thông tin sai lệch);
  - *Cần loại bỏ*: Lặp lại thông tin đã biết của khán giả, tình huống tương tự lặp lại mà không có sự thay đổi, các cảnh chuyển trường đơn giản mà không có quyết định;
  - *Kiểm tra trước khi sắp xếp lại*: Kiểm tra xem có sử dụng thông tin chưa có trong tay hay không, xem ai là nguyên nhân gây ra sự cố, xem những yếu tố nào được tiết lộ trước, xem vị trí của nhân vật bị thương có thể làm gián đoạn kịch bản hay không, xem khán giả biết thông tin trước và điều này có ảnh hưởng đến sự hồi hộp hay không. Sau khi sắp xếp lại, hãy đảm bảo tính nhất quán của `gieo_và_gặt` và `trạng_thái_bàn_giao`;
  - *Ngăn chặn lặp lại*: Không dàn dựng theo "một tập phim để trừng phạt, một tập phim để loại bỏ, một tập phim để gây hiểu lầm", mà dựa vào phản ứng của đối phương và mức độ tăng của chi phí.
- **Ước tính số lượng cảnh và độ dài tập phim (`craft_default`)**: Chỉ khi dự án đã hoàn thành, hãy ước tính số lượng cảnh và thời lượng của các tập phim còn lại dựa trên số lượng từ và giây trung bình của dự án này (không áp dụng số liệu của các dự án khác), tập trung vào việc tăng gấp đôi và xử lý trong giai đoạn phác thảo, không bị ràng buộc.

## 6. Tiêu chuẩn tham khảo về nhịp độ
Trong giai đoạn này, chúng ta sẽ đề xuất bản nháp sơ bộ về nhịp điệu theo hình thức sản xuất dự án (ghi vào báo cáo dự án, trạng thái `proposed`). Sau khi nhà sáng tạo xác nhận hoặc chỉnh sửa thủ công, thông tin sẽ được ghi vào `short-drama` (trạng thái `short-drama.json#/creator_authority/rhythm_profile`, `accepted`, `craft_default`). Nếu không có cài đặt hoặc xác nhận, chúng ta sẽ không kiểm tra.

| Chỉ số nhịp điệu (tên phím cấu hình) | Giải thích | Điểm khởi đầu tham khảo cho kịch bản ngắn (AI, người đóng) | Điểm khởi đầu tham khảo cho kịch bản hoạt hình |
| Hình thức sản xuất (`form`) | Hỗ trợ các hình thức: `ai_live_action`, `motion_comic`, `Phim người đóng`, `Truyện tranh động 2D`, `Hoạt hình 3D cách điệu`, `Tranh thủy mặc`, "Q phiên bản", `Hoạt hình Á Đông`...; Hỗ trợ chỉ điền các mục đã xác nhận theo yêu cầu | `ai_live_action` | `motion_comic` |
| Thời điểm xuất hiện của "hook" đầu tiên (`first_hook_seconds`) | Hook đầu tiên xuất hiện vào giây thứ mấy? | 5 | 5 |
| Khoảng thời gian lớn nhất giữa các điểm nhấn cảm xúc (`beat_interval_seconds_max`) | Khoảng thời gian dài nhất giữa hai lần đối thoại, hành động quan trọng hoặc tiết lộ thông tin mới | 30 | 30 |
| Số lượng lần đảo ngược tình huống đối đầu ít nhất trong một tập (`opposed_reversals_per_episode_min`) | Ít nhất phải có một vài tình huống đối đầu cụ thể giữa các nhân vật | 1 | 1 |
| Kết thúc tập phim ở đỉnh điểm (`end_on_peak`) | Ngắt đoạn ngay tại điểm cao trào hoặc điểm hồi hộp, không kéo dài thêm để kết thúc một cách nhẹ nhàng | `true` | `true` |
| Xem lại tập đầu từ cảnh cuối của tập trước (`reprise_previous_last_beat`) | Xem tập tiếp theo, bắt đầu bằng cách nối lại cảnh cuối của tập trước | `true` | `false` (Tự động nối tập trên ứng dụng) |
| Giới hạn tỷ lệ phần trăm của phần bình luận (`vo_share_max`) | `[VO]` Giới hạn tỷ lệ số lượng từ trong bản ghi âm toàn bộ (sau khi loại bỏ khoảng trắng và dấu ngoặc, giữ lại dấu câu);`[OS]` (Chỉ tính vào mẫu, không tính vào tử) | 0.3 (cần kiểm tra thực nghiệm) | 0.3 (cần kiểm tra thực nghiệm) |
| Độ dài trung bình của khung hình (`target_avg_shot_seconds`) | Giá trị tham khảo thời lượng khung hình trung bình (giây) | 2.5 | 2.6 |
| Giới hạn tỷ lệ khung hình cận cảnh, đặc biệt (`close_shot_share_min`) | Giới hạn tỷ lệ khung hình cận cảnh, đặc biệt, siêu cận cảnh và cận cảnh chi tiết so với tổng số khung hình | 0.45 | 0.45 |
| Số tập cuối cùng để đạt được điểm cao nhất (`first_major_payoff_by_episode`) | Tập phim nào là tập đầu tiên đạt được điểm cao nhất trong toàn bộ phim | 1 | 1 |

Các đoạn phim tĩnh, đoạn phim giải thích hoặc các đoạn phim có nội dung gốc có thể được thử nghiệm trước bằng kỹ năng `short-drama-breakdown` và so sánh với kịch bản, sau đó xác định điểm bắt đầu; đoạn phim giải thích có thể sử dụng `vo_share_max`, đoạn phim về cuộc sống đời thường có thể điều chỉnh khoảng thời gian giữa các cảnh và thời lượng của từng cảnh. So sánh hai yếu tố sau:

- **Thời lượng ngắn nhất của đoạn phim:** Nếu `target_avg_shot_seconds` ngắn hơn thời lượng ngắn nhất của một cảnh trong mô hình mục tiêu (ví dụ, trung bình 2,5 giây trong khi mô hình ngắn nhất là 4 giây), hãy ghi rõ trong báo cáo phương án "sử dụng nhiều cảnh" hoặc điều chỉnh thời lượng trung bình của cảnh để nhà sáng tạo quyết định.
- **Tốc độ đọc và nhịp diễn.** Đo thử một đoạn thoại trong đúng ngôn ngữ của phim. Điền tốc độ đã đo vào `format.pacing` và ước lượng riêng các đoạn hành động. Đọc lại toàn cảnh để điều chỉnh khoảng dừng.
- **Cách xử lý `end_on_peak: true`:** Khi có một cảnh đạt được kết quả trong tập phim hiện tại và đồng thời tạo ra một vấn đề mới cho tập phim tiếp theo, hãy cắt cảnh đó (nếu điểm cao nhất và vấn đề mới là hai sự kiện riêng biệt, hãy thực hiện chúng cùng lúc), ghi lại cảnh quay một cách chân thực (`trạng_thái_bàn_giao`).
## 7. Ví dụ về tổng hợp (Bản phác thảo tập phim "Nhà bếp chung")

Dựa trên kịch bản "[Khu vực cốt truyện và phát triển nhân vật](phat-trien-truyen-va-nhan-vat.md#6-ví-dụ-tổng-hợp-bếp-chung)":

- **Mở đầu và mục tiêu:** Ziman cầm bản sao phiếu giao hàng của Ye Cheng, được ký vào lúc 3 giờ sáng, cùng với bảng danh sách nhân viên ban đầu, và đứng trước hàng chục người bán hàng để buộc Liang phải thừa nhận; Ye Cheng muốn giữ bình tĩnh đám đông, không gây sự chú ý của nhân viên bảo vệ tuần tra bên ngoài.
- **Cao trào và bước ngoặt:** Ye Cheng cố gắng giải quyết bằng cách sao chép lại bảng danh sách nhân viên → Ziman phát hiện ra bản gốc và tố cáo hành vi gian lận → Ye Cheng cố gắng phủ nhận việc sửa đổi bảng danh sách, nhưng vẫn giữ im lặng về việc Li đóng vai trò "lấy vị trí bất chính" → Dân đám đông bắt đầu nghi ngờ Li, và ông ta công khai bảo vệ Ye Cheng, cho rằng ông đến muộn vì phải chăm sóc con, và phản đối Ye Cheng vì đã vi phạm quy định và bị phạt tiền → Cuộc tranh cãi từ "cạnh tranh vị trí" chuyển sang "Ye Cheng sửa bảng danh sách, gây ra tình trạng đình công cho tất cả mọi người".
- **Kết thúc tập phim và bí ẩn:** Sự thật về phiếu giao hàng được tiết lộ trong nhóm bán hàng, Ye Cheng phải đối mặt với hậu quả của việc bảo vệ đồng nghiệp và hành vi không trung thực; Cô công khai trao chìa khóa cửa và bảng danh sách nhân viên cho Ziman để xoa dịu đám đông, Ziman hứa sẽ cho nhân viên bảo vệ vào kiểm tra vào lúc 8 giờ sáng, nhưng không biết rằng có một bản ghi đầy đủ về việc thay thế bất hợp pháp trong tủ lạnh (bao gồm cả ba lần trước đó của Ziman vào mùa đông năm ngoái) đang ẩn mình trong đó, Ye Cheng phải lấy nó đi trước 8 giờ sáng.
- **Phân tích nguyên nhân:** Cách viết "cô lập, tranh cãi, kiểm tra sớm của ban quản lý, căng thẳng của Lý Thường" so với cách viết "do sự cố liên quan đến việc đánh cắp tiền → vì vậy ban quản lý yêu cầu đóng tài khoản vào sáng sớm → nhưng nếu bán hàng không giao tài khoản sẽ bị loại bỏ → vì vậy cô giữ mọi người ổn định, giữ bí mật tài khoản và đặt thời hạn lấy tài khoản trước 8 giờ sáng".
