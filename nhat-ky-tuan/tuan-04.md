# Nhật ký tuần 04 · 30/11 – 06/12/2026 (Giai đoạn Build Tool · Sprint 1 · Mentor Duty giữa tuần 03/12/2026)

**Dự án:** **M45 — LiDAR Point Density & Annotation Difficulty Analyzer**  
**Giai đoạn:** Sprint 1 (`30/11 – 06/12/2026`) — Chuyển từ giai đoạn gán nhãn sang **Build Tool**.

**Vai trò điều phối & phụ trách luồng (theo Master Gantt):**
- **Hoàng Sỹ Khiêm** (`@khiem-hoang` / `2A202603244`) — Nền tảng dữ liệu, thuật toán Scoring & Multi-sweep (`J0.1`, `J0.2`, `J1.2`, `J1.3`, `J3.1`, `J3.2`)
- **Hoàng Thuận Thiên** (`@Tiny208` / `2A202603270`) — EDA phân bố mật độ, Chấm mù & Đánh giá tương quan, Tổng hợp báo cáo (`J1.1`, `J1.5`, `J2.2`, `J4.4`)
- **Hoàng Bá Đạt** (`@dat-hoang` / `2A202603100`) — UI Demo Streamlit + Plotly 3D & Biểu đồ báo cáo (`J4.1`, `J4.2`, `J4.3`)
- **Nguyễn Đức Anh** (`@ducanh-nguyen` / `2A202603209`) — Pre-computed CenterPoint predictions & Xuất bộ test mù (`J2.1`, `J1.4`)
- **Nguyễn Trọng Hùng** (`@tronghung-nguyen` / `2A202603147`) — Thực nghiệm bấm giờ vẽ cuboid 1-sweep vs 5-sweep & Hỗ trợ chấm mù/demo (`J3.3`, hỗ trợ `J1.4`, `J1.5`, `J4.2`, `J4.4`)

---

## Tổng quan tiến độ Master Gantt (tính đến 03/12/2026)

- **Tổng số Job toàn dự án:** `16` (`J0.1` → `J4.4`)
- **Đã hoàn thành (`Done`):** **8 / 16 jobs (50%)** — Vượt tiến độ kế hoạch đầu Sprint 1, không có job nào bị chặn (`0 Blocked`).
- **Đang làm (`In Progress`):** **1 / 16 jobs** (`J4.3` — Đạt đang vẽ bộ biểu đồ EDA 300 DPI, đã xong 2/6 biểu đồ).
- **Sẵn sàng triển khai ngay (`Todo` - đã mở khóa):** **1 / 16 jobs** (`J1.4` — Xuất bộ 60 ảnh test mù, đã mở khóa sau khi `J1.3` hoàn tất).
- **Chờ Upstream (`Todo`):** **6 / 16 jobs** (`J1.5`, `J2.2`, `J3.2`, `J3.3`, `J4.2`, `J4.4`).

---

## Chi tiết công việc tuần 04 (Sprint 1)

| Job ID | Luồng | Tên công việc | DRI | Hỗ trợ | Trạng thái | Kết quả / Ghi chú cập nhật (01/12 – 03/12) |
|---|---|---|---|---|---|---|
| `J0.1` | Nền tảng | Setup repo & tải nuScenes-mini | Khiêm | — | ✅ Done | Hoàn thành repo, `.venv` Python 3.11 & tải bộ dữ liệu `nuScenes-mini` (404 samples). |
| `J0.2` | Critical Path | `extract.py` → `objects.csv` | Khiêm | Thiên | ✅ Done | Trích xuất thành công `data/objects.csv` đủ **18.538 objects / 404 samples**, đã push `main`. |
| `J1.1` | Critical Path | EDA phân bố mật độ điểm | Thiên | — | ✅ Done | Hoàn thành notebook EDA + 3 CSV báo cáo mật độ điểm; chốt ngưỡng Baseline (`≤5 / ≤15 pts`) & Pilot (`≤0.5 / ≤2.0 pts/m²`) vào `thresholds.yaml` & `DECISIONS.md`. |
| `J1.2` | Critical Path | Prototype PCA L-shape + chiếu 3D→2D | Khiêm | — | ✅ Done | Hoàn thiện prototype PCA L-shape và phép chiếu 3D→2D. |
| `J1.3` | Critical Path | Code `scoring.py` (Baseline vs Pilot) | Khiêm | Thiên | ✅ Done | Hoàn thành `src/scoring.py` + **16/16 unit tests** + `outputs/reports/hard_case_list.csv` (18.538 objects / 404 samples); mở khóa `J1.4`. |
| `J2.1` | Song song | Lấy `predictions_3d.json` (CenterPoint) | Đức Anh | Khiêm | ✅ Done | Hoàn thành trích xuất/khớp CenterPoint predictions cho đủ **404/404 samples**. |
| `J3.1` | Song song | Lõi gộp Multi-sweep (1 / 3 / 5 sweeps) | Khiêm | — | ✅ Done | Hoàn thành lõi gộp point cloud 1 / 3 / 5 sweeps. |
| `J4.1` | Song song | Dựng khung UI Streamlit + Plotly | Đạt | Đức Anh | ✅ Done | Dựng khung `app/app.py` + `app/requirements.txt` (lọc Tier Đỏ/Vàng/Xanh, nút gạt 1/5-sweep, layout 2 cột 2D+3D) — PR #1. |
| `J4.3` | Song song | Vẽ bộ biểu đồ báo cáo (≥ 6 PNG 300 DPI) | Đạt | Thiên | 🟡 In Progress | Đã xong **2/6 biểu đồ EDA** (`fig01_density_by_distance.png`, `fig02_density_by_class.png` qua PR #5); 4/6 biểu đồ còn lại chờ `J1.5`, `J2.2`, `J3.2`, `J3.3`. |
| `J1.4` | Critical Path | Xuất bộ 60 ảnh test mù | Đức Anh | Khiêm, Hùng | ⬜ Todo (✅ Sẵn sàng) | Đã được mở khóa từ `J1.3`; Deadline: `05/12/2026`. |
| `J1.5` | Critical Path | Chấm mù 60 mẫu & Chốt Pilot | Thiên | Đức Anh, Hùng | ⬜ Todo (⏳ Chờ `J1.4`) | Chấm mù 30 Baseline + 30 Pilot để khóa công thức Pilot; Deadline: `06/12/2026`. |

---

## Báo cáo Mentor Duty giữa tuần (03/12/2026)

### 1. Điểm sáng tiến độ
- Nhóm đã chuyển đổi sang giai đoạn **Build Tool** rất nhanh và đồng bộ: hoàn thành **50% tổng khối lượng toàn dự án (8/16 jobs)** chỉ trong 3 ngày đầu Sprint 1 (`30/11 – 02/12`).
- Toàn bộ các job nền tảng và lõi thuật toán (`J0.1`, `J0.2`, `J1.1`, `J1.2`, `J1.3`, `J2.1`, `J3.1`, `J4.1`) đều đã **Done**, giúp giải phóng hoàn toàn nhánh **Critical Path** tới bước kiểm chứng thực nghiệm (`J1.4` → `J1.5`).
- Quy trình Git (nhánh feature, PR review, unit test 16/16 pass, chuẩn hóa repo) và cập nhật `DayReport` hàng ngày được duy trì tốt.

### 2. Vướng mắc & Việc cần xử lý tiếp trong nửa cuối Sprint 1 (`03/12 – 06/12`)
- **Tập trung Critical Path (`J1.4` & `J1.5`):** Đức Anh (cùng Khiêm, Hùng hỗ trợ) cần triển khai ngay `J1.4` (xuất 60 ảnh test mù trước `05/12`) để Thiên và nhóm kịp chấm mù `J1.5` và khóa công thức Pilot trước `06/12`, tránh làm trễ chuỗi Sprint 2 (`J2.2`, `J3.2`).
- **Hoàn thiện review PR & đồng bộ báo cáo:** Review nhanh PR #5 (`J4.3` — 2 biểu đồ EDA đầu tiên của Đạt); Hùng cập nhật `SkillMatrix` (hiện đang trống) và chuẩn bị sẵn mẫu `human_timing_log.xlsx` cho `J3.3`.
