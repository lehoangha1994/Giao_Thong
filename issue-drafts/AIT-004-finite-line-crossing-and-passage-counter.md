# AIT-004 [PASSAGE] Xây dựng LineCrossing Hữu hạn và Bộ đếm Lưu lượng Phương tiện Bền vững

- **Type:** feature
- **Area:** passage
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR06, FR13; T12
- **Source of Truth:** Đề cương v3.1 Mục 3.1; Docs/01_requirements.md; Docs/04_system_architecture.md

---

## 1. Context
Đếm lưu lượng giao thông không được đếm dựa trên bounding box hoặc số lượng track ID thuần túy (vì một xe bị mất dấu đổi ID sẽ gây đếm trùng). Thay vào đó, đếm lưu lượng phải dựa trên sự kiện cắt qua một đoạn thẳng ảo (vạch đếm hữu hạn) theo hướng xác định, gọi là một Lượt xe (Passage).

## 2. Objective
Xây dựng thuật toán kiểm tra giao cắt giữa quỹ đạo chuyển động của xe và đoạn thẳng vạch đếm hữu hạn, quản lý Passage bền vững và phân loại theo loại phương tiện/khoảng thời gian.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1; Docs/01_requirements.md; Docs/04_system_architecture.md
- **Mã yêu cầu (FR/E/T):** `FR06, FR13; T12`
- **Thành phần kiến trúc:** area:passage

## 4. Scope

### In Scope
- Thuật toán giao cắt hai đoạn thẳng hình học trong 2D (quỹ đạo p1->p2 và vạch đếm A->B).
- Xác định hướng cắt: Forward (A->B bên trái sang phải) vs Backward (ngược lại).
- Khởi tạo đối tượng PassageRecord với passage_id duy nhất cho mỗi lần cắt hợp lệ.
- Bộ đếm PassageCounter duy trì số đếm theo run_id, camera_id, line_id, direction, vehicle_class.

### Out of Scope
- Không lưu trữ trực tiếp vào PostgreSQL trong module này (ủy thác cho service/worker).
- Không xử lý logic vi phạm vượt đèn đỏ (thuộc AIT-005).

## 5. Technical Requirements
- Kiểm tra đoạn thẳng hữu hạn: chỉ tính khi điểm giao cắt nằm TRONG phạm vi đoạn thẳng vạch đếm, không tính đường thẳng kéo dài vô tận.
- Phòng chống rung lắc (jitter): chỉ kích hoạt cắt vạch khi tâm phương tiện chuyển từ phía này hẳn sang phía kia của vạch.
- Xử lý góc nghiêng và vạch chéo tùy ý.
- Bộ đếm hỗ trợ reset theo epoch và export thống kê ra dictionary/JSON.

## 6. Implementation Plan
1. Hoàn thiện processing/passage/line_crossing.py với hàm check_segment_intersection().
2. Hoàn thiện processing/passage/counter.py quản lý bảng đếm lưu lượng đa chiều.
3. Hoàn thiện processing/passage/passage_manager.py liên kết giữa TrackRecord và LineCrossing.
4. Viết tests/unit/test_line_crossing.py kiểm tra các trường hợp cắt đúng, cắt ngược, đi song song và dừng trên vạch.

## 7. Deliverables
- `processing/passage/line_crossing.py`
- `processing/passage/counter.py`
- `processing/passage/passage_manager.py`
- `tests/unit/test_line_crossing.py`

## 8. Acceptance Criteria
- [ ] Phương tiện cắt qua đoạn vạch đúng chiều: số đếm tăng đúng 1.
- [ ] Phương tiện đi song song với vạch hoặc cắt ngoài phạm vi hai đầu mút: số đếm không tăng.
- [ ] Phương tiện quay đầu cắt ngược lại: ghi nhận đúng hướng Backward, không tăng nhầm Forward.
- [ ] Chạy tests/unit/test_line_crossing.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_line_crossing.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-001, AIT-003
- **Blocks:** AIT-005, AIT-007, AIT-009
- **Related issues:** AIT-004

## 11. Risks and Edge Cases
Quỹ đạo xe bị nhảy bước lớn (frame drop) dẫn đến đoạn nối p1-p2 cắt vạch dù xe ở tốc độ cao; cần đảm bảo thuật toán đoạn thẳng xử lý chính xác bước nhảy này.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/01_requirements.md`
- `Docs/04_system_architecture.md`

## 13. Definition of Done
- [ ] Thuật toán giao cắt đoạn thẳng hữu hạn được kiểm chứng bằng hình học vector.
- [ ] Không đếm lặp khi xe dừng đỗ trên vạch.
- [ ] Unit tests pass.

## 14. Completion Evidence
Kết quả kiểm thử unit test và ma trận nhầm lẫn đếm xe trên synthetic tracks.
