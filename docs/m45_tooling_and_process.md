# M45 — Tooling & Process Guide

**Dự án:** LiDAR Point Density & Annotation Difficulty Analyzer  
**Mục đích file này:** Hướng dẫn onboarding bộ công cụ, quy tắc vận hành nhóm và cơ chế phối hợp giữa Dev và Non-dev. Đọc 1 lần lúc khởi động, không cần cập nhật thường xuyên.  
**Xem task chi tiết tại:** `m45_wbs_sprint_plan.md`

---

## 1. Bộ Công cụ — Single Source of Truth

Nguyên tắc: **mỗi công cụ có đúng 1 vai trò**, không nhập liệu 2 lần giữa các nền tảng.

| Công cụ | Vai trò duy nhất | Ai dùng chính |
| :--- | :--- | :--- |
| **GitHub Projects** | Quản lý thực thi: toàn bộ task chi tiết (Issues), trạng thái Kanban, link PR/commit, blocker | Cả team (2 Dev dùng full Git/PR; 3 Non-dev thao tác Issue trên web UI) |
| **Google Sheets** | Quản lý tổng quan & KPI: Milestone lớn, Scorecard, Decision Log | PM Ops cập nhật; cả team xem để minh bạch đóng góp |
| **Zalo** | Điều phối nhanh: nhắc deadline, check-in ngắn, thông báo khẩn | Cả team (tỷ lệ đọc 100%) |
| **Google Meet** | Họp đồng bộ tuần + pair-debug khi cần share màn hình | Cả team, 1 buổi/tuần |

> Discord **không dùng** — overhead không cần thiết với nhóm 5 người dùng Zalo là chính.

---

## 2. Cấu trúc Chi tiết Từng Công cụ

### 2.1. GitHub Projects — Kanban 5 Cột

**Cột:** `Backlog` → `Ready (Tuần này)` → `In Progress` → `In Review` → `Done`

**Labels tối thiểu:**

| Label | Màu | Dùng khi nào |
| :--- | :--- | :--- |
| `area:dev` | Xanh dương | Task cần viết code Python |
| `area:data` | Xanh lá | Task xử lý/kiểm thử dữ liệu |
| `area:docs` | Tím | Task tài liệu, slide, biểu đồ |
| `blocked` | Đỏ | Task đang bị chặn bởi task khác |
| `good-for-non-dev` | Xanh nhạt | Task không cần Git CLI, Non-dev làm được |

**Quy tắc cho 2 Dev:**
- Làm việc trên nhánh `feat/<mã-task>` (ví dụ: `feat/t1-4-scoring`)
- PR ghi `Closes #<số-issue>` → merge xong thẻ tự nhảy sang Done
- Dev 1 và Dev 2 review chéo PR cho nhau trước khi merge vào `main`
- `main` luôn ở trạng thái chạy được — không push thẳng lên main

**Quy tắc cho 3 Non-dev:**
- Không cần dùng Git CLI — chỉ vào Issue được gắn tên mình trên web
- Làm xong: dán link Drive/file vào comment của Issue và tag PM Ops
- PM Ops kéo thẻ sang `In Review` → `Done` sau khi kiểm tra

### 2.2. Google Sheets — 3 Tab (không hơn)

**Tab 1 — `Milestones`**

Chỉ quản lý ở tầng deliverable lớn (15–20 dòng), không copy chi tiết từ GitHub Issues:

| Cột | Nội dung |
| :--- | :--- |
| ID | M1, M2... |
| Tuần | Sprint 1 / 2 / 3 |
| Đầu ra lớn | Tên deliverable |
| DRI | 1 tên duy nhất chịu trách nhiệm |
| Link Issue | Link GitHub Issue tương ứng |
| Hạn | Ngày cụ thể |
| Trạng thái | Todo / In Progress / Done / Blocked |
| PM Duyệt | Pass / Fail |

**Tab 2 — `Member_Scorecard`**

Tự động tính bằng COUNTIFS, 3 chỉ số:
- Tỷ lệ hoàn thành đúng hạn (%)
- Tỷ lệ đạt nghiệm thu ngay lần đầu, không phải sửa lại (%)
- Tỷ lệ tham gia check-in đầy đủ (%)

Đây là cơ sở duy nhất để đánh giá mức độ đóng góp cuối kỳ.

**Tab 3 — `Decision_Log`**

Ghi mọi quyết định kỹ thuật đã chốt. Chống tình trạng đổi ý giữa chừng hoặc cãi "hồi đó có thống nhất đâu":

| Ngày | Nội dung chốt | Lý do | Người chốt |
| :--- | :--- | :--- | :--- |
| 30/11 | Dùng Streamlit + Plotly cho demo app | Rerun có learning curve dốc, không phù hợp timeline 3 tuần | Dev 1 |
| 30/11 | Bỏ Discord, dùng Zalo + GitHub Issues + Google Meet | Nhóm 5 người, overhead không cần thiết | Cả team |
| ... | ... | ... | ... |

> Risk Register **không có tab riêng** — quản lý bằng label `blocked` trên GitHub Issues để tránh nhập liệu 2 lần.

### 2.3. Zalo — Nhóm Chính

- **Ghim cố định 1 tin nhắn** chứa 3 link: Google Sheets, GitHub Project, Google Meet link dự phòng
- Mọi đầu việc mới giao đều tạo qua tính năng **Giao việc / Nhắc hẹn** để tự nhắc trước deadline
- Thảo luận kỹ thuật dài → chuyển sang comment trong GitHub Issue để giữ lịch sử

---

## 3. Cơ cấu Nhân sự & Vai trò

| Vai trò | Trách nhiệm chính |
| :--- | :--- |
| **Dev 1 — Tech Lead** | Kiến trúc hệ thống, code lõi kỹ thuật (extract, scoring, multisweep, eval), review PR của Dev 2, dùng AI agent cho code + research |
| **Dev 2 — Core Dev** | Module độc lập (Colab notebook, UI Streamlit scaffold, eval_corr), review chéo cho Dev 1, dùng AI agent cho code + research |
| **PM Ops** | Nhắc deadline Zalo, cập nhật Sheets Milestones, tổ chức họp tuần, kéo thẻ Kanban, không làm kỹ thuật |
| **QA / Data** | Chấm 60 mẫu kiểm chứng (T1.6), bấm giờ vẽ cuboid (T2.4), kiểm thử output Dev |
| **Docs / Visual** | Vẽ biểu đồ từ CSV (T2.5), thiết kế slide (T3.3), quay video demo (T3.4), viết tài liệu |

**Nguyên tắc 1 DRI:** Không bao giờ ghi 2–3 tên cùng chịu trách nhiệm cho 1 đầu việc. Có thể làm chung nhưng luôn có 1 người duy nhất đứng tên DRI chịu trách nhiệm về tiến độ và chất lượng.

---

## 4. Handoff Checklist — Dev → Non-dev

Trước mỗi lần Dev bàn giao output cho Non-dev sử dụng tiếp, bắt buộc đủ 3 điều kiện:

- [ ] Chạy thử thông suốt 1 lượt trên máy Dev trước khi giao
- [ ] Có hướng dẫn tối đa 5 bước (ghi trong comment Issue hoặc README ngắn trong thư mục liên quan)
- [ ] Chỉ rõ: nộp kết quả ở đâu, tên file định dạng gì

**Áp dụng cụ thể cho:**

| Thời điểm | Dev giao | Non-dev nhận | Task tiếp theo |
| :--- | :--- | :--- | :--- |
| Sau T1.4 (04/12) | 60 ảnh kiểm chứng + hướng dẫn chấm | QA / Data | T1.6 |
| Sau T2.1 (08/12) | multisweep tool + hướng dẫn 5 bước | QA / Data | T2.4 |
| Sau T2.3 (10/12) | `correlation_metrics.csv` + density CSVs | Docs / Visual | T2.5 |

---

## 5. Nhịp Vận hành & Kỷ luật Nhóm

### 5.1. Check-in Bất đồng bộ (Async)

**Lịch cố định:** 21:00 Thứ 2 – Thứ 4 – Thứ 6 trên Zalo

Mỗi người gửi đúng 3 dòng:
```
[CHECK-IN - DD/MM] - Tên:
1. Đã xong: [Mã Issue] + [Link/Ảnh bằng chứng]
2. Đang vướng: [Ghi rõ hoặc "Không"]
3. 48h tới: [Issue sẽ hoàn thành]
```

> **Quy tắc:** Không có link hoặc ảnh đính kèm = chưa tính hoàn thành.

### 5.2. Họp Đồng bộ Tuần

**Lịch:** 1 buổi/tuần, 20–30 phút trên Google Meet  
**Cách chạy:** Mở thẳng GitHub Projects + Sheets, rà từng thẻ `In Progress` và `blocked`, chốt việc tuần tới. Không đọc lại những gì đã nhắn trên Zalo.

### 5.3. Quy tắc "Báo kẹt sau 2 giờ"

Kẹt quá 2 giờ tự xử lý chưa ra → báo ngay Zalo hoặc comment vào GitHub Issue.

- **Dev:** Hỏi AI agent trước 30 phút. Nếu vẫn không ra → báo nhóm ngay.
- **Non-dev:** Báo PM Ops ngay khi nhận tool/data mà không chạy được.

Hỏi sớm không bao giờ bị trừ điểm. Giấu lỗi làm trễ hạn mới bị ghi vào Scorecard.

### 5.4. Xử lý Vi phạm — Đèn Giao thông (SLA 24h)

| Mức | Dấu hiệu | Hành động |
| :--- | :--- | :--- |
| 🟢 Xanh | Đúng hạn, đủ bằng chứng | Không cần làm gì |
| 🟡 Vàng | Trễ 24h hoặc gắn cờ Blocked mà không báo | PM Ops nhắn 1-1 gỡ vướng ngay; cắt nhỏ task nếu bị quá tải |
| 🔴 Đỏ | Trễ >48h không báo / Bỏ 2 buổi check-in liên tiếp | Ghi vào Member_Scorecard, thu hồi task, kích hoạt fallback ngay |

---

## 6. Gate Review — Chốt Cuối Mỗi Sprint

| Thời điểm | Việc cần chốt | Người chốt |
| :--- | :--- | :--- |
| **06/12 (CN) — Cuối Sprint 1** | Công thức Pilot, ngưỡng Tier Xanh/Vàng/Đỏ → ghi Decision_Log, không sửa lại sau | Dev 1 + cả team xác nhận |
| **13/12 (CN) — Cuối Sprint 2** | Đóng băng toàn bộ số liệu thực nghiệm → không chạy lại experiment sau mốc này | Dev 1 + PM Ops |
| **20/12 (CN) — Cuối Sprint 3** | Repo sạch, README đủ để tái lập được, toàn bộ link nộp sẵn sàng | Cả team |

**Tiêu chuẩn Gate:** PM Ops mở GitHub Projects, filter theo Sprint tương ứng, xác nhận 100% thẻ ở cột `Done` trước khi tuyên bố sprint xong.

---

## 7. Mẫu Tin nhắn Nhanh

### Giao việc chống trì hoãn
```
@Tên — Giao việc #[Số Issue]
- Việc: Mở [file/link], hoàn thành [cụ thể: số dòng, cột nào, bao nhiêu mẫu]
- Ước tính: ~[X] phút
- Deadline: 21:00 ngày DD/MM
- Nộp: Dán link vào comment Issue #[số] và tag @PM_Ops
```

### Báo kẹt
```
🔴 KẸT — [Tên] — Issue #[số]
- Đang làm: [mô tả ngắn]
- Vướng ở: [lỗi cụ thể / câu hỏi cụ thể]
- Đã thử: [liệt kê 1-2 cách đã thử]
- Cần: [hỏi ai / cần gì để tiếp tục]
```

### Check-in async
```
[CHECK-IN - DD/MM] - Tên:
1. Đã xong: [Mã Issue] + [Link/Ảnh bằng chứng]
2. Đang vướng: [Ghi rõ hoặc "Không"]
3. 48h tới: [Issue sẽ hoàn thành]
```
