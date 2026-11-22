# Sổ quyết định

Ghi lại những gì đội đã chốt, và **vì sao**. Ba tuần sau không ai còn nhớ vì sao mask lại vẽ kiểu này — người mới vào đội lại càng không.

**Quyết định đã ghi thì không sửa nội dung.** Đổi ý thì ghi một quyết định mới, và chuyển trạng thái quyết định cũ thành *Bị thay bởi QĐ-xxx*. Nhờ vậy vẫn truy được vì sao các job cũ được gán theo cách cũ.

## Danh sách

| Mã | Quyết định | Ngày | Xuất phát từ | Trạng thái |
|---|---|---|---|---|
| [QĐ-001](#qđ-001) | Quy tắc thứ tự layer Z-Index (nền to vẽ trước, vật nhỏ vẽ sau) | 11/11/2026 | [P-009](problem-backlog.md#p-009) | Hiệu lực |
| [QĐ-002](#qđ-002) | Tiêu chuẩn độ bám viền và phủ kín diện tích trong Semantic Segmentation | 11/11/2026 | [P-003](problem-backlog.md#p-003), [P-005](problem-backlog.md#p-005) | Hiệu lực |
| [QĐ-003](#qđ-003) | Quy chuẩn dán nhãn kết cấu cột (`pole`) liên tục từ chân đế đến ngọn | 12/11/2026 | [P-004](problem-backlog.md#p-004) | Hiệu lực |
| [QĐ-004](#qđ-004) | Quy định bắt buộc khử trùng lặp (Duplicate) và sửa lỗi tự cắt khi dùng AI Assist | 12/11/2026 | [P-001](problem-backlog.md#p-001), [P-002](problem-backlog.md#p-002) | Hiệu lực |
| [QĐ-005](#qđ-005) | Xử lý cắt trừ vùng đè polygon bằng Z-Order và thống nhất nhãn người | 15/11/2026 | [P-010](problem-backlog.md#p-010), [P-011](problem-backlog.md#p-011) | Hiệu lực |
| [QĐ-006](#qđ-006) | Xe Van trong bài toán Semantic Segmentation: Tự động gán nhãn `car` | 15/11/2026 | [P-012](problem-backlog.md#p-012) | Hiệu lực |
| [QĐ-007](#qđ-007) | Gán nhãn chân cầu/trụ cầu: Chỉ tô chân cột cắm dưới đất, không tô thân cầu trên | 15/11/2026 | [P-013](problem-backlog.md#p-013) | Hiệu lực |
| [QĐ-008](#qđ-008) | Cột biển báo giao thông quay ngược mặt sau: Vẫn gán là `traffic_sign` | 15/11/2026 | [P-014](problem-backlog.md#p-014) | Hiệu lực |
| [QĐ-009](#qđ-009) | Quy định không gán nhãn đối với xe cứu thương (Ambulance) | 15/11/2026 | [P-007](problem-backlog.md#p-007) | Hiệu lực |
| [QĐ-010](#qđ-010) | Quy chuẩn vẽ vạch kẻ đường nằm giữa 2 vạch màu vàng (`lane/double yellow`) | 15/11/2026 | [P-007](problem-backlog.md#p-007) | Hiệu lực |
| [QĐ-011](#qđ-011) | Vẽ Bounding Box lồng nhau (người trong cabin) và set trạng thái `truncated` | 15/11/2026 | [P-007](problem-backlog.md#p-007) | Hiệu lực |
| [QĐ-012](#qđ-012) | Gán nhãn tường dải phân cách bê tông và phần đá ốp mố cầu là `wall` | 15/11/2026 | [P-006](problem-backlog.md#p-006) | Hiệu lực |
| [QĐ-013](#qđ-013) | Quy chuẩn Face Annotation: Người quay mặt đi thì không gán nhãn | 19/11/2026 | [P-015](problem-backlog.md#p-015) · Mentor chốt | Hiệu lực |
| [QĐ-014](#qđ-014) | Quy chuẩn gán nhãn lông mày: Bám sát mép trên; không có thì để `outside` | 21/11/2026 | [P-017](problem-backlog.md#p-017) · Mentor Duty | Hiệu lực |
| [QĐ-015](#qđ-015) | Quy chuẩn Pose: Bắt buộc đúng 7 items/frame, không thấy để Outside, chỉ gán người lái | 22/11/2026 | [P-018](problem-backlog.md#p-018) · Mentor Duty | Hiệu lực |
| [QĐ-016](#qđ-016) | Quy trình đóng issue trên CVAT: Bấm Resolve, tuyệt đối không xóa issue | 22/11/2026 | [P-019](problem-backlog.md#p-019) · Thống nhất nội bộ | Hiệu lực |

**Trạng thái:** Hiệu lực · Bị thay bởi QĐ-xxx · Huỷ (ghi lý do)

---

## QĐ-001

**Quy tắc thứ tự layer Z-Index (nền to vẽ trước, vật nhỏ vẽ sau)**

- **Ngày:** 11/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-009](problem-backlog.md#p-009) & Thảo luận nội bộ
- **Bối cảnh:** Khi vẽ Semantic Segmentation, các đối tượng nhỏ (như cột điện `pole`, biển báo, người đi bộ) nằm lọt trong nền lớn (như `building`, `vegetation`, `road`). Nếu chỉnh Z-index thủ công lộn xộn, khi xuất mask đối tượng nhỏ bị nền đè mất dạng, gây sai lệch ground-truth.
- **Quyết định:** Quy ước thứ tự vẽ thống nhất:
  1. Các lớp nền diện tích lớn (Sky, Building, Road, Vegetation) vẽ trước và đặt Z-index thấp nhất.
  2. Các lớp phương tiện (Car, Truck, Bus) và cấu trúc nhỏ hơn vẽ tiếp theo.
  3. Các đối tượng thanh mảnh hoặc tiền cảnh (Pole, Traffic Light, Pedestrian) vẽ sau cùng và gán Z-index cao nhất.
- **Việc phải làm theo:**
  - [x] Phổ biến cho toàn bộ annotator trong đội.
  - [ ] Reviewer kiểm tra mask bằng cách ẩn/hiện lớp nền để phát hiện object bị che khuất.
- **Trạng thái:** Hiệu lực

---

## QĐ-002

**Tiêu chuẩn độ bám viền và phủ kín diện tích trong Semantic Segmentation**

- **Ngày:** 11/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm
- **Xuất phát từ:** [P-003](problem-backlog.md#p-003), [P-005](problem-backlog.md#p-005)
- **Bối cảnh:** Job 1035 xuất hiện tình trạng vẽ đa giác thô sơ 4-8 cạnh cắt cụt gương/lốp xe, và mặt đường bị cắt phẳng lì bỏ sót 20-35% diện tích phía trước nắp ca-pô.
- **Quyết định:**
  1. Tuyệt đối không bê tư duy hình hộp (BBox) sang Semantic Segmentation. Sai số ranh giới pixel đối với phương tiện và con người phải khống chế dưới 2-3 pixels.
  2. Bề mặt đường (`road`) phải dán phủ kín toàn bộ từ mép nắp ca-pô xe camera đến vỉa hè hoặc lề cỏ, không được chừa lại các dải trống vô căn cứ.
- **Việc phải làm theo:**
  - [x] Annotator rà soát lại frame vi phạm trước khi chốt tuần.
- **Trạng thái:** Hiệu lực

---

## QĐ-003

**Quy chuẩn dán nhãn kết cấu cột (`pole`) liên tục từ chân đế đến ngọn**

- **Ngày:** 12/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm
- **Xuất phát từ:** [P-004](problem-backlog.md#p-004)
- **Bối cảnh:** Annotator chỉ khoanh hộp tròn/vuông quanh bóng đèn tín hiệu hoặc biển báo, còn toàn bộ thân cột thép cắm xuống đất bị bỏ quên. Điều này làm xe tự hành không nhận biết được vật thể cản trở vật lý.
- **Quyết định:** Mọi kết cấu dạng cột đỡ (cột đèn tín hiệu giao thông, cột đèn chiếu sáng, cột biển báo) phải dán nhãn `pole` liên tục kéo dài từ chân đế cắm trên mặt đất/vỉa hè đến đỉnh cột.
- **Việc phải làm theo:**
  - [x] Áp dụng cho các jobs Task 237.
- **Trạng thái:** Hiệu lực

---

## QĐ-004

**Quy định bắt buộc khử trùng lặp (Duplicate) và sửa lỗi tự cắt khi dùng AI Assist**

- **Ngày:** 12/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-001](problem-backlog.md#p-001), [P-002](problem-backlog.md#p-002)
- **Bối cảnh:** Việc sử dụng công cụ AI tự động mà không hậu kiểm dẫn đến hiện tượng 8 lớp polygon đè khít lên nhau và đa giác tự thắt nút cánh bướm, làm sập thư viện `pycocotools` / ném exception khi train model.
- **Quyết định:**
  1. Cho phép dùng AI assist để tăng tốc độ nhưng **bắt buộc phải hậu kiểm 100% bằng mắt**.
  2. Khử triệt để mọi polygon đè nhau (chỉ giữ 1 mask chuẩn nhất).
  3. Kiểm tra không để bất kỳ đỉnh nào của polygon tự cắt chéo qua thân (Self-intersection).
- **Việc phải làm theo:**
  - [ ] Xây dựng tool kiểm tra tự động trước khi submit (`source-tool/`).
- **Trạng thái:** Hiệu lực

---

## QĐ-005

**Xử lý cắt trừ vùng đè polygon bằng Z-Order và thống nhất nhãn người**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Nguyễn Trọng Hùng, Nguyễn Đức Anh
- **Xuất phát từ:** [P-010](problem-backlog.md#p-010), [P-011](problem-backlog.md#p-011)
- **Bối cảnh:**
  1. Job 1038 thắc mắc về việc công cụ Polygon không có nút cắt trừ vùng giao nhau như Brush/Mask, lo ngại bị đè mask khi xuất dữ liệu.
  2. Job 1039 bị chồng lấn 2 layer `Person` và `Pedestrian` trên cùng một người đi bộ.
- **Quyết định:**
  1. **Cắt trừ vùng đè nhau bằng Z-Order:** Khi vẽ các đa giác tiếp giáp nhau bằng công cụ Polygon, không cần cắt gọt thủ công ranh giới. Áp dụng quy tắc **Z-Order** (lớp đối tượng phía trên/tiền cảnh luôn có Z-Order cao hơn lớp nền bên dưới). Khi xuất mask semantic segmentation, hệ thống CVAT tự động lấy lớp có Z-Order cao hơn đè lên lớp dưới, tạo đường cắt chuẩn xác 100% không để lại khe hở.
  2. **Thống nhất nhãn người & khử trùng lặp:** Chỉ dùng 1 nhãn duy nhất cho mỗi đối tượng (ưu tiên `Pedestrian` cho người đi bộ). Đã rà soát và xóa bỏ toàn bộ layer duplicate trên Job 1039 trước khi nghiệm thu.
- **Việc phải làm theo:**
  - [x] Đã xử lý và nghiệm thu xong trên Job 1038 và Job 1039.
  - [x] Phổ biến cho toàn đội quy tắc áp dụng Z-Order khi vẽ các vùng giao nhau.
- **Trạng thái:** Hiệu lực

---

## QĐ-006

**Xe Van trong bài toán Semantic Segmentation: Tự động gán nhãn `car`**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-012](problem-backlog.md#p-012)
- **Bối cảnh:** Xe dạng Van (minivan, van chở hàng nhỏ) thường gây phân vân giữa hai nhãn `car` và `truck`, dẫn đến việc các annotator gán nhãn không đồng nhất giữa các frame.
- **Quyết định:** Trong bài toán Semantic Segmentation, toàn bộ các phương tiện dạng **xe van** được quy ước tự động gán nhãn là **`car`**.
- **Việc phải làm theo:**
  - [x] Quán triệt toàn đội áp dụng thống nhất từ tuần 01 trở đi.
- **Trạng thái:** Hiệu lực

---

## QĐ-007

**Gán nhãn chân cầu/trụ cầu: Chỉ tô chân cột cắm dưới đất, không tô thân cầu trên**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-013](problem-backlog.md#p-013)
- **Bối cảnh:** Khi gặp cầu vượt hoặc công trình cầu bắc ngang đường, việc xác định phạm vi gán nhãn hạ tầng dễ gây nhập nhằng giữa phần cản trở giao thông trên mặt đất và phần không gian trên cao.
- **Quyết định:** Đối với vật thể là chân cầu / trụ cầu (có cột chắn hoặc trụ mố cắm xuống mặt đường, vỉa hè): **chỉ tô phần chân cột / trụ chống** cắm dưới mặt đất/vỉa hè; **tuyệt đối không tô phần thân cầu bắc ngang ở phía trên**.
- **Việc phải làm theo:**
  - [x] Áp dụng cho các jobs có hình ảnh hạ tầng cầu vượt.
- **Trạng thái:** Hiệu lực

---

## QĐ-008

**Cột biển báo giao thông quay ngược mặt sau: Vẫn gán là `traffic_sign`**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-014](problem-backlog.md#p-014)
- **Bối cảnh:** Nhiều biển báo giao thông bên đường bị quay ngược mặt lưng về phía camera (không nhìn thấy biểu tượng hoặc nội dung biển báo), gây lúng túng cho annotator không biết nên bỏ qua hay dán nhãn.
- **Quyết định:** Cột biển báo giao thông kể cả khi bị quay ngược mặt (mặt lưng quay về camera, không hiển thị nội dung) vẫn được xác định là đối tượng biển báo giao thông và **phải tô nhãn `traffic_sign`** (phần biển) kết hợp `pole` (phần cột đỡ theo QĐ-003).
- **Việc phải làm theo:**
  - [x] Phổ biến cho annotator và reviewer áp dụng đồng bộ.
- **Trạng thái:** Hiệu lực

---

## QĐ-009

**Quy định không gán nhãn đối với xe cứu thương (Ambulance)**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-007](problem-backlog.md#p-007)
- **Bối cảnh:** Xe cứu thương (Ambulance) là phương tiện chuyên dụng đặc thù nhưng tập nhãn quy định của bài toán không có class riêng, gây phân vân giữa việc gán `car`, `truck` hay bỏ qua.
- **Quyết định:** Xe cứu thương (Ambulance) **quyết định không gán nhãn** (bỏ qua, không vẽ bounding box hay mask).
- **Việc phải làm theo:**
  - [x] Quán triệt toàn đội bỏ qua không gán nhãn khi gặp xe cứu thương.
- **Trạng thái:** Hiệu lực

---

## QĐ-010

**Quy chuẩn vẽ vạch kẻ đường nằm giữa 2 vạch màu vàng (`lane/double yellow`)**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-007](problem-backlog.md#p-007)
- **Bối cảnh:** Khi gặp đoạn đường có vạch kẻ nằm ở khoảng giữa hai đường vạch vàng song song, annotator không rõ phân loại vào nhãn nào và cách vẽ như thế nào.
- **Quyết định:** Đối với vạch kẻ đường nằm giữa 2 vạch màu vàng: **chốt vẽ thành `lane/double yellow` và vẽ một đường ở giữa** (thể hiện chuẩn xác vùng tim đường phân cách hai chiều).
- **Việc phải làm theo:**
  - [x] Áp dụng thống nhất cho các jobs gán nhãn làn đường / BBox.
- **Trạng thái:** Hiệu lực

---

## QĐ-011

**Vẽ Bounding Box lồng nhau (người trong cabin) và set trạng thái `truncated`**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-007](problem-backlog.md#p-007)
- **Bối cảnh:** Tình huống người ngồi bên trong xe (tài xế, hành khách nhìn qua kính lái/cửa sổ cabin), annotator băn khoăn có cần vẽ Bounding Box lồng trong Bounding Box của xe không và thiết lập thuộc tính gì.
- **Quyết định:**
  1. **Có vẽ Bounding Box lồng nhau:** Vẫn vẽ box riêng cho người (`person` / `pedestrian`) bên trong cabin xe.
  2. **Thuộc tính bắt buộc:** Bắt buộc **set tình trạng là `truncated`** (bị cắt cúp / che khuất bởi khung xe).
- **Việc phải làm theo:**
  - [x] Phổ biến toàn đội kiểm tra và tích chọn thuộc tính `truncated` khi vẽ box lồng trong box.
- **Trạng thái:** Hiệu lực

---

## QĐ-012

**Gán nhãn tường dải phân cách bê tông và phần đá ốp mố cầu là `wall`**

- **Ngày:** 15/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Bá Đạt, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-006](problem-backlog.md#p-006)
- **Bối cảnh:** Khi gán nhãn hạ tầng đường bộ tại Job 1038, annotator phân vân phần tường dải phân cách cứng bằng bê tông và phần đá ốp vào mặt đất dưới hai bên đầu cầu có được coi là `wall` hay gán nhãn `curb` / `construction`.
- **Quyết định:** Thống nhất toàn bộ phần **tường của dải phân cách cứng bê tông** và **phần đá ốp vào mặt đất dưới hai bên đầu cầu / mố cầu** được quy ước **gán nhãn là `wall`** trong bài toán Semantic Segmentation.
- **Việc phải làm theo:**
  - [x] Áp dụng cho Job 1038 và toàn bộ các job Semantic Segmentation về sau.
- **Trạng thái:** Hiệu lực

---

## QĐ-013

**Quy chuẩn Face Annotation: Người quay mặt đi thì không gán nhãn**

- **Ngày:** 19/11/2026
- **Người tham gia:** Mentor (chốt), @Tiny208, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Hoàng Bá Đạt, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-015](problem-backlog.md#p-015) (Job 2023 - Task `W2-FACE-G7-T1`)
- **Bối cảnh:** Khi gán nhãn bài toán Face Detection & Landmarks, xuất hiện tình huống người trong ảnh quay lưng lại hoặc quay mặt đi chỗ khác khiến các đặc trưng diện mạo không nhìn thấy được. Annotator phân vân nên đánh dấu hay để nhãn trạng thái `outside`.
- **Quyết định:** Mentor đã chốt chính thức: Đối với tình huống **người quay mặt đi (không hiển thị các đặc điểm nhận diện khuôn mặt) thì quyết định KHÔNG ĐÁNH (không gán nhãn, không vẽ box hay landmark)**.
- **Việc phải làm theo:**
  - [x] Áp dụng ngay cho Job 2023 và toàn bộ các job Face của Task `W2-FACE-G7-T1`.
- **Trạng thái:** Hiệu lực

---

## QĐ-014

**Quy chuẩn gán nhãn lông mày: Bám sát mép trên; không có thì để `outside`**

- **Ngày:** 21/11/2026
- **Người tham gia:** Mentor (chốt), @Tiny208, Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Hoàng Bá Đạt, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-017](problem-backlog.md#p-017) (Job 2023, Job 2024, Job 2025 - Task `W2-FACE-G7-T1`)
- **Bối cảnh:** Trong đợt review cuối tuần (Mentor Duty) bài toán Face Annotation, phát hiện tình trạng annotator đánh lệch điểm lông mày hoặc nhầm vị trí đường viền lông mày; đồng thời gặp tình huống người không có lông mày (do cạo hoặc che khuất) chưa rõ xử lý thế nào.
- **Quyết định:**
  1. **Vị trí landmark lông mày:** Khi gán nhãn điểm mốc lông mày, bắt buộc phải đánh **bám sát mép trên của lông mày**, không đánh vào giữa hay mép dưới.
  2. **Trường hợp không có lông mày:** Đối với người không có lông mày (hoặc bị che khuất hoàn toàn), quy ước **set trạng thái là `outside`**.
- **Việc phải làm theo:**
  - [x] Đã rà soát và fix dứt điểm trên toàn bộ các Job 2023, 2024, 2025.
  - [x] Áp dụng chuẩn mực cho các bài toán Face về sau.
- **Trạng thái:** Hiệu lực

---

## QĐ-015

**Quy chuẩn Pose: Bắt buộc đúng 7 items/frame, không thấy để Outside, chỉ gán người lái**

- **Ngày:** 22/11/2026
- **Người tham gia:** Mentor (chốt), Hoàng Sỹ Khiêm (Lead Pose), Nguyễn Đức Anh (Lead Face), @Tiny208, Hoàng Bá Đạt, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-018](problem-backlog.md#p-018) (Phản hồi từ tool kiểm tra tự động của Mentor trong buổi Mentor Duty tối 22/11/2026)
- **Bối cảnh:** Mentor quét tự động phát hiện: frame 88 bị trống; 18 frame thiếu skeleton (< 7 items do annotator tự ý xóa bộ phận không thấy); 10 frame bị gán thừa/trùng (13–14 items do trong ảnh có 2 người và annotator gán cả 2).
- **Quyết định:**
  1. **Đủ 7 items là bắt buộc:** Mọi frame trong Task Pose bắt buộc phải có **chính xác 7 items (skeleton)**, không được thừa và không được thiếu.
  2. **Không thấy thì để Outside:** Bộ phận/chi thể nào không nhìn thấy (bị khuất hoặc nằm ngoài khung hình) thì bắt buộc phải gán nhãn trạng thái **`Outside`**, tuyệt đối **không được xóa skeleton**.
  3. **Chỉ gán người lái xe:** Trường hợp trong khung hình có từ 2 người trở lên (xe chở 2 người), quy ước **chỉ vẽ người lái chính** (người điều khiển phương tiện), xóa bỏ skeleton của người ngồi sau/người phụ để đảm bảo mỗi frame chỉ có đúng 7 items.
- **Việc phải làm theo:**
  - [x] Đã rà soát và fix xong 100% các frame vi phạm (frame 88, các frame thiếu và 10 frame bị trùng) ngay trong buổi Mentor Duty tối 22/11.
  - [x] Quán triệt toàn đội ghi nhớ quy tắc "7 items/frame" cho các task Pose tiếp theo.
- **Trạng thái:** Hiệu lực

---

## QĐ-016

**Quy trình đóng issue trên CVAT: Bấm Resolve, tuyệt đối không xóa issue**

- **Ngày:** 22/11/2026
- **Người tham gia:** @Tiny208 (chốt), Hoàng Sỹ Khiêm, Nguyễn Đức Anh, Hoàng Bá Đạt, Nguyễn Trọng Hùng
- **Xuất phát từ:** [P-019](problem-backlog.md#p-019) & Thảo luận quy trình Mentor Duty
- **Bối cảnh:** Khi reviewer hoặc mentor cắm issue chỉ ra lỗi trên từng frame, một số bạn có thói quen xóa bỏ issue (Delete) sau khi sửa xong, làm mất lịch sử rà soát và khiến Mentor/Reviewer không đối chiếu lại được.
- **Quyết định:** Khi sửa xong lỗi được cắm trên CVAT:
  1. Bắt buộc **chỉ bấm nút `Resolve`** để đánh dấu đã xử lý xong.
  2. Tuyệt đối **không được xóa (Delete) issue**.
- **Việc phải làm theo:**
  - [x] Áp dụng đồng bộ cho tất cả thành viên trong nhóm.
- **Trạng thái:** Hiệu lực
