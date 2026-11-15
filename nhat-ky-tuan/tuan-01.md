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
| 4 | [Job 1038](https://cvat.edufun.ai/tasks/237/jobs/1038) | SEG (20 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | ✅ 100% | **Complete & Lead Accept**. Đã xử lý vấn đề cắt trừ vùng giao nhau giữa các đa giác bằng cơ chế Z-Order (không cần nút cắt thủ công, mask tự động đè pixel theo Z-Order - [P-010](../problem-backlog.md#p-010), [QĐ-005](../so-quyet-dinh.md#qđ-005)). |
| 5 | [Job 1039](https://cvat.edufun.ai/tasks/237/jobs/1039) | SEG (20 ảnh) | Nguyễn Trọng Hùng | Hoàng Thuận Thiên | ✅ 100% | **Complete & Lead Accept**. Đã fix hoàn tất lỗi chồng lấn giữa hai layer `Person` và `Pedestrian`, nghiệm thu đạt chuẩn ([P-011](../problem-backlog.md#p-011), [QĐ-005](../so-quyet-dinh.md#qđ-005)). |
| 6 | [Job 333](https://cvat.edufun.ai/tasks/97/jobs/333) | BBOX (20 ảnh) | Hoàng Bá Đạt | Nguyễn Đức Anh | ✅ 100% | **Complete & Lead Accept**. Hoàn thành đủ 20 ảnh. Reviewer nhắc nhở lưu ý các lỗi phân loại: single/double yellow vs white, vỉa hè vs curb, truck/bus/car ([P-008](../problem-backlog.md#p-008)). |
| 7 | [Job 334](https://cvat.edufun.ai/tasks/97/jobs/334) | BBOX (20 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | ✅ 100% | **Complete & Lead Accept**. Đã hoàn tất 20 ảnh và duyệt. Đã chốt xong quy định: xe cứu thương không gán nhãn, vạch giữa 2 đường vàng vẽ `lane/double yellow`, box lồng box bật `truncated` ([P-007](../problem-backlog.md#p-007), [QĐ-009](../so-quyet-dinh.md#qđ-009) – [QĐ-011](../so-quyet-dinh.md#qđ-011)). |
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
  - Các lỗi kỹ thuật phát sinh ở đợt review cuối (lỗi cắt trừ vùng đè polygon trên Job 1038 và lỗi chồng lấn `Person`/`Pedestrian` trên Job 1039) đã được đội ngũ xử lý dứt điểm bằng cách áp dụng cơ chế Z-Order và loại bỏ hoàn toàn layer duplicate.
- **Tài liệu hóa quy trình & Vấn đề:**
  - Bổ sung 14 vấn đề vào [`problem-backlog.md`](../problem-backlog.md) (từ P-001 đến P-014).
  - Ban hành **11 quyết định nội bộ** trong [`so-quyet-dinh.md`](../so-quyet-dinh.md) (QĐ-001 đến QĐ-011) để chuẩn hóa quy chuẩn thao tác cho nhóm.
  - Đã chốt các quy tắc gán nhãn quan trọng:
    1. Trong segment đối với xe van thì tự động hiểu là `car` ([QĐ-006](../so-quyet-dinh.md#qđ-006)).
    2. Đối với vật thể là chân cầu (có cột chắn dưới mặt đường, vỉa hè) thì chỉ tô cột chân, không tô phần cầu ở phía trên ([QĐ-007](../so-quyet-dinh.md#qđ-007)).
    3. Đối với cột biển hiệu giao thông (`traffic_sign`) mà bị quay ngược mặt lưng (không hiển thị) thì vẫn tô thành `traffic_sign` ([QĐ-008](../so-quyet-dinh.md#qđ-008)).
    4. Xe cứu thương (Ambulance): quyết định không gán nhãn ([QĐ-009](../so-quyet-dinh.md#qđ-009)).
    5. Vạch kẻ đường nằm giữa 2 vạch màu vàng: vẽ thành `lane/double yellow` và vẽ một đường ở giữa ([QĐ-010](../so-quyet-dinh.md#qđ-010)).
    6. Bounding Box lồng nhau (tài xế trong cabin): có vẽ, và set tình trạng là `truncated` ([QĐ-011](../so-quyet-dinh.md#qđ-011)).

## Vướng mắc & Rào cản

1. **Về giải quyết lỗi kỹ thuật & quy chuẩn:**
   - Đã xử lý dứt điểm các vướng mắc về cắt trừ polygon bằng Z-Order ([P-010](../problem-backlog.md#p-010)) và trùng nhãn `Person`/`Pedestrian` ([P-011](../problem-backlog.md#p-011)).
   - Đã thống nhất toàn bộ các trường hợp xe van, chân cầu, biển ngược, xe cứu thương, vạch đôi vàng và box lồng box ([QĐ-006](../so-quyet-dinh.md#qđ-006) – [QĐ-011](../so-quyet-dinh.md#qđ-011)).
2. **Về quy chuẩn và công cụ còn tồn đọng:**
   - CVAT thiếu cơ chế Auto-Check lỗi Topology trước khi nộp, khiến reviewer phải soi thủ công từng pixel.
   - Chưa rõ quy chuẩn tường dải phân cách bê tông và phần đá ốp dưới mố cầu có được coi là `wall` không ([P-006](../problem-backlog.md#p-006)).

## Kế hoạch tuần 02

- **Rà soát & Duy trì chất lượng:** Tiếp tục áp dụng nghiêm ngặt các quy chuẩn Z-Order và 11 quyết định nội bộ đã ban hành.
- **Giải đáp từ Mentor:** Đưa câu hỏi về tường dải phân cách / đá ốp mố cầu ([P-006](../problem-backlog.md#p-006)) lên Mentor để hoàn thiện guideline.
- **Phát triển Tooling:** Triển khai viết script kiểm tra tự động lỗi topology (mask overlap, holes, duplicate classes) trong thư mục [`source-tool/`](../source-tool/) giúp reviewer phát hiện lỗi nhanh chóng.
- **Tiếp nhận Task Tuần 02:** Nhận phân bổ task mới từ BTC và duy trì mục tiêu hoàn thành 100% đúng hạn.
