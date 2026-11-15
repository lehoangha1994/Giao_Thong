# AIT-006 [EVENT] Động cơ Phát hiện Nghi vấn Đi Ngược Chiều theo Quỹ đạo

- **Type:** feature
- **Area:** event-engine
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR09; E03; T05–T07
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E03); Docs/01_requirements.md; Docs/05_ai_model_design.md

---

## 1. Context
Phát hiện đi ngược chiều đòi hỏi phân tích góc vector di chuyển của quỹ đạo phương tiện so với hướng lưu thông cho phép của làn đường trong một vùng quan sát (ROI). Tránh phát hiện nhầm khi xe chỉ quay đầu nhẹ, lùi chuồng hoặc dao động vị trí khi dừng đỗ.

## 2. Objective
Xây dựng WrongWayEngine phân tích quỹ đạo tích lũy của phương tiện, kiểm tra độ lệch góc so với vector chuẩn và khoảng cách di chuyển tối thiểu để tạo EventRecord đi ngược chiều.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E03)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E03); Docs/01_requirements.md; Docs/05_ai_model_design.md
- **Mã yêu cầu (FR/E/T):** `FR09; E03; T05–T07`
- **Thành phần kiến trúc:** area:event-engine

## 4. Scope

### In Scope
- Tính vector chuyển vị ròng: d = p_current - p_start qua cửa sổ trượt N frame.
- Tính góc giữa d và vector hướng cho phép v_allowed.
- Xác định vi phạm khi: góc lệch > min_angle (thường là 120°–180°), khoảng cách di chuyển > min_distance, và duy trì trong min_duration_seconds.
- Loại trừ trường hợp rẽ hợp lệ hoặc di chuyển ngắn dưới ngưỡng (T05, T07).

### Out of Scope
- Không tự động phạt khi xe rẽ tại ngã tư được phép rẽ.
- Không can thiệp làn đường (thuộc AIT-013).

## 5. Technical Requirements
- Cấu hình theo camera ROI: vector hướng chuẩn (dx, dy), ngưỡng góc, ngưỡng quãng đường pixel.
- Chỉ xét các điểm quỹ đạo nằm TRONG vùng quy định (ROI).
- Gắn kèm thông tin quỹ đạo phục vụ vẽ đường đi vi phạm lên ảnh bằng chứng.
- Độc lập với tỷ lệ FPS nguồn.

## 6. Implementation Plan
1. Hoàn thiện processing/event_engine/wrong_way_engine.py.
2. Cài đặt thuật toán tích lũy vector dịch chuyển và tính góc cosin.
3. Thiết lập bộ lọc loại bỏ nhiễu dao động nhỏ (micro-movements).
4. Viết tests/unit/test_wrong_way_rules.py kiểm tra các ca T05, T06, T07.

## 7. Deliverables
- `processing/event_engine/wrong_way_engine.py`
- `tests/unit/test_wrong_way_rules.py`

## 8. Acceptance Criteria
- [ ] T05: Phương tiện đứng yên hoặc lùi ngắn dưới ngưỡng quãng đường -> Không tạo sự kiện.
- [ ] T06: Phương tiện đi ngược chiều rõ ràng vượt quá quãng đường và thời gian tối thiểu -> Tạo đúng 1 EventRecord có vector quỹ đạo.
- [ ] T07: Phương tiện rẽ hợp lệ theo đúng quy hoạch giao lộ -> Không báo vi phạm ngược chiều.
- [ ] Bộ kiểm thử tests/unit/test_wrong_way_rules.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_wrong_way_rules.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-001, AIT-003
- **Blocks:** AIT-007, AIT-008
- **Related issues:** AIT-006

## 11. Risks and Edge Cases
Camera góc xiên gây biến dạng hình học làm sai lệch góc vector 2D; cần khuyến nghị góc đặt camera hoặc kết hợp homography ở M3.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/01_requirements.md`
- `Docs/11_testing_strategy.md`

## 13. Definition of Done
- [ ] Phủ đầy đủ 3 ca kiểm thử T05–T07.
- [ ] Vector quỹ đạo được trích xuất chính xác.
- [ ] Unit tests pass.

## 14. Completion Evidence
Log kiểm thử pytest test_wrong_way_rules.py trên tập synthetic trajectory.
