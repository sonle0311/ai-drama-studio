# Giữ nhân vật nhất quán qua nhiều cú máy và nhiều tập

Một bảng nhân vật ba góc giúp nhận ra An dù nhìn chính diện, từ bên hay từ sau lưng. Nó chưa cho biết tay nào đang cầm vé, tay áo đã ướt chưa hoặc An đứng ở phía nào của cửa. Khi cảnh chuyển từ toàn sang cận, ba chi tiết đó quyết định người xem có tin đây vẫn là cùng một hành động hay không.

## Ghi phần cố định và phần thay đổi

Trong `Tập phim/EP001/Thiết kế hình ảnh.md`, lập hồ sơ riêng cho nhân vật, tạo hình, bối cảnh và đạo cụ. Ở hồ sơ nhân vật, ghi những dấu nhận diện còn thấy khi đổi đồ, như hàng lông mày, dáng vai hoặc vết chai. Ở mục tạo hình, ghi chiếc áo của buổi sáng, vạt áo bị mưa làm sẫm từ lúc nào và trong những cú nào còn ướt. Một bộ áo mới vẫn thuộc cùng nhân vật.

Khi một chi tiết phải xuất hiện y hệt qua một nhóm cú, dùng trường `Khóa liên tục` và một cụm từ ngắn bằng ngôn ngữ của prompt. Cụm từ chỉ cần mô tả phần phải giữ. Nếu diễn viên cần buông tay ở giữa cú, để động tác đó trong phân cảnh. Khi đọc kịch bản, đánh dấu mục sắp dùng là mới, được tái sử dụng, có trạng thái mới hay còn chờ tác giả quyết định. [Hướng dẫn hồ sơ thiết kế](../skills/short-drama-assets/SKILL.md)

## Biết ảnh nào sẽ thực sự được gửi

| Mã gặp trong tài liệu | Dùng để làm gì |
|---|---|
| `IMG-AN-TAY` | Mục trong `Prompt ảnh.md` mô tả ảnh bàn tay cần tạo. |
| `PLAN-TAY` | Vị trí chờ người dùng gắn ảnh đã định khi thao tác ở công cụ ngoài. |
| `REF-TAY` | Một ảnh đã nằm trong dự án. Đối chiếu đường dẫn, thứ tự và phạm vi ảnh được phép chi phối trước khi gửi. |

Ví dụ, ảnh bàn tay chỉ giữ vị trí vết chai. Hướng sáng của ảnh gốc có thể khác với cảnh ở bến phà. Khai báo rõ điều này để không đưa sai ánh sáng sang cú mới.

```markdown
- Ảnh tham chiếu đầu vào: REF-TAY (Thứ tự: 1) · Đầu vào/ban-tay.png[Bàn tay An] (Vai trò: Ngoại hình; Chi phối: vết chai trên ngón cái; Không được chi phối: hướng sáng, tư thế).
```

Nếu ảnh chưa có trên máy, ghi rằng còn chờ ảnh hoặc giữ `PLAN-*` cho việc gắn ngoài. Chỉ chọn tạo video từ văn bản khi đó là ý định của người làm phim. [Các vai trò của ảnh tham chiếu](../skills/short-drama/references/vai-tro-anh-tham-chieu.md)

## Đối chiếu hai đầu của từng cú

1. Trong `Phân cảnh.md`, ghi `Điểm đầu`, `Hành động` và `Điểm cuối`. Nếu cú trước kết khi An cầm vé bằng tay phải, xác định cú sau mở ở đâu và vào lúc nào. Chuyển sang tay trái cần một động tác hoặc một bước nhảy thời gian có chủ đích.
2. Viết `### Prompt khung đầu` từ những gì thấy đúng ở đầu cú. Tấm vé đang áp vào mặt bàn thì chưa thể đồng thời được soi qua đèn. Chỉ thêm `### Prompt khung cuối` khi hình kết cần cố định.
3. Điền `Thiết kế xuất hiện` bằng các hồ sơ thật sự lọt vào khung. Nếu thấy áo có khóa liên tục, mang nguyên cụm từ cố định vào prompt. Nếu cận mắt và áo nằm ngoài khung, chỉ mô tả phần mặt đang thấy.
4. Khi viết `Prompt video.md`, dùng mã `MOTION-*` cùng số với cú máy và giữ các trạng thái đầu/cuối vừa chốt. Sau khi có ảnh hoặc clip, đặt hai cú kề nhau để kiểm tra mặt, trang phục, tay cầm, hướng nhìn, phía máy và ánh sáng.

Người viết có thể tự đối chiếu trước. Một lượt thẩm định độc lập ghi nhận cả tài liệu nguồn, đầu ra phát sinh và vị trí bị lệch. Khi phát hiện lỗi, sửa tại công đoạn tạo ra nó rồi xem lại các cú phụ thuộc. [Quy trình phim tranh](quy-trinh-truyen-tranh-dong.md) · [Mẫu prompt ảnh nhân vật](prompt-tao-hinh-nhieu-goc.md)
