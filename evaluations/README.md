# Đánh giá

`examples/`: Cung cấp tài liệu để đọc; đây là quy trình kiểm tra toàn diện bằng cách đối chiếu bản gốc, đồng thời sử dụng đánh giá độc lập, không liên quan đến thể loại, để kiểm tra chất lượng kịch bản. Quy trình toàn diện cần trả lời:

> Nếu đưa một tác phẩm dài thực sự vào hệ thống này và đi qua toàn bộ quy trình theo tài liệu, nó có còn hoạt động không?

Ví dụ mẫu chỉ bao gồm các trường hợp đã được xác định. Các lỗi đã được sửa trong v0.4.2 liên quan đến các đầu vào mà ví dụ mẫu không bao gồm:

| Lỗi | Ví dụ mẫu không thể thấy |
|---|---|
| Ước tính thời gian: tính âm 0 giây | `[VO]` / `[OS]` xuất hiện 0 lần trong kịch bản 8 tập |
| Cấu trúc bản ghi âm không thể chứa âm thanh ngoài | Không có bản ghi âm nào |
| Tái tạo chỉ mục sẽ tự động tái lập số khối | Không có kịch bản nào được sửa đổi |

## Quản lý tài khoản

Đầu vào cố định: `Giao bạn quản lý tài khoản/reference-run/Đầu vào/Tiểu thuyết - Giao bạn quản lý tài khoản.txt`
(147,010 byte / 52,552 từ / 20 chương). Bản quyền thuộc sở hữu của chủ kho, mục đích sử dụng bị giới hạn cho mục đích đánh giá và ví dụ quy trình làm việc.

`reference-run/` duy trì cấu trúc kiểm tra hồi quy v0.4.2, tất cả các sản phẩm là `accepted`,
EP001 Ước tính thời gian: 86.2 giây / Mục tiêu: 90 giây. Đây là **tiêu chuẩn kiểm tra**, không phải mẫu.

| Giai đoạn | Quy mô |
|---|---|
| novel-analyze S0–S5 | 437 nút cốt truyện / 14 đơn vị cốt truyện / 24 lựa chọn tập |
| develop | Bản đồ tập (EP001–EP003); 13 bản ánh xạ chỉnh sửa với khoảng cách chính xác |
| write | EP001: 44 khối / 18 câu thoại / Bản ghi âm đầy đủ |
| assets · image-prompts | 2 nhân vật / 2 địa điểm / 2 vật dụng; 7 thông số kỹ thuật cho lời nhắc hình ảnh |
| storyboard · video-prompts | 20 cảnh / 20 khung hình quan trọng / 20 thông số kỹ thuật chuyển động / 2 thùng chứa / 2 bản nhạc |

Bảng ở trên đề cập đến ba thứ: 8 câu thoại, một bản ghi âm bao gồm tất cả 18 câu thoại, và một chỉ mục kịch bản với lịch sử sửa đổi thực tế.

`reference-run/RUN-LOG.md` ghi lại sự can thiệp thủ công và lỗi kiểm tra mà đã xảy ra trong lần chạy này. Trong lần chạy tiếp theo, hãy so sánh với nó để xác định xem đây là vấn đề cũ hay mới.

## Sản phẩm chạy mới

Các dự án, nội dung, phản hồi từ nhà cung cấp và trạng thái hoạt động sau này sẽ được lưu trữ bên ngoài kho, hoặc bị bỏ qua (`evaluations/local-runs/`).
Duy trì tiêu chuẩn kiểm tra hiện có; khi cần thêm các tiện ích công cộng, hãy trích xuất đầu vào nhỏ nhất và cho phép kiểm thử sử dụng nó.
Mô hình thử nghiệm chỉ giữ lại kết quả liên quan đến các dấu hiệu trong [Tóm tắt quan sát](model-behavior-probes.md) và phạm vi áp dụng.

## Tiêu chí chất lượng nội dung đa chủ đề

`content-quality-corpus.json` phiên bản 3 đã đóng băng 16 trường hợp tổng hợp, bao gồm 16 chủ đề khác nhau. Tất cả 12 trường hợp đã được sử dụng để sửa đổi hoặc xem xét kết quả đều thuộc về nhóm phát triển; các hướng dẫn, thang đo, gợi ý, ngưỡng và phương án sao chép đã bị đóng băng, và 4 trường hợp riêng biệt chỉ chạy một lần đã được tạo ra. Bốn trường hợp đối chứng âm bao gồm các câu hỏi thông thường không trực tiếp hướng dẫn mục tiêu đánh giá, để phát hiện liệu kỹ năng có tự động chuyển đổi các kỹ năng cụ thể thành mẫu chung hay không. Kết quả của trường hợp đối chứng sẽ bị loại bỏ ngay lập tức sau khi thực hiện các thay đổi đầu vào nêu trên; lần sau,
cần tạo một trường hợp mới chưa chạy, không thể lặp lại trên cùng một tập câu hỏi.

Người tham gia và cơ sở dữ liệu sử dụng cùng một mô hình sáng tạo, cùng một câu hỏi, cùng một mẫu sáng tạo trung tính và phiên trò chuyện riêng biệt. Bộ tạo không được chạy trực tiếp trong hai kho lưu trữ đầy đủ: mỗi lần gọi đều sử dụng một gốc tạm thời đã được làm sạch mà không có `.git` hoặc `evaluations/`, chỉ vật hóa gói `skills/short-drama-write/` được gán cho arm hiện tại, và gợi ý được nhập từ đầu vào tiêu chuẩn. Báo cáo phải ghi rõ
`workspace_policy: source-bundle-only`, và `workspace_bundle_sha256` tương đương với gói nguồn của arm hiện tại;
nếu không, hệ thống sẽ bị tắt. Điều này ngăn người tham gia xem các câu hỏi, thang đo hoặc báo cáo mới, trong khi cơ sở dữ liệu không thấy môi trường hỗn loạn.

Mỗi trường hợp, mỗi arm được tạo ra 3 lần sao chép độc lập, tất cả đều có trọng số tương đương, không sử dụng phương pháp "tốt nhất trong N" hoặc chỉ lặp lại các tác phẩm có điểm số kém. Mỗi
lần sao chép sau đó được Codex và Kimi đánh giá A/B ngẫu nhiên, tổng cộng 4 báo cáo; một vòng hoàn chỉnh bao gồm 96 tác phẩm sáng tạo và 192 báo cáo đánh giá. Kimi CLI không cung cấp công tắc riêng để đo lường nỗ lực suy luận, do đó, cấu hình và báo cáo phải ghi lại một cách trung thực như
`provider-default`, không gian giả mạo các tệp không thực sự được cung cấp cho nhà cung cấp.

Đánh giá cũng không được thực hiện trong kho lưu trữ đầy đủ hoặc thư mục chạy. Mỗi lần gọi đánh giá sử dụng một gốc tạm thời trống mà không có `.git` hoặc bất kỳ tệp nào, câu hỏi đầy đủ, tác phẩm A/B, thang đo và mẫu JSON cố định chỉ được nhập làm đầu vào gợi ý cho lần gọi này, không được vật hóa trong khu vực làm việc; báo cáo phải ghi rõ `workspace_policy: prompt-only`
Sử dụng bundle SHA cố định cho khu vực làm việc trống. Codex có thể đọc prompt từ stdin, Kimi sử dụng tham số `--prompt` không tương tác;
Cả hai đều không thể đưa prompt hoặc tệp đánh giá vào khu vực làm việc. Điều này ngăn chặn việc hệ thống đánh giá không thể khôi phục phiên bản từ manifest, tên tệp, báo cáo khác hoặc đầu ra trước đó. Báo cáo thiếu thông tin này, ngay cả khi có JSON và điểm số đầy đủ, cũng không thể được tích hợp chính thức.

[`content-quality-rubric.md`](content-quality-rubric.md) chỉ đánh giá kịch bản. `content_quality_gate.py` v5
Đầu tiên, tính trung bình trong môi trường replicate, sau đó chờ quá trình tổng hợp quyền, và cuối cùng tính trung bình trên toàn bộ dữ liệu (phát triển, giữ lại, và toàn bộ). Nó từ chối các replicate bị thiếu, trùng lặp, thêm vào hoặc chọn lọc. Hệ thống không tin tưởng vào manifest tự báo cáo chủ đề và phân chia, mà phải so sánh với cơ sở dữ liệu công khai, đồng thời liên kết với bản gốc, bộ kỹ năng, mẫu tạo/đánh giá, thang đo, cấu hình mô hình, bundle JSON của cơ sở dữ liệu, mỗi tác phẩm, báo cáo, và chứng từ. Nó cũng báo cáo về các bộ mô hình, vị trí A/B, chiều đo đánh giá và thay đổi cho từng trường hợp, đồng thời từ chối lặp lại câu hỏi hoặc tái sử dụng tác phẩm trên nhiều trường hợp/arm/replicate.

Các tác phẩm thực tế, chứng từ, báo cáo, từ vựng riêng và dấu xác thực đáng tin cậy được lưu trữ trong `.omx/`. Dấu xác thực trong manifest chỉ là bản sao đi kèm với bằng chứng; hệ thống yêu cầu nó phải khớp với dấu xác thực được lưu trữ bởi người quản lý khi hệ thống bị đóng băng, và không thể được tái tạo bằng script. Trong quá trình chạy, người quản lý phải cung cấp rõ ràng từ vựng và dấu xác thực mà họ kiểm soát:

```bash
python3 evaluations/content_quality_gate.py path/to/manifest.json
  --trusted-leakage-terms path/to/maintainer-terms.txt
  --trusted-seal path/to/maintainer-seal.json
```

Schema manifest v5, schema cơ sở dữ liệu v3, schema cấu hình v3 và schema chứng từ v2 không tương thích với định dạng cũ; đây là một thay đổi có chủ ý để đảm bảo tính toàn vẹn, không duy trì các nhánh tương thích. Việc sử dụng lịch sử không có thông tin này chỉ có thể được sử dụng như một hướng dẫn chẩn đoán, nhưng không thể được coi là bằng chứng chính thức.
Bộ kiểm tra này không dựa vào việc khẳng định rằng một câu cụ thể tồn tại trong tài liệu. Việc xác minh tính tổng quát của nội dung dựa trên các sản phẩm thực tế từ nhiều thể loại, kiểm thử độc lập, kiểm soát âm đạo và đánh giá mù. Kiểm thử đơn vị chỉ xác minh hành vi khi đối mặt với đầu vào tổng hợp, sửa đổi, sao chép, thiếu hoặc sử dụng lại dữ liệu và tạo ra dữ liệu giả.

## Trước mỗi lần phát hành

Kiểm tra kỹ các công cụ kiểm thử hiện có và quy trình hiện tại.

**Công cụ kiểm thử:** (kịch bản, chạy cùng với kiểm thử):

```bash
python3 -m unittest tests.test_workflow_evaluation
```

Sử dụng 9 kịch bản lịch sử được lưu trữ trong `tests/legacy/` (tài sản, prompt ảnh, kiểm tra, phân cảnh, container giao hàng, thời lượng chuyển động, nhạc, chỉ mục kịch bản, bản ghi âm)
và chỉ mục chương hiện tại, ước tính thời lượng kịch bản và kịch bản trạng thái dự án, để kiểm tra lại lần chạy đã ghi lại:
Kiểm tra xem chỉ mục chương có thể tái tạo từ nguyên tác hay không, số khối sau khi tái tạo chỉ mục kịch bản có giống nhau hay không, ước tính thời lượng kịch bản có ổn định hay không, và 21 sản phẩm vẫn còn `accepted`.
**Mục đích là xác minh "không có sự lùi bước", bất kể kịch bản được viết như thế nào.**

Bộ kiểm thử này không bao gồm bốn giai đoạn: `short-drama-breakdown` chỉ sử dụng khi so sánh với tập phim; `short-drama-produce` liên quan đến các dịch vụ bên ngoài, chứng nhận và xác nhận rõ ràng; `short-drama-edit` dựa vào các tài liệu truyền thông được tạo ra thực tế; và `short-drama-review` khởi tạo đánh giá riêng theo yêu cầu, đều không được thực hiện trong bộ kiểm thử này.

**Chạy quy trình làm việc chính:** (người hoặc Agent, chạy một lần cho bản nháp): Công cụ kiểm thử chạy kết quả đã ghi lại,
Bước này chạy quy trình thực tế. Tạo một dự án mới, chỉ cung cấp nguyên bản, và đi theo các kỹ năng SKILL.md đến
câu nhắc video trong EP001, và điền vào 5 tài liệu cần thiết theo hợp đồng hiện tại. `reference-run/` được sử dụng để kiểm tra lịch sử, không yêu cầu sản phẩm mới phải sử dụng định dạng hoặc văn bản cũ; tập trung ghi lại **bước nào cần can thiệp thủ công**, **người kiểm tra nào báo lỗi** và **các bước trong tài liệu có thể thực hiện hay không**.

**Trước khi chạy, hãy cố định bộ công cụ trong một lần nộp.** Việc chạy thực tế có thể mất vài giờ, và các tệp kỹ năng không được thay đổi:

```bash
git rev-parse HEAD # Ghi lại, viết vào báo cáo thực tế
git worktree add /tmp/eval-run <commit> # Chạy trên bản sao cố định này, không sử dụng workspace đang chỉnh sửa
```

Liên kết báo cáo thực tế với commit này; trong quá trình này, không thay đổi bộ công cụ, đảm bảo rằng mọi vấn đề đều có thể được gán cho cùng một phiên bản tài liệu và kịch bản.

Điều quan trọng là phải tránh: Lỗi nghiêm trọng nhất trong lần kiểm tra trước là phương pháp tái tạo được viết trong `SKILL.md` không khớp với hành vi thực tế của kịch bản,
Trong đó, tất cả các thử nghiệm đều thành công. Các vấn đề phát hiện được sẽ được xử lý theo định dạng "Lịch sử cập nhật" (`CONTRIBUTING.md`): sửa lỗi trước khi phát hành và ghi lại theo danh mục.

`CHANGELOG.md`: Các lỗi không thể sửa sẽ được báo cáo.

`Giao bạn quản lý tài khoản`: Phần này chỉ tập trung vào việc kiểm tra xem quy trình làm việc chính có diễn ra suôn sẻ hay không; nội dung A/B sử dụng dữ liệu độc lập theo chủ đề, không sử dụng kết quả chạy lại để chứng minh chất lượng kịch bản.
