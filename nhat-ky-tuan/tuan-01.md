# Nhật ký tuần 01 · 09/11 – 15/11/2026

**Lead tuần này:**
- Hoàng Thuận Thiên (@Tiny208 / 2A202603270) — Lead Task Semantic Segmentation
- Hoàng Bá Đạt (2A202603100) — Lead Task Bounding Box

**Dữ liệu / task CVAT:**
- **Task 237 (Semantic Segmentation):** [W1-SEG-G7-T1](https://cvat.edufun.ai/tasks/237) — Chỉ tiêu: 100 ảnh (5 jobs: 1035, 1036, 1037, 1038, 1039)
- **Task 97 (Bounding Box 2D):** [W1-BBOX-G7-T1](https://cvat.edufun.ai/tasks/97) — Chỉ tiêu: 100 ảnh (5 jobs: 333, 334, 335, 336, 337)

## Thành viên và phân công

| Thành viên | MSSV | GitHub | Vị trí | Phân công tuần 01 |
|---|---|---|---|---|
| Hoàng Thuận Thiên | 2A202603270 | @Tiny208 | Lead Task SEG · Annotator · Reviewer | Điều phối Task 237; Gán Job 1036, Job 334; Review Job 1039, Job 335; Tổng hợp báo cáo tuần |
| Hoàng Bá Đạt | 2A202603100 | @dat-hoang | Lead Task BBOX · Annotator · Reviewer | Điều phối Task 97; Gán Job 1035, Job 333; Review Job 1037, Job 337 |
| Hoàng Sỹ Khiêm | 2A202603244 | @khiem-hoang | Annotator · Reviewer | Gán Job 1037, Job 335; Review Job 1035, Job 334 |
| Nguyễn Đức Anh | 2A202603209 | @ducanh-nguyen | Annotator · Reviewer | Gán Job 1038, Job 336; Review Job 1036, Job 333 |
| Nguyễn Trọng Hùng | 2A202603147 | @tronghung-nguyen | Annotator · Reviewer | Gán Job 1039, Job 337; Review Job 1038, Job 336 |

## Công việc

| # | Task & Job CVAT | Loại bài toán | Annotator | Reviewer | Hoàn thành | Ghi chú & Tình trạng Review |
|---|---|---|---|---|---|---|
| 1 | [Job 1035](https://cvat.edufun.ai/tasks/237/jobs/1035) | SEG (20 ảnh) | Hoàng Bá Đạt | Hoàng Sỹ Khiêm | ⛔ 0% | **Rejected (Reviewer & Lead từ chối)**. Phát hiện hàng loạt lỗi nghiêm trọng: đa giác thô sơ chém cụt xe ([P-005](../problem-backlog.md#p-005)), bỏ trống 20-35% mặt đường ([P-003](../problem-backlog.md#p-003)), bỏ thân cột đèn ([P-004](../problem-backlog.md#p-004)), đa giác tự thắt nút số 8 ([P-001](../problem-backlog.md#p-001)), dán đè polygon không lọc NMS ([P-002](../problem-backlog.md#p-002)). Yêu cầu làm lại hoàn toàn. |
| 2 | [Job 1036](https://cvat.edufun.ai/tasks/237/jobs/1036) | SEG (20 ảnh) | Hoàng Thuận Thiên | Nguyễn Đức Anh | ✅ 100% | **Complete & Lead Accept**. Đã khắc phục triệt để các lỗi ban đầu (thiếu object, tô chưa kín). Các điểm chưa rõ quy ước trong guideline đã tổng hợp lại để gửi mentor. |
| 3 | [Job 1037](https://cvat.edufun.ai/tasks/237/jobs/1037) | SEG (20 ảnh) | Hoàng Sỹ Khiêm | Hoàng Bá Đạt | ✅ 100% | **Complete & Lead Accept (9.6/10)**. Mask bám sát chi tiết, sạch sẽ, không lem taplo camera, phân loại đúng nhãn (car, truck, traffic_light, pole, road, sidewalk). |
| 4 | [Job 1038](https://cvat.edufun.ai/tasks/237/jobs/1038) | SEG (20 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | 🟡 80% | Đã gán xong 20 ảnh, đang hoàn thiện review. Chờ giải đáp thắc mắc tường dải phân cách và đá ốp đầu cầu có tính là `wall` không ([P-006](../problem-backlog.md#p-006)). |
| 5 | [Job 1039](https://cvat.edufun.ai/tasks/237/jobs/1039) | SEG (20 ảnh) | Nguyễn Trọng Hùng | Hoàng Thuận Thiên | ⛔ 50% | **Rejected**. Reviewer đã comment chi tiết từng lỗi trên từng frame ảnh, trả về cho annotator sửa lại. |
| 6 | [Job 333](https://cvat.edufun.ai/tasks/97/jobs/333) | BBOX (20 ảnh) | Hoàng Bá Đạt | Nguyễn Đức Anh | 🟡 70% | Đã review (Complete) nhưng ghi nhận nhiều lỗi sai nghiêm trọng: nhầm single/double yellow với white, nhầm vỉa hè với road curb, nhầm area/alternative với area/direct, sai truck/bus/car ([P-008](../problem-backlog.md#p-008)). Đang chỉnh sửa lại. |
| 7 | [Job 334](https://cvat.edufun.ai/tasks/97/jobs/334) | BBOX (20 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | 🟡 80% | Đã gán 20 ảnh, đang review. Chờ chốt các câu hỏi về vạch kẻ giữa 2 đường vàng, xe cứu thương, vẽ box lồng box ([P-007](../problem-backlog.md#p-007)). |
| 8 | [Job 335](https://cvat.edufun.ai/tasks/97/jobs/335) | BBOX (20 ảnh) | Hoàng Sỹ Khiêm | Hoàng Thuận Thiên | ⛔ 80% | **Rejected**. Gặp vướng mắc tại frame #181 (không rõ vạch kẻ đường), #147 (không rõ làn phương tiện). Lỗi nhỏ, đang tiến hành sửa nhanh. |
| 9 | [Job 336](https://cvat.edufun.ai/tasks/97/jobs/336) | BBOX (20 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | 🟡 80% | Đã gán 20 ảnh, đang trong giai đoạn review chéo. |
| 10 | [Job 337](https://cvat.edufun.ai/tasks/97/jobs/337) | BBOX (20 ảnh) | Nguyễn Trọng Hùng | Hoàng Bá Đạt | ⛔ 30% | **Rejected**. Lỗi nghiêm trọng: dùng BBox bao quanh vạch kẻ đường, mặt đường, toà nhà; vẽ đè 3-4 hộp lồng nhau; gán sai bus thành train (frame 97); vẽ cần gạt nước (frame 95); chưa tích occluded ([P-008](../problem-backlog.md#p-008)). Yêu cầu sửa gấp. |

*Mức hoàn thành: ✅ xong và đã qua review · 🟡 đang làm / đang review · ⛔ bị chặn / rejected cần sửa · ⬜ chưa bắt đầu*

## Tổng kết tuần 01

- **Khối lượng đã thực hiện:**
  - Task SEG (Task 237): 100 / 100 ảnh (Đạt 100% mục tiêu gán ban đầu).
  - Task BBOX (Task 97): 80 / 100 ảnh (Đạt 80% tiến độ tuần).
  - Tổng số lượng ảnh toàn nhóm đã gán: **180 / 200 ảnh (90%)**.
- **Chất lượng và kết quả Review:**
  - Task SEG: 2/5 jobs được Lead nghiệm thu (Job 1036, Job 1037), 2/5 jobs bị Rejected cần vẽ lại/sửa (Job 1035, Job 1039), 1 job đang rà soát hoàn tất (Job 1038).
  - Task BBOX: 3/5 jobs bị trả về hoặc phát hiện nhiều lỗi sai bản chất (Job 333, Job 335, Job 337), cần hướng dẫn lại quy chuẩn gán BBox.
- **Vấn đề kỹ thuật nổi bật:**
  - Bóc tách 9 vấn đề lớn vào [`problem-backlog.md`](../problem-backlog.md) (từ P-001 đến P-009).
  - Các lỗi nghiêm trọng gồm: Đa giác tự cắt chéo thắt nút số 8 (làm sập code huấn luyện mô hình), chạy AI assist dán đè đa tầng không lọc NMS (duplicate masks), cắt cúp cụt mặt đường và bỏ sót thân cột đèn.
  - Ban hành 4 quyết định nội bộ trong [`so-quyet-dinh.md`](../so-quyet-dinh.md) (QĐ-001 đến QĐ-004) để chuẩn hóa quy trình vẽ.

## Vướng mắc & Rào cản

1. **Về quy chuẩn gán nhãn:**
   - Chưa có quy định rõ cho xe cứu thương (`ambulance`), vạch phân chia nằm giữa 2 vạch vàng, quy chuẩn dải phân cách đá ốp dưới mố cầu có gán `wall` không ([P-006](../problem-backlog.md#p-006), [P-007](../problem-backlog.md#p-007)).
   - Một số thành viên chưa nắm vững sự khác biệt giữa Bounding Box và Semantic Segmentation dẫn đến tư duy đóng khung hộp thô sơ hoặc nhầm lẫn class đối tượng hạ tầng giao thông.
2. **Về công cụ CVAT:**
   - CVAT không có tính năng tự động kiểm tra vi phạm Topology (Self-intersecting, Gap, Overlap) khiến reviewer phải soi thủ công 100% bằng mắt ở độ phóng đại cao.
   - Hiện tượng giật lag canvas và nguy cơ mất dữ liệu khi session mạng không ổn định ([P-009](../problem-backlog.md#p-009)).

## Kế hoạch tuần 02

- **Sửa chữa và nghiệm thu:** Tập trung dồn lực yêu cầu annotator chỉnh sửa dứt điểm các jobs bị Rejected (Job 1035, Job 1039, Job 333, Job 335, Job 337).
- **Hoàn thành chỉ tiêu:** Hoàn thành 20 ảnh còn lại của Task BBOX để đạt 100/100 ảnh.
- **Hỏi Mentor:** Gửi danh sách các câu hỏi edge case (xe cứu thương, đá ốp đầu cầu, vạch đường đặc thù) lên Mentor để nhận hướng dẫn chuẩn mực.
- **Tooling:** Xây dựng script QA tự động kiểm tra mask sau export (kiểm tra Self-intersecting polygons, Overlap và Duplicate layers) trong thư mục [`source-tool/`](../source-tool/).
