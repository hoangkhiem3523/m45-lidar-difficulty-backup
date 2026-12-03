# Lưu ý Nghiên cứu & Audit Kỹ thuật M45 (Chuẩn Golden Test Set & 3D LiDAR Công nghiệp — v2)

> **Ngày cập nhật:** 04/12/2026 (v2 — đã vá thêm 2 bẫy toán/logic & 5 mảnh ghép audit nâng cao)  
> **Mục đích:** Bộ đặc tả kỹ thuật kín kẽ làm kim chỉ nam triển khai 1 thể cho Sprint 1–2 (`J1.3 v2`, `J1.4 v2`, `J1.5`, `J2.2`, `J3.2`).  
> **Tham chiếu công nghiệp ("Pháp sư Trung Quốc"):** DetZero (Shanghai AI Lab & CUHK, ICCV 2023), OpenMMLab (`MMDetection3D`), OpenPCDet, SUSTechPOINTS, Xtreme1 (BasicAI), Data Closed-Loop của Momenta / Baidu Apollo / Huawei ADS / Horizon Robotics.

---

## Phần 1: 5 Yếu tố BẮT BUỘC của Tập Test ("Golden Test Set" — 黄金测试集)

### 1.1. Chống rò rỉ dữ liệu ở cấp `Scene` & `Instance` (Zero Data Leakage)
* **Nguyên tắc công nghiệp:** Dữ liệu LiDAR theo chuỗi thời gian (nuScenes 2Hz, 40 keyframes/scene dài 20s) **tuyệt đối không chia ngẫu nhiên theo frame/object**. Phải tách theo `scene_token` / chuyến xe và tách rạch ròi tập **Tune ngưỡng** khỏi tập **Test cuối**.
* **Lỗ hổng đang có trong M45:**
  * **Trùng vật thể ngay trong bộ Blind Test 60 mẫu (`outputs/blind_test/mapping_key_SECRET.csv`):** Trong 30 ca `Pilot_Red`, chỉ có **16 `instance_token` độc lập**. Có 1 chiếc xe bus lặp tới **5 lần** (`2e19253f...`), 1 chiếc lặp **4 lần** (`89f39b68...`), 2 chiếc lặp **3 lần** (`270f83c6...`, `2c44e4c8...`).
  * **Threshold Overfitting:** Toàn bộ `v1.0-mini` chỉ có 10 scenes; nhóm đang vừa EDA + chốt ngưỡng `configs/thresholds.yaml` (`red_max_density=0.5`, `yellow=2.0`) vừa đánh giá trên chính 10 scenes đó.
  * **Train Leakage ở `J2.2` (CenterPoint pretrained trên `v1.0-mini`):** Trong 10 scenes của `v1.0-mini`:
    * **6 scenes thuộc `trainval: TRAIN`:** `scene-0061`, `scene-0655`, `scene-0757`, `scene-1077`, `scene-1094`, `scene-1100` *(chứa toàn bộ 3 scene đêm/mưa!)*.
    * **4 scenes thuộc `trainval: VAL`:** `scene-0103`, `scene-0553`, `scene-0796`, `scene-0916` *(0 scene đêm, 0 scene mưa!)*.
    * → Nếu chạy pretrained CenterPoint trên toàn bộ 404 samples mà không tách riêng tập `VAL`, **60% dữ liệu là model đã học thuộc lòng** → méo chỉ số IoU/yaw và hệ số tương quan `J2.2`.

### 1.2. Phân tầng đại diện, Phủ ODD & Chốt Data Scope (Giải xung đột `v1.0-mini`)
* **Xung đột không thể giải nếu chỉ ở lại `v1.0-mini`:** Trên `v1.0-mini`, 4 scenes `VAL` có **0 scene đêm và 0 scene mưa** → không thể thỏa mãn đồng thời *Zero Train Leakage (1.1)* và *Phủ đủ ODD Ngày/Đêm/Mưa + Long-tail (1.2)*.
* **Quyết định Data Scope (P0):**
  * **`v1.0-mini` (10 scenes / 404 samples):** Đóng khung chỉ dùng cho **Dev / Debug / Smoke Test / Demo Streamlit offline**.
  * **Sprint 2 (`J2.2` & Golden Test Set cuối cùng):** Kéo một lát cắt phân tầng từ **official `v1.0-trainval` (phân mảnh `val`)** — tối thiểu **30–50 scenes** (hoặc đủ 150 scenes `val` nếu kịp dung lượng Colab) phủ đủ 4 trục:
    1. **Cự ly:** `0–15m`, `15–30m`, `30–50m`, `>50m`.
    2. **Class dài đuôi (Long-tail):** `car`, `pedestrian`, `truck`, `bus`, `trailer`, `bicycle`, `construction_vehicle`, `trafficcone`, `barrier`.
    3. **Môi trường (ODD):** Ban ngày / Ban đêm / Trời mưa.
    4. **Che khuất (`Occlusion`) & Tĩnh/Động (`Static vs Moving`).**
  * *(Mẹo triển khai Colab với 100 CU: chỉ cần tải `v1.0-trainval_meta.tgz` ~100MB + 1–2 part blob chứa các scene `val` mục tiêu, hoặc ưu tiên dùng pre-computed CenterPoint predictions trên `val` để đỡ tốn storage/GPU).*

### 1.3. Không thiên lệch chọn mẫu & Bắt buộc có nhóm Đối chứng đo False Negative
* **Lỗ hổng trong `src/select_blind_cases.py` (dòng 27–36):**
  * Chỉ lấy vùng bất đồng (`Baseline=Red & Pilot!=Red` vs `Baseline!=Red & Pilot=Red`), khiến phân bố lệch pha hoàn toàn:
    * `Baseline_Red` (30 ca): **20/30 là `pedestrian`**, 21/30 ở cự ly gần `15–30m` (3–5 điểm).
    * `Pilot_Red` (30 ca): **28/30 là xe bus/truck lớn** (`bus.rigid`: 16, `truck`: 10, `bus.bendy`: 2), 20/30 ở cự ly cực xa `>50m` (6–19 điểm).
  * **Thiếu đo False Negative (Miss Rate):** Không có mẫu `Pilot != Red` để kiểm tra xem Pilot có bỏ lọt ca khó giao nhầm cho Junior hay không.
* **Hướng sửa (`J1.4 v2`):**
  * Loại cứng nhóm `Unobservable (0 pts)` trước khi bốc mẫu (xem Điểm 0 bên dưới).
  * Loại trùng `instance_token` (tối đa **1 mẫu / vật thể**).
  * Phân tầng theo class/cự ly.
  * Bổ sung **15–20 ca Control (`Pilot != Red`)** để đo **False Negative Rate (Miss Rate)**.
  * Gọi chính xác tên chỉ số là **Disagreement Precision** + **False Negative Rate**.

### 1.4. Độ tin cậy Ground Truth của Tập Test — Rubric Cứng, Multi-Annotator Consensus & Mini-Pilot Gán Thật
* **Bẫy tụt Kappa:** Nếu chỉ đưa ảnh cho 2–3 người chấm cảm tính "khó/dễ", hệ số **Cohen's Kappa ($\kappa$)** rất dễ tụt dưới `0.6` do mỗi người hiểu "khó" một kiểu.
* **Chốt Rubric hành vi cụ thể cho `is_hard = 1` (trước khi chạy `J1.5`):**
  * Đánh **`is_hard = 1`** nếu chỉ nhìn **1-sweep LiDAR (+ ảnh camera tương ứng)** mà annotator **không thể xác định chắc chắn ít nhất 1 trong 3 yếu tố**:
    1. **Kích thước thật (`L` hoặc `W`)** của vật thể mà không phải đoán mò.
    2. **Vị trí tâm box** với sai số ước lượng **$< 0.3\text{m}$**.
    3. **Hướng đầu–đuôi (`yaw`)** với sai số ước lượng **$< 15^\circ$** (áp cho các vật có hướng rõ như `vehicle.*`).
  * Bắt buộc **≥ 2–3 người chấm độc lập**, tính **Cohen's Kappa** (mục tiêu $\kappa \ge 0.75$) hoặc Fleiss' Kappa, chốt nhãn bằng majority vote / senior consensus.
* **Bổ sung Mini-Pilot gán cuboid thật (P1):** Ngoài chấm ảnh 0/1, gán cuboid thật trên **~30–40 box** (kết hợp/mở rộng từ `J3.3`) để có thêm bằng chứng định lượng: **giây/box**, **3D IoU Drop**, và **sai số `yaw` thực tế**.

### 1.5. Bất biến / Khóa cứng (Frozen / Immutable Golden Set)
* Tuyệt đối không nhìn đáp án tập test rồi sửa ngược ngưỡng trong `configs/thresholds.yaml` để kéo điểm trên chính tập test đó. Nếu có chỉnh công thức sau `J1.5`, phải đánh giá lại trên một tập test mới chưa từng đụng tới.

---

## Phần 2: 5 Điểm Kỹ Thuật Chí Mạng Trong Code & Thuật Toán M45

### Điểm 0 (MỚI — P0): Tách cứng nhóm `num_lidar_pts == 0` sang Tier riêng `Unobservable`
* **Số liệu thực tế từ `outputs/reports/zero_pts_ratio.csv`:** Có tới **4,278 / 18,538 vật thể (23.08%)** trong `v1.0-mini` có `num_lidar_pts == 0` (được nuScenes gán nhãn nhờ camera/radar/nội suy quỹ đạo).
* **Tác hại nếu trộn chung vào Tier Đỏ:** Làm méo toàn bộ phân bố mật độ (`density = 0`), PCA (`pca = 0`), Blind Test và tỷ lệ cứu của 5-sweep.
* **Hướng xử lý:**
  * Tách nhóm `num_pts == 0` thành tier riêng **`Unobservable` (Camera/Track-only)** **trước** khi chấm `density`/`pca_ratio` và **trước** khi bốc mẫu Blind Test `J1.4`.
  * Ở `J3.2` (Multi-sweep), báo cáo tách làm 2 chỉ số minh bạch:
    1. **Recovery Rate trên `Unobservable`:** % ca 0 điểm (1-sweep) xuất hiện lại điểm LiDAR ở 3/5-sweep.
    2. **Rescue Rate trên `Red (≥ 1 pt)`:** % ca Đỏ có điểm được nâng hạng lên Vàng/Xanh ở 3/5-sweep.

### Điểm 1 (BUG P0): `cam_visible` đang `True` 99.91% — Fix sạch KHÔNG rò rỉ GT
* **Số liệu thực tế từ `outputs/reports/hard_case_list.csv`:** `cam_visible == True` tới **18,522 / 18,538 (99.91%)**, chỉ **16 ca False (0.09%)**. Toàn bộ 5,480 ca `visibility = 1` (bị che 60–100%) vẫn báo `cam_visible = True`.
* **Nguyên nhân:** `project_box_to_camera()` trong `src/nusc_utils.py` (dòng 122–161) chỉ chiếu toán học 8 đỉnh vào 6 camera phủ 360° (`BoxVisibility.ANY`), không xét kích thước pixel hay vật cản phía trước.
* **⚠️ CẢNH BÁO ĐỎ CHỐNG RÒ RỈ GT:** Cột `visibility` (1–4) của nuScenes là **nhãn GT do người gán** → **CHỈ được dùng để kiểm chứng (Validation/EDA), TUYỆT ĐỐI CẤM dùng làm feature đầu vào trong `scoring.py`!**
* **Hướng sửa sạch 100% không rò GT:**
  1. **Ngưỡng kích thước bbox 2D tối thiểu:** ví dụ `bbox_w < 20 px` hoặc `bbox_h < 20 px` (hoặc `area < 400 px²`) → coi là `cam_visible = False` (ở xa quá nhỏ mắt người cũng không nhận ra trên ảnh).
  2. **2D Z-buffer Occlusion Proxy:** Chiếu toàn bộ 3D boxes trong sample (GT ở bước benchmark offline, Proposal boxes ở bước chạy thật) lên từng ảnh camera theo thứ tự **từ gần đến xa (depth $z$ tăng dần)**; nếu các box đứng trước che lấp **$> 60\text{--}70\%$** diện tích 2D của box đứng sau → đánh `cam_visible = False`.

### Điểm 2 (Vật lý cảm biến — P1): Multi-sweep Motion Smear (Bóng ma xe chạy nhanh)
* LiDAR nuScenes quay 20Hz → 5 sweeps cách nhau `0.20s`. Xe chạy 50 km/h ($\approx 14\text{ m/s}$) di chuyển **~2.8–3.5m** trong 5 sweeps.
* `LidarPointCloud.from_file_multisweep()` chỉ bù `ego_pose`, không bù vận tốc vật thể động → xe chạy nhanh bị kéo vệt dài (**motion smear / ghosting**).
* **Cách làm chuẩn DetZero / SUSTechPOINTS:**
  * Trong `J3.2` (`multisweep_rescue.csv`): dùng `nusc.box_velocity(ann_token)` tách báo cáo Rescue Rate theo **Static vs Moving** (ngưỡng `0.5 m/s`).
  * Trong ảnh BEV (`src/multisweep.py`) và Demo Streamlit (`app/app.py`): **tô màu điểm theo thời gian sweep ($\Delta t$)** (keyframe màu đậm, sweep cũ nhạt dần) để annotator phân biệt ngay đâu là vật thể hiện tại, đâu là đuôi bóng ma.

### Điểm 3 (Hình học — P0): Vá lỗi `pca_ratio` phạt oan xe dài & Bẫy "Scale Blindness" (False Easy)
* **2 lỗi của `pca_ratio` ($\lambda_2 / \lambda_1$) bản cũ:**
  1. Phạt oan xe bus (`w=2.9m, l=12.1m`) / trailer vì tỷ lệ tự nhiên $(w/l)^2 \approx 0.057 < 0.15$ dù rõ 2 cạnh chữ L.
  2. Không có ý nghĩa L-shape với người đi bộ / cọc tiêu (`0.5m × 0.5m`).
* **2 bẫy toán nếu chỉ chuẩn hóa đơn thuần `(x/l, y/w)`:**
  1. **Bắt buộc xoay về hệ tọa độ cục bộ trước khi scale:** Phải tịnh tiến về tâm box và xoay góc $-\text{yaw}$ thành `(x_local, y_local)` trước rồi mới chia `(l, w)`. *(Xác nhận: `points_in_local_box()` trong `src/nusc_utils.py` đã làm đúng bước xoay về hệ cục bộ — cần giữ chặt thứ tự này và khóa bằng unit test).*
  2. **Bẫy "cục điểm vuông nhỏ" (Scale Blindness → False Easy):** Nếu xe bus ($l=12\text{m}, w=3\text{m}$) chỉ dính một cụm nhỏ ở góc đuôi $\Delta x_{\text{local}}=2.0\text{m}, \Delta y_{\text{local}}=0.5\text{m}$ (mất > 80% thân xe), sau khi chuẩn hóa `(x_local/l, y_local/w)` cụm điểm thành $0.167 \times 0.167 \rightarrow \lambda_2/\lambda_1 \approx 1.0$ → báo Easy giả!
* **Công thức vá chuẩn (Class-aware + Normalized Local PCA + Span Ratio):**
  * Chỉ áp dụng kiểm tra L-shape cho nhóm có hướng hình học rõ (`vehicle.*`, trừ hoặc tách ngưỡng riêng cho `pedestrian`/`trafficcone`).
  * Tính trong hệ tọa độ cục bộ `(x_local, y_local)`:
    $$\text{span\_x} = \frac{\max(x_{\text{local}}) - \min(x_{\text{local}})}{l}, \quad \text{span\_y} = \frac{\max(y_{\text{local}}) - \min(y_{\text{local}})}{w}$$
  * Tính `pca_ratio_norm` trên `(x_local / l, y_local / w)`.
  * Một xe chỉ được coi là **rõ khung chữ L** khi thỏa **đồng thời**:
    * `pca_ratio_norm >= min_pca_ratio` **VÀ**
    * `span_x >= min_span_x` **VÀ** `span_y >= min_span_y` (VD: `>= 0.35`, đảm bảo cả 2 trục dài/rộng đều có độ phủ thật chứ không phải cụm điểm nhỏ ở góc).

### Điểm 4 (Phản biện — P1): Chạy trên CenterPoint Proposals & Bịt lỗ hổng "Pure LiDAR-FN"
* **Câu hỏi 1:** *"Chưa có GT box thì lấy đâu ra `w, l` để chấm độ khó?"*
  * → Kiến trúc thực tế (Xtreme1 / Momenta / DetZero): **Stage 1** dùng AI Pre-labeler (CenterPoint) sinh **Proposal 3D boxes** → **Stage 2** M45 chấm độ khó ngay trên Proposal boxes để phân luồng Xanh / Vàng / Đỏ.
* **Câu hỏi 2 (Sát thủ):** *"Những ca khó nhất (2–4 điểm, che khuất nặng) chính CenterPoint cũng bỏ sót (False Negative — 0 proposal), vậy M45 lấy gì chấm?"*
  * **Cách vá cho kín kẽ:**
    1. Khi chạy Stage 1 phục vụ QA/Pre-labeling, **hạ ngưỡng tự tin xuống rất thấp** (VD: `score_thr = 0.1` thay vì `0.3–0.5`) để vớt tối đa ứng viên yếu (recall cao nhất có thể) đưa vào M45 sàng lọc.
    2. **Tách rõ Scope & Roadmap v2 trong báo cáo:**
       * **In-scope (M45 Stage-2):** Xử lý toàn bộ nhóm **Detected Proposals (`TP + FP + Low-confidence`)**.
       * **Out-of-scope / Roadmap v2:** Nhóm **Pure LiDAR-FN (0 proposal)** cần kết hợp **Camera 2D Frustum Proposals** (2D detector chiếu ngược vào 3D) hoặc **nội suy từ Multi-frame Tracking**.

---

## Phần 3: Chiến lược Kiểm chứng, Ablation Study & Physics Invariant Tests

### 3.1. Ablation Study (Chứng minh không có feature nào thừa)
So sánh tuần tự đóng góp từng thành phần trên cùng bộ Golden Test Set:
1. `Baseline`: chỉ đếm `num_pts`
2. `+ Unobservable Split + Area Density` (`num_pts / (w * l)`)
3. `+ Local Norm PCA & Span Ratio (class-aware)`
4. `+ Fixed Z-buffer cam_visible (min_bbox_px + 2D occlusion)`
5. `+ 5-sweep Multi-sweep Rescue (tách Static vs Moving)`

### 3.2. Physics Invariant Unit Tests (Bổ sung vào `tests/test_geometry_core.py`)
1. **Rigid Transform Invariance (SE(3)):** Xoay & tịnh tiến ngẫu nhiên đồng thời cả point cloud lẫn 3D box → `num_pts_box`, `density`, `span_x`, `span_y`, `pca_ratio_norm`, và `tier_pilot` **phải bất biến** (sai số $< 10^{-6}$).
2. **Static Wall / Parked Car Thickness Check:** Gộp 5 sweeps trên vật thể tĩnh (xe đỗ / tường) và kiểm tra độ dày phân tán điểm không bị nhân đôi lớp (xác minh phép biến đổi `ego_pose` không ngược dấu / ngược thứ tự).

### 3.3. Chuẩn Thống kê Báo cáo (Robust Statistics)
* Mọi chỉ số phân bố lệch nặng (mật độ điểm, sai số `yaw`, 3D IoU, thời gian vẽ giây/box) **bắt buộc báo cáo theo `Median`, `IQR (P25–P75)` và `P90`** thay vì chỉ dùng `Mean` (tránh bị kéo lệch bởi các ca cực gần hoặc outlier).

---

## Phần 4: Bảng Checklist Thực Thi 1 Thể (Sprint 1–2)

| Ưu tiên | Hạng mục | Nội dung cốt lõi cần code / chốt | File đích |
| :---: | :--- | :--- | :--- |
| **P0** | **Data Scope** | Chốt `v1.0-mini` chỉ cho Dev/Smoke/Demo; lên kế hoạch kéo lát cắt **30–50+ scenes từ `v1.0-trainval` (`val`)** cho `J2.2` & Golden Test Set (đủ Đêm/Mưa + Zero Train Leakage) | `DECISIONS.md`, Colab `J2.2` |
| **P0** | **Điểm 0 (`Unobservable`)** | Tách cứng `num_lidar_pts == 0` sang tier riêng `Unobservable` trước khi tính density/PCA & trước khi bốc Blind Test | `src/scoring.py`, `src/select_blind_cases.py` |
| **P0** | **Điểm 1 (`cam_visible`)** | Cấm dùng `visibility` GT làm feature; thêm `min_bbox_px` (20×20px) + **2D Z-buffer Occlusion Proxy** (> 60–70% bị che → `False`) | `src/nusc_utils.py`, `configs/thresholds.yaml` |
| **P0** | **Điểm 3 (`PCA + Span`)** | Dùng tọa độ cục bộ `(x_local, y_local)` scale theo `(l, w)` + ghép cặp `span_x`, `span_y` (`>= 0.35`) + class-aware (`vehicle.*`) để chặn lỗi False Easy | `src/geometry_pilot.py`, `src/scoring.py` |
| **P0** | **Blind Test v2 (`J1.4`)** | Loại trùng `instance_token`, bỏ `0 pts`, phân tầng class/dist, thêm **15–20 ca Control (`Pilot != Red`)** đo Miss Rate | `src/select_blind_cases.py` |
| **P1** | **Rubric & Kappa (`J1.5`)** | Viết rubric cứng (`L/W`, tâm $< 0.3\text{m}$, `yaw` $< 15^\circ$), chấm chéo ≥ 2–3 người + tính **Cohen's Kappa ($\kappa \ge 0.75$)** + mini-test gán cuboid thật (30–40 ca) | `docs/annotation_guideline.md` |
| **P1** | **Proposals (`J2.2`)** | Chạy CenterPoint ngưỡng thấp (`score_thr = 0.1`) để vớt ca yếu + tách `VAL` + ghi rõ giới hạn Pure LiDAR-FN vào Roadmap v2 | `src/eval_corr.py`, `DECISIONS.md` |
| **P1** | **Multi-sweep (`J3.2`)** | Tách Rescue Rate `Static vs Moving` (`nusc.box_velocity()`, ngưỡng `0.5 m/s`) + tách Recovery Rate của `Unobservable` + tô màu điểm theo $\Delta t$ | `src/multisweep.py`, `app/app.py` |
| **P1** | **Validation & Tests** | Thêm **Ablation Study** theo từng feature, **Rigid Transform & Static Thickness Unit Tests**, báo cáo đủ **Median / IQR / P90** | `tests/test_geometry_core.py`, `EXPERIMENTS.md` |
