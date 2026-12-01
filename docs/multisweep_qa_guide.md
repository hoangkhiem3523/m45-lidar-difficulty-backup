# Hướng dẫn 5 bước dùng Tool Multi-sweep (cho QA / J3.3)

Tài liệu ngắn để xuất nhanh ảnh BEV đối chiếu `1-sweep` vs `5-sweep` và file điểm nhẹ `.npz` cho từng ca khó (`ann_token`).

1. **Mở terminal tại thư mục gốc repo** (`A-058` / `m45-lidar-difficulty`).
2. **Kích hoạt môi trường ảo:**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
3. **Lấy `ann_token` của ca khó** cần kiểm tra từ `outputs/reports/multisweep_rescue.csv` (hoặc `data/objects.csv`).
4. **Chạy 1 lệnh xuất ca mẫu (1-sweep vs 5-sweep):**
   ```powershell
   python src/multisweep.py --export-ann <ann_token> --out-dir outputs/figures/multisweep_cases
   ```
5. **Mở ảnh `<sample>_<ann>_bev.png`** trong `outputs/figures/multisweep_cases/` để đối chiếu điểm 1-sweep (trái) vs 5-sweep (phải) và ghi kết quả vào `human_timing_log.xlsx` theo đúng quy tắc trong `docs/annotation_guideline.md`.
