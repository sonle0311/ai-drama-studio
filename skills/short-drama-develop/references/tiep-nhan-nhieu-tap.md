# Nhập kịch bản có nhiều tập

Dùng quy trình này khi tác giả đã có một tệp kịch bản gồm nhiều tập. Công cụ đánh dấu ranh giới theo dòng và byte. Người viết đọc từng phần rồi quyết định nội dung dàn ý. Giữ nguyên bản thảo trong `Đầu vào/`, kể cả khoảng trắng và kiểu xuống dòng. Nếu thay bản thảo, lập lại chỉ mục trước khi tiếp tục.

## Đánh dấu và kiểm tra ranh giới

Mở terminal tại thư mục dự án. Đặt biến `SKILL_DIR` thành đường dẫn đến thư mục đã cài của `short-drama-develop`. Các ví dụ dưới đây dùng tên bản thảo `Toàn bộ kịch bản.txt`.

```sh
script="$SKILL_DIR/scripts/episode_intake.py"
source_file="Đầu vào/Toàn bộ kịch bản.txt"
dev="Phát triển dự án"
work="$dev/_work"
index="$work/chỉ mục tập.json"
outline="$dev/Dàn ý từng tập.jsonl"
mkdir -p "$work"
python3 "$script" index "$source_file" --source-ref "$source_file" --out "$index"
python3 "$script" verify "$index" "$source_file"
```

Các tiêu đề như `Tập 1`, `TẬP 02: Bến cũ`, `# EP 3` và `Episode 4` được nhận dạng. Bản thảo có thể bắt đầu ở tập bất kỳ hoặc nhảy số. Kiểm tra `unmapped_spans` để biết đoạn nào chưa thuộc tập nào. Đọc vài dòng quanh mỗi điểm cắt để phát hiện mục lục, lời mở đầu hay ghi chú đi lạc vào cuối tập trước.

Nếu cần tự chọn ranh giới, ghi một đối tượng JSON trên mỗi dòng, dùng khóa kỹ thuật `episode_id`, `line_start` và tùy chọn `line_end`. Đếm dòng từ 1. Khi bỏ `line_end`, công cụ dùng phần ngay trước tập sau làm điểm cuối.

```jsonl
{"episode_id":"EP005","line_start":12}
{"episode_id":"EP008","line_start":58}
```

```sh
python3 "$script" manual-index "$source_file" "$work/ranh giới.jsonl" --source-ref "$source_file" --out "$index"
python3 "$script" verify "$index" "$source_file"
```

## Viết dàn ý cho từng tập

`progress` trả về `completed`, `pending` và `next_batch`. Chọn quy mô từng đợt theo độ dài bản thảo và phần nội dung có thể đọc kỹ. Ví dụ dưới đây xử lý một tập mỗi lần. `slice` giữ nguyên byte của bản thảo trong phạm vi tập.

```sh
python3 "$script" progress "$index" "$source_file" "$outline" --batch-size 1
python3 "$script" slice "$index" "$source_file" EP001 --out "$work/EP001.txt"
```

Điền [mẫu dàn ý từng tập](<../assets/Dàn ý từng tập.jsonl>) theo phần vừa đọc. Mỗi dòng chứa một đối tượng JSON hoàn chỉnh. Ví dụ cho tệp `Phát triển dự án/_work/đợt mới.jsonl`:

```jsonl
{"mã_tập":"EP001","tiêu_đề":"Chuyến đò muộn","mục_tiêu":"Mai tìm người giữ chìa khóa bến.","mở_đầu":"Chiếc đò trống trôi khỏi cầu.","xung_đột":"Chủ bến sắp khóa cổng.","bước_ngoặt":"Mai nghe tiếng gọi từ khoang đò.","cao_trào":"Mai mở cổng để kéo người lên bờ.","kết_tập":"Người vừa được cứu đưa cô chiếc chìa khóa.","trạng_thái_bàn_giao":"Mai giữ chìa khóa, cổng bến vẫn mở.","gieo_và_gặt":[],"địa_điểm":["Bến đò"],"nhân_vật":["Mai","chủ bến"]}
```

Các trường từ `tiêu_đề` đến `trạng_thái_bàn_giao` là văn bản. Ba trường `gieo_và_gặt`, `địa_điểm` và `nhân_vật` là danh sách. Các dự án cũ có thể tiếp tục dùng `episode_id`, `title`, `goal`, `hook`, `conflict`, `turn`, `climax`, `ending_hook`, `handoff_state`, `setup_payoff`, `locations` và `characters`. Nếu cả hai tên của cùng một trường xuất hiện với hai giá trị khác nhau, công cụ báo tên trường để sửa và dừng trước khi ghi kết quả. Các trường mở rộng như `source_chapters` và mã trong chỉ mục được giữ nguyên.

## Kiểm tra và hợp nhất

```sh
batch="$work/đợt mới.jsonl"
candidate="$work/dàn ý sau hợp nhất.jsonl"
python3 "$script" check-map "$batch"
python3 "$script" merge "$index" "$source_file" "$batch" "$outline" --out "$candidate" --batch-size 1
python3 "$script" check-map "$candidate"
```

Kiểm tra kết quả trước khi chuyển tệp đã duyệt thành `Phát triển dự án/Dàn ý từng tập.jsonl`. Lệnh `merge` giữ các tập chưa được sửa và sắp xếp theo mã tập. `added` liệt kê tập mới, `updated` liệt kê tập thay đổi. Chạy lại cùng nội dung, kể cả khi đổi sang tên trường tương đương, sẽ giữ nguyên dàn ý hiện hành. Sau khi gián đoạn, chạy lại `progress` để biết tập nào còn thiếu. Khi chuyển thể từ tiểu thuyết đã có chỉ mục chương, truyền thêm `--novel-index` và đường dẫn chỉ mục cho `check-map` để đối chiếu nguồn.
