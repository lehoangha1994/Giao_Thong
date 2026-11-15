# AIT-018 [DEPLOY] Đóng gói Hệ thống Đa Dịch vụ qua Docker Compose và Streaming WebRTC

- **Type:** deployment / research
- **Area:** deployment
- **Priority:** P2
- **Milestone:** M3 (Tuần 21–22)
- **Traceability:** FR21, FR22; E12; T20
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/04_system_architecture.md`; `docs/12_deployment_and_mlops.md`.

## 1. Bối cảnh và Mục tiêu (Thí nghiệm E12)
Đóng gói toàn bộ các dịch vụ (PostgreSQL, Backend API, Pipeline Worker, MediaMTX) vào Docker Compose hỗ trợ cả chế độ CPU và GPU. Tích hợp giải pháp truyền hình ảnh WebRTC độ trễ thấp và đồng bộ lớp phủ bounding box AI trên trình duyệt.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Khởi chạy thành công toàn bộ hệ thống bằng một lệnh duy nhất: `docker compose -f deploy/docker-compose.cpu.yml up -d`.
- [ ] Dịch vụ PostgreSQL và API có cơ chế kiểm tra sức khỏe `healthcheck` tự động phục hồi.
- [ ] **T20:** Kiểm thử đồng bộ lớp phủ: Trình duyệt chỉ hiển thị lớp phủ bounding box lên khung hình có đúng timestamp tương ứng, độ lệch đồng bộ $<100\text{ ms}$.
- [ ] Đo lường độ trễ Glass-to-Glass và tải hệ thống tại thí nghiệm E12.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-009, AIT-014, AIT-017.
- **Blocks:** Không có.
- **Ước lượng:** 2 ngày công.

