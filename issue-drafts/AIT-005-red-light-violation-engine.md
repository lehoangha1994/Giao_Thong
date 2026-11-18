# AIT-005 [EVENT] Động cơ Phát hiện Nghi vấn Vượt Đèn Đỏ theo Dòng Thời gian

- **Type:** feature
- **Area:** event-engine
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR07, FR08; E03; T01–T04
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E03); docs/01_requirements.md; docs/05_ai_model_design.md

---

## 1. Context
Vi phạm vượt đèn đỏ là tính năng trọng tâm của hệ thống. Nguyên tắc cốt lõi: Sự kiện nghi vượt đèn đỏ PHẢI được xác định dựa trên trạng thái đèn giao thông TẠI THỜI ĐIỂM CẮT VẠCH DỪNG (crossing timestamp), chứ tuyệt đối không được lấy trạng thái đèn tại thời điểm xác nhận sau đó. Nếu xe cắt vạch lúc đèn xanh, dù sau đó đèn chuyển đỏ thì xe vẫn không vi phạm.

## 2. Objective
Xây dựng động cơ RedLightEngine kiểm tra sự kiện vượt đèn đỏ dựa trên dòng thời gian tín hiệu đèn, quan sát crossing interval và tạo EventRecord nghi vấn có đầy đủ căn cứ.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E03)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E03); docs/01_requirements.md; docs/05_ai_model_design.md
- **Mã yêu cầu (FR/E/T):** `FR07, FR08; E03; T01–T04`
- **Thành phần kiến trúc:** area:event-engine

## 4. Scope

### In Scope
- Nhận timeline trạng thái đèn (RED, YELLOW, GREEN, UNKNOWN) theo source_timestamp.
- Kiểm tra điều kiện: (1) Cắt vạch dừng stop_line đúng chiều; (2) Trạng thái đèn tại thời điểm crossing là RED; (3) Xe tiếp tục di chuyển sâu vào giao lộ.
- Tạo EventRecord với event_type='red_light_violation', gắn kèm crossing_timestamp, light_color='RED'.
- Xử lý ca biên: xe cắt lúc đèn xanh rồi đèn chuyển đỏ -> KHÔNG báo vi phạm (T02).

### Out of Scope
- Không tự động xử phạt hành chính (hệ thống chỉ tạo hồ sơ nghi vấn cho con người duyệt).
- Không nhận diện vi phạm khi đèn ở trạng thái UNKNOWN mà không đủ cấu hình.

## 5. Technical Requirements
- Tra cứu trạng thái đèn tại [t_crossing - delta, t_crossing + delta].
- Hỗ trợ bộ đệm lịch sử để xác nhận hành vi xe vượt hẳn qua giao lộ (không chỉ dừng nhô đầu qua vạch).
- Loại bỏ trường hợp xe lùi hoặc phương tiện ưu tiên nếu có nhãn cấu hình.
- Sinh EventRecord đầy đủ metadata phục vụ module tạo bằng chứng EvidenceBuilder.

## 6. Implementation Plan
1. Hoàn thiện processing/event_engine/base_rule.py với giao diện evaluate().
2. Hoàn thiện processing/event_engine/red_light_engine.py với logic đối chiếu crossing timestamp và light timeline.
3. Xử lý kịch bản T01, T02, T03, T04 trong engine.
4. Viết tests/unit/test_red_light_rules.py kiểm tra toàn bộ 4 ca kiểm thử tiêu chuẩn.

## 7. Deliverables
- `processing/event_engine/base_rule.py`
- `processing/event_engine/red_light_engine.py`
- `tests/unit/test_red_light_rules.py`

## 8. Acceptance Criteria
- [ ] T01: Cắt vạch dừng khi đèn đỏ tạo đúng 1 EventRecord nghi vượt đèn đỏ.
- [ ] T02: Cắt vạch khi đèn xanh, sau đó đèn chuyển đỏ -> Tuyệt đối không tạo sự kiện vượt đèn đỏ.
- [ ] T03: Dừng sát vạch, bounding box dao động nhấp nhô qua lại -> Không tạo sự kiện vi phạm.
- [ ] T04: Xe xuất hiện sau vạch dừng hoặc trạng thái đèn UNKNOWN -> Ghi nhận thiếu lịch sử, không tạo sự kiện giả.
- [ ] Bộ kiểm thử tests/unit/test_red_light_rules.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_red_light_rules.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-001, AIT-003, AIT-004
- **Blocks:** AIT-007, AIT-008
- **Related issues:** AIT-005

## 11. Risks and Edge Cases
Đèn giao thông bị che khuất hoặc nhấp nháy dẫn đến trạng thái UNKNOWN; cần cơ chế hold trạng thái gần nhất có giới hạn thời gian (persistence window).

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `docs/01_requirements.md`
- `docs/07_experiment_and_evaluation.md`
- `docs/11_testing_strategy.md`

## 13. Definition of Done
- [ ] Phủ đầy đủ 4 ca kiểm thử T01–T04.
- [ ] EventRecord chứa đầy đủ mốc thời gian crossing và trạng thái đèn.
- [ ] Unit tests pass 100%.

## 14. Completion Evidence
Log kiểm thử test_red_light_rules.py trên tập fixture ánh sáng tổng hợp.
