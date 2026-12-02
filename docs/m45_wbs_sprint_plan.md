# M45 — WBS & Sprint Plan

**Tên đề tài:** LiDAR Point Density & Annotation Difficulty Analyzer  
**Bộ dữ liệu:** nuScenes (`v1.0-mini` cho phát triển/demo, mở rộng thống kê khi cần)  
**Thời gian triển khai:** 3 tuần (Thứ 2, 30/11/2026 – Chủ nhật, 20/12/2026)  
**Mục đích file này:** WBS chi tiết, phân công task, DoD và Risk Register. Xem quy trình vận hành và bộ công cụ tại file `m45_tooling_and_process.md`.  
**Mục tiêu cốt lõi:** Giải quyết điểm nghẽn thiếu nhân sự gán nhãn 3D bằng hệ thống tự động chấm độ khó hình học, loại bỏ thời gian đoán mò góc hướng (`yaw`) ở các ca thưa điểm và giải cứu ca khó bằng gộp nhiều frame LiDAR (multi-sweep).  
**Chỉ số đánh giá chính:**
* `Hard-case Precision` (đối chứng Baseline đếm điểm vs Pilot hình học 3D + chiếu 2D).
* `Correlation density–error` (tương quan giữa mật độ/độ trải điểm với sai số 3D IoU, sai số góc `yaw` và thời gian vẽ thực tế).
* `Multi-sweep Rescue Rate` (tỷ lệ % vật thể khó được cứu lên mức dễ vẽ sau khi gộp 3–5 sweeps).

---

## 1. Hệ thống Quản lý Tập trung

Toàn bộ nhóm chỉ vận hành trên đúng **3 nền tảng** để tránh phân tán thông tin và loại bỏ rào cản sử dụng công cụ:

### 1.1. Google Sheets — Master Project Tracker
Dùng để theo dõi tiến độ và minh bạch đóng góp của từng thành viên, gồm 3 tab bắt buộc:
* **Tab 1 — `Milestones`:** Chỉ quản lý ở tầng deliverable lớn (15–20 dòng), không copy chi tiết từ GitHub Issues. Cột: `ID` | `Tuần` | `Đầu ra lớn` | `DRI` | `Link Issue GitHub` | `Hạn` | `Trạng thái` | `PM Duyệt`.
* **Tab 2 — `Member_Scorecard`:** Tự động tổng hợp bằng công thức `COUNTIFS`: Tỷ lệ hoàn thành đúng hạn (%), Tỷ lệ đạt nghiệm thu ngay lần đầu không phải sửa lại (%), Tỷ lệ tham gia check-in đầy đủ (%). Đây là cơ sở duy nhất để đánh giá mức độ đóng góp cuối kỳ.
* **Tab 3 — `Decision_Log`:** Lưu toàn bộ các quyết định kỹ thuật đã chốt (ngưỡng mật độ điểm, định nghĩa Tier Xanh/Vàng/Đỏ, công thức chấm điểm Pilot, cấu hình multi-sweep) kèm ngày chốt để tránh thay đổi yêu cầu giữa chừng.

> Risk Register **không có tab riêng** — quản lý bằng label `blocked` trên GitHub Issues để tránh nhập liệu 2 lần.

### 1.2. GitHub Repository — Kho Lưu trữ Mã nguồn & Sản phẩm
Khóa cứng cấu trúc thư mục ngay từ ngày đầu khởi động. Không push dữ liệu raw nuScenes lên repo, chỉ lưu các bảng CSV đã trích xuất, mã nguồn và báo cáo:

```text
m45-lidar-difficulty/
├── configs/             # File cấu hình ngưỡng Baseline / Pilot
├── data/                # Chỉ lưu file CSV/JSON đã xử lý (không push raw ~4GB)
├── src/
│   ├── extract.py       # Đọc nuScenes-mini -> objects.csv
│   ├── scoring.py       # Bộ chấm điểm Baseline vs Pilot (PCA L-shape + chiếu 2D-3D)
│   ├── multisweep.py    # Gộp 3-5 sweeps (bù ego-pose) & đo tỷ lệ cứu ca khó
│   └── eval_corr.py     # Tính Correlation density-error (3D IoU, sai số yaw)
├── notebooks/           # Notebook chạy GPU Colab (3D detector benchmark)
├── app/                 # Mã nguồn giao diện demo tương tác (Streamlit + Plotly)
├── outputs/
│   ├── figures/         # Toàn bộ biểu đồ PNG chuẩn báo cáo (300 DPI)
│   └── reports/         # hard_case_list.csv, bảng EDA, SOP Auto-Routing
└── docs/                # Slide thuyết trình, kịch bản Q&A, video demo dự phòng
```

### 1.3. Kênh Giao tiếp — Zalo (Chính) + Google Meet (Họp)
* **Zalo:** Ghim cố định 1 tin nhắn chứa 3 link (Google Sheets, GitHub Project, Google Meet link dự phòng). Mọi đầu việc giao mới đều tạo qua tính năng *Giao việc / Nhắc hẹn* để tự nhắc trước deadline. Thảo luận kỹ thuật dài → chuyển sang comment trong GitHub Issue.
* **Google Meet:** Họp đồng bộ 1 buổi/tuần 20–30 phút, pair-debug khi cần share màn hình.

> Discord **không dùng** — overhead không cần thiết với nhóm 5 người dùng Zalo là chính.

---

## 2. Cơ cấu Nhân sự & Ma trận Phân quyền (RACI)

### 2.1. Phân bổ Vai trò

* **Dev 1 — Tech Lead:** Kiến trúc hệ thống, lập trình lõi kỹ thuật (extract, scoring, multisweep, eval), module multi-sweep, review PR của Dev 2, duyệt chất lượng đầu ra (Gatekeeper). Dùng AI agent cho cả code lẫn research.
* **Dev 2 — Core Dev:** Module độc lập (Colab notebook, UI Streamlit scaffold, eval_corr), review chéo cho Dev 1. Dùng AI agent cho cả code lẫn research.
* **PM Ops:** Nhắc deadline Zalo, cập nhật Google Sheets Milestones, tổ chức họp tuần, kéo thẻ Kanban, không làm kỹ thuật.
* **QA / Data:** Chấm 60 mẫu kiểm chứng (T1.6), bấm giờ vẽ cuboid (T2.4), kiểm thử output Dev.
* **Docs / Visual:** Vẽ biểu đồ từ CSV (T2.5), thiết kế slide (T3.3), quay video demo (T3.4), viết tài liệu.

### 2.2. Ma trận RACI
*Chú thích: **R** (Responsible — Trực tiếp thực hiện) | **A** (Accountable — Chịu trách nhiệm duyệt cuối) | **C** (Consulted — Tham vấn) | **I** (Informed — Nhận thông báo).*

| Hạng mục đầu ra (Deliverable) | Dev 1 (Tech Lead) | Dev 2 (Core Dev) | PM Ops | QA / Data | Docs / Visual |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Kiến trúc hệ thống & Bộ lọc hình học (Baseline/Pilot) | **R / A** | C | I | I | I |
| Kiểm chứng `hard-case precision` (chấm 60 ca mẫu) | A | I | I | **R** | I |
| Chạy 3D Detector trên Colab & đo `Correlation` | A | **R** | I | I | I |
| Thực nghiệm bấm giờ vẽ cuboid (1-sweep vs 5-sweep) | A | C | I | **R** | C |
| Module gộp Multi-sweep & Demo App Streamlit + Plotly | **R / A** | C | I | I | I |
| Báo cáo EDA, SOP Auto-Routing, Slide & Video Backup | A | C | C | I | **R** |

**Nguyên tắc 1 DRI:** Không bao giờ ghi 2–3 tên cùng chịu trách nhiệm cho 1 đầu việc. Có thể làm chung nhưng luôn có 1 người duy nhất đứng tên DRI chịu trách nhiệm về tiến độ và chất lượng.

---

## 3. Kế hoạch Triển khai Chi tiết (WBS)

> **Quy tắc nghiệm thu chung:** Mọi đầu việc chỉ được chuyển sang trạng thái `Done` khi có đường dẫn file cụ thể trên GitHub/Drive và đạt đủ **Tiêu chuẩn nghiệm thu (Definition of Done — DoD)**.

### Sprint 1: Xây lõi hình học & Kiểm chứng Hard-case (30/11 – 06/12/2026)

| Task ID | Đầu việc cụ thể | Owner | Deadline | Đầu ra (Output) & Tiêu chuẩn nghiệm thu (DoD) |
| :--- | :--- | :--- | :--- | :--- |
| **T1.1** | Khởi tạo Repo GitHub, Google Sheets Tracker, kênh giao tiếp & phân công RACI | PM Ops | 30/11 (T2) | Link Sheet và Repo hoạt động; 100% thành viên tham gia và xác nhận vai trò. |
| **T1.2** | Tải `nuScenes-mini` (~4GB), viết `src/extract.py` quét toàn bộ 404 sample | Dev 1 | 01/12 (T3) | File `data/objects.csv` đủ cột (`sample_token`, `ann_token`, `class`, `dist`, `num_pts`, `size_wlh`, `visibility`), chạy không lỗi. |
| **T1.3** | Thống kê EDA thô: phân bố mật độ điểm theo khoảng cách và theo từng class | Dev 2 | 02/12 (T4) | Notebook + 3 bảng CSV (`density_by_dist`, `density_by_class`, `zero_pts_ratio`). |
| **T1.4-pre** | Research & prototype PCA L-shape fitting: Dùng AI agent tìm implementation PCA oriented bounding box cho point cloud Python (numpy/sklearn), prototype trên 5–10 object mẫu, chọn approach và ghi vào Decision_Log | Dev 1 | 03/12 (T4) | Đoạn code prototype ~30 dòng chạy được; ghi rõ approach đã chọn và lý do vào Decision_Log trước khi viết `scoring.py` chính thức. |
| **T1.4** | Code `src/scoring.py`: **Baseline** (ngưỡng `num_pts`) vs **Pilot** (mật độ chuẩn hóa theo diện tích + độ trải XY bằng PCA + kiểm tra chéo chiếu camera 2D). Dùng `nuscenes-devkit` (`get_sample_data`, `Box.render`) làm chuẩn đối chiếu cho phép chiếu 3D→2D. | Dev 1 | 04/12 (T6) | File `outputs/reports/hard_case_list.csv` có đủ cột `tier_baseline`, `tier_pilot` (Xanh/Vàng/Đỏ) và cột giải thích lý do gắn cờ. |
| **T1.5** | Xuất bộ ảnh kiểm chứng mù gồm 60 object (30 từ Baseline, 30 từ Pilot, đã ẩn nhãn thuật toán) | Dev 1 | 05/12 (T7) | ⚠️ **Blocked by T1.4** — chỉ bắt đầu sau khi `scoring.py` đã chạy được. Thư mục 60 ảnh ghép (crop camera 2D + góc nhìn BEV 3D điểm LiDAR) đã tải lên Drive. |
| **T1.6** | Chấm điểm mù 60 mẫu: đánh dấu ca thực sự khó xác định góc `yaw`/kích thước để tính **Hard-case Precision** | QA / Data | 06/12 (CN) | File `verify_60_cases.xlsx` điền đủ 60/60 dòng (`0/1` + ghi chú lỗi cụ thể), ra bảng so sánh % Precision giữa Baseline và Pilot. |
| **T1.7** | **Gate Review Sprint 1 (Họp 30 phút — 20:00 CN):** Chốt công thức Pilot & số liệu Precision | Cả team | 06/12 (CN) | Cập nhật biên bản chốt trên `Decision_Log`; toàn bộ task Sprint 1 chuyển `Done`. |

### Sprint 2: Chứng minh tương quan lỗi & Giải cứu bằng Multi-sweep (07/12 – 13/12/2026)

| Task ID | Đầu việc cụ thể | Owner | Deadline | Đầu ra (Output) & Tiêu chuẩn nghiệm thu (DoD) |
| :--- | :--- | :--- | :--- | :--- |
| **T2.1** | Viết `src/multisweep.py` gộp 1, 3, 5 sweeps (có bù ego-pose) & chấm lại toàn bộ object bằng bộ Pilot | Dev 1 | 08/12 (T3) | File `multisweep_rescue.csv` thống kê rõ tỷ lệ % ca Tier Đỏ được nâng hạng lên Vàng/Xanh khi tăng số sweep. |
| **T2.2** | Dựng Colab Notebook: ưu tiên tìm pre-computed CenterPoint predictions trên nuScenes-mini trước; chỉ chạy inference tự chọn nếu không tìm được format phù hợp | Dev 2 | 09/12 (T4) | File `predictions_3d.json` chứa kết quả dự đoán khớp đủ 404 sample (giới hạn tiêu thụ dưới 2 giờ GPU L4/A100). |
| **T2.3** | Code `src/eval_corr.py`: ghép box dự đoán với Ground Truth, tính 3D IoU, sai số góc `yaw` & hệ số tương quan (Pearson/Spearman) | Dev 2 | 10/12 (T5) | File `correlation_metrics.csv` kèm p-value chứng minh mối tương quan giữa mật độ/độ trải điểm với mức độ sai số. |
| **T2.4** | Thực nghiệm người thật: chọn 15 cuboid khó, tổ chức bấm giờ vẽ ở 2 chế độ (1-sweep gốc vs 5-sweep) | QA / Data | 11/12 (T6) | ⚠️ **Blocked by T2.1** — chỉ bắt đầu sau khi `multisweep.py` chạy được và có hướng dẫn sử dụng. File `human_timing_log.xlsx` ghi đầy đủ thời gian vẽ (giây/cuboid) và độ lệch IoU/yaw của ít nhất 2–3 người vẽ. |
| **T2.5** | Thiết kế trọn bộ biểu đồ báo cáo (Scatter density–error, Boxplot theo class, Bar chart cứu ca khó, Biểu đồ giảm thời gian vẽ) | Docs / Visual | 13/12 (CN) | Tối thiểu 6 ảnh PNG (300 DPI), đồng bộ bảng màu và cỡ chữ lưu tại `outputs/figures/`. |
| **T2.6** | **Gate Review Sprint 2 (Họp 30 phút — 20:00 CN):** Khóa sổ toàn bộ dữ liệu thực nghiệm | Cả team | 13/12 (CN) | Chốt sạch 100% số liệu; đóng băng phần thuật toán để tập trung đóng gói ở Sprint 3. |

### Sprint 3: Xây dựng Demo, Đóng gói & Tổng duyệt (14/12 – 20/12/2026)

| Task ID | Đầu việc cụ thể | Owner | Deadline | Đầu ra (Output) & Tiêu chuẩn nghiệm thu (DoD) |
| :--- | :--- | :--- | :--- | :--- |
| **T3.1** | Xây dựng Demo tương tác bằng **Streamlit + Plotly**: lọc theo Tier, hiển thị song song Camera 2D + Point Cloud 3D xoay trực tiếp + nút gạt 1-sweep / 5-sweep | Dev 1 (backend/data binding) + Docs/Visual (UI layout) | 16/12 (T4) | Ứng dụng chạy mượt trên máy cá nhân, không lỗi văng, hiển thị sẵn tối thiểu 10 ca khó tiêu biểu. |
| **T3.2** | Biên soạn tài liệu chính sách vận hành **Auto-Routing Policy** + hoàn thiện `README.md` | PM Ops + Docs / Visual | 17/12 (T5) | File `outputs/reports/final_report.md` (hoặc PDF) đủ 4 phần: Pain point → Phương pháp → Thực nghiệm → Giá trị vận hành. |
| **T3.3** | Thiết kế Slide thuyết trình (12–15 slide, tối giản chữ, tập trung vào biểu đồ và ảnh trực quan 2D–3D) | Docs / Visual | 18/12 (T6) | Bản slide hoàn chỉnh trong `docs/`, đã qua vòng soát lỗi số liệu và chính tả của Dev 1. |
| **T3.4** | Quay video demo dự phòng (60–90 giây, độ phân giải 1080p) toàn bộ luồng tương tác của app | QA / Data + Docs / Visual | 18/12 (T6) | File `docs/demo_backup.mp4` rõ nét, phát mượt offline phòng sự cố phần cứng/mạng lúc thi. |
| **T3.5** | **Dry-run (Tổng duyệt):** Chạy thử thuyết trình bấm giờ thực tế + diễn tập Q&A phản biện | Cả team | 19/12 (T7) | Khớp đúng khung thời gian quy định; chốt danh sách 10 câu hỏi phản biện trọng tâm và câu trả lời. |
| **T3.6** | Chỉnh sửa cuối cùng sau Dry-run, dọn dẹp repo và bàn giao sản phẩm nộp thi | Cả team | 20/12 (CN) | Repo sạch, mã nguồn chạy tái lập được 100%, toàn bộ link và file nộp sẵn sàng. |

---

## 4. Quản trị Rủi ro (Risk Register)

| Rủi ro tiềm ẩn | Dấu hiệu cảnh báo sớm | Phương án dự phòng (Fallback Plan) |
| :--- | :--- | :--- |
| **Lỗi tương thích CUDA / thư viện 3D trên Colab** | Tốn quá **3 giờ** ở T2.2 vẫn chưa chạy được inference | Dừng sửa môi trường. Chuyển sang sử dụng pre-computed predictions công khai trên nuScenes hoặc tăng cỡ mẫu thí nghiệm gán tay từ 15 lên 40 cuboid để tính tương quan trực tiếp từ dữ liệu người thật. |
| **QA / Data chậm/bỏ ngang khâu chấm 60 mẫu (T1.6) hoặc bấm giờ vẽ (T2.4)** | Quá hạn 21:00 tối Thứ 6 vẫn chưa nộp file Excel | Dev 1 tự chấm nhanh 40 mẫu và tự bấm giờ đối chiếu để giữ đúng tiến độ; ghi nhận 0% hoàn thành cho đầu việc bị bỏ trên `Member_Scorecard`. |
| **Ứng dụng Demo Streamlit bị giật, lag hoặc crash tại phòng thi** | Máy quá nóng hoặc lỗi driver khi kết nối máy chiếu | Chuyển ngay sang phát video dự phòng `docs/demo_backup.mp4` (T3.4) và thuyết minh trực tiếp đè lên video. |
| **Lệch hệ tọa độ khi chiếu hộp 3D sang ảnh camera 2D** | Hộp 2D bị dịch vị trí hoặc xoay sai góc khi kiểm tra trực quan | Sử dụng trực tiếp các hàm chuẩn của `nuscenes-devkit` (`get_sample_data`, `Box.render`) làm chuẩn đối chiếu trước khi áp dụng tính toán tùy chỉnh. |
| **PCA L-shape fitting mất quá nhiều thời gian implement** | Dev 1 tốn quá 4 giờ ở T1.4-pre mà chưa có prototype chạy được | Dùng AI agent tra cứu repo có sẵn (ví dụ: L-shape fitting từ paper Zhang et al.), adapt trực tiếp thay vì viết từ đầu. |
