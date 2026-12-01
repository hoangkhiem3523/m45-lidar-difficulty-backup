# M45 — LiDAR Point Density & Annotation Difficulty Analyzer (Đội A-058)

Tự động chấm **độ khó hình học 3D** cho từng vật thể LiDAR (`nuScenes v1.0-mini`, 404 samples) theo 3 mức **Xanh / Vàng / Đỏ** để phân luồng gán nhãn, và **gộp 3–5 frame LiDAR (multi-sweep)** nhằm cứu các ca thưa điểm.

## Tài liệu nhanh cho cả team (Build Phase — M45)
- [`index.html`](index.html) — **Trang chính 3 tab** (Tổng quan · Chia việc 5 người · Chi tiết 16 Job), mở trực tiếp bằng trình duyệt.
- [`configs/thresholds.yaml`](configs/thresholds.yaml) — Toàn bộ ngưỡng Baseline, Pilot và tham số Multi-sweep.
- [`DECISIONS.md`](DECISIONS.md) — Nhật ký chốt quyết định kỹ thuật (dùng khi phản biện).
- [`EXPERIMENTS.md`](EXPERIMENTS.md) — Bảng chốt số liệu thực nghiệm duy nhất (dùng chung cho biểu đồ, báo cáo, slide).
- [`docs/annotation_guideline.md`](docs/annotation_guideline.md) — Quy tắc chấm mù 60 mẫu (`J1.5`) và bấm giờ 15 cuboid (`J3.3`).

## Data Contract (khóa join: `sample_token, ann_token`)
1. `data/objects.csv` — `sample_token, ann_token, class, dist, num_pts, w, l, h, visibility`
2. `outputs/reports/hard_case_list.csv` — thêm `density, pca_ratio, cam_visible, tier_baseline, tier_pilot, reason`
3. `outputs/reports/multisweep_rescue.csv` — thêm `tier_1s, tier_3s, tier_5s, rescued`
4. `outputs/reports/correlation_metrics.csv` — thêm `iou_3d, yaw_err_deg, matched`

## 3 Quy ước làm việc gọn
1. **Không push dữ liệu thô** (`data/v1.0-mini/` ~4GB đã có trong `.gitignore`).
2. **Không hard-code ngưỡng** trong Python — đọc từ `configs/thresholds.yaml`.
3. **Pull trước khi push**; mọi số liệu chốt ghi vào `EXPERIMENTS.md`.

---

## Hồ sơ đội gán nhãn (Tuần 1–3)

| Đường dẫn | Dùng để | Cập nhật khi nào |
|---|---|---|
| [`nhat-ky-tuan/`](nhat-ky-tuan/) | Ai giữ vị trí nào, được phân công gì, xong tới đâu | Đầu tuần phân công, cuối tuần chốt |
| [`problem-backlog.md`](problem-backlog.md) | Edge case gặp khi gán nhãn mà guideline chưa trả lời được, kèm link CVAT | **Ngay khi gặp** |
| [`so-quyet-dinh.md`](so-quyet-dinh.md) | Những gì đội đã chốt, và vì sao | Mỗi lần chốt một vấn đề |
| [`source-tool/`](source-tool/) | Source code công cụ đội tự viết để gỡ pain point khi gán nhãn | Khi đã xác định được pain point đáng làm tool |
