# Sổ tay Vận hành và Xử lý Sự cố (Troubleshooting & Operations Guide)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Cấu trúc chuẩn:** Mỗi sự cố được mô tả theo 4 bước chuẩn hóa: Triệu chứng $\rightarrow$ Nguyên nhân & Cách kiểm tra $\rightarrow$ Quy trình xử lý $\rightarrow$ Cách thức xác minh.

---

## 1. Phân định Lỗi Dự kiến (Known Constraints) và Lỗi Vận hành Thực tế

- **Giới hạn Kỹ thuật Dự kiến (Known Constraints):**
  - Mưa to bão lớn hoặc sương mù dày đặc làm giảm chất lượng hình ảnh, dẫn đến việc mô hình phát hiện bỏ sót phương tiện. Trong điều kiện này, hệ thống sẽ tự động gán cờ cảnh báo `LOW_VISIBILITY_DEGRADED` thay vì coi đây là lỗi phần mềm.
  - Ban đêm trên các tuyến đường không có đèn chiếu sáng công cộng: Bounding box xe máy và người bị suy giảm độ tin cậy. Phạm vi công bố chỉ áp dụng cho điều kiện có đủ ánh sáng.
- **Sự cố Vận hành Thực tế (Operational Incidents):** Các lỗi phần cứng, lỗi kết nối mạng, tràn bộ nhớ hoặc xung đột dịch vụ được xử lý theo danh mục dưới đây.

---

## 2. Danh mục Xử lý Sự cố Kỹ thuật Phổ biến

### 2.1 Sự cố 01: Không Thể Kết Nối Cơ Sở Dữ Liệu PostgreSQL
- **Triệu chứng:** Khi khởi động backend API hoặc chạy lệnh migration Alembic, màn hình xuất hiện thông báo lỗi: `OperationalError: could not connect to server: Connection refused`.
- **Nguyên nhân & Cách kiểm tra:**
  - Dịch vụ PostgreSQL chưa được khởi động hoặc cấu hình tường lửa chặn cổng 5432.
  - Chuỗi kết nối `DATABASE_URL` trong tệp `.env` bị sai thông tin tài khoản, mật khẩu hoặc cổng kết nối.
  - Kiểm tra bằng lệnh: `docker ps` (nếu chạy Docker) hoặc kiểm tra trạng thái dịch vụ trong Windows Services.
- **Quy trình xử lý:**
  1. Khởi động lại dịch vụ PostgreSQL:
     ```bash
     docker compose up -d postgres
     # Hoặc trên Windows: Start-Service postgresql-x64-16
     ```
  2. Kiểm tra lại thông số trong `.env`: Đảm bảo `traffic_user` và `traffic_secure_pass` khớp với cấu hình cơ sở dữ liệu.
- **Xác minh:** Chạy lệnh `pg_isready -h localhost -p 5432` hoặc khởi chạy lại API server để xác nhận trạng thái thành công.

---

### 2.2 Sự cố 02: Pipeline Bị Tràn Bộ Đệm hoặc Rò rỉ Bộ nhớ RAM (Memory Leak)
- **Triệu chứng:** Pipeline xử lý video hoạt động bình thường trong vài phút đầu, sau đó tốc độ khung hình (FPS) giảm đột ngột và tiến trình bị hệ điều hành tắt ép buộc (Out of Memory - OOM Killed).
- **Nguyên nhân & Cách kiểm tra:**
  - Bộ đệm khung hình `RingBuffer` không giới hạn dung lượng lưu trữ tối đa (`max_size`), khiến các khung hình thô chưa kịp xử lý tích tụ liên tục trong bộ nhớ RAM.
  - Bật tính năng lưu ảnh chụp bằng chứng nhưng không giải phóng mảng bộ nhớ NumPy (`cv2.Mat`) sau khi ghi tệp.
  - Kiểm tra mức tiêu thụ RAM thông qua Task Manager trên Windows hoặc lệnh `htop` trên Linux.
- **Quy trình xử lý:**
  1. Cấu hình lại biến `FRAME_BUFFER_SIZE` trong `.env` xuống mức an toàn (khuyến nghị 60–120 khung hình).
  2. Đảm bảo trong mã nguồn, các khung hình đã đọc được dọn dẹp khỏi hàng đợi ngay khi đã được tiêu thụ bởi module Perception và Tracking.
- **Xác minh:** Chạy kiểm thử tải `tests/integration/test_pipeline_flow.py` liên tục với video dài 10 phút và theo dõi đồ thị bộ nhớ RAM duy trì ổn định dưới 4 GB.

---

### 2.3 Sự cố 03: Mất Kết nối Luồng Camera Trực tiếp RTSP (T19)
- **Triệu chứng:** Luồng phân tích camera bị dừng đột ngột, không có khung hình mới được nạp vào hệ thống, log xuất hiện thông báo: `RTSP Stream disconnected: read frame failed`.
- **Nguyên nhân & Cách kiểm tra:**
  - Kết nối mạng giữa camera IP và máy chủ bị gián đoạn, camera khởi động lại hoặc thay đổi địa chỉ IP DHCP.
  - Kiểm tra bằng lệnh ping hoặc mở luồng bằng trình xem VLC: `vlc rtsp://<camera_ip>:554/stream1`.
- **Quy trình xử lý:**
  1. Module `RTSPStreamReader` được cấu hình tự động kích hoạt chế độ phục hồi (Auto-Reconnect) với thuật toán Exponential Backoff (thử lại sau 1s, 2s, 4s, tối đa 30s).
  2. Khi kết nối lại thành công, hệ thống tự động tăng `stream_epoch` lên 1 đơn vị, xóa sạch trạng thái các track đang dở dang để ngăn chặn việc nối nhầm quỹ đạo qua khoảng thời gian mất dữ liệu.
- **Xác minh:** Ngắt kết nối cáp mạng trong 5 giây sau đó cắm lại; xác nhận trên giao diện API phiên chạy chuyển sang `stream_epoch = 2` và tiếp tục đếm xe chính xác.

---

### 2.4 Sự cố 04: Bộ Đếm Không Tăng Dù Phương Tiện Đã Cắt Qua Vạch Dừng
- **Triệu chứng:** Quan sát video thấy xe máy và ô tô di chuyển qua ngã tư liên tục nhưng chỉ số `passages_counted` trong API vẫn bằng 0.
- **Nguyên nhân & Cách kiểm tra:**
  - Tọa độ đoạn vạch dừng (`stop_line`) trong cấu hình camera bị khai báo sai (ví dụ: vạch nằm ngoài vùng chuyển động của xe).
  - Hướng di chuyển quy định (`inbound` / `outbound`) bị ngược so với hướng di chuyển thực tế của phương tiện.
  - Điểm đại diện của phương tiện dùng để xét cắt vạch bị cấu hình sai (ví dụ dùng tâm box thay vì điểm đáy tiếp xúc mặt đường).
- **Quy trình xử lý:**
  1. Mở tệp cấu hình camera tương ứng trong `configs/camera_templates/`.
  2. Kiểm tra lại tọa độ hai đầu mút của đoạn vạch $[(x_1, y_1), (x_2, y_2)]$; đảm bảo đoạn vạch cắt ngang luồng di chuyển.
  3. Đảm bảo điểm đại diện tính toán giao cắt là điểm chính giữa đáy hộp bao (`bottom_center_point = (cx, y_bottom)`).
- **Xác minh:** Chạy bộ kiểm thử đơn vị `test_line_crossing.py` với tọa độ vạch đã chỉnh sửa để xác nhận giao cắt thành công.

---

## 3. Quy trình Báo cáo và Ghi nhận Nhật ký Lỗi (Incident Logging)

Mỗi lỗi phát sinh trong quá trình vận hành phải được ghi lại với đầy đủ ngữ cảnh trong nhật ký hệ thống:
```json
{
  "timestamp": "2026-11-13T08:30:15.120Z",
  "level": "ERROR",
  "service": "pipeline_worker",
  "run_id": "RUN_20261113_0800_001",
  "camera_id": "CAM_01",
  "stream_epoch": 1,
  "frame_sequence": 4520,
  "error_type": "EVIDENCE_STORAGE_FULL",
  "message": "Không thể ghi tệp clip vi phạm do dung lượng phân vùng ổ đĩa đã đạt 98%",
  "stack_trace": "Traceback (most recent call last): ..."
}
```

