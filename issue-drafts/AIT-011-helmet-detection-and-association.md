# AIT-011 [HELMET] Nhận diện Mũ Bảo hiểm và Liên kết Người với Phương tiện

- **Type:** feature
- **Area:** perception
- **Priority:** P1
- **Milestone:** M2
- **Traceability:** FR11; E05; T10, T11
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E05); Docs/05_ai_model_design.md; Docs/07_experiment_and_evaluation.md

---

## 1. Context
Phát hiện người điều khiển hoặc người ngồi sau xe máy không đội mũ bảo hiểm đòi hỏi giải quyết bài toán liên kết (Association): phân biệt người đi bộ với người ngồi trên xe, xác định đúng số người trên từng xe và nhận diện trạng thái đầu (có mũ, không mũ, hoặc không rõ do che khuất).

## 2. Objective
Xây dựng pipeline phát hiện mũ bảo hiểm gồm: phát hiện người, phát hiện vùng đầu, phân loại mũ bảo hiểm, và thuật toán liên kết người với bounding box xe máy theo không gian - thời gian.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E05)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E05); Docs/05_ai_model_design.md; Docs/07_experiment_and_evaluation.md
- **Mã yêu cầu (FR/E/T):** `FR11; E05; T10, T11`
- **Thành phần kiến trúc:** area:perception

## 4. Scope

### In Scope
- Mô hình phát hiện đầu người và phân loại: helmet, no_helmet, unknown.
- Thuật toán gán người vào xe máy dựa trên tỷ lệ giao cắt IoU và vị trí tương quan trọng tâm.
- Hỗ trợ trường hợp xe chở 2–3 người: đánh giá trạng thái mũ độc lập cho từng người (T10).
- T11: Người đi bộ đi ngang qua gần xe máy hoặc đầu bị che khuất -> Ghi nhận unknown, không liên kết sai vào xe máy.

### Out of Scope
- Không phạt tự động người đi bộ đội hoặc không đội mũ.
- Không nhận diện khuôn mặt.

## 5. Technical Requirements
- Vùng đầu chỉ xét khi kích thước pixel đủ lớn (tối thiểu 20x20 px); dưới ngưỡng này bắt buộc trả về unknown.
- Đánh giá mũ tích lũy qua nhiều khung hình (temporal voting) để tránh nhấp nháy do góc khuất ngắn.
- Tạo EventRecord với event_type='no_helmet_violation' khi người ngồi trên xe máy không đội mũ quá N khung hình.

## 6. Implementation Plan
1. Thiết kế module ai/detection/helmet_detector.py.
2. Cài đặt thuật toán association liên kết person bounding box với motorcycle bounding box.
3. Cài đặt temporal aggregation lọc kết quả qua chuỗi khung hình.
4. Viết tests/unit/test_helmet_association.py kiểm tra T10, T11.

## 7. Deliverables
- `ai/detection/helmet_detector.py`
- `processing/event_engine/helmet_engine.py`
- `tests/unit/test_helmet_association.py`

## 8. Acceptance Criteria
- [ ] T10: Người lái có mũ, người ngồi sau không mũ -> Nhận diện chính xác 1 vi phạm cho đúng đối tượng ngồi sau trên xe đó.
- [ ] T11: Người đi bộ đứng gần xe máy -> Không bị gán nhầm thành người ngồi trên xe; đầu bị che khuất trả về unknown.
- [ ] Chạy tests/unit/test_helmet_association.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_helmet_association.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-002, AIT-003
- **Blocks:** Không có
- **Related issues:** AIT-011

## 11. Risks and Edge Cases
Góc camera từ xa khiến vùng đầu quá nhỏ (dưới 15px) dẫn đến tỷ lệ unknown cao; cần quy định rõ độ phân giải tối thiểu trong tài liệu triển khai.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/05_ai_model_design.md`
- `Docs/07_experiment_and_evaluation.md`

## 13. Definition of Done
- [ ] Thuật toán association người-xe hoạt động ổn định.
- [ ] Phủ đủ ca T10 và T11.
- [ ] Unit tests pass.

## 14. Completion Evidence
Báo cáo thử nghiệm E05 so sánh nhận diện frame đơn lẻ vs liên kết temporal.
