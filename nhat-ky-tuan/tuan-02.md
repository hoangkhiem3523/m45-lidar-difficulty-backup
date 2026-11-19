# Nhật ký tuần 02 · 17/11 – 23/11/2026

**Lead tuần này:**
- Hoàng Sỹ Khiêm (@khiem-hoang / 2A202603244) — Lead Task Pose Estimation (`W2-POSE-G7-T1`)
- Nguyễn Đức Anh (@ducanh-nguyen / 2A202603209) — Lead Task Face Annotation (`W2-FACE-G7-T1`)

**Dữ liệu / task CVAT:**
- **Task Pose (Keypoint Estimation):** `W2-POSE-G7-T1` ([Task 412](https://cvat.edufun.ai/tasks/412)) — Chỉ tiêu: 150 ảnh (5 jobs: 1665, 1667, 1669, 1670, 1672) — **Đã gán: 150 / 150 ảnh (100%)**
- **Task Face (Face Detection & Landmarks):** `W2-FACE-G7-T1` ([Task 483](https://cvat.edufun.ai/tasks/483)) — Chỉ tiêu: 150 ảnh (5 jobs: 2022, 2023, 2024, 2025, 2026) — **Đã gán: 120 / 150 ảnh (80%)**

## Thành viên và phân công

| Thành viên | MSSV | GitHub | Vị trí | Phân công tuần 02 |
|---|---|---|---|---|
| Hoàng Sỹ Khiêm | 2A202603244 | @khiem-hoang | Lead Task POSE · Annotator · Reviewer | Điều phối Task POSE; Gán Job 1669 (POSE - 30 ảnh) & Job 2024 (FACE - 30 ảnh); Review chéo Job 1667 & Job 2023 |
| Nguyễn Đức Anh | 2A202603209 | @ducanh-nguyen | Lead Task FACE · Annotator · Reviewer | Điều phối Task FACE; Gán Job 1670 (POSE - 30 ảnh) & Job 2025 (FACE - 30 ảnh); Review chéo Job 1672 & Job 2024 |
| Hoàng Thuận Thiên | 2A202603270 | @Tiny208 | Annotator · Reviewer | Gán Job 1667 (POSE - 30 ảnh) & Job 2023 (FACE - 30 ảnh); Review chéo Job 1665 & Job 2022; Tổng hợp báo cáo tuần |
| Hoàng Bá Đạt | 2A202603100 | @dat-hoang | Annotator · Reviewer | Gán Job 1665 (POSE - 30 ảnh) & Job 2022 (FACE - 30 ảnh); Review chéo Job 1669 & Job 2026 |
| Nguyễn Trọng Hùng | 2A202603147 | @tronghung-nguyen | Annotator · Reviewer | Gán Job 1672 (POSE - 30 ảnh) & Job 2026 (FACE - 30 ảnh); Review chéo Job 1670 & Job 2025 |

## Công việc

| # | Task & Job CVAT | Loại bài toán | Annotator | Reviewer | Hoàn thành | Ghi chú & Tình trạng Review |
|---|---|---|---|---|---|---|
| 1 | [Job 1665](https://cvat.edufun.ai/tasks/412/jobs/1665) | POSE (30 ảnh) | Hoàng Bá Đạt | Hoàng Thuận Thiên | 🟡 100% gán | Đã hoàn thành gán nhãn 30/30 ảnh; đang trong giai đoạn review kiểm tra các điểm khớp keypoint. |
| 2 | [Job 1667](https://cvat.edufun.ai/tasks/412/jobs/1667) | POSE (30 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | ✅ 100% | **Complete & Lead Accept**. Reviewer phát hiện sai khuỷu tay và hông ở nhiều frame; Annotator đã sửa xong toàn bộ (Đã fix) và được nghiệm thu. |
| 3 | [Job 1669](https://cvat.edufun.ai/tasks/412/jobs/1669) | POSE (30 ảnh) | Hoàng Sỹ Khiêm | Hoàng Bá Đạt | ✅ 100% | **Complete & Lead Accept**. Reviewer ghi nhận lỗi: nhầm hướng cổ chân #16 (ảnh 73), nhầm hướng ống chân/cổ chân #15, #17 (ảnh 76), nhầm hông và ống chân #13, #15 (ảnh 77), cần nội suy kỹ ống chân (ảnh 78); Annotator đã sửa xong toàn bộ (Đã fix) và nghiệm thu đạt. |
| 4 | [Job 1670](https://cvat.edufun.ai/tasks/412/jobs/1670) | POSE (30 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | 🟡 100% gán | Đã hoàn thành 30/30 ảnh phần gán; chuyển giao Reviewer kiểm tra chất lượng. |
| 5 | [Job 1672](https://cvat.edufun.ai/tasks/412/jobs/1672) | POSE (30 ảnh) | Nguyễn Trọng Hùng | Nguyễn Đức Anh | 🟡 100% gán | Đã hoàn thành 30/30 ảnh phần gán; chuyển giao Reviewer kiểm tra chất lượng. |
| 6 | [Job 2022](https://cvat.edufun.ai/tasks/483/jobs/2022) | FACE (30 ảnh) | Hoàng Bá Đạt | Hoàng Thuận Thiên | 🟡 100% gán | Đã hoàn thành gán nhãn 30/30 ảnh; đang chờ Reviewer kiểm tra các điểm landmark khuôn mặt. |
| 7 | [Job 2023](https://cvat.edufun.ai/tasks/483/jobs/2023) | FACE (30 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | 🟡 100% gán | Đã hoàn thành 30/30 ảnh. Chốt quy chuẩn từ Mentor: Tình huống người quay mặt đi thì **không đánh nhãn** ([P-015](../problem-backlog.md#p-015), [QĐ-013](../so-quyet-dinh.md#qđ-013)). Chờ Reviewer nghiệm thu. |
| 8 | [Job 2024](https://cvat.edufun.ai/tasks/483/jobs/2024) | FACE (30 ảnh) | Hoàng Sỹ Khiêm | Nguyễn Đức Anh | 🟡 100% gán | Đã hoàn thành gán nhãn 30/30 ảnh; chuyển giao Reviewer nghiệm thu. |
| 9 | [Job 2025](https://cvat.edufun.ai/tasks/483/jobs/2025) | FACE (30 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | 🟡 100% gán | Đã hoàn thành gán nhãn 30/30 ảnh; chuyển giao Reviewer kiểm tra. |
| 10 | [Job 2026](https://cvat.edufun.ai/tasks/483/jobs/2026) | FACE (30 ảnh) | Nguyễn Trọng Hùng | Hoàng Bá Đạt | 🟡 Đang làm | Job duy nhất còn lại của tuần 2 đang được khẩn trương hoàn thiện nốt. |

*Mức hoàn thành: ✅ xong và đã qua review / nghiệm thu · 🟡 đang làm / chờ review · ⛔ bị chặn / rejected cần sửa · ⬜ chưa bắt đầu*

## Tổng kết tuần 02

- **Khối lượng thực hiện:**
  - Task POSE (`W2-POSE-G7-T1`): **150 / 150 ảnh (100% chỉ tiêu gán nhãn)** — Đã có 2/5 jobs hoàn thành review và nghiệm thu (Job 1667 và Job 1669).
  - Task FACE (`W2-FACE-G7-T1`): **120 / 150 ảnh (80% chỉ tiêu gán nhãn)** — Đã hoàn thành 4/5 jobs, chỉ còn duy nhất Job 2026 đang hoàn thiện.
  - Tổng số lượng ảnh đã gán toàn nhóm: **270 / 300 ảnh (90% chỉ tiêu tuần 02)**.
- **Tiến độ cá nhân:**
  - 4/5 thành viên (Hoàng Thuận Thiên, Hoàng Sỹ Khiêm, Hoàng Bá Đạt, Nguyễn Đức Anh) đã hoàn thành 100% chỉ tiêu gán nhãn cá nhân (60/60 ảnh mỗi người).
  - Nguyễn Trọng Hùng đã xong Task POSE (30/30 ảnh) và đang tập trung hoàn thành nốt Task FACE.
- **Quy chuẩn ban hành mới:**
  - Ban hành **[QĐ-013](../so-quyet-dinh.md#qđ-013)**: Đối với tình huống người quay mặt đi (không thấy mắt, mũi, miệng) trong bài toán Face thì **không đánh nhãn** (đã thống nhất cùng Mentor).
  - Cập nhật **[P-016](../problem-backlog.md#p-016)** rút kinh nghiệm về các lỗi keypoints: nhầm hướng cổ chân/ống chân (keypoints 15, 16, 17), nhầm hông và ống chân (13, 15) và lưu ý nội suy phần chi thể bị che khuất.

## Vướng mắc & Rào cản

1. **Về quy chuẩn kỹ thuật:**
   - Đã giải quyết xong câu hỏi về trường hợp quay mặt đi trong Face Annotation ([QĐ-013](../so-quyet-dinh.md#qđ-013)).
   - Các điểm khớp khuỷu tay, cổ chân, hông trong bài toán Pose cần người gán bám sát giải phẫu học cơ thể người và kiểm tra kỹ hướng xoay của khớp để tránh bị cắm issue nhầm điểm.
2. **Về quy trình và công cụ:**
   - Thống nhất quy ước điền bảng theo dõi: Reviewer điền nhận xét lỗi vào **cột K**, cột G chỉ để annotator ghi chú vấn đề khi gán.
   - Tập trung đẩy nhanh tiến độ review chéo cho 7 jobs còn lại trước khi kết thúc tuần.

## Kế hoạch hoàn thành tuần 02

- **Chốt 100% tiến độ gán:** Hoàn thành 30 ảnh còn lại của Job 2026 (Task FACE) để đưa tổng số ảnh gán đạt 300/300 (100%).
- **Nghiệm thu toàn bộ các Jobs:** Reviewer các jobs (Job 1665, 1670, 1672, 2022, 2023, 2024, 2025, 2026) tiến hành kiểm tra, annotator sửa nhanh các lỗi được cắm trên CVAT để đạt `Complete & Lead Accept`.
- **Tổng kết chất lượng:** Rà soát lại dữ liệu lần cuối trước khi nộp báo cáo tổng kết tuần 02 lên hệ thống.
