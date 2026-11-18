# AIT-013 [LANE] Phát hiện Sự kiện Nghi vấn Đi Sai Làn đường theo Quy tắc Cấu hình

- **Type:** feature
- **Area:** event-engine
- **Priority:** P1
- **Milestone:** M2
- **Traceability:** FR10; E07; T13
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E07); docs/01_requirements.md; docs/05_ai_model_design.md

---

## 1. Context
Vi phạm đi sai làn đường xảy ra khi một loại phương tiện (ví dụ: xe tải, xe máy) di chuyển vào làn đường cấm loại phương tiện đó theo biển báo/vạch kẻ đường được cấu hình trước. Cần phân định rõ giữa việc chuyển làn hợp lệ và hành vi cố tình đi sai làn duy trì liên tục.

## 2. Objective
Xây dựng LaneViolationEngine kiểm tra loại phương tiện đối chiếu với quy định làn đường (Lane ROI), áp dụng ngưỡng thời gian/quãng đường duy trì để tạo EventRecord sai làn.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E07)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E07); docs/01_requirements.md; docs/05_ai_model_design.md
- **Mã yêu cầu (FR/E/T):** `FR10; E07; T13`
- **Thành phần kiến trúc:** area:event-engine

## 4. Scope

### In Scope
- Cấu hình đa giác làn đường (Lane Polygon) và danh sách phương tiện được phép / bị cấm.
- Kiểm tra vị trí phương tiện nằm trong làn đường cấm.
- Áp dụng ngưỡng duy trì: chỉ báo vi phạm khi xe nằm trong làn cấm liên tục > min_duration_seconds và min_distance_meters.
- T13: Phương tiện chỉ chạm sát biên làn hoặc chuyển làn để rẽ trong phạm vi cho phép -> Không báo vi phạm sai làn.

### Out of Scope
- Không tự động vẽ làn bằng mô hình AI phân đoạn phức tạp trong M2 (sử dụng cấu hình định sẵn từ Admin - E07 baseline).
- Không xử lý đè vạch liền (được coi là một luật riêng biệt).

## 5. Technical Requirements
- Hỗ trợ cấu hình nhiều làn đường trên một hướng di chuyển.
- Tọa độ kiểm tra là điểm tiếp xúc mặt đường (bottom-center của bounding box), không dùng tâm box.
- Tính toán tỷ lệ thời gian nằm trong làn (in-lane ratio > 0.8).
- Tạo EventRecord với event_type='lane_violation'.

## 6. Implementation Plan
1. Mở rộng cấu hình camera_template hỗ trợ định nghĩa lanes và allowed_classes.
2. Triển khai processing/event_engine/lane_engine.py.
3. Xử lý logic dung sai biên và ngoại lệ rẽ (T13).
4. Viết tests/unit/test_lane_rules.py.

## 7. Deliverables
- `processing/event_engine/lane_engine.py`
- `tests/unit/test_lane_rules.py`

## 8. Acceptance Criteria
- [ ] Phương tiện thuộc nhóm cấm đi vào làn cấm và duy trì vượt ngưỡng thời gian -> Tạo đúng 1 EventRecord sai làn.
- [ ] Phương tiện được phép đi trong làn đó -> Không báo vi phạm.
- [ ] T13: Xe chạm nhẹ biên làn hoặc đang chuyển hướng ở khu vực rẽ -> Không tạo sự kiện giả.
- [ ] Unit tests pass 100%.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_lane_rules.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-003, AIT-004
- **Blocks:** Không có
- **Related issues:** AIT-013

## 11. Risks and Edge Cases
Sai lệch phối cảnh khi xe to (xe buýt, xe tải) che lấp vạch kẻ đường khiến bottom-center box bị dịch chuyển; cần dung sai biên làn.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `docs/01_requirements.md`
- `docs/11_testing_strategy.md`

## 13. Definition of Done
- [ ] Động cơ phát hiện sai làn theo luật cấu hình hoạt động.
- [ ] Phủ ca kiểm thử T13.
- [ ] Unit tests pass.

## 14. Completion Evidence
Báo cáo thử nghiệm E07 baseline cấu hình làn đường.
