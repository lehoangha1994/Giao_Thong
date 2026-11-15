# AIT-018 [DEPLOY] Đóng gói Hệ thống Đa Dịch vụ qua Docker Compose và Streaming WebRTC

- **Type:** deployment
- **Area:** streaming
- **Priority:** P2
- **Milestone:** M3
- **Traceability:** FR21, FR22; E12; T20
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E12); Docs/12_deployment_and_mlops.md; Docs/04_system_architecture.md

---

## 1. Context
Để phục vụ nghiệm thu đồ án tốt nghiệp và triển khai thực địa, toàn bộ các thành phần của hệ thống (FastAPI backend, Worker phân tích video AI, MediaMTX streaming server, PostgreSQL, Frontend Web UI) cần được đóng gói trong các container Docker và điều phối thống nhất thông qua Docker Compose.

## 2. Objective
Xây dựng Dockerfile chuẩn hóa, cấu hình docker-compose.yml đa dịch vụ, tích hợp máy chủ MediaMTX truyền phát video WebRTC độ trễ thấp (< 500ms) có đồng bộ lớp phủ AI.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E12)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E12); Docs/12_deployment_and_mlops.md; Docs/04_system_architecture.md
- **Mã yêu cầu (FR/E/T):** `FR21, FR22; E12; T20`
- **Thành phần kiến trúc:** area:streaming

## 4. Scope

### In Scope
- Viết Dockerfile tối ưu đa tầng (multi-stage build) cho Backend API và Worker.
- Cấu hình docker-compose.yml kết nối: api, worker, db (PostgreSQL), streaming (MediaMTX), frontend (Nginx).
- Tích hợp WebRTC streaming qua MediaMTX phục vụ xem trực tiếp trên trình duyệt.
- T20: Đồng bộ hóa lớp phủ AI: metadata bounding box và sự kiện vi phạm khớp chính xác với timestamp của khung hình đang phát, không vẽ sai thời điểm do trễ mạng.

### Out of Scope
- Không triển khai cụm Kubernetes đa node (vượt quá phạm vi đồ án 1 người).
- Không thiết lập chứng chỉ SSL/TLS thương mại có phí (sử dụng self-signed cho môi trường test).

## 5. Technical Requirements
- Hỗ trợ cả chế độ chạy thuần CPU và chế độ tăng tốc GPU qua NVIDIA Container Toolkit.
- Biến môi trường được nạp an toàn từ tệp .env, có file mẫu .env.example hoàn chỉnh.
- Healthcheck được cấu hình cho từng container đảm bảo thứ tự khởi động đúng (db -> api -> worker).
- Một lệnh duy nhất: docker compose up -d kích hoạt toàn bộ hệ thống sẵn sàng hoạt động.

## 6. Implementation Plan
1. Viết Dockerfile cho backend và worker.
2. Cấu hình mediamtx.yml và docker-compose.yml.
3. Xây dựng cơ chế timestamp sync cho lớp phủ WebRTC.
4. Viết tài liệu hướng dẫn vận hành và chạy thử nghiệm triển khai (T20, E12).

## 7. Deliverables
- `Dockerfile`
- `docker-compose.yml`
- `configs/mediamtx.yml`
- `tests/integration/test_docker_compose.py`

## 8. Acceptance Criteria
- [ ] Toàn bộ hệ thống khởi động thành công với docker compose up -d mà không báo lỗi container exited.
- [ ] Giao diện Web truy cập được tại http://localhost:8080, API docs tại http://localhost:8000/docs.
- [ ] Luồng WebRTC phát mượt mà trên trình duyệt với độ trễ thấp.
- [ ] T20: Khung hình hiển thị kèm bounding box đồng bộ đúng thời điểm diễn ra sự kiện.
- [ ] Kiểm thử tích hợp pass.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Kiểm tra cú pháp và build: docker compose config và chạy test_docker_compose.py
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-009, AIT-014, AIT-017
- **Blocks:** Không có (Mục tiêu nghiệm thu cuối)
- **Related issues:** AIT-018

## 11. Risks and Edge Cases
Dung lượng Docker image quá lớn do cài đặt CUDA/PyTorch; cần tối ưu layer cache và loại bỏ file thừa trong .dockerignore.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/12_deployment_and_mlops.md`
- `Docs/15_troubleshooting_and_operations.md`

## 13. Definition of Done
- [ ] Đóng gói hoàn chỉnh toàn bộ hệ thống bằng Docker Compose.
- [ ] Ca kiểm thử T20 và thực nghiệm E12 được xác nhận.
- [ ] Sẵn sàng phục vụ Live Demo đồ án tốt nghiệp.

## 14. Completion Evidence
Ảnh chụp màn hình hệ thống chạy trong Docker, video demo luồng WebRTC và log khởi động của compose.
