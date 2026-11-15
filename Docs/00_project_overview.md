# Tổng quan Dự án: Hệ thống Giám sát và Phân tích Giao thông Thông minh ứng dụng AI

> **AI Based Intelligent Traffic Monitoring and Analysis System**
>
> Phiên bản tài liệu: 0.1 (giai đoạn thiết kế) | Cập nhật: 13/11/2026 | Trạng thái: Chưa có code

---

## 1. Bài Toán và Động Lực

### 1.1 Bối cảnh giao thông Việt Nam

Giao thông đô thị tại Việt Nam, đặc biệt tại các thành phố lớn như Hà Nội và TP.HCM, đang đối mặt với tình trạng vi phạm luật giao thông phổ biến: vượt đèn đỏ, đi ngược chiều, không đội mũ bảo hiểm, và dừng đỗ sai quy định. Hiện tại, việc giám sát và xử phạt chủ yếu dựa vào lực lượng cảnh sát giao thông trực tiếp tại hiện trường hoặc hệ thống camera thủ công. Điều này dẫn đến:

- **Thiếu hạ tầng giám sát tự động:** Phần lớn hệ thống camera giao thông chỉ ghi hình mà không có khả năng phân tích thông minh tự động.
- **Chi phí nhân lực cao:** Việc theo dõi liên tục nhiều luồng camera đòi hỏi nhiều người giám sát, không hiệu quả.
- **Bằng chứng vi phạm thiếu hệ thống:** Khi phát hiện vi phạm, việc trích xuất bằng chứng (ảnh, clip) thủ công tốn nhiều thời gian và dễ bỏ sót.
- **Thống kê lưu lượng thủ công:** Việc đếm lưu lượng xe theo loại phương tiện, hướng di chuyển phụ thuộc vào con người, dễ sai lệch.

### 1.2 Giải pháp đề xuất

Dự án này xây dựng một hệ thống phần mềm hỗ trợ người giám sát giao thông thông qua:

1. **Phân tích video tự động:** Nhận diện phương tiện, theo dõi quỹ đạo, phân loại loại xe.
2. **Phát hiện sự kiện nghi vi phạm:** Phát hiện các hành vi như vượt đèn đỏ, đi ngược chiều, sai làn.
3. **Tạo hồ sơ sự kiện có bằng chứng:** Tự động lưu ảnh chụp, đoạn clip, metadata cho từng sự kiện.
4. **Luồng duyệt bằng người:** Người giám sát xem xét và xác nhận / bác bỏ từng hồ sơ sự kiện.
5. **Thống kê và báo cáo:** Thống kê lưu lượng, phân bố vi phạm theo thời gian và vị trí.

> **Lưu ý quan trọng:** Hệ thống **KHÔNG** xử phạt tự động. Mọi quyết định xử phạt vẫn do con người thực hiện sau khi xem xét bằng chứng.

---

## 2. Người Dùng Mục Tiêu

### 2.1 Người vận hành (Traffic Operator)

| Thuộc tính | Mô tả |
|---|---|
| **Vai trò** | Nhân viên trung tâm giám sát giao thông |
| **Nhiệm vụ chính** | Xem luồng camera, duyệt hồ sơ sự kiện nghi vi phạm |
| **Trình độ kỹ thuật** | Trung bình – không cần biết về AI/ML |
| **Nhu cầu chính** | Giao diện rõ ràng, hồ sơ sự kiện đầy đủ bằng chứng, duyệt nhanh |
| **Quyền hạn** | Xem camera, duyệt/bác bỏ sự kiện, xem thống kê cơ bản |

**Luồng công việc điển hình:**
1. Mở giao diện web → xem danh sách sự kiện chưa duyệt
2. Click vào sự kiện → xem ảnh, clip, metadata (biển số nếu có, loại vi phạm, thời gian)
3. Xác nhận (Confirmed) hoặc Bác bỏ (Dismissed) với lý do
4. Xem thống kê lưu lượng cuối ca

### 2.2 Quản trị viên (Administrator)

| Thuộc tính | Mô tả |
|---|---|
| **Vai trò** | Người quản lý hệ thống, thường là kỹ thuật viên hoặc trưởng ca |
| **Nhiệm vụ chính** | Cấu hình camera, vùng phân tích, model AI; quản lý tài khoản; xem báo cáo tổng hợp |
| **Trình độ kỹ thuật** | Cao hơn – hiểu khái niệm cơ bản về camera, vùng quan tâm |
| **Nhu cầu chính** | Công cụ cấu hình trực quan (vẽ ROI, vạch đếm, vạch dừng); quản lý model AI; xuất báo cáo |
| **Quyền hạn** | Toàn quyền hệ thống |

**Luồng công việc điển hình:**
1. Thêm camera mới → upload video test hoặc nhập RTSP URL
2. Vẽ ROI, vạch đếm, vạch dừng, vùng đèn tín hiệu trên giao diện
3. Chọn model và cấu hình tham số (ngưỡng confidence, loại vi phạm cần phát hiện)
4. Khởi động run phân tích → theo dõi tiến trình
5. Xuất báo cáo định kỳ (CSV/PDF)

### 2.3 Hội đồng phản biện (Academic Evaluation Board)

| Thuộc tính | Mô tả |
|---|---|
| **Vai trò** | Giảng viên hướng dẫn và hội đồng đánh giá đồ án tốt nghiệp |
| **Nhiệm vụ chính** | Đánh giá tính khả thi, chất lượng thiết kế, kết quả demo |
| **Nhu cầu chính** | Tài liệu rõ ràng, demo trực tiếp, số liệu thực nghiệm minh bạch |
| **Quyền hạn** | Xem toàn bộ tài liệu, tham dự demo |

---

## 3. Phạm Vi Hệ Thống

### 3.1 Đầu vào

| Loại đầu vào | Mô tả | Ghi chú |
|---|---|---|
| Video file (MP4, AVI) | Video ghi sẵn từ camera cố định | Ưu tiên trong M1 |
| RTSP stream | Luồng video trực tiếp từ camera IP | Mục tiêu M2 (FR02) |
| Cấu hình vùng (YAML/JSON) | ROI, vạch đếm, vạch dừng, vùng đèn | Vẽ qua UI hoặc file |
| Metadata camera | camera_id, vị trí, góc camera, fps, độ phân giải | Nhập thủ công hoặc EXIF |

### 3.2 Đầu ra

| Loại đầu ra | Mô tả | FR liên quan |
|---|---|---|
| Hồ sơ sự kiện nghi vi phạm | Ảnh chụp, clip ngắn, metadata đầy đủ | FR08–FR12, FR14 |
| Thống kê lưu lượng | Số lượt xe theo loại, hướng, thời gian | FR06, FR16 |
| Báo cáo | CSV / PDF tổng hợp theo ngày/tuần | FR16 |
| Heatmap mật độ | Bản đồ nhiệt phân bố phương tiện | FR20 |
| Trạng thái duyệt | Lịch sử confirmed/dismissed theo reviewer | FR15 |

### 3.3 Phạm vi triển khai đầu tiên (Milestone 1)

Để đảm bảo tính khả thi trong điều kiện đồ án 1 người:

- **Số lượng camera:** 1 camera cố định
- **Nguồn video:** Video MP4/AVI quay sẵn (không yêu cầu real-time ở M1)
- **Điều kiện:** Ban ngày, thời tiết thuận lợi, góc camera cố định
- **Môi trường:** Máy tính có GPU NVIDIA (cấu hình cụ thể chưa xác định – xem FR21/02_feasibility)
- **Số người dùng:** 1-2 người dùng đồng thời (đủ cho demo đồ án)

### 3.4 Giới hạn rõ ràng (Out of Scope)

> Các tính năng sau **KHÔNG** nằm trong phạm vi đồ án này:

| Nội dung | Lý do loại trừ |
|---|---|
| ❌ Xử phạt tự động | Yêu cầu pháp lý phức tạp, ngoài phạm vi kỹ thuật đồ án |
| ❌ Tracking xuyên camera (multi-camera re-ID) | Độ phức tạp rất cao, cần dataset chuyên biệt |
| ❌ Cảnh báo quá tốc độ chính thức | Homography và calibration camera cần độ chính xác cao; chỉ ước lượng demo trong E10 |
| ❌ Nhận diện khuôn mặt | Vấn đề pháp lý và đạo đức (privacy), không liên quan đến bài toán vi phạm xe |
| ❌ Xử lý ban đêm/mưa/sương mù | Ngoài phạm vi điều kiện demo ban đầu; có thể mở rộng sau |
| ❌ Tích hợp hệ thống cơ sở dữ liệu dân cư | Không có quyền truy cập, ngoài phạm vi đồ án |
| ❌ Mobile app | Chỉ web UI trong phạm vi đồ án |

---

## 4. Tiêu Chí Thành Công

### 4.1 Tiêu chí kỹ thuật theo Milestone

| Milestone | Tuần | Tiêu chí thành công |
|---|---|---|
| **M1** | 1–8 | FR01–FR09 chạy được trên video test, pipeline E → detection → tracking → counting → event detection hoạt động end-to-end |
| **M2** | 9–16 | FR10–FR17 hoạt động; FR02 (RTSP); giao diện duyệt hoàn chỉnh; API ổn định |
| **M3** | 17–24 | FR18–FR22 hoàn thành; tối ưu hiệu năng; báo cáo; demo đủ điều kiện bảo vệ |

### 4.2 Tiêu chí học thuật

- Có tài liệu thiết kế đầy đủ theo cấu trúc quy định
- Có ít nhất 3 thí nghiệm (E01, E02, E03/E04) với số liệu thực tế
- Demo trực tiếp được trên video thực
- Phân tích ưu/nhược điểm trung thực

---

## 5. Bảng Tóm Tắt 22 Yêu Cầu Chức Năng

| Mã | Tên ngắn | Mô tả tóm tắt | Milestone |
|---|---|---|---|
| **FR01** | Nhập video/metadata | Upload MP4/AVI + metadata camera | M1 |
| **FR02** | RTSP stream | Kết nối luồng video RTSP trực tiếp | M2 |
| **FR03** | Cấu hình ROI/vạch/làn/đèn | Vẽ vùng quan tâm, vạch đếm, vạch dừng, vùng đèn tín hiệu | M1 |
| **FR04** | Phát hiện phương tiện | Detection xe máy, ô tô, xe buýt, xe tải, người đi bộ | M1 |
| **FR05** | Tracking/quỹ đạo | Theo dõi từng phương tiện qua nhiều frame | M1 |
| **FR06** | Đếm lượt | Đếm phương tiện qua vạch theo hướng và loại | M1 |
| **FR07** | Nhận diện đèn tín hiệu | Nhận diện trạng thái đỏ/vàng/xanh/unknown | M1 |
| **FR08** | Phát hiện vượt đèn đỏ | Phát hiện phương tiện qua vạch khi đèn đỏ | M1 |
| **FR09** | Phát hiện ngược chiều | Phát hiện phương tiện đi ngược chiều quy định | M1 |
| **FR10** | Phát hiện sai làn | Phát hiện phương tiện đi sai làn đường | M2 |
| **FR11** | Mũ bảo hiểm/liên kết người-xe | Nhận diện mũ bảo hiểm, liên kết người lái với xe máy | M2 |
| **FR12** | OCR biển số | Nhận dạng ký tự biển số xe Việt Nam | M2 |
| **FR13** | Passage/chống trùng | Ghi nhận passage, chống tạo hồ sơ trùng lặp | M2 |
| **FR14** | Evidence/clip | Tự động cắt và lưu ảnh+clip bằng chứng vi phạm | M1–M2 |
| **FR15** | Duyệt cảnh báo | Giao diện xem xét và duyệt/bác bỏ sự kiện | M2 |
| **FR16** | Thống kê/xuất báo cáo | Thống kê lưu lượng, biểu đồ, xuất CSV/PDF | M2–M3 |
| **FR17** | Tài khoản/phân quyền | Quản lý tài khoản, phân quyền operator/admin | M2 |
| **FR18** | Model/run management | Quản lý model AI, cấu hình run, lịch sử run | M2–M3 |
| **FR19** | Geometry/ước lượng tốc độ | Homography, ước lượng vận tốc phương tiện (demo) | M3 |
| **FR20** | Heatmap mật độ | Bản đồ nhiệt phân bố phương tiện theo thời gian | M3 |
| **FR21** | Runtime/container | Đóng gói Docker, hỗ trợ CPU và GPU | M3 |
| **FR22** | WebRTC streaming | Stream video phân tích thời gian thực qua WebRTC | M3 |

---

## 6. Roadmap Tổng Quan (24 Tuần)

```
Tuần:  1   2   3   4   5   6   7   8 | 9  10  11  12  13  14  15  16 | 17  18  19  20  21  22  23  24
       |←────────── Milestone 1 ──────────→|←────── Milestone 2 ───────→|←────── Milestone 3 ──────→|

M1 (Tuần 1-8): Foundation & Core Detection
  - Tài liệu thiết kế (tuần 1-2)
  - Môi trường dev, cấu trúc project (tuần 2-3)
  - E01: Detection benchmark (tuần 3-4)
  - E02: Tracking benchmark (tuần 4-5)
  - FR01, FR03, FR04, FR05, FR06 (tuần 3-6)
  - E03: Event detection (FR07, FR08, FR09) (tuần 6-7)
  - FR14 evidence cơ bản (tuần 7-8)
  - Demo M1 (tuần 8)

M2 (Tuần 9-16): Extended Features & UI
  - FR10 sai làn, FR11 mũ bảo hiểm (tuần 9-11)
  - E06: OCR biển số (FR12) (tuần 10-12)
  - FR13 passage/chống trùng, FR15 giao diện duyệt (tuần 11-13)
  - FR02 RTSP, FR16 thống kê, FR17 tài khoản (tuần 13-15)
  - FR18 model management (tuần 14-16)
  - Demo M2 (tuần 16)

M3 (Tuần 17-24): Optimization & Polish
  - E10: Homography/tốc độ (FR19) (tuần 17-19)
  - FR20 heatmap (tuần 18-20)
  - E08/E11: Tối ưu hiệu năng, TensorRT (tuần 19-21)
  - FR21 Docker packaging (tuần 20-22)
  - FR22 WebRTC (tuần 21-23)
  - Báo cáo đồ án, chuẩn bị bảo vệ (tuần 22-24)
  - Demo cuối (tuần 24)
```

---

## 7. Kiến Trúc Tổng Quan (Dự Kiến)

> Đây là kiến trúc dự kiến ở giai đoạn thiết kế, chưa có code. Chi tiết tại `docs/10_system_architecture.md` (do agent khác tạo).

```
┌─────────────────────────────────────────────────────────────┐
│                        Web UI (Browser)                      │
│           Camera config | Review | Analytics                 │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP REST / WebSocket
┌──────────────────────────▼──────────────────────────────────┐
│                    API Server (FastAPI*)                      │
│    Runs API | Events API | Analytics API | Config API        │
└──────┬─────────────────────────────────┬────────────────────┘
       │ Message Queue*                  │ SQL
┌──────▼──────────┐             ┌────────▼────────┐
│ Processing      │             │  PostgreSQL*     │
│ Worker          │             │  (metadata,      │
│ (Pipeline)      │             │   events, users) │
│  - Detection    │             └─────────────────┘
│  - Tracking     │
│  - Event Rules  │             ┌─────────────────┐
│  - Evidence Gen │             │  File Storage   │
└──────┬──────────┘             │  (video clips,  │
       │                        │   evidence imgs) │
┌──────▼──────────┐             └─────────────────┘
│  Model Layer    │
│  (YOLO* +       │
│   Tracker* +    │
│   OCR*)         │
└─────────────────┘

* Dấu (*) = chưa chốt công nghệ cụ thể, xem ADR trong docs/16_architecture_decision_records.md
```

---

## 8. Liên Kết Tài Liệu

| File | Nội dung |
|---|---|
| [01_requirements.md](01_requirements.md) | Chi tiết 22 FR + NFR |
| [02_feasibility_study.md](02_feasibility_study.md) | Phân tích khả thi kỹ thuật/dữ liệu/phần cứng |
| [03_research_and_references.md](03_research_and_references.md) | Tài liệu tham khảo, thư viện đề xuất |
| [16_architecture_decision_records.md](16_architecture_decision_records.md) | ADR – các quyết định kiến trúc |
| [17_project_readiness_checklist.md](17_project_readiness_checklist.md) | Checklist sẵn sàng dự án |

---

*Tài liệu này thuộc giai đoạn Prompt 01 – thiết kế tài liệu nền tảng. Trạng thái: Chưa có code.*
