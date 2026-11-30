# Guideline Chấm mẫu & Thực nghiệm Bấm giờ (M45)

> Tài liệu ngắn dành cho **Thiên, Đức Anh, Thành viên #5** khi làm `J1.5` (chấm mù 60 mẫu) và `J3.3` (bấm giờ vẽ 15 cuboid) để đảm bảo số liệu khách quan, thống nhất.

---

## 1. Quy tắc Chấm mù 60 mẫu (`J1.5`)

Mỗi ảnh gồm 2 khung: **Trái = Camera 2D** · **Phải = Point Cloud LiDAR (BEV)**. Không biết trước ca nào là của Baseline hay Pilot.

Chấm vào cột `is_hard` (`1` hoặc `0`) trong file `verify_60_cases.xlsx`:

- **Chấm `1` (Thực sự KHÓ vẽ 3D cuboid)** nếu dính ít nhất 1 dấu hiệu sau:
  1. Điểm LiDAR quá thưa hoặc chỉ thành **1 vệt thẳng / 1 cụm nhỏ**, không nhìn rõ 2 cạnh (hình chữ L) để xác định hướng đầu–đuôi (`yaw`).
  2. Không ước lượng được chiều dài hoặc chiều rộng thật của vật thể nếu không phải đoán mò.
  3. Bị che khuất nặng trên cả LiDAR lẫn Camera 2D.
- **Chấm `0` (DỄ vẽ — thuật toán báo giả)** nếu:
  1. Nhìn rõ khung dáng / 2 cạnh (chữ L) trên BEV LiDAR, đặt được hướng `yaw` và kích thước tương đối chắc tay.
  2. Vật thể nhỏ (người đi bộ, cọc tiêu...) tuy ít điểm nhưng nhìn rõ vị trí & biên trên cả LiDAR + Camera.

**Bắt buộc ghi 1 câu ngắn ở cột `note`** (VD: *"chỉ dính 1 cạnh sau xe, không đoán được chiều dài"*, *"rõ hình chữ L, dễ vẽ"*).

---

## 2. Quy tắc Bấm giờ vẽ 15 cuboid khó (`J3.3`)

- **Số người vẽ:** Tối thiểu **2 người** độc lập trên cùng bộ 15 ca khó.
- **Chống thiên lệch nhớ hình (Order Bias):**
  - Người A: vẽ **1-sweep** trước → nghỉ ngắn / đảo thứ tự → vẽ **5-sweep**.
  - Người B: vẽ **5-sweep** trước → nghỉ ngắn / đảo thứ tự → vẽ **1-sweep**.
- **Cách bấm giờ:** Bắt đầu bấm khi mở vật thể, dừng ngay khi chốt xong vị trí + kích thước + góc `yaw`.
- **Ghi log vào `human_timing_log.xlsx`:** `annotator, case_id, mode (1s/5s), seconds, yaw_diff_deg, iou_3d, note`.
