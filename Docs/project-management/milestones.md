# Phân kỳ Cột mốc Dự án (Project Milestones)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **Cập nhật:** 13/11/2026  

---

## 1. Lộ trình Chuẩn 24 Tuần

### Milestone 1 (M1: Tuần 1–8) — Nền tảng và Luồng Xử lý Cốt lõi
- **Trọng tâm:** Ingest video, phát hiện, theo dõi, đếm lượt xe qua vạch, phát hiện vượt đèn đỏ và đi ngược chiều, lưu bằng chứng và cung cấp API tối thiểu.
- **Danh sách Issue thuộc M1:** `AIT-001`, `AIT-002`, `AIT-003`, `AIT-004`, `AIT-005`, `AIT-006`, `AIT-007`, `AIT-008`, `AIT-009`.
- **Thực nghiệm liên quan:** Baseline E01, E02; nghiên cứu cốt lõi E03, E04 quy mô nhỏ.
- **Tiêu chuẩn kiểm thử:** T01–T09, T12, T17, T18, T22.

### Milestone 2 (M2: Tuần 9–16) — Nghiệp vụ Mở rộng, Giao diện và Luồng Trực tiếp
- **Trọng tâm:** Mũ bảo hiểm, OCR biển số, vi phạm sai làn, kết nối camera RTSP, giao diện duyệt vi phạm, bản đồ nhiệt Heatmap.
- **Danh sách Issue thuộc M2:** `AIT-010`, `AIT-011`, `AIT-012`, `AIT-013`, `AIT-014`, `AIT-016`.
- **Thực nghiệm liên quan:** E05, E06, E07, E09.
- **Tiêu chuẩn kiểm thử:** T10, T11, T13, T14, T19, T23, T24.

### Milestone 3 (M3: Tuần 17–24) — Hình học Tốc độ, Tối ưu hóa và Đóng gói Hoàn thiện
- **Trọng tâm:** Homography ước lượng tốc độ, tối ưu TensorRT, WebRTC streaming, đóng gói Docker Compose, hoàn thiện 12 thí nghiệm và khóa luận.
- **Danh sách Issue thuộc M3:** `AIT-015`, `AIT-017`, `AIT-018`.
- **Thực nghiệm liên quan:** E08, E10, E11, E12.
- **Tiêu chuẩn kiểm thử:** T15, T16, T20, T21.

---

## 2. Kế hoạch Ưu tiên Rút gọn 12 Tuần (1-Person Fast-Track Plan)

Khi thời hạn bảo vệ thực tế bị cố định trong 12 tuần:
- **Tuần 1–4:** Hoàn thiện 100% Milestone 1 (AIT-001 đến AIT-009).
- **Tuần 5–8:** Tích hợp RTSP cơ bản (AIT-014) và giao diện kiểm duyệt web tối thiểu (FR15).
- **Tuần 9–10:** Thực hiện hai thí nghiệm nghiên cứu cốt lõi E03 (Xác nhận theo dòng thời gian) và E04 (Chống trùng lặp theo lượt xe).
- **Tuần 11–12:** Đóng gói Docker Compose chạy trên CPU, hoàn thiện báo cáo và slide thuyết trình đồ án tốt nghiệp.
- **Các issue bảo lưu backlog:** Mũ bảo hiểm nâng cao (AIT-011), OCR biển số phức tạp (AIT-012), Homography tốc độ (AIT-015), TensorRT INT8 (AIT-017) được giữ lại với trạng thái nghiên cứu mở rộng trong báo cáo.

