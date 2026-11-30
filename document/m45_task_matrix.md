# M45 — Task IO & Skill Matrix

> File chính để **chia việc**. Quy trình và công cụ xem `m45_tooling_and_process.md`.

## 1. Mục tiêu dự án

- **Bài toán:** Thiếu người gán nhãn 3D → tự động chấm **độ khó hình học** của từng object LiDAR (nuScenes-mini), cứu ca khó bằng **multi-sweep**.
- **3 chỉ số cần chứng minh:**
  1. `Hard-case Precision` — Pilot (hình học 3D + chiếu 2D) tốt hơn Baseline (đếm điểm).
  2. `Correlation density–error` — mật độ/độ trải điểm tương quan với sai số IoU, `yaw`, thời gian vẽ.
  3. `Multi-sweep Rescue Rate` — % ca Đỏ được nâng hạng khi gộp 3–5 sweeps.
- **Thời gian:** 30/11 – 20/12/2026 (3 sprint × 1 tuần).

---

## 2. Bảng Task theo IO

**Mã skill:** xem mục 3. **DRI** = 1 người chịu trách nhiệm duy nhất, *(hỗ trợ)* ghi trong ngoặc.

### Sprint 1 — Lõi hình học & kiểm chứng Hard-case (30/11 – 06/12)

| ID | Mục đích | Input | Output (DoD) | Skill | DRI | Hạn | Chặn bởi |
|---|---|---|---|---|---|---|---|
| T1.1 | Có hạ tầng làm việc chung | — | Repo + Sheets + nhóm Zalo chạy; 5/5 người xác nhận vai trò | PM, GIT | PM Ops | 30/11 (T2) | — |
| T1.2 | Có bảng dữ liệu object để mọi bước sau dùng | nuScenes-mini (~4GB) | `data/objects.csv` đủ cột `sample_token, ann_token, class, dist, num_pts, size_wlh, visibility`, 404 sample | PY, NUSC | Dev 1 | 01/12 (T3) | T1.1 |
| T1.3 | Hiểu phân bố mật độ điểm để đặt ngưỡng | `objects.csv` | Notebook + 3 CSV: `density_by_dist`, `density_by_class`, `zero_pts_ratio` | PY, STAT, VIZ | Dev 2 | 02/12 (T4) | T1.2 |
| T1.4-pre | Chọn cách fit PCA L-shape trước khi code chính | 5–10 object mẫu | Prototype ~30 dòng chạy được + approach ghi vào `Decision_Log` | PY, GEO | Dev 1 | 03/12 (T5) | T1.2 |
| T1.4 | Chấm tier Baseline vs Pilot cho từng object | `objects.csv`, approach T1.4-pre, ngưỡng T1.3 | `outputs/reports/hard_case_list.csv` có `tier_baseline`, `tier_pilot` (Xanh/Vàng/Đỏ) + cột lý do | PY, GEO, NUSC | Dev 1 | 04/12 (T6) | T1.3, T1.4-pre |
| T1.5 | Tạo bộ test mù để đo Precision khách quan | `hard_case_list.csv` | 60 ảnh ghép (crop camera + BEV LiDAR), 30 Baseline + 30 Pilot, ẩn nhãn, có trên Drive + hướng dẫn chấm | PY, NUSC, VIZ | Dev 1 | 05/12 (T7) | T1.4 |
| T1.6 | Đo **Hard-case Precision** | 60 ảnh + hướng dẫn chấm | `verify_60_cases.xlsx` 60/60 dòng (`0/1` + ghi chú) + bảng % Precision Baseline vs Pilot | QA | QA / Data | 06/12 (CN) | T1.5 |
| T1.7 | **Gate 1:** chốt công thức Pilot, không sửa về sau | Kết quả T1.4, T1.6 | `Decision_Log` cập nhật; mọi task S1 = Done | PM | PM Ops *(Dev 1 chốt kỹ thuật)* | 06/12 (CN) | T1.6 |

### Sprint 2 — Tương quan lỗi & Multi-sweep (07/12 – 13/12)

| ID | Mục đích | Input | Output (DoD) | Skill | DRI | Hạn | Chặn bởi |
|---|---|---|---|---|---|---|---|
| T2.1 | Đo **Rescue Rate** khi gộp sweep | nuScenes-mini, `scoring.py` (Pilot đã chốt) | `src/multisweep.py` (1/3/5 sweeps, bù ego-pose) + `multisweep_rescue.csv` + hướng dẫn 5 bước cho QA | PY, GEO, NUSC | Dev 1 | 08/12 (T3) | T1.7 |
| T2.2 | Có box dự đoán của model 3D để đo sai số | nuScenes-mini; ưu tiên pre-computed CenterPoint | `predictions_3d.json` khớp 404 sample (≤ 2h GPU) | ML, NUSC | Dev 2 | 09/12 (T4) | T1.2 |
| T2.3 | Chứng minh **Correlation density–error** | `predictions_3d.json`, GT, `hard_case_list.csv` | `src/eval_corr.py` + `correlation_metrics.csv` (IoU, lỗi `yaw`, Pearson/Spearman + p-value) | PY, STAT, GEO | Dev 2 | 10/12 (T5) | T2.2 |
| T2.4 | Chứng minh multi-sweep **giảm thời gian vẽ** thực tế | 15 cuboid khó + tool T2.1 | `human_timing_log.xlsx`: giây/cuboid, lệch IoU/`yaw`, 1-sweep vs 5-sweep, ≥ 2 người vẽ | QA | QA / Data | 11/12 (T6) | T2.1 |
| T2.5 | Biến số liệu thành bằng chứng trực quan | CSV từ T1.3, T1.6, T2.1, T2.3, T2.4 | ≥ 6 PNG 300 DPI trong `outputs/figures/`, đồng bộ màu/font | VIZ | Docs / Visual | 13/12 (CN) | T2.3, T2.4 |
| T2.6 | **Gate 2:** đóng băng số liệu | Toàn bộ output S2 | Số liệu chốt 100%; không chạy lại experiment | PM | PM Ops *(Dev 1 xác nhận số liệu)* | 13/12 (CN) | T2.5 |

### Sprint 3 — Demo, đóng gói, tổng duyệt (14/12 – 20/12)

| ID | Mục đích | Input | Output (DoD) | Skill | DRI | Hạn | Chặn bởi |
|---|---|---|---|---|---|---|---|
| T3.1 | Demo trực quan để thuyết phục giám khảo | `hard_case_list.csv`, `multisweep.py` | App Streamlit + Plotly: lọc Tier, Camera 2D + point cloud 3D, nút 1/5-sweep; ≥ 10 ca khó; không crash | PY, APP | Dev 1 *(Dev 2: scaffold; Docs: layout)* | 16/12 (T4) | T2.6 |
| T3.2 | Chuyển kết quả thành quy trình vận hành | Số liệu + biểu đồ đã chốt | `final_report.md` 4 phần (Pain point → Phương pháp → Thực nghiệm → Giá trị) + Auto-Routing Policy + `README.md` | DOC | Docs / Visual *(PM Ops hỗ trợ)* | 17/12 (T5) | T2.6 |
| T3.3 | Kể câu chuyện trong 12–15 slide | Biểu đồ T2.5, report T3.2 | Slide trong `docs/`, Dev 1 đã soát số liệu | PRES | Docs / Visual | 18/12 (T6) | T3.2 |
| T3.4 | Phòng sự cố demo tại phòng thi | App T3.1 | `docs/demo_backup.mp4` 60–90s, 1080p, chạy offline | PRES | Docs / Visual *(QA quay/test)* | 18/12 (T6) | T3.1 |
| T3.5 | Tập dượt thời gian & phản biện | Slide, app, video | Khớp thời lượng; 10 câu Q&A + trả lời | PRES, PM | PM Ops | 19/12 (T7) | T3.3, T3.4 |
| T3.6 | Nộp bài sạch, tái lập được | Toàn bộ sản phẩm | Repo sạch, chạy lại 100%, đủ link nộp | GIT, DOC | Dev 1 | 20/12 (CN) | T3.5 |

---

## 3. Skill Matrix

### 3.1. Danh mục skill

| Mã | Skill | Ví dụ cụ thể |
|---|---|---|
| PY | Python / Pandas | Đọc/ghi CSV, xử lý bảng, viết script |
| GEO | Hình học 3D | PCA, xoay box, chiếu 3D→2D, bù ego-pose |
| NUSC | nuScenes-devkit | `get_sample_data`, `Box.render`, sweeps |
| ML | Chạy model 3D trên Colab | GPU, CUDA, format prediction nuScenes |
| STAT | Thống kê | Pearson/Spearman, p-value, phân bố |
| APP | Streamlit + Plotly | UI tương tác, point cloud 3D |
| VIZ | Vẽ biểu đồ | matplotlib/Sheets, chuẩn hóa màu, 300 DPI |
| QA | Đánh giá & gán nhãn 3D | Nhìn point cloud ước lượng `yaw`, bấm giờ, ghi log |
| DOC | Viết tài liệu | Report, README, policy |
| PRES | Slide & video | Thiết kế slide, quay/dựng video |
| PM | Điều phối | Deadline, họp, Kanban, Scorecard |
| GIT | GitHub | Repo, Issue, PR, review |

### 3.2. Skill × Task (số task cần skill → độ ưu tiên đào tạo)

| Skill | Task cần | Số task |
|---|---|---|
| PY | T1.2, T1.3, T1.4-pre, T1.4, T1.5, T2.1, T2.3, T3.1 | 8 |
| GEO | T1.4-pre, T1.4, T2.1, T2.3 | 4 |
| NUSC | T1.2, T1.4, T1.5, T2.1, T2.2 | 5 |
| ML | T2.2 | 1 |
| STAT | T1.3, T2.3 | 2 |
| APP | T3.1 | 1 |
| VIZ | T1.3, T1.5, T2.5 | 3 |
| QA | T1.6, T2.4 | 2 |
| DOC | T3.2, T3.6 | 2 |
| PRES | T3.3, T3.4, T3.5 | 3 |
| PM | T1.1, T1.7, T2.6, T3.5 | 4 |
| GIT | T1.1, T3.6 | 2 |

### 3.3. Skill × Vai trò

Mức: **3** = làm chính · **2** = làm được / thay thế · **1** = hỗ trợ · **–** = không cần.
*Đây là mức kỳ vọng theo vai trò. Từng người tự chấm lại theo năng lực thật ở buổi kick-off.*

| Skill | Dev 1 | Dev 2 | PM Ops | QA / Data | Docs / Visual |
|---|:-:|:-:|:-:|:-:|:-:|
| PY | 3 | 3 | – | 1 | 1 |
| GEO | 3 | 2 | – | 1 | – |
| NUSC | 3 | 2 | – | – | – |
| ML | 1 | 3 | – | – | – |
| STAT | 2 | 3 | – | 1 | 1 |
| APP | 3 | 2 | – | – | 1 |
| VIZ | 1 | 2 | – | 1 | 3 |
| QA | 2 | 1 | – | 3 | 1 |
| DOC | 1 | 1 | 2 | 1 | 3 |
| PRES | – | – | 2 | 2 | 3 |
| PM | 1 | – | 3 | – | – |
| GIT | 3 | 3 | 1 | 1 | 1 |

**Người làm thay (backup) cho các task quan trọng:**

| Task | DRI | Backup |
|---|---|---|
| T1.4, T2.1 (lõi hình học) | Dev 1 | Dev 2 |
| T2.2, T2.3 (model + tương quan) | Dev 2 | Dev 1 |
| T1.6, T2.4 (chấm mẫu, bấm giờ) | QA / Data | Dev 1 tự chấm 40 mẫu |
| T2.5, T3.3 (biểu đồ, slide) | Docs / Visual | Dev 2 (biểu đồ), PM Ops (slide) |
| T3.1 (demo) | Dev 1 | Phát video T3.4 |

---

## 4. Luồng phụ thuộc

```mermaid
flowchart LR
    T11[T1.1 Setup] --> T12[T1.2 extract]
    T12 --> T13[T1.3 EDA]
    T12 --> T14p[T1.4-pre PCA]
    T13 --> T14[T1.4 scoring]
    T14p --> T14
    T14 --> T15[T1.5 60 ảnh]
    T15 -->|handoff| T16[T1.6 QA chấm]
    T16 --> G1{{Gate 1}}
    G1 --> T21[T2.1 multisweep]
    T12 --> T22[T2.2 Colab pred]
    T22 --> T23[T2.3 eval_corr]
    T21 -->|handoff| T24[T2.4 QA bấm giờ]
    T23 -->|handoff| T25[T2.5 biểu đồ]
    T24 --> T25
    T25 --> G2{{Gate 2}}
    G2 --> T31[T3.1 demo]
    G2 --> T32[T3.2 report]
    T32 --> T33[T3.3 slide]
    T31 --> T34[T3.4 video]
    T33 --> T35[T3.5 dry-run]
    T34 --> T35
    T35 --> T36[T3.6 nộp]
```

**Điểm nghẽn:** Dev 1 nằm trên đường găng (T1.2 → T1.4 → T1.5 → T2.1 → T3.1). Nếu Dev 1 trễ 1 ngày, QA và cả Sprint 2 trễ theo → ưu tiên gỡ vướng cho Dev 1 trước.

**Fallback cho task rủi ro:**
- **T1.4-pre** quá 4h chưa có prototype → adapt L-shape fitting có sẵn (Zhang et al.).
- **T2.2** quá 3h lỗi môi trường → dùng pre-computed predictions, hoặc tăng T2.4 từ 15 lên 40 cuboid.
- **T1.6 / T2.4** quá 21:00 T6 chưa nộp → Dev 1 tự chấm/bấm giờ.
- **T3.1** crash lúc thi → phát video T3.4.
