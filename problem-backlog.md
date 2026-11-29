# Problem backlog

Những chỗ gặp trong lúc gán nhãn mà **guideline chưa trả lời được**, các ca lỗi sai quy chuẩn nghiêm trọng, cộng các pain point về công cụ.

Ghi ngay khi gặp, kể cả lúc chưa biết xử lý thế nào. Một edge case không được ghi lại thì mỗi người sẽ tự xử lý theo một kiểu — và đó là nguồn lớn nhất của nhãn không nhất quán.

## Danh sách

| Mã | Tóm tắt | Loại | Mục guideline / Bài toán | Trạng thái | Kết quả |
|---|---|---|---|---|---|
| [P-001](#p-001) | Lỗi hình học OGC — Đa giác tự thắt nút số 8 (Self-Intersecting Polygons) | Lỗi thuật toán (Blocker) | Semantic Segmentation | ✅ Đã chốt | [QĐ-004](so-quyet-dinh.md#qđ-004) |
| [P-002](#p-002) | AI — Dán đè đa tầng không qua lọc NMS (Duplicate Stacking) | Lỗi chất lượng (Critical) | Semantic Segmentation | ✅ Đã chốt | [QĐ-004](so-quyet-dinh.md#qđ-004) |
| [P-003](#p-003) | Bỏ sót diện tích mặt đường nghiêm trọng (Under-Segmentation) | Lỗi quy chuẩn (Critical) | Dense Annotation | ✅ Đã chốt | [QĐ-002](so-quyet-dinh.md#qđ-002) |
| [P-004](#p-004) | Bỏ thân cột đèn/biển báo, chỉ khoanh bóng đèn lơ lửng | Lỗi phân loại (Critical) | Infrastructure Taxonomy | ✅ Đã chốt | [QĐ-003](so-quyet-dinh.md#qđ-003) |
| [P-005](#p-005) | Ranh giới đa giác cẩu thả, bê tư duy BBox vào Segment (4-8 cạnh) | Lỗi chất lượng (Critical) | Boundary Tightness | ✅ Đã chốt | [QĐ-002](so-quyet-dinh.md#qđ-002) |
| [P-006](#p-006) | Tường dải phân cách và đá ốp đầu cầu có tính là `wall` không? | Guideline chưa nói tới | Semantic Segmentation | ✅ Đã chốt | [QĐ-012](so-quyet-dinh.md#qđ-012) |
| [P-007](#p-007) | Vạch giữa 2 đường vàng, xe cứu thương, vẽ box lồng box | Guideline chưa nói tới | Bounding Box 2D | ✅ Đã chốt | [QĐ-009](so-quyet-dinh.md#qđ-009) – [QĐ-011](so-quyet-dinh.md#qđ-011) |
| [P-008](#p-008) | Dùng BBox bao vạch đường/toà nhà, nhầm bus thành train, vẽ cần gạt nước | Lỗi nhận thức quy chuẩn | Bounding Box 2D | 🗣️ Đã quán triệt | — |
| [P-009](#p-009) | CVAT thiếu Auto-Check lỗi Topology và giật lag khi frame nặng | Pain point công cụ | CVAT / Tooling | 🛠️ Làm tool | [`source-tool/`](source-tool/) |
| [P-010](#p-010) | Công cụ Polygon không có nút cắt giao nhau (xử lý bằng Z-Order) | Pain point công cụ | CVAT Segmentation | ✅ Đã chốt & Đã giải quyết | [QĐ-005](so-quyet-dinh.md#qđ-005) |
| [P-011](#p-011) | Chồng chéo và nhầm lẫn giữa hai lớp `Person` và `Pedestrian` | Lỗi quy chuẩn phân loại | Semantic Segmentation | ✅ Đã chốt & Đã fix | [QĐ-005](so-quyet-dinh.md#qđ-005) |
| [P-012](#p-012) | Phân loại xe Van trong Semantic Segmentation (gán là `car` hay `truck`) | Guideline mơ hồ | Semantic Segmentation | ✅ Đã chốt | [QĐ-006](so-quyet-dinh.md#qđ-006) |
| [P-013](#p-013) | Quy chuẩn gán nhãn vật thể là chân cầu / trụ cầu vượt | Guideline chưa nói tới | Infrastructure Taxonomy | ✅ Đã chốt | [QĐ-007](so-quyet-dinh.md#qđ-007) |
| [P-014](#p-014) | Cột biển báo giao thông (`traffic_sign`) bị quay ngược mặt sau | Guideline chưa nói tới | Infrastructure Taxonomy | ✅ Đã chốt | [QĐ-008](so-quyet-dinh.md#qđ-008) |
| [P-015](#p-015) | Người quay mặt đi trong Face Annotation: Có đánh hay để outside? | Guideline chưa nói tới | Face Annotation | ✅ Đã chốt | [QĐ-013](so-quyet-dinh.md#qđ-013) |
| [P-016](#p-016) | Lỗi định hướng keypoints trong Pose: Nhầm cổ chân, ống chân, hông | Lỗi kỹ thuật gán nhãn | Pose Estimation | ✅ Đã chốt & Đã fix | Hướng dẫn Task 412 |
| [P-017](#p-017) | Quy chuẩn gán nhãn lông mày và trường hợp người không có lông mày | Guideline chưa nói tới | Face Annotation | ✅ Đã chốt & Đã fix | [QĐ-014](so-quyet-dinh.md#qđ-014) |
| [P-018](#p-018) | Lỗi thiếu/thừa skeleton trong Pose (quét tool mentor: 7 items/frame, xe 2 người) | Lỗi quy chuẩn gán nhãn | Pose Estimation | ✅ Đã chốt & Đã fix | [QĐ-015](so-quyet-dinh.md#qđ-015) |
| [P-019](#p-019) | Thói quen bấm Delete thay vì Resolve khi đóng issue trên CVAT | Sai quy trình kiểm soát | CVAT / Quy trình Review | ✅ Đã chốt | [QĐ-016](so-quyet-dinh.md#qđ-016) |
| [P-020](#p-020) | Cách vẽ Cuboid 3D cho xe đầu kéo và rơ-moóc (`truck` vs `trailer`) | Guideline chưa nói tới | Cuboid 3D Annotation | ↗️ Hỏi BTC / Mentor | Chờ Mentor chốt |

**Loại:**
- *Guideline chưa nói tới:* Tình huống thực tế chưa được đề cập trong tài liệu hướng dẫn.
- *Guideline mơ hồ:* Đọc guideline ra nhiều cách hiểu khác nhau.
- *Lỗi thuật toán / Blocker:* Lỗi vi phạm cấu trúc hình học làm sập code huấn luyện mô hình.
- *Lỗi chất lượng (Critical):* Vi phạm nghiêm trọng về tính chính xác và đầy đủ của ground-truth.
- *Pain point công cụ:* Thao tác trên phần mềm bị hạn chế, thiếu tính năng tự động cắt hoặc kiểm tra lỗi.

**Trạng thái:** 🔴 Mở · 🗣️ Đã quán triệt · ↗️ Hỏi BTC / Mentor · ✅ Đã chốt (trỏ sang QĐ) · 🛠️ Làm tool (trỏ sang `source-tool/`) · ⚪ Bỏ (ghi lý do)

---

## P-001

**Lỗi hình học OGC — Đa giác tự thắt nút số 8 (Self-Intersecting Polygons)**

- **Loại:** Lỗi thuật toán (Blocker)
- **Mục guideline / Bài toán:** Semantic Segmentation
- **Người phát hiện:** Hoàng Sỹ Khiêm (Reviewer Job 1035) · 10/11/2026
- **Link CVAT:**
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 00: Shape #673493 `building` và Shape #673498 `lane/crosswalk` cắt chéo thân)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 01: Shape #673552 `building` bị thắt nút)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 02: Shape #673608 `car` bị thắt nút xoắn ruột gà)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 18: Shape #673590 `fence` và Shape #673571 `sidewalk` bị thắt nút 2 vị trí)
- **Mô tả:** Vi phạm định lý đa giác đơn giản OGC (Open Geospatial Consortium). Các cạnh của polygon tự cắt chéo qua nhau tạo thành hình số 8 / thắt nút cánh bướm.
- **Hậu quả:** Khi nạp vào `pycocotools` / `torchvision`, quy tắc Even-Odd Fill Rule bị đảo ngược, biến đối tượng thành lỗ thủng và ném `TopologyException` làm sập quá trình huấn luyện mô hình.
- **Xử lý:** Xóa bỏ và vẽ lại đa giác khép kín theo đúng chiều kim đồng hồ hoặc ngược chiều kim đồng hồ, tuyệt đối không để các cạnh cắt nhau.
- **Kết quả:** ✅ [QĐ-004](so-quyet-dinh.md#qđ-004)

---

## P-002

**AI — Dán đè đa tầng không qua lọc NMS (Duplicate Stacking)**

- **Loại:** Lỗi chất lượng (Critical)
- **Mục guideline / Bài toán:** Semantic Segmentation
- **Người phát hiện:** Hoàng Sỹ Khiêm (Reviewer Job 1035) · 10/11/2026
- **Link CVAT:**
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 00: `area/alternative` có tới 8 lớp polygon đè khít 100%: Shapes #673489, #673490, #673486...)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 01: Xe Toyota đỏ bị 2 nhãn `car` đè nhau 100%: Shapes #673542 & #673532)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 05: Cây cối đè nhau 100% #673699 & #673698; xe hơi đè nhau 95% #673684 & #673681)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 13: Người đi bộ đè nhau 83% #673830 & #673828)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 18: Cây cối bị đè 3 lớp 100% #673563, #673575, #673567)
- **Mô tả:** Chạy công cụ hỗ trợ AI tự động nhưng không kiểm tra lại bằng mắt, dẫn đến nhiều lớp polygon đè khít lên nhau 80% – 100%.
- **Hậu quả:** Gây sai lệch nghiêm trọng trọng số loss function khi train, mô hình bị tính loss nhiều lần cho cùng một pixel, dẫn đến overfitting và dự đoán chồng chéo.
- **Xử lý:** Lọc và xóa bỏ toàn bộ các lớp duplicate, chỉ giữ lại duy nhất 1 nhãn chuẩn xác nhất cho mỗi vùng không gian trước khi nộp review.
- **Kết quả:** ✅ [QĐ-004](so-quyet-dinh.md#qđ-004)

---

## P-003

**Bỏ sót diện tích mặt đường nghiêm trọng (Under-Segmentation / Incomplete Road)**

- **Loại:** Lỗi quy chuẩn (Critical)
- **Mục guideline / Bài toán:** Semantic Segmentation (Dense Annotation)
- **Người phát hiện:** Hoàng Sỹ Khiêm (Reviewer Job 1035) · 10/11/2026
- **Link CVAT:**
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 03: Mảng nhựa đường lớn nhất trước taxi bỏ trắng 100%)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 05: Mặt đường bị thủng ruột dải 100px ở giữa)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 17: Lỗ hổng lớn không dán giữa làn trước mũi xe)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 16: Đường tối dưới gầm cầu vượt bỏ trắng 100%)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 07, 08, 09, 10: Đáy mặt đường cắt ngang phẳng lì, bỏ sót 20% - 35% diện tích)
- **Mô tả:** Semantic Segmentation là bài toán phân vùng kín (Dense Annotation), nhưng mặt đường bị cắt phẳng lì bằng thước kẻ, bỏ trắng diện tích lớn phía trước xe camera hoặc bị khoét lỗ lủng đoạn giữa đường.
- **Hậu quả:** Xe tự hành (Autonomous Driving) sẽ nhận diện đây là chướng ngại vật hoặc vùng không thể di chuyển (non-drivable area), gây ra hiện tượng phanh khẩn cấp ảo (Phantom Braking).
- **Xử lý:** Dán nhãn phủ kín toàn bộ bề mặt nhựa đường từ mép nắp ca-pô xe camera đến ranh giới vỉa hè / hàng rào, không để khoảng trống vô thừa nhận.
- **Kết quả:** ✅ [QĐ-002](so-quyet-dinh.md#qđ-002)

---

## P-004

**Bỏ thân cột đèn, chỉ khoanh bóng đèn lơ lửng (Missing Pole Bodies)**

- **Loại:** Lỗi phân loại (Critical)
- **Mục guideline / Bài toán:** Infrastructure Taxonomy
- **Người phát hiện:** Hoàng Sỹ Khiêm (Reviewer Job 1035) · 10/11/2026
- **Link CVAT:**
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 03: Cột thép treo đèn tín hiệu và cột đèn vỉa hè bỏ rơi, chỉ khoanh hộp đèn vàng)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 10: Chỉ khoanh bóng đèn xanh, bỏ qua thân cột)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 04, 08, 09, 12: Cột biển báo, cột đèn, giàn thép bỏ chân đế)
- **Mô tả:** Vi phạm nghiêm trọng quy chuẩn phân loại hạ tầng. Chỉ khoanh hộp quanh bóng đèn tín hiệu hoặc biển báo, còn toàn bộ thân cột thép cắm xuống đất bị bỏ qua.
- **Hậu quả:** Mô hình không học được cấu trúc vật lý của cột đèn / biển báo giao thông; camera xe tự hành sẽ bỏ qua cột đèn, dẫn đến nguy cơ va chạm vật lý nguy hiểm.
- **Xử lý:** Dán nhãn toàn bộ kết cấu từ chân đế cắm trên vỉa hè/mặt đường lên đến ngọn cột với nhãn `pole`.
- **Kết quả:** ✅ [QĐ-003](so-quyet-dinh.md#qđ-003)

---

## P-005

**Ranh giới đa giác cẩu thả, bê tư duy BBox vào Segment (Coarse Boundary)**

- **Loại:** Lỗi chất lượng (Critical)
- **Mục guideline / Bài toán:** Semantic Segmentation (Boundary Tightness)
- **Người phát hiện:** Hoàng Sỹ Khiêm (Reviewer Job 1035) · 10/11/2026
- **Link CVAT:**
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 19: Xe SUV trắng chiếm nửa màn hình vẽ đúng 8 đỉnh, 2 gương chiếu hậu lòi ra ngoài 100%)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 04: Xe tải thùng trắng ở giữa bị đóng hình bát giác chém cụt nóc và bỏ rơi 2 bánh)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 12: Vespa vẽ hình chữ nhật 4 cạnh; Người đi bộ đóng khung chữ nhật quanh hai chân)
  - https://cvat.edufun.ai/tasks/237/jobs/1035 (Frame 16: Lexus RX350 vẽ lục giác thô sơ)
- **Mô tả:** Không bám sát ranh giới pixel (Poor Boundary Tightness). Đa giác vẽ thô sơ 4-8 cạnh như hình hộp BBox, chém cụt gương, lốp, cản xe hoặc phình to nuốt không khí.
- **Hậu quả:** Giảm nghiêm trọng chỉ số mIoU và Boundary F1-score; mô hình nhận diện xe bị méo mó, mất chi tiết an toàn.
- **Xử lý:** Bắt buộc vẽ đa giác bám sát mép viền thực tế của xe cộ và người (dung sai sai lệch < 2-3 pixels).
- **Kết quả:** ✅ [QĐ-002](so-quyet-dinh.md#qđ-002)

---

## P-006

**Tường dải phân cách và đá ốp đầu cầu có tính là `wall` không?**

- **Loại:** Guideline chưa nói tới
- **Mục guideline / Bài toán:** Semantic Segmentation
- **Người phát hiện:** Nguyễn Đức Anh (Job 1038) · 12/11/2026
- **Link CVAT:** https://cvat.edufun.ai/tasks/237/jobs/1038
- **Mô tả:** Tường của dải phân cách cứng bằng bê tông và phần đá ốp vào mặt đất dưới 2 bên đầu cầu không rõ thuộc lớp `wall`, `fence` hay `curb` / `construction`.
- **Kết quả chốt:** Đã thống nhất **gán là `wall`** đối với toàn bộ phần tường dải phân cách cứng bằng bê tông và phần đá ốp mặt đất dưới hai bên đầu cầu / mố cầu ([QĐ-012](so-quyet-dinh.md#qđ-012)).
- **Kết quả:** ✅ Đã chốt ([QĐ-012](so-quyet-dinh.md#qđ-012)).

---

## P-007

**Vạch giữa 2 đường vàng, loại nhãn cho xe cứu thương, vẽ box lồng box**

- **Loại:** Guideline chưa nói tới
- **Mục guideline / Bài toán:** Bounding Box 2D
- **Người phát hiện:** Hoàng Thuận Thiên (Job 334) · 12/11/2026
- **Link CVAT:** https://cvat.edufun.ai/tasks/97/jobs/334
- **Mô tả & Kết quả chốt:**
  1. *Xe cứu thương (Ambulance):* Quyết định **không gán nhãn** ([QĐ-009](so-quyet-dinh.md#qđ-009)).
  2. *Vạch kẻ đường nằm giữa 2 vạch màu vàng:* Chốt vẽ thành nhãn **`lane/double yellow` và vẽ một đường ở giữa** ([QĐ-010](so-quyet-dinh.md#qđ-010)).
  3. *Vẽ Bounding Box lồng trong Box (người trong cabin xe):* **Có vẽ**, và bắt buộc **set tình trạng là `truncated`** ([QĐ-011](so-quyet-dinh.md#qđ-011)).
- **Kết quả:** ✅ Đã chốt toàn bộ ([QĐ-009](so-quyet-dinh.md#qđ-009) – [QĐ-011](so-quyet-dinh.md#qđ-011)).

---

## P-008

**Lỗi nhầm lẫn phân loại nghiêm trọng và vẽ BBox bao quanh hạ tầng tĩnh**

- **Loại:** Lỗi nhận thức quy chuẩn
- **Mục guideline / Bài toán:** Bounding Box 2D
- **Người phát hiện:** Nguyễn Đức Anh (Job 333) & Hoàng Bá Đạt (Job 337) · 13/11/2026
- **Link CVAT:**
  - https://cvat.edufun.ai/tasks/97/jobs/333 (Nhầm single/double yellow với white; nhầm vỉa hè với road curb; nhầm area/alternative với area/direct; nhầm truck/bus/car)
  - https://cvat.edufun.ai/tasks/97/jobs/337 (Dùng BBox bao vạch kẻ đường, mặt đường và toà nhà; vẽ đè 3-4 hộp lồng nhau; gán sai bus thành train tại Frame 97; vẽ cả cần gạt nước xe camera tại Frame 95; quên tích occluded)
- **Mô tả:** Annotator áp dụng sai quy định của bài toán BBox: BBox chỉ dùng cho các đối tượng hữu hạn cần phát hiện vị trí (xe cộ, người...), không dùng BBox để bao toàn bộ mặt đường, toà nhà hay vạch kẻ đường.
- **Xử lý:** Quán triệt lại guideline của bài toán Bounding Box cho toàn bộ đội viên; rà soát chỉnh sửa toàn bộ các ca lỗi.
- **Kết quả:** 🗣️ Đã quán triệt & nghiệm thu tuần.

---

## P-009

**Pain point công cụ CVAT: Thiếu Auto-Check lỗi Topology và rủi ro giật lag/mất dữ liệu**

- **Loại:** Pain point công cụ
- **Mục guideline / Bài toán:** QA Tooling & Workflow
- **Người phát hiện:** Nhóm A-058 tổng hợp · 14/11/2026
- **Mô tả:**
  1. *Thiếu QA Tooling:* CVAT không tự phát hiện lỗi hình học (Gap hở ranh giới, Overlap đè class, Self-intersecting polygon). Reviewer phải soi kính lúp 300-500% bằng mắt thường rất chậm và dễ sót.
  2. *Lag & Mất dữ liệu:* Canvas giật lag khi frame có hàng chục nghìn điểm; không có auto-save mượt, khi rớt mạng dễ mất 30-45 phút công sức.
- **Hướng giải quyết:**
  1. Viết script Python QA trong thư mục `source-tool/` để tự động kiểm tra file mask sau khi export (phát hiện chồng lấn, đa giác lỗi, lỗ hổng).
  2. Bật Hardware Acceleration trên Chromium và đặt cấu hình nhắc nhở lưu định kỳ.
- **Kết quả:** 🛠️ Đang xây dựng script trong [`source-tool/`](source-tool/).

---

## P-010

**Công cụ Polygon không có nút cắt giao nhau (Xử lý bằng Z-Order)**

- **Loại:** Pain point công cụ
- **Mục guideline / Bài toán:** Semantic Segmentation Tooling
- **Người phát hiện:** Nguyễn Trọng Hùng (Reviewer Job 1038) · 15/11/2026
- **Link CVAT:** https://cvat.edufun.ai/tasks/237/jobs/1038
- **Mô tả:** Khi gán nhãn các vùng tiếp giáp nhau (như ranh giới đường, vỉa hè, cây xanh, ô tô), annotator dùng công cụ Polygon truyền thống thì không có tính năng tự động cắt trừ (subtract/cut overlapping area) khi vẽ đè lên nhau, dẫn đến lo ngại các mảng bị đè lớp. Trong khi đó, nếu chuyển sang dùng công cụ Mask (Brush tool) thì CVAT lại có nút hỗ trợ cắt giao.
- **Giải pháp đã chốt & xử lý:** Không cần phải cắt thủ công đường biên polygon hay chuyển đổi công cụ. Trong CVAT, khi xuất mask semantic segmentation, hệ thống tự động xử lý dựa trên thuộc tính **Z-Order** (lớp có Z-Order cao hơn sẽ tự động đè lên và cắt trừ phần pixel của lớp có Z-Order thấp hơn bên dưới). Do đó, chỉ cần gán đúng thứ tự Z-Order (vật nhỏ/tiền cảnh > nền) là giải quyết triệt để vấn đề mà không tốn công căn chỉnh đỉnh polygon.
- **Kết quả:** ✅ Đã giải quyết & áp dụng ([QĐ-005](so-quyet-dinh.md#qđ-005)).

---

## P-011

**Chồng chéo và nhầm lẫn giữa hai lớp `Person` và `Pedestrian`**

- **Loại:** Lỗi quy chuẩn phân loại
- **Mục guideline / Bài toán:** Semantic Segmentation Taxonomy
- **Người phát hiện:** Hoàng Thuận Thiên (Reviewer Job 1039) · 15/11/2026
- **Link CVAT:** https://cvat.edufun.ai/tasks/237/jobs/1039
- **Mô tả:** Trong Job 1039, xuất hiện tình trạng cùng một người đang đi bộ nhưng lại bị gắn đồng thời cả hai layer `Person` và `Pedestrian` đè lên nhau.
- **Hậu quả:** Gây mâu thuẫn nhãn (label ambiguity) và lỗi chồng đè đối tượng 100%, gây nhiễu khi huấn luyện mạng nơ-ron phân đoạn.
- **Giải pháp đã xử lý:** Đã tiến hành rà soát và fix trực tiếp trên Job 1039: xóa bỏ hoàn toàn layer bị duplicate, thống nhất chỉ dùng duy nhất nhãn chuẩn xác cho người đi bộ, đảm bảo không còn đối tượng nào bị chồng lấn hai lớp.
- **Kết quả:** ✅ Đã fix & nghiệm thu hoàn tất ([QĐ-005](so-quyet-dinh.md#qđ-005)).

---

## P-012

**Phân loại xe Van trong Semantic Segmentation (gán là `car` hay `truck`)**

- **Loại:** Guideline mơ hồ
- **Mục guideline / Bài toán:** Semantic Segmentation Taxonomy
- **Người phát hiện:** Toàn đội A-058 · 15/11/2026
- **Mô tả:** Các dòng xe van (như van chở hàng, minivan gia đình) có kích thước nằm giữa ô tô con và xe tải nhỏ, khiến annotator phân vân giữa hai nhãn `car` và `truck`.
- **Kết quả chốt:** Trong bài toán Semantic Segmentation, toàn bộ các phương tiện dạng **xe van** được quy ước tự động gán nhãn là **`car`**.
- **Kết quả:** ✅ [QĐ-006](so-quyet-dinh.md#qđ-006)

---

## P-013

**Quy chuẩn gán nhãn vật thể là chân cầu / trụ cầu vượt**

- **Loại:** Guideline chưa nói tới
- **Mục guideline / Bài toán:** Infrastructure Taxonomy (Semantic Segmentation)
- **Người phát hiện:** Toàn đội A-058 · 15/11/2026
- **Mô tả:** Đối với các công trình cầu vượt bắc qua đường giao thông có hệ thống chân cột/trụ chống cắm xuống mặt đường hoặc vỉa hè, chưa rõ phạm vi gán nhãn hạ tầng có bao gồm cả dầm/thân cầu trên không hay không.
- **Kết quả chốt:** Chỉ tô phần **chân cột / trụ chống** cắm dưới mặt đường hoặc vỉa hè; **tuyệt đối không tô phần thân cầu bắc ngang ở phía trên**.
- **Kết quả:** ✅ [QĐ-007](so-quyet-dinh.md#qđ-007)

---

## P-014

**Cột biển báo giao thông (`traffic_sign`) bị quay ngược mặt sau**

- **Loại:** Guideline chưa nói tới
- **Mục guideline / Bài toán:** Infrastructure Taxonomy
- **Người phát hiện:** Toàn đội A-058 · 15/11/2026
- **Mô tả:** Biển báo giao thông cắm ven đường có mặt sau (mặt lưng) quay về phía camera (không nhìn thấy ký hiệu mặt trước). Chưa rõ có được coi là biển báo giao thông cần gán hay bỏ qua.
- **Kết quả chốt:** Vẫn xác định là biển báo giao thông và **phải tô nhãn `traffic_sign`** (phần biển) kết hợp `pole` (phần thân cột đỡ theo QĐ-003).
- **Kết quả:** ✅ [QĐ-008](so-quyet-dinh.md#qđ-008)

---

## P-015

**Người quay mặt đi trong Face Annotation: Có đánh hay để outside?**

- **Loại:** Guideline chưa nói tới
- **Mục guideline / Bài toán:** Face Detection & Landmarks (Task `W2-FACE-G7-T1`)
- **Người phát hiện:** Hoàng Thuận Thiên (Job 2023) · 19/11/2026
- **Mô tả:** Trong Job 2023, xuất hiện tình huống người quay lưng lại hoặc ngoảnh mặt đi khiến toàn bộ các đặc điểm khuôn mặt (mắt, mũi, miệng) không nhìn thấy được. Annotator băn khoăn nên gán nhãn hay gắn cờ trạng thái `outside`.
- **Kết quả chốt:** Đã xin ý kiến Mentor và Mentor chốt: **Không đánh** (không vẽ bounding box hay landmark cho người quay mặt đi) ([QĐ-013](so-quyet-dinh.md#qđ-013)).
- **Kết quả:** ✅ Đã chốt ([QĐ-013](so-quyet-dinh.md#qđ-013)).

---

## P-016

**Lỗi định hướng keypoints trong Pose: Nhầm cổ chân, ống chân, hông**

- **Loại:** Lỗi kỹ thuật gán nhãn
- **Mục guideline / Bài toán:** Human Pose Estimation (Task 412 / `W2-POSE-G7-T1`)
- **Người phát hiện:** Hoàng Sỹ Khiêm (Review Job 1667) & Hoàng Bá Đạt (Review Job 1669) · 19/11/2026
- **Mô tả:** Trong quá trình review Task Pose, phát hiện các lỗi sai lệch keypoint:
  - Sai vị trí khuỷu tay và hông ở nhiều frame (Job 1667).
  - Nhầm hướng cổ chân điểm 16 (ảnh 73); nhầm hướng ống chân và cổ chân điểm 15, 17 (ảnh 76); nhầm hông và ống chân điểm 13, 15 (ảnh 77); nội suy chưa chuẩn phần ống chân bị che khuất (ảnh 78 - Job 1669).
- **Xử lý:** Reviewer đã cắm issue trực tiếp trên CVAT và Annotator đã sửa xong toàn bộ (Đã fix), Lead đã nghiệm thu Complete. Quán triệt đội ngũ chú ý thứ tự số hiệu keypoint theo sơ đồ giải phẫu học cơ thể người.
- **Kết quả:** ✅ Đã fix & nghiệm thu hoàn tất.

---

## P-017

**Quy chuẩn gán nhãn lông mày và trường hợp người không có lông mày**

- **Loại:** Guideline chưa nói tới / Lỗi kỹ thuật gán nhãn
- **Mục guideline / Bài toán:** Face Detection & Landmarks (Task `W2-FACE-G7-T1`)
- **Người phát hiện:** Hoàng Sỹ Khiêm (Review Job 2023), Nguyễn Đức Anh (Review Job 2024 & Annotate Job 2025) · 21/11/2026
- **Mô tả:**
  1. *Vị trí landmark lông mày:* Annotator dễ bị đánh lệch hoặc đánh vào giữa/dưới lông mày. Quy định chuẩn yêu cầu phải **đánh sát mép trên của lông mày** (Job 2024).
  2. *Người không có lông mày:* Trường hợp người cạo lông mày hoặc lông mày bị che khuất hoàn toàn (Job 2025).
- **Kết quả chốt:**
  1. Landmark lông mày bắt buộc phải bám sát mép trên lông mày (Job 2023 và 2024 đã annotate lại và fix hoàn tất).
  2. Trường hợp người không có lông mày: **chốt để trạng thái `outside`** theo hướng dẫn của Mentor ([QĐ-014](so-quyet-dinh.md#qđ-014)).
- **Kết quả:** ✅ Đã chốt & Đã fix ([QĐ-014](so-quyet-dinh.md#qđ-014)).

---

## P-018

**Lỗi thiếu/thừa skeleton trong Pose Estimation (quét tool tự động của Mentor)**

- **Loại:** Lỗi quy chuẩn gán nhãn / Lỗi số lượng đối tượng
- **Mục guideline / Bài toán:** Human Pose Estimation (Task 412 / `W2-POSE-G7-T1`)
- **Người phát hiện:** Mentor (quét bằng tool kiểm tra tự động trong buổi Mentor Duty tối 22/11/2026) · Phổ biến bởi Hoàng Sỹ Khiêm, Nguyễn Đức Anh, @Tiny208
- **Mô tả:**
  - Mentor chạy tool tự động quét toàn bộ Task Pose và phát hiện:
    1. *Frame 88:* Bị bỏ trống hoàn toàn (chưa có skeleton).
    2. *18 frame bị thiếu skeleton (< 7 items):* Ví dụ frame 36 chỉ có 1 skeleton, frame 64 có 2, frame 86 có 3. Nguyên nhân do annotator thấy bộ phận người bị che khuất thì tự ý xóa skeleton đi thay vì giữ lại.
    3. *10 frame bị gán thừa/trùng (13–14 items):* Gồm các frame 11, 33, 41, 81, 96, 105, 109, 113, 119, 129. Nguyên nhân do ảnh chụp xe máy chở 2 người (tài xế và người ngồi sau), annotator gán cả 2 người dẫn tới gấp đôi số skeleton (14 items thay vì 7).
- **Xử lý:**
  - Quy chuẩn bắt buộc: Mỗi frame phải có **chính xác 7 items**.
  - Bộ phận nào không nhìn thấy thì phải set trạng thái **`Outside`**, tuyệt đối **không được xóa skeleton**.
  - Đối với xe chở 2 người, chỉ gán nhãn cho người lái xe chính, xóa bỏ skeleton của người ngồi sau.
  - Cả nhóm đã phối hợp rà soát nhanh qua bảng danh sách đối tượng, bổ sung frame 88, kéo đủ 7 items ở 18 frame thiếu và xóa người phụ ở 10 frame thừa.
- **Kết quả:** ✅ Đã chốt & Đã fix ([QĐ-015](so-quyet-dinh.md#qđ-015)). Toàn bộ Task Pose đã được chấp thuận (Acceptance) và chuyển trạng thái Complete.

---

## P-019

**Quy trình đóng issue bằng nút Resolve trên CVAT (tránh xóa mất lịch sử issue)**

- **Loại:** Sai quy trình kiểm soát chất lượng
- **Mục guideline / Bài toán:** CVAT / Quy trình Review & Mentor Duty
- **Người phát hiện:** Hoàng Thuận Thiên, Hoàng Sỹ Khiêm, Nguyễn Đức Anh · 22/11/2026
- **Mô tả:** Trong quá trình xử lý phản hồi từ Mentor Duty, một số thành viên có thói quen xóa bỏ (Delete) issue sau khi sửa xong thay vì bấm `Resolve`. Việc này làm mất lịch sử comment và checklist của reviewer/mentor, khiến mentor không thể đối chiếu lại các lỗi đã được sửa hay chưa.
- **Xử lý:** Quán triệt trong đội ngũ quy trình bắt buộc: Sau khi hoàn thành việc sửa lỗi theo yêu cầu của reviewer hoặc mentor, **chỉ bấm nút `Resolve`**, tuyệt đối **không được bấm xóa (Delete)** issue.
- **Kết quả:** ✅ Đã chốt ([QĐ-016](so-quyet-dinh.md#qđ-016)).

---

## P-020

**Cách vẽ và phân nhãn xe đầu kéo & rơ-moóc (`truck` vs `trailer`) trong Cuboid 3D**

- **Loại:** Guideline chưa nói tới
- **Mục guideline / Bài toán:** Cuboid 3D Annotation (Task `W3-Cuboid3d-G7-T1`)
- **Người phát hiện:** Hoàng Thuận Thiên (`@Tiny208`, Job `2817`) · 29/11/2026
- **Mô tả:** Khi gán nhãn Cuboid 3D trong Job `2817`, gặp tình huống xe đầu kéo nối liền với phần thân rơ-moóc phía sau. Annotator chưa rõ quy chuẩn:
  1. Đánh tách riêng 2 cuboid (phần đầu kéo là `truck`, phần thân rơ-moóc là `trailer`)?
  2. Hay gộp chung lại thành 1 cuboid duy nhất? Và nếu đánh 1 cái thì chọn nhãn `truck` hay `trailer`?
- **Xử lý:** Đưa vào báo cáo Mentor Duty cuối tuần 03 (29/11/2026) để xin ý kiến chốt chính thức từ Mentor và thống nhất áp dụng cho toàn bộ 5 jobs của Task `W3-Cuboid3d-G7-T1`.
- **Kết quả:** ↗️ Chờ Mentor chốt.
