# AIT-003 [TRACKING] Adapter ByteTrack vs BoT-SORT trên Cùng Detection Batch

- **Type:** feature
- **Area:** tracking
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR05; E02; T08
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E02); docs/05_ai_model_design.md; docs/07_experiment_and_evaluation.md

---

## 1. Context
Theo dõi đa đối tượng (Multi-Object Tracking - MOT) là khâu then chốt để duy trì định danh (track_id) và xây dựng quỹ đạo phương tiện. Cần một adapter tracking chuẩn hỗ trợ ByteTrack và baseline IoUTracker trên cùng một chuỗi batch DetectionRecord.

## 2. Objective
Cung cấp kiến trúc adapter theo dõi đối tượng đồng nhất, duy trì ID nhất quán trong một phiên chạy, và ghi nhận trạng thái mất dấu/tái nhận diện.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E02)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E02); docs/05_ai_model_design.md; docs/07_experiment_and_evaluation.md
- **Mã yêu cầu (FR/E/T):** `FR05; E02; T08`
- **Thành phần kiến trúc:** area:tracking

## 4. Scope

### In Scope
- Triển khai BaseTracker trong ai/tracking/base.py.
- Triển khai IoUTracker làm baseline nhẹ chạy CPU trong ai/tracking/iou_tracker.py.
- Bọc ByteTrack adapter trong ai/tracking/bytetrack_adapter.py.
- Quản lý vòng đời quỹ đạo: khởi tạo, cập nhật, đánh dấu Lost và xóa Track hết hạn.

### Out of Scope
- Không thực hiện trích xuất đặc trưng Re-ID nặng bằng mạng nơ-ron sâu trong M1.
- Không liên kết track xuyên nhiều camera.

## 5. Technical Requirements
- Đầu vào: frame_sequence, source_timestamp, List[DetectionRecord].
- Đầu ra: List[TrackRecord] chứa track_id duy nhất trong epoch, bbox hiện tại và trajectory lịch sử.
- Giữ nguyên thứ tự và không duplicate track_id trong cùng một frame.
- Xử lý khi mất dấu: track chuyển sang trạng thái Lost trong tối đa N frame trước khi xoá.

## 6. Implementation Plan
1. Hoàn thiện ai/tracking/base.py định nghĩa update(frame_record, detections) -> List[TrackRecord].
2. Hoàn thiện ai/tracking/iou_tracker.py với thuật toán so khớp IoU thuần túy.
3. Thiết lập adapter ai/tracking/bytetrack_adapter.py tương thích với giao diện chuẩn.
4. Viết tests/unit/test_iou_tracker.py kiểm chứng tính liên tục của ID và xử lý đổi hướng.

## 7. Deliverables
- `ai/tracking/base.py`
- `ai/tracking/iou_tracker.py`
- `ai/tracking/bytetrack_adapter.py`
- `tests/unit/test_iou_tracker.py`

## 8. Acceptance Criteria
- [ ] Quỹ đạo phương tiện được lưu trữ liên tục kèm source_timestamp cho từng vị trí tâm.
- [ ] Một track không bị mất ID khi đối tượng di chuyển bình thường không bị che khuất.
- [ ] T08: Khi đối tượng mất dấu tạm thời và xuất hiện lại gần vị trí cũ, tracker hỗ trợ phục hồi liên kết.
- [ ] Bộ unit test tests/unit/test_iou_tracker.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_iou_tracker.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-001, AIT-002
- **Blocks:** AIT-004, AIT-005, AIT-006
- **Related issues:** AIT-003

## 11. Risks and Edge Cases
Hiện tượng ID switch trong giao thông đông đúc, tắc đường hoặc xe máy đi sát nhau. Cần tham số max_age và min_hits điều chỉnh được.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `docs/05_ai_model_design.md`
- `docs/11_testing_strategy.md`

## 13. Definition of Done
- [ ] BaseTracker interface được áp dụng chuẩn mực.
- [ ] IoUTracker và ByteTrackAdapter hoạt động trên cùng schema.
- [ ] Unit tests pass.

## 14. Completion Evidence
Báo cáo kiểm thử tracker synthetic và đo tỷ lệ duy trì ID.
