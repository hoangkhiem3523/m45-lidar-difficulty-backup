# DECISIONS — Nhật ký chốt quyết định kỹ thuật (M45)

> Chỉ ghi những quyết định ảnh hưởng đến thuật toán, ngưỡng hoặc kiến trúc để có bằng chứng khi phản biện.

| Ngày | Hạng mục | Quyết định đã chốt | Lý do | Người chốt |
| :--- | :--- | :--- | :--- | :--- |
| 30/11 | Hệ tọa độ chuẩn | Quy toàn bộ point cloud & GT box về hệ `LIDAR_TOP` của keyframe hiện tại; tính PCA/mật độ trong hệ local của từng box | Tránh lệch tọa độ giữa `extract`, `scoring`, `multisweep` và `eval_corr` | Khiêm |
| 30/11 | Chiếu 3D→2D | Dùng trực tiếp `get_sample_data` & `Box.render` của `nuscenes-devkit` | Tránh tự viết ma trận chiếu gây lệch vị trí box trên ảnh camera | Khiêm |
| 30/11 | Demo App | Dùng `Streamlit + Plotly`, đọc dữ liệu pre-extract nhẹ trong `app/demo_cases/` | Chạy mượt offline khi thuyết trình, không load 4GB raw lúc demo | Khiêm, Đạt |
| 30/11 | Thư viện Python | Ghim `numpy<2.0` trong `requirements.txt` | Tránh lỗi tương thích với `nuscenes-devkit` | Khiêm |
| 30/11 | Chiến lược 100 CU Colab | Không train lại model 3D; chỉ dùng ~10–20 CU cho inference CenterPoint (1-sweep vs 5-sweep) + chạy mở rộng thống kê trên 1 phần `trainval` (nếu kịp tiến độ) | Đúng trọng tâm Data-centric, tránh sa lầy debug train, tăng sức nặng số liệu (cỡ mẫu lớn + chứng minh AI pre-label cũng mạnh lên nhờ multi-sweep) | Khiêm |
| 01/12 | Quy ước `num_pts` & import `src/` | `extract.py` (`objects.csv`) giữ `ann["num_lidar_pts"]` của nuScenes; `geometry_pilot.py` và `multisweep.py` lọc trực tiếp `points_in_local_box()` với `min_distance=1.0` nên có thể chênh nhẹ ở biên box. Toàn bộ module trong `src/` hỗ trợ cả chạy script (`python src/*.py`) lẫn import package (`from src.* import ...`) | Đảm bảo nhất quán khi `J3.2` import trực tiếp `src/scoring.py` và giải thích rõ nếu có chênh lệch nhỏ giữa Baseline metadata vs Pilot/Multi-sweep point cloud | Khiêm |
| *TBD* | Ngưỡng Baseline & Pilot | *Cập nhật sau J1.1 (EDA) & khóa cứng sau J1.5* | Dựa trên phân bố P10/P25 và kết quả chấm mù 60 mẫu | Khiêm, Thiên |
