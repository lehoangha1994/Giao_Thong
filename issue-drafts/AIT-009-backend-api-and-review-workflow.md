# AIT-009 [BACKEND] Xây dựng REST API Tra cứu Phiên, Sự kiện và Kiểm duyệt Vi phạm

- **Type:** feature
- **Area:** backend
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR15, FR16, FR18
- **Source of Truth:** Đề cương v3.1 Mục 3.1; Docs/13_api_and_interface_contracts.md; Docs/04_system_architecture.md

---

## 1. Context
Người vận hành trung tâm giám sát giao thông cần tương tác với hệ thống thông qua giao diện Web để duyệt các sự kiện vi phạm nghi vấn. Phía backend cần cung cấp REST API hoàn chỉnh bằng FastAPI để tra cứu phiên chạy, xem danh sách sự kiện kèm bằng chứng, và thực hiện phê duyệt / bác bỏ.

## 2. Objective
Xây dựng hệ thống REST API với FastAPI, quản lý cơ sở dữ liệu SQLite/PostgreSQL qua SQLAlchemy, cung cấp đầy đủ các endpoint truy vấn và luồng duyệt sự kiện (Review Workflow).

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1; Docs/13_api_and_interface_contracts.md; Docs/04_system_architecture.md
- **Mã yêu cầu (FR/E/T):** `FR15, FR16, FR18`
- **Thành phần kiến trúc:** area:backend

## 4. Scope

### In Scope
- Quản lý phiên phân tích: POST /runs (tạo phiên), GET /runs/{run_id} (trạng thái), GET /runs (danh sách).
- Quản lý sự kiện vi phạm: GET /events (lọc theo run_id, camera_id, event_type, review_status), GET /events/{event_id}.
- Luồng kiểm duyệt: POST /events/{event_id}/review (cập nhật review_status: confirmed | dismissed kèm reviewer_id, review_note, timestamp).
- Phục vụ static files: endpoint tải ảnh bằng chứng và xem video clip.
- Tra cứu số đếm lưu lượng: GET /runs/{run_id}/counts.

### Out of Scope
- Không xây dựng phân quyền JWT RBAC phức tạp trong M1 (thuộc AIT-010).
- Không tích hợp thanh toán hay xử phạt trực tiếp.

## 5. Technical Requirements
- FastAPI framework với Pydantic response models chuẩn.
- Cơ sở dữ liệu SQLAlchemy models: RunModel, EventModel, PassageCountModel.
- Ghi nhận lịch sử duyệt: khi trạng thái thay đổi, ghi rõ thời gian và lý do bác bỏ nếu dismissed.
- Hỗ trợ phân trang (pagination: limit, offset) và sắp xếp theo source_timestamp.

## 6. Implementation Plan
1. Hoàn thiện backend/db/models.py và session.py.
2. Hoàn thiện backend/api/schemas.py với Request/Response Pydantic schemas.
3. Hoàn thiện backend/api/main.py triển khai các router endpoints.
4. Viết tests/integration/test_api_runs.py kiểm tra toàn bộ luồng tạo run -> truy vấn events -> duyệt vi phạm.

## 7. Deliverables
- `backend/api/main.py`
- `backend/api/schemas.py`
- `backend/db/models.py`
- `backend/db/session.py`
- `tests/integration/test_api_runs.py`

## 8. Acceptance Criteria
- [ ] GET /health trả về 200 OK.
- [ ] POST /runs tạo thành công phiên chạy với trạng thái queued/processing.
- [ ] GET /events trả về đúng danh sách sự kiện theo bộ lọc.
- [ ] POST /events/{id}/review cập nhật chính xác review_status thành confirmed hoặc dismissed; từ chối khi ID không tồn tại (404).
- [ ] Bộ kiểm thử tests/integration/test_api_runs.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/integration/test_api_runs.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-001, AIT-004, AIT-007, AIT-008
- **Blocks:** AIT-010, AIT-016, AIT-018
- **Related issues:** AIT-009

## 11. Risks and Edge Cases
Khóa cơ sở dữ liệu khi worker ghi sự kiện đồng thời với API đọc; cần sử dụng transaction phù hợp và connection pooling.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/13_api_and_interface_contracts.md`
- `Docs/04_system_architecture.md`

## 13. Definition of Done
- [ ] Các API endpoint tuân thủ tài liệu đặc tả OpenAPI/Swagger.
- [ ] Luồng duyệt sự kiện hoạt động trơn tru.
- [ ] Kiểm thử tích hợp pass 100%.

## 14. Completion Evidence
Log kiểm thử API test_api_runs.py và file xuất Swagger docs/schema JSON.
