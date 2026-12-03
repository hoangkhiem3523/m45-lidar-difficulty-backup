# Lưu ý Nghiên cứu & Audit Kỹ thuật M45 (Chuẩn Golden Test Set & 3D LiDAR Công nghiệp)

> **Ngày ghi nhận:** 04/12/2026  
> **Mục đích:** Tổng hợp các điểm chí mạng cần nghiên cứu sâu & xử lý 1 thể trước khi chốt Sprint 1–2 (`J1.3 v2`, `J1.4 v2`, `J1.5`, `J2.2`, `J3.2`).  
> **Tham chiếu công nghiệp ("Pháp sư Trung Quốc"):** DetZero (Shanghai AI Lab & CUHK, ICCV 2023), OpenMMLab (`MMDetection3D`), OpenPCDet, SUSTechPOINTS, Xtreme1 (BasicAI), Data Closed-Loop của Momenta / Baidu Apollo / Huawei ADS / Horizon Robotics.

---

## Phần 1: 5 Yếu tố BẮT BUỘC của Tập Test ("Golden Test Set" — 黄金测试集)

### 1. Chống rò rỉ dữ liệu ở cấp `Scene` & `Instance` (Zero Data Leakage)
* **Nguyên tắc công nghiệp:** Dữ liệu LiDAR theo chuỗi thời gian (nuScenes 2Hz, 40 keyframes/scene dài 20s) **tuyệt đối không chia ngẫu nhiên theo frame/object**. Phải tách theo `scene_token` / chuyến xe và tách rạch ròi tập **Tune ngưỡng** khỏi tập **Test cuối**.
* **Lỗ hổng đang có trong M45:**
  * **Trùng vật thể ngay trong bộ Blind Test 60 mẫu (`outputs/blind_test/mapping_key_SECRET.csv`):** Trong 30 ca `Pilot_Red`, chỉ có **16 `instance_token` độc lập**. Có 1 chiếc xe bus lặp tới **5 lần** (`2e19253f...`), 1 chiếc lặp **4 lần** (`89f39b68...`), 2 chiếc lặp **3 lần** (`270f83c6...`, `2c44e4c8...`).
  * **Threshold Overfitting:** Toàn bộ `v1.0-mini` chỉ có 10 scenes; nhóm đang vừa EDA + chốt ngưỡng `configs/thresholds.yaml` (`red_max_density=0.5`, `yellow=2.0`) vừa đánh giá trên chính 10 scenes đó.
  * **Train Leakage ở `J2.2` (CenterPoint pretrained trên `v1.0-mini`):** Trong 10 scenes của `v1.0-mini`:
    * **6 scenes thuộc `trainval: TRAIN`:** `scene-0061`, `scene-0655`, `scene-0757`, `scene-1077`, `scene-1094`, `scene-1100` *(gồm toàn bộ 3 scene đêm/mưa!)*.
    * **4 scenes thuộc `trainval: VAL`:** `scene-0103`, `scene-0553`, `scene-0796`, `scene-0916`.
    * → Nếu chạy pretrained CenterPoint trên toàn bộ 404 samples mà không tách riêng 4 scenes `VAL`, **60% dữ liệu là model đã học thuộc lòng** → méo chỉ số IoU/yaw và hệ số tương quan `J2.2`.

### 2. Phân tầng đại diện & Phủ đủ Corner Case / Long-tail (Stratification & ODD)
* Phải phân tầng đủ 4 trục:
  1. **Cự ly:** `0–15m`, `15–30m`, `30–50m`, `>50m`.
  2. **Class dài đuôi (Long-tail):** `car`, `pedestrian`, `truck`, `bus`, `trailer`, `bicycle`, `construction`, `trafficcone`, `barrier`.
  3. **Môi trường (ODD):** Ban ngày / Ban đêm / Trời mưa *(lưu ý: `mini_val` chỉ có `scene-0103`, `scene-0916` → 0 scene đêm, 0 scene mưa)*.
  4. **Che khuất (Occlusion / `visibility`) & Tĩnh/Động (`Static vs Moving`).**

### 3. Không thiên lệch chọn mẫu & Bắt buộc có nhóm Đối chứng đo False Negative
* **Lỗ hổng trong `src/select_blind_cases.py` (dòng 27–36):**
  * Chỉ lấy vùng bất đồng (`Baseline=Red & Pilot!=Red` vs `Baseline!=Red & Pilot=Red`).
  * Phân bố thực tế bị lệch pha hoàn toàn:
    * `Baseline_Red` (30 ca): **20/30 là `pedestrian`**, 21/30 ở cự ly gần `15–30m` (3–5 điểm).
    * `Pilot_Red` (30 ca): **28/30 là xe bus/truck lớn** (`bus.rigid`: 16, `truck`: 10, `bus.bendy`: 2), 20/30 ở cự ly cực xa `>50m` (6–19 điểm).
  * **Thiếu đo False Negative (Miss Rate):** Không có mẫu `Pilot != Red` để kiểm tra xem Pilot có bỏ lọt ca khó giao nhầm cho Junior hay không.
* **Hướng sửa (`J1.4 v2`):**
  * Loại trùng `instance_token` (tối đa 1 mẫu / vật thể).
  * Phân tầng theo class/cự ly.
  * Bổ sung **15–20 ca Control (`Pilot != Red`)** để đo **False Negative Rate (Miss Rate)**.
  * Gọi đúng tên chỉ số là **Disagreement Precision** + **False Negative Rate**.

### 4. Độ tin cậy Ground Truth của Tập Test (Multi-Annotator Consensus & IAA)
* Tập test chấm `is_hard = 0/1` không được chỉ do 1 người chấm cảm tính.
* Bắt buộc **≥ 2–3 người chấm độc lập** trên cùng bộ ảnh `J1.5`, tính **Cohen's Kappa ($\kappa \ge 0.75$)** (hoặc Fleiss' Kappa) rồi chốt nhãn theo majority vote / consensus.

### 5. Bất biến / Khóa cứng (Frozen / Immutable Golden Set)
* Không nhìn đáp án tập test rồi sửa ngược ngưỡng trong `configs/thresholds.yaml` để kéo điểm trên chính tập test đó. Nếu có chỉnh công thức sau `J1.5` thì phải kiểm chứng lại trên một tập mẫu mới độc lập.

---

## Phần 2: 4 Điểm Kỹ Thuật Chí Mạng Khác Trong Code M45

### Điểm 1 (BUG P0): `cam_visible` đang `True` tới 99.91% → Nhánh Camera 2D gần như vô dụng
* **Số liệu thực tế từ `outputs/reports/hard_case_list.csv`:**
  * `cam_visible == True`: **18,522 / 18,538 (99.91%)**.
  * `cam_visible == False`: **16 / 18,538 (0.09%)**.
  * Toàn bộ **5,480 vật thể có `visibility = 1` (bị che khuất 60–100%)** vẫn bị gắn `cam_visible = True`.
* **Nguyên nhân:** `project_box_to_camera()` trong `src/nusc_utils.py` (dòng 122–161) chỉ chiếu toán học 8 đỉnh 3D vào 6 camera (`BoxVisibility.ANY`). Vì 6 camera phủ 360°, hầu như 100% hộp đều lọt khung hình kể cả khi bị xe tải/tường chắn phía trước.
* **Hậu quả:** Nhánh `if low_pca and cam_missing:` trong `src/scoring.py` (dòng 112–114) gần như không bao giờ chạy (0/30 ca `Pilot_Red` dính `cam_not_visible`).
* **Hướng sửa:** Thêm ngưỡng kích thước bbox 2D tối thiểu (vd: `min_bbox_w`, `min_bbox_h` hoặc `min_bbox_area` theo pixel, vì hộp `< 20x20 px` ở xa mắt người không nhìn rõ) + cân nhắc kiểm tra occlusion / depth proxy.

### Điểm 2 (Vật lý cảm biến — P1): Multi-sweep Motion Smear (Bóng ma xe chạy nhanh)
* LiDAR nuScenes quay 20Hz → 5 sweeps cách nhau `0.20s`. Xe chạy 50 km/h ($\approx 14\text{ m/s}$) di chuyển ~**2.8–3.5m** trong 5 sweeps.
* `LidarPointCloud.from_file_multisweep()` trong `src/nusc_utils.py` **chỉ bù `ego_pose`**, không bù vận tốc vật thể động → xe chạy nhanh bị kéo vệt dài (**motion smear / ghosting**), điểm rơi ra ngoài GT box hiện tại hoặc làm méo hình dạng chữ L.
* **Cách làm chuẩn DetZero / SUSTechPOINTS:**
  * Trong `J3.2` (`multisweep_rescue.csv`): dùng `nusc.box_velocity(ann_token)` tách báo cáo Rescue Rate theo **Static vs Moving** (ngưỡng `0.5 m/s`).
  * Trong ảnh BEV (`src/multisweep.py`) và Demo Streamlit (`app/app.py`): **tô màu điểm theo thời gian sweep ($\Delta t$)** (keyframe màu đậm, sweep cũ nhạt dần) để annotator không vẽ nhầm đuôi bóng ma.

### Điểm 3 (Hình học — P0): `pca_ratio` ($\lambda_2 / \lambda_1$) phạt oan xe dài & thiếu ý nghĩa với người đi bộ
* Trong `src/geometry_pilot.py` (dòng 41–51), dùng chung ngưỡng `pca_ratio < 0.15`:
  * **Xe bus (`w=2.9m, l=12.1m`) / trailer (`w=2.3m, l=14m`):** Kể cả khi rõ 2 cạnh chữ L, tỷ lệ tự nhiên $(w/l)^2 \approx 0.057 < 0.15$ → bị phạt oan `i_shape_pca`.
  * **Người đi bộ / cọc tiêu (`0.5m x 0.5m`):** Không có hình chữ L để định hướng `yaw` bằng LiDAR như xe hơi.
* **Hướng sửa:** Chuẩn hóa tọa độ theo kích thước box `(x / l, y / w)` trước khi tính PCA **và/hoặc** áp rule **class-aware** (chỉ áp L-shape PCA cho `vehicle.*`).

### Điểm 4 (Phản biện — P1): "Chưa có GT box thì lấy đâu ra `w, l` để chấm độ khó?"
* Hiện `src/scoring.py` dùng `w, l` và cắt điểm từ GT nuScenes.
* **Kiến trúc thực tế (Xtreme1 / Momenta / DetZero):**
  * **Stage 1:** AI Pre-labeler (CenterPoint) tạo **Proposal 3D boxes**.
  * **Stage 2:** M45 chạy trực tiếp trên **Proposal boxes** để phân luồng Xanh (duyệt nhanh) / Vàng (Junior) / Đỏ (bật 5-sweep + Senior).
* **Thực nghiệm cần làm ở `J2.2`:** Chạy thử M45 trên Proposal boxes của CenterPoint (`data/predictions_3d.json`) và đo độ khớp tier so với chạy trên GT → bịt kín 100% lỗ hổng logic khi phản biện.

---

## Phần 3: Checklist Thực Thi Khi Làm 1 Thể

- [ ] **P0-1 (`J1.3 v2`):** Fix `cam_visible` + chuẩn hóa PCA `(x/l, y/w)` + class-aware rule → cập nhật `configs/thresholds.yaml`, `tests/test_scoring.py`, chạy lại `outputs/reports/hard_case_list.csv`.
- [ ] **P0-2 (`J1.4 v2`):** Nâng cấp `src/select_blind_cases.py` (loại trùng `instance_token`, phân tầng class/dist, thêm 15–20 ca Control `Pilot != Red`) → xuất lại `blind_cases_input.csv` v2 để Đức Anh render lại ảnh.
- [ ] **P0-3 (`J1.5`):** Cập nhật `docs/annotation_guideline.md` thêm bắt buộc ≥ 2–3 người chấm độc lập + tính Cohen's Kappa ($\kappa \ge 0.75$).
- [ ] **P1-1 (`J2.2`):** Tách báo cáo riêng trên 4 scenes `trainval:VAL` (`scene-0103, 0553, 0796, 0916`) + test M45 trên CenterPoint Proposal boxes.
- [ ] **P1-2 (`J3.2`):** Tách Static vs Moving (`nusc.box_velocity()`) + tô màu điểm theo $\Delta t$ trong BEV & Streamlit Demo.
- [ ] **P2 (Báo cáo / `DECISIONS.md`):** Ghi rõ giới hạn `v1.0-mini` (10 scenes, scene đêm/mưa nằm ở `mini_train`) & chính sách tách tập Tune vs Test.
