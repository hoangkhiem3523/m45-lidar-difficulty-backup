# M45 — LiDAR Point Density & Annotation Difficulty Analyzer

Tự động chấm **độ khó hình học 3D** cho từng vật thể LiDAR (`nuScenes v1.0-mini`, 404 samples) theo 3 mức **Xanh / Vàng / Đỏ** để phân luồng gán nhãn, và **gộp 3–5 frame LiDAR (multi-sweep)** nhằm cứu các ca thưa điểm.

## Xem nhanh tổng quan & chia việc
Mở trực tiếp file [`index.html`](index.html) bằng trình duyệt (1 file duy nhất, 3 tab):
1. **Tổng quan:** Bài toán, 3 chỉ số cần chứng minh, 4 sản phẩm đầu ra, luồng chạy.
2. **Chia việc 5 người:** Bảng phân công lọc theo tên + bảng tick kỹ năng.
3. **Chi tiết 16 Job:** Input, Output (DoD), các bước làm và bẫy kỹ thuật cho từng job.

## Cấu trúc thư mục
- `index.html` — Trang tổng hợp chính gửi cho cả team xem.
- `document/` — Tài liệu chi tiết & bản nháp tham khảo.
