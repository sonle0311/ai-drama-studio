# Danh mục kiểm tra nguyên tác và so sánh chi tiết

Để kiểm tra `Phát triển dự án/source-analysis/` (đường dẫn → `short-drama-novel-analyze`) và `dự án phát triển/phân tích so sánh.md` cũng như `nhập/so sánh/<REF-ID>/` (đường dẫn → `short-drama-breakdown`).

## 1. Kiểm tra chi tiết nguyên tác (đường dẫn → `short-drama-novel-analyze`)

- **Cấu trúc chỉ mục và phạm vi phân tách quyền (`NVA-01 · structural_invariant`, `NVA-03` · `structural_invariant`)**:
- Chỉ khi không phát hiện ra sự thiếu sót trong phân chia chương, số thứ tự mục lục, khoảng dòng không liên tục hoặc không khai báo phạm vi cục bộ nhưng vô tình bỏ sót các chương mục tiêu, thì mới xác định là có sự gián đoạn cấu trúc;
- **Phòng sai sót:** Các cảnh báo thường thấy trong văn bản trực tuyến về việc tác giả bỏ qua chương/số chương/tiểu luận không được coi là gián đoạn; Nếu tác giả chỉ định phạm vi chương được cấp phép (ví dụ: 50 chương hoặc cuốn đầu tiên) và làm rõ các chương được bao gồm, thì **không được áp dụng quy tắc "không cắt hoàn toàn" để loại trừ**. Kiểm tra xem `_index.json` có bị cắt các tiểu mục trong chương hay không.
- **Xác định phạm vi, tổng hợp và sử dụng nguồn gốc:**
  - Chỉ rõ tỷ lệ lấy mẫu và số chương thực tế, không vượt quá phạm vi đã xác định (`triage.md`), dự đoán các chương chưa đọc hoặc tạo ra `episode-candidates.jsonl` (`NVA-05 · reviewed_invariant`);
  - Phân tích dựa trên vai trò của cốt truyện, không sao chép nguyên bản một cách toàn bộ (`NVA-04 · reviewed_invariant`), đồng thời làm rõ những thay đổi về lựa chọn, sự khác biệt thông tin, lợi thế hoặc mối quan hệ (`NVA-06 · reviewed_invariant`);
  - Vị trí chương, số tiền, lời thoại và nhân vật đều được ghi rõ vị trí và số dòng trong bản gốc (`NVA-02 · reviewed_invariant`) và có thể kiểm tra lại, nếu bản gốc không ghi rõ thì đánh dấu "Không rõ ràng" để tránh hiểu sai (`NVA-07 · reviewed_invariant`);
  - Mô tả cách chuyển đổi âm thanh/hình ảnh theo ý muốn, kết hợp với các yếu tố tâm lý/bối cảnh (`NVA-09 · reviewed_invariant`), lựa chọn tập phim dựa trên tiến trình và kết thúc tập, thay vì cắt cứng theo số chương (`NVA-10 · reviewed_invariant`).
- **Các yếu tố không bị chặn:** Chi tiết về việc hợp nhất tên nhân vật, thứ tự ưu tiên của các điểm nhấn thuộc `craft_default` (cao nhất là `minor` / `note`); từ chương nào bắt đầu, và tuyến phụ nào được giữ lại, cùng với tổng số tập phim được thống nhất bởi nhà sáng tạo và `short-drama-develop` (`taste_option`); quy trình xem xét tài liệu không bị tắc nghẽn.

## 2. Phân tích và xác minh chi tiết (Đường dẫn → `short-drama-breakdown`)

- **Đăng ký, loại bỏ thông tin nhạy cảm và "phục hồi/tách biệt":**
  - Trước khi bắt đầu, đăng ký `REF-ID`, vị trí tài liệu, mục đích sử dụng và quyền truy cập, nếu không được phê duyệt, chỉ chạy kịch bản ngoại tuyến (`BRK-01 · reviewed_invariant`);
  - **Ngăn chặn sai sót (tài liệu riêng của người sáng tạo so với dự án chính/mở):** Người sáng tạo có thể ghi rõ tên phim tham khảo, số tập và nguồn trên `study` (không bị coi là vi phạm, chỉ cấm sao chép nguyên văn các câu thoại được bảo vệ bản quyền); nhưng không được phép trộn lẫn tài liệu sáng tạo của dự án chính và tài liệu công khai vào `BRK-02 · reviewed_invariant` (tên phim, nhân vật độc quyền, câu thoại nguyên vẹn hoặc đoạn độc đáo);
  - "Nhập/Phân tích/<REF-ID>/Phục hồi/" phải được tách biệt nghiêm ngặt với dự án chính, chỉ `owned` / `licensed` và kèm theo cơ sở khi mới có thể sao chép toàn bộ thành một dự án độc lập, không được phép trộn lẫn các tệp phục hồi tập phim vào thư mục tập phim của dự án chính (`BRK-11 · reviewed_invariant`).
- **Phạm vi, quy tắc có thể học và ranh giới trách nhiệm:**
  - Kết quả phân tích phải phân biệt giữa sự thật, phân tích tác dụng và những điểm mù, thống kê ghi rõ phạm vi mẫu, ngưỡng và nguồn trích dẫn (`BRK-03 · reviewed_invariant`); có thể tham khảo các phương pháp, ghi rõ số lượng câu chuyện độc lập, cách giải quyết vấn đề và điều kiện thất bại, một phương pháp duy nhất được coi là trường hợp đặc biệt (`BRK-04 · reviewed_invariant`);
  - Bảng so sánh độ dài phải làm rõ nguồn gốc của số liệu từ ước tính giấy hoặc đo thực tế (`measure`) (`BRK-06 · reviewed_invariant`), không sử dụng giá trị trung bình từ các đối tượng bên ngoài làm tiêu chí, (`BRK-07 · reviewed_invariant`), không thay đổi trực tiếp các tài liệu kỹ năng khác (`BRK-08 · reviewed_invariant`).
- **Kiểm tra phục hồi video:**
- Ưu tiên sử dụng kết quả đo thực tế, xác định điểm bắt đầu và kết thúc của đoạn hội thoại theo bản ghi, suy luận dựa trên các tiêu chí, không thêm thông tin không có trong bản gốc, không thay đổi tên nhân vật và sử dụng các thuật ngữ khác, nếu không khớp với kết quả đo thực tế, thì phải xử lý thủ công (`BRK-12 · reviewed_invariant`).
 - Kiểm tra và sửa các từ nhạy cảm/các lỗi phát âm, đảm bảo không có sai sót khi cắt cảnh. `[OS]`, Phần mở đầu `Nhân vật:` Hoàn thiện, các đoạn phim bị lỗi hoặc không phù hợp được đưa vào mục "Kiểm tra và đối chiếu" và xử lý các đoạn nối giữa các tập phim. `craft_default`, chỉ ghi lại những khác biệt `minor` / `note`Không kích hoạt riêng lẻ `REVISE`(Nếu file "Kịch bản.md" còn chứa các dấu hiệu bất hợp pháp hoặc vi phạm các quy tắc đã được xác định, thì...) `SCR-05 · structural_invariant` Hoặc `BRK-12 · reviewed_invariant` (Xác định phân loại).
