# Nhật ký tuần 03 · 23/11 – 29/11/2026 (Báo cáo Mentor Duty cuối tuần · 29/11/2026)

**Lead tuần này:**
- Nguyễn Trọng Hùng (`@tronghung-nguyen` / `2A202603147`) — Lead Task Cuboid 3D (`W3-Cuboid3d-G7-T1`)

**Dữ liệu / task CVAT:**
- **Task Cuboid 3D:** `W3-Cuboid3d-G7-T1` (Ngày tạo: 23/11/2026) — Chỉ tiêu: **200 ảnh** (5 jobs: `2816`, `2817`, `2818`, `2819`, `2820`) — **Hoàn thành gán nhãn: 200 / 200 ảnh (100% chỉ tiêu Annotate)**

## Thành viên và phân công

| Thành viên | MSSV | GitHub | Vị trí | Phân công tuần 03 |
|---|---|---|---|---|
| Nguyễn Trọng Hùng | 2A202603147 | `@tronghung-nguyen` | Lead Task Cuboid 3D · Annotator · Reviewer | Điều phối Task `W3-Cuboid3d-G7-T1`; Gán Job `2820` (40 ảnh); Review chéo Job `2819` |
| Hoàng Thuận Thiên | 2A202603270 | `@Tiny208` | Annotator · Reviewer | Gán Job `2817` (40 ảnh); Review chéo Job `2820`; Tổng hợp báo cáo tuần |
| Hoàng Sỹ Khiêm | 2A202603244 | `@khiem-hoang` | Annotator · Reviewer | Gán Job `2818` (40 ảnh); Review chéo Job `2817` |
| Hoàng Bá Đạt | 2A202603100 | `@dat-hoang` | Annotator · Reviewer | Gán Job `2816` (40 ảnh); Review chéo Job `2818` |
| Nguyễn Đức Anh | 2A202603209 | `@ducanh-nguyen` | Annotator · Reviewer | Gán Job `2819` (40 ảnh); Review chéo Job `2816` |

## Công việc

| # | Task & Job CVAT | Loại bài toán | Annotator | Reviewer | Hoàn thành | Ghi chú & Tình trạng Review |
|---|---|---|---|---|---|---|
| 1 | Job `2816` (`W3-Cuboid3d-G7-T1`) | Cuboid 3D (40 ảnh) | Hoàng Bá Đạt | Nguyễn Đức Anh | 🟡 Đã gán 40/40 | Hoàn thành gán nhãn 40/40 ảnh; đang chờ Reviewer hoàn tất kiểm tra & cập nhật trạng thái Review / Lead Accept. |
| 2 | Job `2817` (`W3-Cuboid3d-G7-T1`) | Cuboid 3D (40 ảnh) | Hoàng Thuận Thiên | Hoàng Sỹ Khiêm | 🟡 Đã gán 40/40 | Hoàn thành gán nhãn 40/40 ảnh. Ghi nhận câu hỏi edge case về cách vẽ `truck` và `trailer` ([P-020](../problem-backlog.md#p-020)) — chờ Mentor chốt; đang chờ Reviewer kiểm tra. |
| 3 | Job `2818` (`W3-Cuboid3d-G7-T1`) | Cuboid 3D (40 ảnh) | Hoàng Sỹ Khiêm | Hoàng Bá Đạt | 🟡 Đã gán 40/40 | Hoàn thành gán nhãn 40/40 ảnh; đang chờ Reviewer kiểm tra & cập nhật trạng thái Review / Lead Accept. |
| 4 | Job `2819` (`W3-Cuboid3d-G7-T1`) | Cuboid 3D (40 ảnh) | Nguyễn Đức Anh | Nguyễn Trọng Hùng | 🟡 Đã gán 40/40 | Hoàn thành gán nhãn 40/40 ảnh; đang chờ Reviewer kiểm tra & cập nhật trạng thái Review / Lead Accept. |
| 5 | Job `2820` (`W3-Cuboid3d-G7-T1`) | Cuboid 3D (40 ảnh) | Nguyễn Trọng Hùng | Hoàng Thuận Thiên | 🟡 Đã gán 40/40 | Hoàn thành gán nhãn 40/40 ảnh; đang chờ Reviewer kiểm tra & cập nhật trạng thái Review / Lead Accept. |

*Mức hoàn thành: ✅ xong và đã qua review / nghiệm thu · 🟡 đang làm / chờ review · ⛔ bị chặn / rejected cần sửa · ⬜ chưa bắt đầu*

## Tổng kết cuối tuần 03 (Báo cáo Mentor Duty 29/11/2026)

- **Khối lượng thực hiện:**
  - Task `W3-Cuboid3d-G7-T1`: Đã hoàn thành **200 / 200 ảnh (100% chỉ tiêu gán nhãn)** trên cả 5/5 jobs (`2816`, `2817`, `2818`, `2819`, `2820`), chia đều 40 ảnh/thành viên.
- **Tình trạng Review & Nghiệm thu:**
  - Đã phân công đầy đủ vòng **Reviewer chéo** cho cả 5/5 jobs (không ai tự review job của mình).
  - Hiện tại trên Google Sheet các cột kết quả review (`Review Done`, `Review status`, `Lead accept`) vẫn chưa được cập nhật hoàn tất; nhóm đang tiến hành review chéo và rà soát nốt trước khi chốt `Complete`.
- **Edge case phát sinh cần hỏi Mentor:**
  - **[P-020](../problem-backlog.md#p-020) (Job `2817` — Hoàng Thuận Thiên):** Tình huống xe đầu kéo (`truck`) kéo theo phần thân rơ-moóc (`trailer`): nên tách 2 cuboid (`truck` cho đầu + `trailer` cho thân) hay gộp thành 1 cuboid duy nhất (và nếu gộp 1 cái thì chọn nhãn nào)?

## Vướng mắc & Kế hoạch tiếp theo

1. **Vướng mắc cần xử lý trong buổi Mentor Duty:**
   - Chốt quy chuẩn gán nhãn xe đầu kéo + rơ-moóc ([P-020](../problem-backlog.md#p-020)) để nhóm đồng bộ lại toàn bộ 5 jobs `2816`–`2820` trước khi Lead bấm `Accept`.
   - Đôn đốc các Reviewer chéo hoàn thành kiểm tra, cắm/resolve issue trên CVAT và cập nhật đầy đủ `Review status` + `Lead accept` lên Google Sheet.
2. **Kế hoạch tuần 04:**
   - Hoàn tất nghiệm thu 100% Task `W3-Cuboid3d-G7-T1` sau khi nhận phản hồi từ Mentor.
   - Tiếp nhận task tuần 04 từ Ban tổ chức và phân công đều khối lượng ngay đầu tuần.
