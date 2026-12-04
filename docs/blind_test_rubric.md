# M45 — Blind Test Annotation Rubric & CVAT Local Protocol (J1.4 / J1.5)

> **Mục tiêu:** Đánh giá công bằng độ chính xác cảnh báo ca khó giữa **Baseline** (chỉ đếm điểm) và **Pilot v2** (mật độ + hình học L-shape chuẩn hóa + Camera 2D chống occlusion), đồng thời đo **Miss Rate** trên nhóm **Control** (`Pilot != Red`) với chuẩn thống kê sạch (không bias, không leak).

---

## 1. Quy tắc Chống Bias & Zero Leak (Bắt buộc)

1. **Tuyệt đối KHÔNG mở** `outputs/blind_test/mapping_key_SECRET.csv` và `outputs/blind_test/annotator_manifests_SECRET.csv` trước khi toàn bộ 3 annotator hoàn tất chấm mù và export kết quả từ CVAT.
2. **Mỗi annotator chấm trên thư mục riêng đã xáo trộn thứ tự độc lập** (`annotator_A/`, `annotator_B/`, `annotator_C/`), tên ảnh chỉ là `A_001.png .. A_090.png` (không chứa class, token, số điểm, tier, hay 5-sweep).
3. **5 ảnh đầu tiên** của mỗi pack là **Warm-up** để quen mắt (sẽ tự động loại khỏi metric chính khi tổng hợp); **5 ảnh lặp bí mật (Sentinel)** trộn ngẫu nhiên dùng để đo độ ổn định nội tại (Intra-annotator agreement).
4. **Quy trình chấm độc lập:** 3 annotator chấm riêng, không trao đổi đáp án trước khi khóa file export; độ đồng thuận được đo bằng **Fleiss' Kappa ($\kappa$)** và **Majority Vote (2/3)** làm nhãn đồng thuận cuối cùng.

---

## 2. Tiêu chí Gán nhãn `is_hard` (Rubric C4)

Với mỗi ảnh ghép 2 panel (**Trái:** Camera 2D có khung 3D nét đứt cyan; **Phải:** LiDAR BEV 1-sweep cố định `[-12m, +12m]`, lưới `2m x 2m`, không có mũi tên hướng):

Hãy đặt mình vào vị trí **người gán nhãn 3D cuboid chỉ có 1-sweep LiDAR + ảnh Camera hiện tại** và trả lời:
> *"Nếu phải vẽ lại chính xác hộp 3D cuboid cho vật thể này mà KHÔNG có khung gợi ý, tôi có đủ thông tin hình học để chốt kích thước (L/W), tâm box, và góc quay (yaw) không?"*

### Gắn `is_hard = 1` (KHÓ — Cần cảnh báo / cần Multi-sweep hỗ trợ) nếu **BẤT KỲ** điều kiện nào sau đây đúng:
1. **Không ước lượng được kích thước (`L / W`)**: Cụm điểm LiDAR chỉ nằm gọn trên 1 mảnh/1 cạnh nhỏ, mất hẳn chiều dài hoặc bề rộng (sai số ước lượng dễ vượt `> 0.5m` với xe hoặc `> 0.3m` với vật nhỏ).
2. **Không chốt được tâm box (`Center`)**: Cụm điểm quá thưa (1–3 điểm lẻ tẻ) hoặc bị che khuất mạnh khiến sai số đặt tâm hộp dễ vượt **`> 0.3m`**.
3. **Mơ hồ góc quay (`Yaw`) với vật có phương hướng (`vehicle.*`)**: Chỉ thấy 1 đường thẳng (I-shape) hoặc 1 cụm điểm nhỏ, không tạo được góc chữ L rõ ràng và ảnh Camera cũng không đủ rõ để chốt góc hướng trong sai số **`< 15°`**.
4. **Camera bị che khuất / ngoài khung hình / quá nhỏ** khiến không thể kiểm chứng vật thể là gì hoặc bị lẫn với vật thể bên cạnh.

### Gắn `is_hard = 0` (DỄ — Có thể gán nhãn 3D tin cậy ngay trên 1-sweep) nếu **TẤT CẢ** điều kiện sau đều đạt:
1. Nhìn thấy rõ vật thể trên Camera 2D (không bị che khuất phần lớn) **HOẶC** hình dạng LiDAR BEV đủ dày và sắc nét để nhận diện không mơ hồ.
2. Với xe (`vehicle.*`): LiDAR BEV thể hiện rõ **2 cạnh giao nhau (chữ L)** hoặc đủ điểm phân bố dọc cả chiều dài lẫn chiều rộng để ước lượng `L/W`, tâm (`< 0.3m`), và góc `yaw (< 15°)`.
3. Với người đi bộ / vật thể nhỏ (`human.*`, `traffic_cone`, `barrier`): Cụm điểm tập trung rõ ràng quanh thân vật thể (không lẫn nhiễu nền) và đủ để đặt tâm box sai số `< 0.3m`.

---

## 3. Hướng dẫn Chấm mù trên CVAT Local

1. **QA kỹ thuật trước khi chấm (`J1.4`):**
   - Nạp thư mục ảnh mẫu vào CVAT local, lướt nhanh 1–2 phút kiểm tra 3 tiêu chí:
     - Khung 3D nét đứt trên Camera 2D khớp đúng vật thể (hoặc hiển thị thông báo fallback sạch nếu vật thể bị che khuất/ngoài góc cam).
     - BEV LiDAR 1-sweep bên phải sắc nét, tọa độ tương đối cố định `[-12m, +12m]`, lưới `2m x 2m`.
     - **Zero leak:** Tiêu đề chỉ hiện `CASE_XXX` (hoặc `A_XXX`), không lọt class/token/số điểm/tier.
2. **Tạo Task phân loại trên CVAT Local (`J1.5`):**
   - Tạo 1 Project/Task mới cho từng annotator (`M45_Blind_A`, `M45_Blind_B`, `M45_Blind_C`).
   - Cấu hình **Tag labels** (phân loại cấp ảnh):
     - `is_hard_1` (phím tắt `1`) — Khó
     - `is_hard_0` (phím tắt `0`) — Dễ
     - *(Tùy chọn)* tag phụ `uncertain` nếu phân vân sát ranh giới.
   - Bấm phím tắt gắn tag và `F` để chuyển ảnh tiếp theo (tốc độ ~5–8 giây/ảnh, toàn bộ 90 ảnh mất ~10 phút).
3. **Export kết quả:**
   - Export định dạng **CVAT for images 1.1 (XML)** hoặc **Datumaro / CSV** vào `outputs/blind_test/grades/annotator_{A,B,C}.csv` với 2 cột tối thiểu: `blind_id, is_hard`.
   - Chỉ sau khi đủ 3 file export mới chạy script tổng hợp ghép với `mapping_key_SECRET.csv` và `annotator_manifests_SECRET.csv` để tính **Precision, Miss Rate (FNR), Fleiss' $\kappa$, Intra-annotator consistency, và Bootstrap 95% CI**.
