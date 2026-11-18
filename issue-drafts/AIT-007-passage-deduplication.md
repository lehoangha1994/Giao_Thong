# AIT-007 [DEDUP] Cơ chế Chống Trùng lặp Sự kiện theo Lượt xe và Bảo vệ Số đếm

- **Type:** feature
- **Area:** event-engine
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR13; E04; T08, T09, T18
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E04); docs/01_requirements.md; docs/04_system_architecture.md

---

## 1. Context
Trong điều kiện giao thông thực tế, một phương tiện vi phạm có thể bị mất dấu track_id tạm thời do che khuất và được cấp một ID mới khi xuất hiện lại, hoặc pipeline gặp sự cố phải retry một batch frame. Nếu không có cơ chế chống trùng lặp nghiệp vụ, hệ thống sẽ sinh ra nhiều hồ sơ vi phạm cho cùng một hành vi của cùng một chiếc xe.

## 2. Objective
Xây dựng cơ chế khử trùng lặp sự kiện (Deduplication) liên kết theo lượt xe (Passage) và khóa idempotency, đồng thời bảo vệ số đếm lưu lượng không bị gộp sai.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E04)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E04); docs/01_requirements.md; docs/04_system_architecture.md
- **Mã yêu cầu (FR/E/T):** `FR13; E04; T08, T09, T18`
- **Thành phần kiến trúc:** area:event-engine

## 4. Scope

### In Scope
- Khóa khử trùng lặp sự kiện duy nhất: (camera_id, stream_epoch, passage_id, event_type).
- Khóa bảo vệ số đếm lưu lượng: (camera_id, stream_epoch, passage_id, line_id).
- Xử lý khi track bị đổi ID: liên kết lại với passage_id đã mở nếu khoảng cách không gian và thời gian thỏa mãn ngưỡng dung sai.
- Tách biệt rõ ràng giữa hai phương tiện đi sát nhau (không dùng cooldown chung làm mất sự kiện của xe thứ hai - T09).

### Out of Scope
- Không gộp hai loại vi phạm khác nhau của cùng một xe (ví dụ: vừa vượt đèn đỏ vừa đi ngược chiều phải sinh đủ 2 hồ sơ độc lập).
- Không lưu trữ phân tán Redis trong M1 (lưu trữ in-memory / database lock).

## 5. Technical Requirements
- Khử trùng lặp đa tầng: (1) In-memory bloom/set cho pipeline thời gian thực; (2) Unique constraint / UPSERT ở database.
- Khi có sự kiện trùng xuất hiện: cập nhật metadata mở rộng của sự kiện đã có (ví dụ kéo dài clip), không tạo bản ghi event_id mới.
- T18: Khung hình đến trễ, lệch thứ tự hoặc gửi lại không làm tăng số đếm hay nhân bản sự kiện.
- Đo lường cả hai chiều: Tỷ lệ trùng lặp (Duplicate rate) và Tỷ lệ gộp nhầm (Merge error).

## 6. Implementation Plan
1. Hoàn thiện processing/event_engine/deduplication.py với PassageDeduplicator.
2. Cài đặt logic khóa theo passage_id và cửa sổ dung sai thời gian.
3. Tách biệt bộ đếm lưu lượng với bộ lọc sự kiện vi phạm.
4. Viết tests/unit/test_deduplication.py kiểm tra các ca T08, T09, T18.

## 7. Deliverables
- `processing/event_engine/deduplication.py`
- `tests/unit/test_deduplication.py`

## 8. Acceptance Criteria
- [ ] T08: Xe đã tạo sự kiện, bị mất dấu đổi ID rồi tiếp tục di chuyển -> Không sinh sự kiện vi phạm thứ hai.
- [ ] T09: Hai xe đi sát nhau cùng vi phạm -> Tạo đủ 2 sự kiện riêng biệt, không bị cơ chế cooldown gộp nhầm.
- [ ] T18: Nạp lại cùng một batch frame -> Trạng thái hệ thống và số lượng sự kiện không thay đổi (idempotent).
- [ ] Bộ kiểm thử tests/unit/test_deduplication.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_deduplication.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-005, AIT-006
- **Blocks:** AIT-008, AIT-009
- **Related issues:** AIT-007

## 11. Risks and Edge Cases
Cửa sổ thời gian dedup quá lớn sẽ bỏ sót khi một xe vi phạm vòng lặp lại nhiều lần; quá nhỏ sẽ không chặn được mất dấu lâu. Cần cấu hình dedup_window_seconds hợp lý.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `docs/01_requirements.md`
- `docs/07_experiment_and_evaluation.md`

## 13. Definition of Done
- [ ] Cơ chế khử trùng theo passage_id hoạt động chính xác.
- [ ] Phủ đầy đủ ca kiểm thử T08, T09, T18.
- [ ] Unit tests pass 100%.

## 14. Completion Evidence
Log kiểm thử test_deduplication.py chứng minh tỷ lệ duplicate = 0% trên kịch bản synthetic.
