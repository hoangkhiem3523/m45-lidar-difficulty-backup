# Nhật ký tuần 02 · 17/11 – 23/11/2026 (Nghiệm thu Mentor Duty cuối tuần)

**Lead tuần này:**
- Hoàng Sỹ Khiêm (@khiem-hoang / 2A202603244) — Lead Task Pose Estimation (`W2-POSE-G7-T1`)
- Nguyễn Đức Anh (@ducanh-nguyen / 2A202603209) — Lead Task Face Annotation (`W2-FACE-G7-T1`)

**Dữ liệu / task CVAT:**
- **Task Pose (Keypoint Estimation):** `W2-POSE-G7-T1` ([Task 412](https://cvat.edufun.ai/tasks/412)) — Chỉ tiêu: 150 ảnh (5 jobs: 1665, 1667, 1669, 1670, 1672) — **Hoàn thành: 150 / 150 ảnh (100% qua nghiệm thu)**
- **Task Face (Face Detection & Landmarks):** `W2-FACE-G7-T1` ([Task 483](https://cvat.edufun.ai/tasks/483)) — Chỉ tiêu: 150 ảnh (5 jobs: 2022, 2023, 2024, 2025, 2026) — **Hoàn thành: 150 / 150 ảnh (100% qua nghiệm thu)**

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
| 1 | [Job 1665](https://cvat.edufun.ai/tasks/412/jobs/1665) | POSE (30 ảnh) | Hoàng Bá Đạt | Hoàng Thuận Thiên | ✅ 100% | **Complete & Complete**. Reviewer cắm issue các điểm keypoints lệch khớp; Annotator đã fix hoàn tất và nghiệm thu đạt. |
| 2 | [Job 1667](https://cvat.edufun.ai/tasks/412/jobs/1667) | POSE (30 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | ✅ 100% | **Complete & Complete**. Reviewer phát hiện sai khuỷu tay và hông ở nhiều chỗ; Annotator đã sửa xong toàn bộ (Đã fix) và nghiệm thu. |
| 3 | [Job 1669](https://cvat.edufun.ai/tasks/412/jobs/1669) | POSE (30 ảnh) | Hoàng Sỹ Khiêm | Hoàng Bá Đạt | ✅ 100% | **Complete & Complete**. Reviewer ghi nhận lỗi nhầm hướng cổ chân #16, ống chân #15/#17, hông #13/#15 và yêu cầu nội suy ống chân; Annotator đã fix hoàn tất ([P-016](../problem-backlog.md#p-016)). |
| 4 | [Job 1670](https://cvat.edufun.ai/tasks/412/jobs/1670) | POSE (30 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | ✅ 100% | **Complete & Complete**. Reviewer cắm issue trực tiếp trên CVAT; Annotator đã sửa xong toàn bộ (Đã fix). |
| 5 | [Job 1672](https://cvat.edufun.ai/tasks/412/jobs/1672) | POSE (30 ảnh) | Nguyễn Trọng Hùng | Nguyễn Đức Anh | ✅ 100% | **Complete & Complete**. Đã kiểm tra các điểm khớp bị che khuất; Annotator đã fix hoàn tất theo góp ý của Reviewer. |
| 6 | [Job 2022](https://cvat.edufun.ai/tasks/483/jobs/2022) | FACE (30 ảnh) | Hoàng Bá Đạt | Hoàng Thuận Thiên | ✅ 100% | **Complete & Complete**. Đã rà soát bounding box và các điểm landmark khuôn mặt; Annotator đã fix xong toàn bộ. |
| 7 | [Job 2023](https://cvat.edufun.ai/tasks/483/jobs/2023) | FACE (30 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | ✅ 100% | **Complete & Complete**. Áp dụng quy chuẩn người quay mặt đi thì không đánh ([QĐ-013](../so-quyet-dinh.md#qđ-013)); Reviewer yêu cầu chỉnh lệch lông mày; Annotator đã annotation lại và fix hoàn tất. |
| 8 | [Job 2024](https://cvat.edufun.ai/tasks/483/jobs/2024) | FACE (30 ảnh) | Hoàng Sỹ Khiêm | Nguyễn Đức Anh | ✅ 100% | **Complete & Complete**. Quán triệt quy chuẩn điểm landmark lông mày phải bám sát mép trên ([QĐ-014](../so-quyet-dinh.md#qđ-014)); Annotator đã fix xong toàn bộ. |
| 9 | [Job 2025](https://cvat.edufun.ai/tasks/483/jobs/2025) | FACE (30 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | ✅ 100% | **Complete & Complete**. Chốt quy chuẩn tình huống người không có lông mày thì để trạng thái `outside` ([QĐ-014](../so-quyet-dinh.md#qđ-014)); Annotator đã fix hoàn tất. |
| 10 | [Job 2026](https://cvat.edufun.ai/tasks/483/jobs/2026) | FACE (30 ảnh) | Nguyễn Trọng Hùng | Hoàng Bá Đạt | ✅ 100% | **Complete & Complete**. Reviewer cắm issue kiểm tra các điểm landmark; Annotator đã fix hoàn tất và nghiệm thu đạt. |

*Mức hoàn thành: ✅ xong và đã qua review / nghiệm thu · 🟡 đang làm / chờ review · ⛔ bị chặn / rejected cần sửa · ⬜ chưa bắt đầu*

## Tổng kết tuần 02 (Kết quả Mentor Duty & Nghiệm thu chính thức)

- **Khối lượng thực hiện:**
  - Task POSE (`W2-POSE-G7-T1`): **150 / 150 ảnh (100%)** — Cả 5/5 jobs đã review, sửa lỗi theo tool mentor và nghiệm thu `Complete / Acceptance`.
  - Task FACE (`W2-FACE-G7-T1`): **150 / 150 ảnh (100%)** — Cả 5/5 jobs đã review, sửa lỗi mép trên lông mày và nghiệm thu `Complete / Acceptance`.
  - Tổng số lượng ảnh hoàn thành toàn nhóm: **300 / 300 ảnh (100% chỉ tiêu tuần 02)**.
- **Chất lượng và kết quả Mentor Duty tối 22/11/2026:**
  - **Tool tự động quét lỗi của Mentor:** Mentor sử dụng tool QA tự động quét Task Pose và phát hiện:
    - *Frame 88:* Bị bỏ trống.
    - *18 frame thiếu skeleton (< 7 items):* Do annotator xóa skeleton khi gặp chi thể bị che khuất.
    - *10 frame thừa/trùng skeleton (13–14 items):* Do ảnh chụp xe máy chở 2 người và annotator gán cả 2.
  - **Xử lý nhanh chóng và triệt để:**
    - Toàn đội đã họp trao đổi nhanh, quán triệt quy định bắt buộc: **mỗi frame phải có đúng 7 items**, chi thể khuất set **`Outside`** (không được xóa), và đối với xe chở 2 người thì **chỉ gán nhãn người lái xe** ([QĐ-015](../so-quyet-dinh.md#qđ-015)).
    - Quán triệt quy trình đóng issue trên CVAT: **chỉ bấm `Resolve`**, tuyệt đối **không xóa (`Delete`) issue** để giữ lịch sử nghiệm thu cho Mentor kiểm tra ([QĐ-016](../so-quyet-dinh.md#qđ-016)).
    - Cả nhóm đồng loạt rà soát và fix dứt điểm toàn bộ các frame lỗi ngay trong buổi làm việc.
  - **Kết quả nghiệm thu:** 10/10 jobs của cả hai Task Pose và Face đều đã được chuyển trạng thái sang **Acceptance** và **Complete**.
- **Quy chuẩn ban hành mới trong tuần 02:**
  - **[QĐ-013](../so-quyet-dinh.md#qđ-013):** Tình huống người quay mặt đi (không hiển thị các đặc điểm khuôn mặt) thì **không đánh nhãn** (đã chốt cùng Mentor).
  - **[QĐ-014](../so-quyet-dinh.md#qđ-014):** Điểm landmark lông mày bắt buộc phải đánh **bám sát mép trên của lông mày**; trường hợp người không có lông mày thì quy ước để trạng thái **`outside`**.
  - **[QĐ-015](../so-quyet-dinh.md#qđ-015):** Quy chuẩn Pose: Bắt buộc đúng 7 items/frame, không thấy để `Outside`, chỉ gán người lái xe (xóa skeleton người ngồi sau).
  - **[QĐ-016](../so-quyet-dinh.md#qđ-016):** Quy trình đóng issue trên CVAT: Bắt buộc bấm `Resolve`, tuyệt đối không `Delete` issue.
  - **[P-016](../problem-backlog.md#p-016):** Đúc rút cẩm nang các lỗi keypoint dễ nhầm lẫn trong Pose Estimation (hướng cổ chân #16, ống chân #15/#17, hông #13/#15 và kỹ thuật nội suy chi thể bị che khuất).
  - **[P-018](../problem-backlog.md#p-018) & [P-019](../problem-backlog.md#p-019):** Xử lý dứt điểm các lỗi phát hiện qua tool kiểm tra tự động của mentor và chuẩn hóa thao tác resolve issue trên CVAT.

## Vướng mắc & Rào cản đã giải quyết

1. **Về quy chuẩn kỹ thuật:**
   - Đã giải quyết triệt để vấn đề người quay mặt đi ([QĐ-013](../so-quyet-dinh.md#qđ-013)) và trường hợp người không có lông mày / vị trí mép trên lông mày ([QĐ-014](../so-quyet-dinh.md#qđ-014)).
   - Giải quyết triệt để lỗi thiếu/thừa skeleton trong Pose thông qua quy tắc "chuẩn 7 items/frame, chi thể khuất để Outside, chỉ gán người lái" ([QĐ-015](../so-quyet-dinh.md#qđ-015)).
2. **Về quy trình làm việc:**
   - Đội ngũ phối hợp phản ứng nhanh: khi mentor quét ra lỗi qua tool tự động, toàn nhóm đã cùng đăng nhập CVAT, chia nhau đối chiếu theo bảng object list và fix dứt điểm chỉ trong vòng 30 phút.
   - Thống nhất quy trình xử lý issue: chuyển toàn bộ các issue đã sửa sang trạng thái `Resolve` ([QĐ-016](../so-quyet-dinh.md#qđ-016)), đảm bảo tính minh bạch và truy vết chất lượng cho ban mentor.

## Kế hoạch tuần 03

- **Báo cáo Mentor Duty:** Đại diện nhóm báo cáo kết quả hoàn thành 100% chỉ tiêu tuần 02 (300/300 ảnh) và trình bày các quyết định quy chuẩn đã ban hành.
- **Tiếp nhận Task Tuần 03:** Tiếp nhận phân công task mới từ BTC/Mentor và phân chia khối lượng đồng đều cho các thành viên ngay đầu tuần.
- **Duy trì Tooling:** Tiếp tục hoàn thiện các script QA tự động trong `source-tool/` để phục vụ công tác kiểm tra chất lượng dữ liệu các tuần tiếp theo.
