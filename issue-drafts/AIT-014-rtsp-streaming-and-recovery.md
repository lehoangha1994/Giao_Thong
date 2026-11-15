# AIT-014 [STREAMING] Kết nối Luồng RTSP Trực tiếp với Cơ chế Tự Phục hồi và Epoch Mới

- **Type:** feature
- **Area:** source
- **Priority:** P1
- **Milestone:** M2 (Tuần 15–16)
- **Traceability:** FR02; E09; T19, T21
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/04_system_architecture.md`; `docs/15_troubleshooting_and_operations.md`.

## 1. Bối cảnh và Mục tiêu (Thí nghiệm E09)
Tiếp nhận luồng video camera IP thời gian thực qua giao thức RTSP. Xử lý hiện tượng gián đoạn mạng, tự động kết nối lại (Auto-Reconnect) và khởi tạo `stream_epoch` mới để đảm bảo tính an toàn của trạng thái theo dõi.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Tiếp nhận luồng RTSP H.264/H.265 ổn định từ camera mạng.
- [ ] **T19:** Khi luồng bị ngắt kết nối (mô phỏng mất mạng 5 giây) $\rightarrow$ Hệ thống tự động thử lại theo cơ chế Exponential Backoff; khi phục hồi thành công, tăng `stream_epoch += 1` và reset bộ đệm tracking, ngăn chặn việc nối nhầm quỹ đạo qua khoảng thời gian mất dữ liệu.
- [ ] **T21:** Bộ đệm backpressure hoạt động an toàn, tự động bỏ các khung hình quá cũ khi mạng chậm mà không gây tràn bộ nhớ RAM.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-001, AIT-003.
- **Blocks:** Không có.
- **Ước lượng:** 2 ngày công.

