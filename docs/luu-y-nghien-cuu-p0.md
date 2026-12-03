# Master Audit Register (v3 — Final Frozen) & Kế hoạch Code Freeze 3 Ngày (T6–T7–CN)

> **Ngày chốt:** 04/12/2026 (v3 — Đã rà soát, gạn lọc toàn bộ **40 hạng mục `A1–E12`** & khóa kế hoạch code 3 ngày trước hạn nộp **13/12/2026**).  
> **Nguyên tắc thực thi:** Code Freeze toàn bộ vào tối **Chủ Nhật `06/12`** để tuần cuối (`07/12–13/12`) tập trung 100% cho Blind Test (`J1.5`), chạy đối chiếu số liệu (`J2.2`, `J3.2`), ghép Demo (`J4.2`), vẽ biểu đồ (`J4.3`) và viết Báo cáo + Slide (`J4.4`).  
> **Tham chiếu công nghiệp:** DetZero (Shanghai AI Lab & CUHK), OpenMMLab (`MMDetection3D`), OpenPCDet, SUSTechPOINTS, Xtreme1 (BasicAI), Data Closed-Loop (Momenta / Baidu Apollo / Huawei ADS).

---

## Phần 1: Quyết định Gạn lọc (Cắt / Gộp / Scope Guardrails)

Để tránh làm thừa, tránh bẫy SDK và đảm bảo kịp **Code Freeze 3 ngày**:

| Hạng mục | Quyết định | Lý do kỹ thuật & thực chiến |
| :--- | :--- | :--- |
| **Box-only Z-buffer (`B1`)** | **Bỏ, thay bằng `E6`** | Chiếu LiDAR frame hiện tại vào 2D bbox (**LiDAR Depth Consistency**) + ngưỡng `min_bbox_px >= 20px` vừa ngắn code hơn vừa bắt được cả tường bê tông, trụ cầu, gốc cây lẫn xe khác (thứ mà Box Z-buffer bỏ sót). |
| **RANSAC / Patchwork++ (`B4`)** | **Bỏ, thay bằng `E4`** | Cắt đáy cục bộ thích nghi `z_cut = min(0.15, 0.15 * h)` chỉ tốn 2 dòng code, chạy nhanh, không cắt cụt `traffic_cone` (~0.75m) / `debris` (~0.46m), không kéo thêm dependency nặng. |
| **`ring_index` (`B5`)** | **Đẩy sang V2 / Bonus** | `LidarPointCloud.from_file()` trong `nuscenes-devkit` mặc định cắt mất cột thứ 5 (`ring_index`). Giữ **`z_span / h`** (trục đứng) + **`E5` Local BEV Grid 4×2** (trục ngang) đã đủ mạnh; chỉ làm `ring_index` nếu tuần sau dư thời gian. |
| **Gán 3D Cuboid tool thật (`C4`)** | **Thu gọn, giữ Rubric cứng** | Dựng tool gán 3D cuboid cho 5 người tốn 3–4 ngày lệch trục chính. Giữ **Rubric hành vi cứng + `E9` (shuffle, ẩn metadata, warm-up, sentinel) + đo giây/ca** trên Blind Test đã đủ đạt $\kappa \ge 0.75$. |
| **Độ sáng / Blur ảnh 2D (`B8`)** | **Đẩy trọn sang V2** | Không code Laplacian variance ở v1; ghi rõ vào `DECISIONS.md` / Known Limitations. |
| **150 scenes `v1.0-trainval` (`A3`)** | **Scope còn 1–2 blob parts** | Tải trước `v1.0-trainval_meta.tgz` (~300MB), chạy script chọn đúng **1–2 blob parts (~30–60GB trên Colab)** có mật độ `val` scenes Đêm + Mưa + Long-tail cao nhất (~20–30 scenes `val` sạch). |
| **Additive Data Contract** | **Bắt buộc giữ 15 cột cũ** | Giữ nguyên 15 cột `DATA_CONTRACT_COLUMNS` trong `outputs/reports/hard_case_list.csv`; mọi cột mới chỉ **append** về cuối để không làm gãy code `J1.4`, `J2.2`, `app/app.py`. |

---

## Phần 2: Master Audit Register Đã Chốt (40 Hạng mục: `A1–E12`)

Quy ước: **`D1` / `D2` / `D3`** = Ngày code (Thứ 6 `04/12`, Thứ 7 `05/12`, Chủ Nhật `06/12`); **`V2`** = Đưa vào `DECISIONS.md` / Known Limitations / Playbook (0 dòng code).

### Nhóm A: Dữ liệu, Phân chia tập & Chống rò rỉ (Data & Leakage)
| ID | Tên lỗ hổng | Lịch | Hướng xử lý chốt |
| :---: | :--- | :---: | :--- |
| **A1** | Trùng `instance_token` trong Blind Test (bus lặp 5×) | **D1** | Khóa ràng buộc tối đa **1 sample / `instance_token`** trong `select_blind_cases.py`. |
| **A2** | Threshold Overfitting & Thiếu Golden Set bất biến | **D2–D3** | Tách rạch ròi tập chỉnh `thresholds.yaml` và tập đánh giá cuối; khóa cứng Golden Set. |
| **A3** | Xung đột `v1.0-mini` (6 train / 4 val, 0 đêm/mưa) | **D2–D3** | `v1.0-mini` cho Dev/Smoke/Demo; code script chọn **1–2 blob parts `v1.0-trainval` (`val`)** đủ Đêm/Mưa/Long-tail cho xác nhận `J2.2` & Golden Set. |
| **A4** | Thiên lệch chọn mẫu & Thiếu Control (Miss Rate) | **D1** | Phân tầng Blind Test theo `Class × Dist`; bổ sung **15–20 ca Control (`Pilot != Red`)** đo False Negative Rate. |
| **A5** | Gộp 0-point box (23.08%) vào chung rổ Hard | **D1** | Tách cứng tier **`Unobservable`** (`num_pts == 0`) trước khi chấm density/PCA, trước Rescue Rate và trước Blind Test. |
| **A6** | Nguy cơ rò rỉ GT khi sửa `cam_visible` | **D1** | **Cấm tuyệt đối** dùng cột `visibility` (1–4) của nuScenes làm feature trong `scoring.py` (chỉ dùng để validate/EDA). |
| **A7** | Lệch nguồn đếm `num_lidar_pts` metadata vs tự cắt | **D1** | Dùng đúng **1 hàm `count_clean_points_in_box()` thống nhất** cho Baseline, Pilot, 1-sweep và 5-sweep. |

### Nhóm B: Vật lý LiDAR, Hình học 3D & Camera
| ID | Tên lỗ hổng | Lịch | Hướng xử lý chốt |
| :---: | :--- | :---: | :--- |
| **B1** | Bug `cam_visible` True 99.91% | **D1** | Thay bằng **`min_bbox_px` ($\ge 20\text{px}$) + `E6` LiDAR Depth Consistency** (không dùng GT `visibility`). |
| **B2** | Lỗi `pca_ratio` phạt oan xe dài & Scale Blindness | **D1** | Xoay về `(x_local, y_local)` → scale `(x/l, y/w)` → ghép cặp `pca_ratio_norm` + **P95–P05 `span_x`, `span_y`** (`E4`) + **BEV Grid 4×2** (`E5`); chỉ áp L-shape cho `vehicle.*`. |
| **B3** | Multi-sweep Motion Smear (bóng ma vật động) | **D2** | Tách báo cáo Rescue Rate theo **`Static` / `Moving` ($0.5\text{ m/s}$) / `Unknown_Velocity`** (`E11`); tô màu theo $\Delta t$ trên BEV & Demo. |
| **B4** | Nhiễu điểm mặt đường (Ground Contamination) | **D1** | Cắt lớp đáy thích nghi **`z_cut = min(0.15, 0.15 * h)`** (`E4`) trước khi đếm điểm, tính mật độ và PCA. |
| **B5** | Mù trục Z & kênh `ring_index` | **D1 / V2** | **D1:** Tính **`z_span_ratio = z_span / h`** (P0). **V2/Bonus:** `ring_index` (do `nuscenes-devkit` mặc định cắt cột 5). |
| **B6** | Bẫy đảo chiều `(w, l, h)` vs `(x, y, z)` & Quaternion | **D1** | Khóa bằng **Unit Test bất đối xứng cứng** (`l=10m, w=2m`, điểm dọc trục mũi xe $\Rightarrow \text{span\_x}=1.0, \text{span\_y}=0.0$). |
| **B7** | Cắt hụt điểm trên AI Proposal lệch tâm | **D2** | Dùng **Box Padding (`+0.2m` đã lọc đáy)** + đo tỷ lệ điểm vỏ/lõi khi chấm trên CenterPoint Proposals. |
| **B8** | Lệch pha thời gian LiDAR–Camera & ảnh mờ/tối | **V2** | Ghi rõ vào `DECISIONS.md` / Known Limitations. |
| **B9** | Vật liệu hấp thụ (intensity) & Multipath trời mưa | **V2** | Ghi rõ vào `DECISIONS.md` / Known Limitations. |
| **B10** | Vùng mù nóc xe (Roof Blind Cone, $r < 5\text{m}$) | **V2** | Ghi chú trong EDA/Guideline & tách nhóm biên $0\text{–}5\text{m}$ khi phân tích mật độ. |

### Nhóm C: Kiểm chứng Model (`J2.2`), Blind Test (`J1.5`) & Thống kê
| ID | Tên lỗ hổng | Lịch | Hướng xử lý chốt |
| :---: | :--- | :---: | :--- |
| **C1** | Thiếu thực nghiệm AI Proposals & Pure LiDAR-FN | **D2** | Chạy M45 trực tiếp trên `predictions_3d.json` (`min_score=0.1` sẵn có!) + ghi rõ Pure LiDAR-FN vào Roadmap V2. |
| **C2** | Lệch Taxonomy 23 vs 10 class & bán kính 50/40/30m | **D2** | Map 23→10 class chuẩn nuScenes và lọc đúng bán kính **50m (xe) / 40m (người, xe 2 bánh) / 30m (cone, barrier)** trước khi tính Miss Rate. |
| **C3** | Bẫy 3D IoU sụp đổ trên vật thể nhỏ | **D2** | Báo cáo bộ lỗi chuẩn nuScenes (**ATE, ASE, AOE**) + tính 3D IoU **tách riêng từng nhóm class**. |
| **C4** | Thiếu Rubric cứng cho Blind Test | **D1** | Viết `docs/blind_test_rubric.md` (tiêu chí `L/W`, tâm $<0.3\text{m}$, `yaw` $<15^\circ$) để giữ Cohen's Kappa $\kappa \ge 0.75$. |
| **C5** | Nhiễu nội tại GT nuScenes & `bus.bendy` | **D3** | Gắn cờ `vehicle.bus.bendy` và GT 1–2 điểm xa $>50\text{m}$ khi phân tích lỗi ở `J1.5`/`J2.2`. |
| **C6** | Thiếu Ablation, Sensitivity & Invariant Tests | **D1 & D3** | **D1:** Unit tests (SE(3) Rigid Transform Invariance + Static Thickness). **D3:** Script Ablation + Sensitivity $\pm 15\%$ + Median/IQR/P90. |

### Nhóm D: Vận hành 4D & Kỹ thuật Hệ thống
| ID | Tên lỗ hổng | Lịch | Hướng xử lý chốt |
| :---: | :--- | :---: | :--- |
| **D1** | Tư duy Frame-level thay vì Track-level (4D) | **D1 & D3** | Tính `track_max_pts` (`groupby('instance_token').max()`) tách Frame-Hard vs True Track-Hard. |
| **D2** | Hiệu ứng vách đá (Threshold Cliff) & Budget Senior | **D1 & D3** | **D1:** Xuất thêm continuous `risk_score` $S \in [0, 1]$ trong `scoring.py`. **D3:** Vẽ đường cong **Recall@Budget (10/15/20%)**. |
| **D3** | Khả năng chuyển cảm biến 32→64/128-beam | **D3 / V2** | Ghi quy trình hiệu chỉnh lại `thresholds.yaml` theo phân vị (quantile) vào `DECISIONS.md` / Báo cáo. |
| **D4** | Matching không tất định & Reproducibility | **D1 & D2** | **Hungarian Matching** (`scipy.optimize.linear_sum_assignment`), cố định seed, lưu **SHA256 hash của `thresholds.yaml`** vào metadata output. |
| **D5** | Thiếu mô phỏng Unit Economics ("So what?") | **D3** | Script xuất bảng mô phỏng tiết kiệm giờ Senior & giảm rework trên quy mô 10.000 frame. |

### Nhóm E: 12 Lỗ hổng Tầng Đáy & Bẫy Tự Cắn Ngược
| ID | Tên lỗ hổng | Lịch | Hướng xử lý chốt |
| :---: | :--- | :---: | :--- |
| **E1** | Rolling-Shutter trong 1 sweep khi cua gấp | **V2** | Ghi vào `DECISIONS.md` / Known Limitations (gắn cờ scene ego yaw-rate cao nếu phân tích sâu). |
| **E2** | Cụt sweep ở Keyframe 0 & Multi-sweep 2 chiều | **D2** | Cửa sổ trượt **2 chiều thích nghi đủ 5 sweeps** trong scene (frame 0 lấy `t..t+4`, giữa lấy `t-2..t+2`, cuối lấy `t-4..t`). |
| **E3** | Bất định hướng $180^\circ$ & vật đối xứng quay | **D2** | Bỏ AOE cho `traffic_cone`, tính AOE $\bmod \pi$ ($180^\circ$) cho `barrier`, tách **Yaw Drift ($<90^\circ$)** vs **Heading Flip ($\approx 180^\circ$)**. |
| **E4** | 1 điểm ngoại lai phá `span` & cắt đáy cụt vật thấp | **D1** | Dùng **P95–P05** cho `span_x/y` (khi $n \ge 10$) và **`z_cut = min(0.15, 0.15 * h)`** cho lọc đáy. |
| **E5** | Dồn cục điểm cự ly gần (Point Clumping) | **D1** | Bổ sung **Local BEV Grid Occupancy (lưới $4\times 2$)** đo tỷ lệ ô có $\ge 1$ điểm. |
| **E6** | Vật cản tĩnh vô hình (tường/trụ cầu) & ranh giới cam | **D1** | **LiDAR Depth Consistency**: nếu $>55\%$ điểm LiDAR chiếu lọt 2D bbox nằm gần hơn object $\ge 1.5\text{m}$ → `cam_visible = False`. |
| **E7** | Ngụy lặp mẫu (Pseudoreplication) làm phồng $p$-value | **D3** | Tính **95% CI bằng Scene-level Block Bootstrap** & báo cáo Effect Size làm chỉ số chính. |
| **E8** | Nghịch lý Simpson & nhiễu đồng biến theo `distance` | **D3** | Tính **Partial Correlation** (khử `distance` + `class`) & bảng **Within-Distance (`car 20–35m`)**. |
| **E9** | Human Bias trong Blind Test | **D1** | Trộn thứ tự độc lập từng người, xóa sạch metadata (chỉ `CASE_001...`), cài 5–10 ca **warm-up** + **sentinel**. |
| **E10** | Tràn hàng đợi Đỏ do Background FP ở `score_thr=0.1` | **D2** | Chạy **Cross-Class NMS** (`BEV IoU > 0.3`) trước và tách bucket `0.1 <= conf < 0.3` sang luồng **"Quick Reject (2s)"**. |
| **E11** | `nusc.box_velocity()` trả về `NaN` trên 1-frame track | **D1–D2** | Check `np.isnan(vel).any()` trước khi so `0.5 m/s` → tách riêng trạng thái **`Unknown_Velocity`**. |
| **E12** | Điểm mù Escape Rate trên luồng Xanh | **V2** | Đưa quy định **Random Audit 5–10%** luồng Xanh vào Auto-Routing Playbook. |

---

## Phần 3: Task Breakdown Code Freeze 3 Ngày (T6 `04/12` – CN `06/12`)

### Ngày 1 — Thứ 6 (`04/12`): Core Engine v2 + Mở khóa `J1.4` & `J1.5`
* **T1.1 — Config (`configs/thresholds.yaml`):** Bổ sung toàn bộ tham số cho `E4` (`z_cut`, `span_quantiles`), `B2+E5` (`min_span_x/y`, `min_bev_grid_occ`, `l_shape_classes`), `B1+E6` (`min_bbox_px`, `depth_occl_margin_m`, `depth_occl_ratio`), `B5` (`min_z_span_ratio`), `D2` (`risk_score` weights), `E9` (warm-up/sentinel).
* **T1.2 — Utilities (`src/nusc_utils.py`):** Thống nhất 1 hàm `extract_clean_local_points()` (`A7`, `B4+E4`), nâng cấp `project_box_to_camera()` với `min_bbox_px` + **LiDAR Depth Consistency** (`B1+E6`), thêm helper `get_safe_velocity()` xử lý `NaN` (`E11`).
* **T1.3 — Geometry (`src/geometry_pilot.py`):** Tính `pca_ratio_norm` trên `(x_local/l, y_local/w)`, `span_x/y` dùng P95–P05 (`B2+E4`), `bev_grid_occ` $4\times 2$ (`E5`), `z_span_ratio` (`B5-lite`).
* **T1.4 — Scoring (`src/scoring.py`):** Tách tier `Unobservable` (`A5`), cấm GT `visibility` (`A6`), class-aware L-shape (`B2`), tính `risk_score` (`D2`), `track_max_pts` (`D1`), lưu SHA256 hash `thresholds.yaml` (`D4`), giữ nguyên 15 cột contract cũ + append cột mới.
* **T1.5 — Blind Test Sampler & Rubric (`src/select_blind_cases.py`, `docs/blind_test_rubric.md`):** Khóa 1 `instance_token` (`A1`), bỏ `Unobservable` (`A5`), phân tầng Class $\times$ Dist + 15–20 Control (`A4`), shuffle độc lập + ẩn metadata + warm-up/sentinel (`E9`), viết Rubric cứng (`C4`).
* **T1.6 — Unit Tests (`tests/test_core_invariants.py`):** Khóa `B6` (`l=10, w=2`), SE(3) Rigid Transform Invariance (`C6`), `A7` unified counter, `E11` `NaN` velocity. Chạy full `v1.0-mini` → xuất `hard_case_list.csv` v2 & `blind_cases_input.csv` v2 giao Đức Anh.

### Ngày 2 — Thứ 7 (`05/12`): Full `J2.2` (CenterPoint Eval) + `J3.2` (Bidirectional Multi-sweep)
* **T2.1 — CenterPoint Eval (`src/eval_corr.py`):** Map 23→10 class + bán kính 50/40/30m (`C2`); Hungarian Matching + fixed seed (`D4`); tính **ATE / ASE / AOE** (bỏ AOE `traffic_cone`, mod $180^\circ$ `barrier`, tách Yaw Drift vs Heading Flip `C3+E3`) + 3D IoU tách theo class; tách riêng báo cáo 4 `val` scenes vs 6 `train` scenes; hỗ trợ `--dataroot --version` để tuần sau cắm lát cắt `trainval` chạy 1 lệnh.
* **T2.2 — Proposal Mode (`src/eval_corr.py`):** Chạy M45 trực tiếp trên `predictions_3d.json` (`score_thr=0.1`) kèm **Cross-Class NMS** + tách bucket `0.1–0.3` Quick Reject (`C1+E10`) + Box Padding `+0.2m` (`B7`).
* **T2.3 — Bidirectional Multi-sweep (`src/multisweep.py`):** Cửa sổ trượt **2 chiều đủ 5 sweeps** trong scene (`E2`), dùng đúng hàm đếm sạch thống nhất (`A7`, `B4+E4`), tách Recovery Rate (`Unobservable`) và Rescue Rate theo `Static` / `Moving` / `Unknown_Velocity` (`B3+E11`), xuất màu theo $\Delta t$ cho BEV & Demo; thêm unit test Static Thickness (`C6`).

### Ngày 3 — Chủ Nhật (`06/12`): Analysis Suite, `trainval` Selector & Code Freeze
* **T3.1 — Statistical & Ops Analysis Suite (`src/analysis_suite.py`):** Tự động xuất bảng & CSV từ output của `J1.3`/`J2.2`/`J3.2`:
  * Scene-level Block Bootstrap 95% CI (`E7`) + Partial Correlation & Within-Distance `car 20–35m` (`E8`).
  * Ablation Study + Sensitivity $\pm 15\%$ + Median/IQR/P90 (`C6`) + flag `bus.bendy` & GT 1–2 pts $>50\text{m}$ (`C5`).
  * Recall@Budget 10/15/20% (`D2`) + Track-level vs Frame-level Hard (`D1`) + bảng Unit Economics 10.000 frames (`D5`).
* **T3.2 — `v1.0-trainval` Val Slice Helper (`src/select_val_blobs.py`):** Script đọc `v1.0-trainval_meta.tgz` chọn ra 1–2 blob parts có mật độ `val` scenes Đêm + Mưa + Long-tail cao nhất (`A3`) để Đức Anh chạy Colab đầu tuần sau (nếu kịp quota).
* **T3.3 — Documentation & Code Freeze (`DECISIONS.md`):** Cập nhật toàn bộ Known Limitations & Roadmap V2 (`B5 ring_index`, `B8`, `B9`, `B10`, `E1`, `E12`, `D3` quantile scaling), chạy full `pytest`, chốt Code Freeze tối CN `06/12`.
