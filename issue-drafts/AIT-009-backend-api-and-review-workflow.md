# AIT-009 [BACKEND] Xây dựng REST API Tra cứu Phiên, Sự kiện và Kiểm duyệt Vi phạm

- **Type:** feature
- **Area:** backend
- **Priority:** P0
- **Milestone:** M1 (Tuần 7–8)
- **Traceability:** FR15, FR16, FR18
- **Nguồn:** Đề cương v3.1 Mục 3.1; `docs/13_api_and_interface_contracts.md`.

## 1. Bối cảnh và Mục tiêu
Cung cấp các điểm cuối REST API phục vụ khởi tạo phiên phân tích, tra cứu tiến độ, truy vấn danh sách vi phạm, và cập nhật quyết định kiểm duyệt bằng chứng (Human-in-the-Loop Review).

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] `POST /api/v1/runs` tiếp nhận yêu cầu và trả về HTTP 202 Accepted với `run_id` ngay lập tức.
- [ ] `GET /api/v1/runs/{run_id}/counts` trả về số đếm lưu lượng chính xác theo từng làn.
- [ ] `GET /api/v1/runs/{run_id}/events` trả về danh sách sự kiện kèm link bằng chứng.
- [ ] `POST /api/v1/events/{event_id}/review` cập nhật trạng thái `approved` / `dismissed`, ghi nhận danh tính người duyệt và lý do từ chối. Hỗ trợ tiêu đề `Idempotency-Key`.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-001, AIT-004, AIT-007, AIT-008.
- **Blocks:** AIT-010, M2.
- **Ước lượng:** 2 ngày công.

