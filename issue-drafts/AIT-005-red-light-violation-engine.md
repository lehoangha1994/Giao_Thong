# AIT-005 [EVENT] Động cơ Phát hiện Nghi vấn Vượt Đèn Đỏ theo Dòng Thời gian

- **Type:** feature / core-research
- **Area:** event-engine
- **Priority:** P0
- **Milestone:** M1 (Tuần 5–6)
- **Traceability:** FR07, FR08; E03; T01, T02, T03, T04
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/05_ai_model_design.md`; `docs/07_experiment_and_evaluation.md`.

## 1. Bối cảnh và Mục tiêu (Nghiên cứu Cốt lõi E03)
Xây dựng động cơ phát hiện hành vi vượt đèn đỏ dựa trên xác nhận theo dòng thời gian (Temporal Confirmation). Giải quyết triệt để 3 ca phản ví dụ gây báo động giả phổ biến: xe qua lúc xanh rồi đèn đỏ, xe dừng rung lắc sát vạch, và xe xuất hiện sau vạch.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] **T01:** Xe cắt vạch đúng chiều khi đèn đỏ và có đủ lịch sử quan sát $\rightarrow$ Sinh đúng 1 `EventRecord` vượt đèn đỏ.
- [ ] **T02:** Xe cắt vạch lúc đèn XANH, sau đó đèn chuyển sang ĐỎ khi xe đang ở giữa ngã tư $\rightarrow$ Số sự kiện bằng 0.
- [ ] **T03:** Xe dừng sát vạch dừng, bounding box rung lắc nhẹ $\rightarrow$ Số sự kiện bằng 0.
- [ ] **T04:** Xe xuất hiện đột ngột sau vạch dừng hoặc đèn tín hiệu ở trạng thái unknown $\rightarrow$ Số sự kiện bằng 0.
- [ ] Bộ kiểm thử `tests/unit/test_red_light_rules.py` đạt 100% PASS.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-001, AIT-003, AIT-004.
- **Blocks:** AIT-007, AIT-008.
- **Ước lượng:** 2 ngày công.

