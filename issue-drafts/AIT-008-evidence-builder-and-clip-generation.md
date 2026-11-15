# AIT-008 [EVIDENCE] Đóng gói Hồ sơ Bằng chứng: Ảnh Chú thích, Crop và Clip Ngữ cảnh

- **Type:** feature
- **Area:** evidence
- **Priority:** P0
- **Milestone:** M1 (Tuần 7–8)
- **Traceability:** FR14; T12, T17, T22
- **Nguồn:** Đề cương v3.1 Mục 3.1; `docs/04_system_architecture.md`; `docs/14_security_privacy_and_responsible_ai.md`.

## 1. Bối cảnh và Mục tiêu
Khi một sự kiện vi phạm được xác nhận, hệ thống tự động trích xuất các khung hình từ `RingFrameBuffer` để tạo:
1. Ảnh toàn cảnh chú thích bounding box phương tiện và thông tin vi phạm.
2. Ảnh cắt cận cảnh (crop) phương tiện và biển số.
3. Đoạn video clip 7 giây (3s trước crossing, 4s sau crossing).

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Các tệp bằng chứng được lưu an toàn trong `storage/runs/{run_id}/evidence/`; chống Path Traversal.
- [ ] **T17:** Xử lý ngoại lệ `FrameBufferExpiredError` an toàn khi khung hình cũ đã bị xoay vòng xóa khỏi bộ đệm; chuyển `evidence_status = FAILED`, không gây crash hệ thống.
- [ ] **T22:** Xử lý lỗi đầy ổ đĩa hoặc lỗi ghi file an toàn; bản ghi sự kiện trong DB vẫn được bảo toàn.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-005, AIT-006, AIT-007.
- **Blocks:** AIT-009.
- **Ước lượng:** 1.5 ngày công.

