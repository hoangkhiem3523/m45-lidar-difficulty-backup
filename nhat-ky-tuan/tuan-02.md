# Nhật ký tuần 02 · 17/11 – 23/11/2026

**Lead tuần này:**
- Hoàng Sỹ Khiêm (@khiem-hoang / 2A202603244) — Lead Task Pose Estimation (`W2-POSE-G7-T1`)
- Nguyễn Đức Anh (@ducanh-nguyen / 2A202603209) — Lead Task Face Annotation (`W2-FACE-G7-T1`)

**Dữ liệu / task CVAT:**
- **Task Pose (Keypoint Estimation):** `W2-POSE-G7-T1` — Chỉ tiêu: 150 ảnh (5 jobs: 1665, 1667, 1669, 1670, 1672) — **Hiện tại: 90 / 150 ảnh (60%)**
- **Task Face (Face Detection & Landmarks):** `W2-FACE-G7-T1` ([Task 483](https://cvat.edufun.ai/tasks/483)) — Chỉ tiêu: 150 ảnh (5 jobs: 2022, 2023, 2024, 2025, 2026) — **Hiện tại: 60 / 150 ảnh (40%)**

## Thành viên và phân công

| Thành viên | MSSV | GitHub | Vị trí | Phân công tuần 02 |
|---|---|---|---|---|
| Hoàng Sỹ Khiêm | 2A202603244 | @khiem-hoang | Lead Task POSE · Annotator · Reviewer | Điều phối Task POSE; Gán Job 1669 (POSE - 30 ảnh) & Job 2024 (FACE - 30 ảnh); Review chéo Job 1667 & Job 2023 |
| Nguyễn Đức Anh | 2A202603209 | @ducanh-nguyen | Lead Task FACE · Annotator · Reviewer | Điều phối Task FACE; Gán Job 1670 (POSE - 30 ảnh) & Job 2025 (FACE - 30 ảnh); Review chéo Job 1670 & Job 2024 |
| Hoàng Thuận Thiên | 2A202603270 | @Tiny208 | Annotator · Reviewer | Gán Job 1667 (POSE - 30 ảnh) & Job 2023 (FACE - 30 ảnh); Review chéo Job 1665 & Job 2022; Tổng hợp báo cáo tuần |
| Hoàng Bá Đạt | 2A202603100 | @dat-hoang | Annotator · Reviewer | Gán Job 1665 (POSE - 30 ảnh) & Job 2022 (FACE - 30 ảnh); Review chéo Job 1669 & Job 2026 |
| Nguyễn Trọng Hùng | 2A202603147 | @tronghung-nguyen | Annotator · Reviewer | Gán Job 1672 (POSE - 30 ảnh) & Job 2026 (FACE - 30 ảnh); Review chéo Job 1672 & Job 2025 |

## Công việc

| # | Task & Job CVAT | Loại bài toán | Annotator | Reviewer | Hoàn thành | Ghi chú & Tình trạng Review |
|---|---|---|---|---|---|---|
| 1 | Job 1665 | POSE (30 ảnh) | Hoàng Bá Đạt | Hoàng Thuận Thiên | 🟡 0% | Đang tiến hành gán nhãn điểm keypoints theo khung xương người. |
| 2 | Job 1667 | POSE (30 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | 🟡 100% gán | Đã hoàn thành gán nhãn toàn bộ 30/30 ảnh; đã chuyển giao cho Reviewer kiểm tra chất lượng. |
| 3 | Job 1669 | POSE (30 ảnh) | Hoàng Sỹ Khiêm | Hoàng Bá Đạt | 🟡 100% gán | Đã hoàn thành gán nhãn toàn bộ 30/30 ảnh; chờ Reviewer kiểm tra. |
| 4 | [Job 1670](https://cvat.edufun.ai/tasks/483/jobs/2025) | POSE (30 ảnh) | Nguyễn Đức Anh | Nguyễn Đức Anh | 🟡 100% gán | Đã hoàn thành 30/30 ảnh phần gán; đang tiến hành tự rà soát lại các điểm khớp bị che khuất. |
| 5 | Job 1672 | POSE (30 ảnh) | Nguyễn Trọng Hùng | Nguyễn Trọng Hùng | 🟡 0% | Đang trong quá trình thực hiện gán nhãn. |
| 6 | Job 2022 | FACE (30 ảnh) | Hoàng Bá Đạt | Hoàng Thuận Thiên | 🟡 0% | Đang tiến hành gán nhãn bounding box và điểm mốc khuôn mặt (landmarks). |
| 7 | Job 2023 | FACE (30 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | 🟡 100% gán | Đã hoàn thành gán nhãn toàn bộ 30/30 ảnh; chuyển giao cho Reviewer nghiệm thu. |
| 8 | Job 2024 | FACE (30 ảnh) | Hoàng Sỹ Khiêm | Nguyễn Đức Anh | 🟡 100% gán | Đã hoàn thành gán nhãn toàn bộ 30/30 ảnh; chuyển giao Reviewer. |
| 9 | [Job 2025](https://cvat.edufun.ai/tasks/483/jobs/2025) | FACE (30 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | 🟡 0% | Đang tiếp tục gán nhãn theo tiến độ phân công. |
| 10 | Job 2026 | FACE (30 ảnh) | Nguyễn Trọng Hùng | Hoàng Bá Đạt | 🟡 0% | Đang trong quá trình thực hiện gán nhãn. |

*Mức hoàn thành: ✅ xong và đã qua review / nghiệm thu · 🟡 đang làm / chờ review · ⛔ bị chặn / rejected cần sửa · ⬜ chưa bắt đầu*

## Tổng kết tuần 02 (Cập nhật tiến độ giữa tuần)

- **Khối lượng thực hiện:**
  - Task POSE (`W2-POSE-G7-T1`): **90 / 150 ảnh (60%)** — Đã xong phần gán của Job 1667, 1669, 1670.
  - Task FACE (`W2-FACE-G7-T1`): **60 / 150 ảnh (40%)** — Đã xong phần gán của Job 2023, 2024.
  - Tổng số lượng ảnh đã gán toàn nhóm: **150 / 300 ảnh (50% chỉ tiêu tuần 02)**.
- **Tiến độ cá nhân:**
  - Hoàng Thuận Thiên (@Tiny208) và Hoàng Sỹ Khiêm (@khiem-hoang) đã hoàn thành xuất sắc 100% chỉ tiêu gán nhãn cá nhân của cả 2 task (60/60 ảnh mỗi người).
  - Nguyễn Đức Anh đã xong 30 ảnh Task POSE và đang tiếp tục gán Task FACE.
  - Hoàng Bá Đạt và Nguyễn Trọng Hùng đang tiếp tục thực hiện các jobs được giao.

## Vướng mắc & Điểm cần lưu ý

1. **Đặc thù bài toán Pose Estimation (Keypoints):**
   - Các điểm khớp bị che khuất (occluded keypoints: khuỷu tay, đầu gối, mắt cá chân khi người ngồi hoặc bị vật cản che): cần thống nhất quy định ước lượng vị trí giải phẫu học hay ẩn điểm đó (set visibility/occluded flag).
   - Người ở hậu cảnh xa hoặc bị mờ nhòe do chuyển động: khó xác định điểm chính xác, cần chú ý không đánh bừa.
2. **Đặc thù bài toán Face Annotation & Landmarks:**
   - Các khuôn mặt nghiêng góc lớn (> 60 độ hoặc nhìn từ phía sau): một số điểm landmark (mắt, mũi, khóe miệng đối diện) bị khuất hoàn toàn.
   - Khuôn mặt bị che chắn bởi phụ kiện (khẩu trang y tế, kính râm dày, tóc xõa): cần quy định rõ việc đánh dấu landmark ước lượng hay bỏ qua.
3. **Quy trình Review:**
   - Các thành viên đã hoàn thành lượt gán đang đôn đốc reviewer bắt đầu kiểm tra chéo từng job để phát hiện sai lệch sớm, tránh dồn ứ vào cuối tuần.

## Kế hoạch nửa cuối tuần 02

- **Đẩy nhanh tiến độ gán nhãn:** Đôn đốc hoàn thành 150 ảnh còn lại của 2 Task POSE và FACE trước thời hạn chốt tuần, đạt 300/300 ảnh (100%).
- **Tiến hành Review chéo toàn diện:** Bắt đầu vòng kiểm tra chất lượng cho các jobs đã nộp (1667, 1669, 1670, 2023, 2024), phản hồi lỗi và chỉnh sửa ngay trong phiên.
- **Họp chốt quy chuẩn & Edge Case:** Gom các trường hợp góc mặt nghiêng, điểm khớp bị che khuất vào `problem-backlog.md` để thống nhất phương án xử lý chung toàn đội.
