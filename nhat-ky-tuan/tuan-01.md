# Nhật ký tuần 01 · 09/11 – 15/11/2026

**Lead tuần này:**
- Hoàng Thuận Thiên (@Tiny208 / 2A202603270) — Lead Task Semantic Segmentation
- Hoàng Bá Đạt (2A202603100) — Lead Task Bounding Box

**Dữ liệu / task CVAT:**
- **Task 237 (Semantic Segmentation):** [W1-SEG-G7-T1](https://cvat.edufun.ai/tasks/237) — Chỉ tiêu: 100 ảnh (5 jobs: 1035, 1036, 1037, 1038, 1039) — **Hoàn thành: 100/100 (100%)**
- **Task 97 (Bounding Box 2D):** [W1-BBOX-G7-T1](https://cvat.edufun.ai/tasks/97) — Chỉ tiêu: 100 ảnh (5 jobs: 333, 334, 335, 336, 337) — **Hoàn thành: 100/100 (100%)**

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
| 1 | [Job 1035](https://cvat.edufun.ai/tasks/237/jobs/1035) | SEG (20 ảnh) | Hoàng Bá Đạt | Hoàng Sỹ Khiêm | ✅ 100% | **Complete & Lead Accept**. Đã qua kiểm tra và nghiệm thu chốt tuần. Có ghi chú lưu ý annotator kiểm tra lại phần kitp5 theo quy định. |
| 2 | [Job 1036](https://cvat.edufun.ai/tasks/237/jobs/1036) | SEG (20 ảnh) | Hoàng Thuận Thiên | Nguyễn Đức Anh | ✅ 100% | **Complete & Lead Accept**. Đã fix hoàn tất các lỗi thiếu object và lem viền; ghi nhận các vấn đề về guideline để hỏi mentor. |
| 3 | [Job 1037](https://cvat.edufun.ai/tasks/237/jobs/1037) | SEG (20 ảnh) | Hoàng Sỹ Khiêm | Hoàng Bá Đạt | ✅ 100% | **Complete & Lead Accept (Đạt 9.6/10)**. Mask bám sát chi tiết, sạch sẽ, không lem taplo xe camera, phân loại nhãn chuẩn xác. |
| 4 | [Job 1038](https://cvat.edufun.ai/tasks/237/jobs/1038) | SEG (20 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | ✅ 100% | **Complete & Lead Accept (Tạm chấp nhận cho pass)**. Còn nhiều chỗ đa giác bị giao nhau. Ghi nhận vướng mắc: công cụ Polygon không hỗ trợ nút cắt giao nhau như công cụ Mask/Brush ([P-010](../problem-backlog.md#p-010)). |
| 5 | [Job 1039](https://cvat.edufun.ai/tasks/237/jobs/1039) | SEG (20 ảnh) | Nguyễn Trọng Hùng | Hoàng Thuận Thiên | ✅ 100% | **Complete & Lead Accept (Nghiệm thu có điều kiện)**. Đã cho pass tiến độ tuần, nhưng cảnh báo annotator còn các lỗi tồn đọng cần rà soát lại đầu tuần 2 (như layer `Person` và `Pedestrian` bị đè lên nhau - [P-011](../problem-backlog.md#p-011)). |
| 6 | [Job 333](https://cvat.edufun.ai/tasks/97/jobs/333) | BBOX (20 ảnh) | Hoàng Bá Đạt | Nguyễn Đức Anh | ✅ 100% | **Complete & Lead Accept**. Hoàn thành đủ 20 ảnh. Reviewer nhắc nhở lưu ý các lỗi phân loại: single/double yellow vs white, vỉa hè vs curb, truck/bus/car ([P-008](../problem-backlog.md#p-008)). |
| 7 | [Job 334](https://cvat.edufun.ai/tasks/97/jobs/334) | BBOX (20 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | ✅ 100% | **Complete & Lead Accept**. Đã hoàn tất 20 ảnh và duyệt. Các câu hỏi về loại xe cứu thương và box lồng box được tổng hợp hỏi mentor ([P-007](../problem-backlog.md#p-007)). |
| 8 | [Job 335](https://cvat.edufun.ai/tasks/97/jobs/335) | BBOX (20 ảnh) | Hoàng Sỹ Khiêm | Hoàng Thuận Thiên | ✅ 100% | **Complete & Lead Accept**. Đã sửa nhanh các lỗi lặt vặt liên quan đến làn phương tiện (#147) và vạch kẻ đường (#181), nghiệm thu đạt. |
| 9 | [Job 336](https://cvat.edufun.ai/tasks/97/jobs/336) | BBOX (20 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | ✅ 100% | **Complete & Lead Accept**. Hoàn thành 20 ảnh, đã review và nghiệm thu đạt chỉ tiêu. |
| 10 | [Job 337](https://cvat.edufun.ai/tasks/97/jobs/337) | BBOX (20 ảnh) | Nguyễn Trọng Hùng | Hoàng Bá Đạt | ✅ 100% | **Complete & Lead Accept**. Hoàn thành 20 ảnh. Đã nghiệm thu kèm nhắc nhở nghiêm túc các lỗi tư duy sai về BBox (bao quanh vạch đường/mặt đường, vẽ cần gạt nước xe camera, nhầm bus thành train). |

*Mức hoàn thành: ✅ xong và đã qua review / nghiệm thu · 🟡 đang làm / đang review · ⛔ bị chặn / rejected cần sửa · ⬜ chưa bắt đầu*

## Tổng kết tuần 01

- **Khối lượng thực hiện:**
  - Task SEG (Task 237): **100 / 100 ảnh (100%)**
  - Task BBOX (Task 97): **100 / 100 ảnh (100%)**
  - Tổng số lượng ảnh toàn nhóm hoàn thành: **200 / 200 ảnh (100% chỉ tiêu tuần)**.
- **Chất lượng và kết quả Nghiệm thu:**
  - 10 / 10 jobs đã hoàn thành vòng review (Complete) và được Lead chấp thuận nghiệm thu (Accept) để chốt tiến độ tuần 1.
  - Tuy nhiên, một số job (Job 1038, 1039, 333, 337) là nghiệm thu có điều kiện / tạm pass để kịp tiến độ, annotator vẫn phải rà soát và khắc phục triệt để các lỗi kỹ thuật đã được chỉ ra vào đầu tuần 2.
- **Tài liệu hóa quy trình & Vấn đề:**
  - Bổ sung 11 vấn đề vào [`problem-backlog.md`](../problem-backlog.md) (từ P-001 đến P-011).
  - Ban hành 5 quyết định nội bộ trong [`so-quyet-dinh.md`](../so-quyet-dinh.md) (QĐ-001 đến QĐ-005) để chuẩn hóa quy chuẩn thao tác cho nhóm.

## Vướng mắc & Rào cản

1. **Về công cụ gán nhãn CVAT:**
   - Khi vẽ phân vùng phức tạp có nhiều đối tượng tiếp giáp nhau, công cụ **Polygon** không có tính năng tự động cắt phần giao nhau (subtract/cut overlap), trong khi công cụ **Mask (Brush)** mới hỗ trợ cắt trừ vùng đè. Điều này khiến annotator dễ để lại các vùng đa giác đè chéo nhau ([P-010](../problem-backlog.md#p-010)).
   - CVAT thiếu cơ chế Auto-Check lỗi Topology trước khi nộp, khiến reviewer phải soi thủ công từng pixel.
2. **Về quy chuẩn và phân loại nhãn:**
   - Tình trạng nhầm lẫn và đè lớp giữa hai nhãn tương đồng: `Person` và `Pedestrian` ([P-011](../problem-backlog.md#p-011)).
   - Chưa có hướng dẫn cụ thể về nhãn xe cứu thương (`ambulance`), vạch kẻ nằm giữa 2 vạch vàng, và tường dải phân cách đá ốp mố cầu có gán `wall` hay không.

## Kế hoạch tuần 02

- **Rà soát chất lượng tồn đọng:** Dành phiên làm việc đầu tuần để annotator các Job 1038, 1039, 333, 337 xử lý dứt điểm các lỗi chồng lấn layer (`Person` vs `Pedestrian`), xóa bỏ các đa giác tự cắt chéo.
- **Giải đáp từ Mentor:** Đưa các câu hỏi edge case (quy chuẩn cắt đa giác trong CVAT, xe cứu thương, tường mố cầu) lên buổi Q&A với Mentor để có guideline chuẩn.
- **Phát triển Tooling:** Triển khai viết script kiểm tra tự động lỗi topology (mask overlap, holes, duplicate classes) trong thư mục [`source-tool/`](../source-tool/) giúp reviewer phát hiện lỗi nhanh chóng.
- **Tiếp nhận Task Tuần 02:** Nhận phân bổ task mới từ BTC và duy trì mục tiêu hoàn thành 100% đúng hạn.
