# EXPERIMENTS — Bảng chốt số liệu thực nghiệm (Single Source of Truth)

> Mọi con số đưa vào **biểu đồ (`J4.3`)**, **báo cáo & slide (`J4.4`)** đều lấy duy nhất từ bảng này để tránh lệch số liệu giữa các thành viên.

## 1. KPI 1 — Hard-case Precision (Chấm mù 60 mẫu · `J1.5`)

| Phương pháp | Số mẫu chấm | Số ca thực sự khó | Hard-case Precision (%) | Ghi chú |
| :--- | :---: | :---: | :---: | :--- |
| Baseline (`num_pts`) | 30 | *TBD* | *TBD* | Chỉ đếm số điểm |
| Pilot (3D Geo + 2D Cam) | 30 | *TBD* | *TBD* | Khóa công thức sau J1.5 |

## 2. KPI 2 — Correlation density–error (`J2.2` · 404 samples)

| Cặp biến | Pearson `r` | Spearman `ρ` | `p-value` | Kết luận |
| :--- | :---: | :---: | :---: | :--- |
| Mật độ điểm vs 3D IoU | *TBD* | *TBD* | *TBD* | *TBD* |
| Mật độ điểm vs Sai số `yaw` (°) | *TBD* | *TBD* | *TBD* | *TBD* |
| PCA spread ratio vs Sai số `yaw` (°) | *TBD* | *TBD* | *TBD* | *TBD* |

## 3. KPI 3 — Multi-sweep Rescue Rate (`J3.2`) & Bấm giờ thực tế (`J3.3`)

| Chế độ | % Tier Đỏ | % Đỏ → Vàng/Xanh (Rescue Rate) | Thời gian vẽ TB (giây/cuboid) | Sai số `yaw` TB (°) |
| :--- | :---: | :---: | :---: | :---: |
| 1-sweep (gốc) | *TBD* | — | *TBD* | *TBD* |
| 3-sweeps | *TBD* | *TBD* | — | — |
| 5-sweeps | *TBD* | *TBD* | *TBD* | *TBD* |
