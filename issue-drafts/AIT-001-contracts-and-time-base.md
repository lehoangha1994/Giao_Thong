# AIT-001 [CONTRACT] Chuẩn hóa Schema FrameRecord, Detection, Track, Event và Time Contract

- **Type:** feature
- **Area:** contracts
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR01, FR18; T12
- **Source of Truth:** Đề cương v3.1 Mục 3.1; Docs/04_system_architecture.md; Docs/13_api_and_interface_contracts.md

---

## 1. Context
Hệ thống phân tích video giao thông AI hoạt động theo kiến trúc đường ống nhiều tầng (Ingest -> Perception -> Tracking -> Event Engine -> Evidence/API/DB). Để tránh sai lệch ngữ nghĩa dữ liệu, trôi lệch thời gian giữa frame và metadata, hoặc lỗi xung đột trường dữ liệu giữa các module độc lập, hệ thống bắt buộc phải thiết lập một bộ hợp đồng dữ liệu chuẩn hóa, nghiêm ngặt bằng Pydantic.

## 2. Objective
Xây dựng và đóng gói toàn bộ các schema dữ liệu cốt lõi (FrameRecord, DetectionRecord, TrackRecord, EventRecord, RunRecord) với quy ước thời gian nguồn (source_timestamp / PTS) bất biến và cơ chế xác thực trường bắt buộc.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1; Docs/04_system_architecture.md; Docs/13_api_and_interface_contracts.md
- **Mã yêu cầu (FR/E/T):** `FR01, FR18; T12`
- **Thành phần kiến trúc:** area:contracts

## 4. Scope

### In Scope
- Định nghĩa các Pydantic BaseModels trong processing/contracts/.
- Thống nhất run_id ánh xạ 1-1 với processing_run_id trong database.
- Thiết lập time base bất biến dựa trên source_timestamp (PTS nguồn microsecond) độc lập với tốc độ đọc hoặc CPU processing time.
- Validation dữ liệu đầu vào: ném ValidationError khi kích thước ảnh <= 0, bbox vượt giới hạn hoặc sequence không tăng.

### Out of Scope
- Không cài đặt logic đọc video thực tế (thuộc AIT-001/VideoSource).
- Không kết nối database hay lưu trữ đĩa (thuộc AIT-008/AIT-009).

## 5. Technical Requirements
- FrameRecord: schema_version, run_id, camera_id, stream_epoch, frame_sequence, source_timestamp, time_base, width, height, frame_ref.
- DetectionRecord: detection_id, frame_sequence, source_timestamp, class_id, class_name, confidence, bbox_xyxy, mask/keypoints optional.
- TrackRecord: track_id, current_bbox, trajectory (list điểm tâm và timestamp), velocity_vector, state (Active, Lost, Deleted).
- EventRecord: event_id, event_type, run_id, camera_id, track_id, passage_id, initial_timestamp, confirmed_timestamp, review_status, evidence_status, metadata.
- Mọi schema hỗ trợ serialize/deserialize JSON mượt mà (model_dump / model_validate).

## 6. Implementation Plan
1. Rà soát processing/contracts/frame_record.py, detection_record.py, track_record.py, event_record.py.
2. Bổ sung các validator kiểm tra tính hợp lệ của bbox (x2 > x1, y2 > y1, toạ độ không âm) và width/height > 0.
3. Chuẩn hóa time_base quy ước rõ microseconds vs milliseconds.
4. Viết unit tests kiểm tra toàn bộ validation và serialization trong tests/unit/test_contracts.py.

## 7. Deliverables
- `processing/contracts/frame_record.py`
- `processing/contracts/detection_record.py`
- `processing/contracts/track_record.py`
- `processing/contracts/event_record.py`
- `tests/unit/test_contracts.py`

## 8. Acceptance Criteria
- [ ] Schema FrameRecord chứa đủ 10 trường bắt buộc; ném ValidationError khi width <= 0 hoặc height <= 0.
- [ ] Schema DetectionRecord kiểm tra chặt chẽ tọa độ bbox (x1 < x2, y1 < y2); class_name nằm trong danh mục phương tiện được định nghĩa.
- [ ] Schema EventRecord hỗ trợ độc lập hai trạng thái: review_status (pending, confirmed, dismissed) và evidence_status (pending, ready, failed).
- [ ] Bộ kiểm thử tests/unit/test_contracts.py đạt 100% PASS.
- [ ] T12: source_timestamp bất biến khi thay đổi tốc độ xử lý hoặc bước sampling.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy lệnh kiểm thử tự động: pytest tests/unit/test_contracts.py tests/integration/test_timestamp_invariance.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** Không có (Root task)
- **Blocks:** AIT-002, AIT-003, AIT-004, AIT-005
- **Related issues:** AIT-001

## 11. Risks and Edge Cases
Trôi lệch định dạng timestamp giữa video MP4 (microseconds) và camera RTSP (NTP/epoch). Cần trường time_base rõ ràng.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/04_system_architecture.md`
- `Docs/13_api_and_interface_contracts.md`
- `Docs/requirements-traceability.csv`

## 13. Definition of Done
- [ ] Toàn bộ Acceptance Criteria được thỏa mãn.
- [ ] Unit tests pass 100% không warning.
- [ ] Code tuân thủ PEP 8 và strict type hinting.
- [ ] Ma trận truy vết cập nhật trạng thái AIT-001 sang Ready/Done.

## 14. Completion Evidence
PR hợp nhất mã nguồn, log kết quả kiểm thử pytest đạt 100% PASS.
