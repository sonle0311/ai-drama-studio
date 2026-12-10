# Thể hiện Kịch bản Quay được (Từ Kịch bản → Prompt Đúng Ý)

Tài liệu chắt lọc quy tắc thể hiện kịch bản để khi chuyển sang `Phân cảnh.md`, `Prompt ảnh.md` và `Prompt video.md`, model tạo hình/video hiểu đúng hành động, cảm xúc và âm thanh mà không phải tự đoán.

## 1. Quy tắc viết những gì máy quay thấy & micro thu được

- **Luôn viết ở thì hiện tại, câu ngắn, giàu động từ vật lý:** Thay vì viết *"Minh cảm thấy hoang mang và nhớ lại chuyện cũ"*, viết rõ hành vi hữu hình mà khung hình quay được (*"Minh khựng tay trên nắm cửa. Vai anh hạ xuống, mắt dán chặt vào tờ biên lai ướt nước mưa"*).
- **Giới thiệu nhân vật lần đầu bằng `TÊN (tuổi)` + 2–3 nét nhận diện cố định:** Ví dụ `MINH (29), kính gọng mảnh, áo khoác gió xanh đậm`. Nhờ đó `short-drama-assets` rút đúng danh sách thực thể và tách thẻ trang phục không bỏ sót.
- **Viết HOA các tiếng động nổi bật cần nghe rõ trong clip:** Ví dụ `PHẬP. Cửa sắt khép lại.`, `CẠCH. Tiếng khóa chốt xoay nửa vòng.`, `LỘP CỘP. Bước chân vội ngoài hành lang (O.S.).`. Đây là nguồn trực tiếp cho mục `【Âm thanh】` trong `Prompt video.md`.
- **Dùng `(O.S.)` cho âm thanh/người ở trong không gian nhưng ngoài khung hình:** Tránh để model video tự nhét người đang nói ở ngoài khung vào trong hình.

## 2. Cấu trúc Diễn xuất `Bên trong → Bên ngoài` (Chống đơ mặt / diễn lố)

Viết thẳng tính từ cảm xúc (*"anh rất buồn"*, *"cô tức giận"*) khiến model video dễ diễn cứng, biểu cảm giả hoặc cười/nhăn vô lý. Với **mỗi khoảnh khắc chuyển tâm lý quan trọng** trong `Kịch bản.md`, viết rõ cặp dẫn hướng ngay dưới hành động:

```text
Minh đặt tập hồ sơ xuống bàn, không nhìn Lan.
  Bên trong: cố giữ vẻ bình tĩnh của người nắm thế chủ động nhưng sợ cô phát hiện trang cuối bị xé.
  Bên ngoài: hai ngón tay cái ấn chặt mép bìa nhựa cho tới khi đầu ngón tay trắng bệch, ánh mắt lướt nhanh sang phía cửa ra vào.
```

- **Bên trong:** Động cơ, nỗi sợ hoặc giằng co nội tâm đang diễn ra (1 câu ngắn).
- **Bên ngoài:** Phản ứng cơ thể, ánh mắt, hơi thở, cử động tay chân cụ thể máy quay ghi lại được.
- Khi chuyển sang `Prompt video.md`, đưa trọn cặp này vào khối `【Diễn biến】` giúp diễn xuất có chiều sâu và khớp tuyệt đối với kịch bản.

## 3. Phân tách rõ Sự thật cốt lõi & Chi tiết quay

- **Giữ chuẩn tiêu đề cảnh của studio:** Dùng `## EP001-SC001 Nội · Bối cảnh · Thời điểm` kèm comment ẩn `<!-- HỒI 1 -->`, `<!-- HỒI 2 -->`, `<!-- HỒI 3 -->` để `duration_estimate.py --three-act-qc` và `creator_markdown_check.py` đo tự động.
- **Một nguồn sự thật duy nhất (Single Source of Truth):** Nếu muốn đổi màu áo, bỏ một đạo cụ, đổi thoại hay đổi vị trí nhân vật, **sửa ngược về `Kịch bản.md` và `Thiết kế hình ảnh.md` trước**, sau đó mới đồng bộ lại `Phân cảnh.md` và `Prompt video.md` — không vá chắp tay rời rạc từng prompt video.
