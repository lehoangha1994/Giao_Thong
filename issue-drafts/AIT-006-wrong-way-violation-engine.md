# AIT-006 [EVENT] Động cơ Phát hiện Nghi vấn Đi Ngược Chiều theo Quỹ đạo

- **Type:** feature / core-research
- **Area:** event-engine
- **Priority:** P0
- **Milestone:** M1 (Tuần 5–6)
- **Traceability:** FR09; E03; T05, T06, T07
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/05_ai_model_design.md`; `docs/11_testing_strategy.md`.

## 1. Bối cảnh và Mục tiêu (Nghiên cứu Cốt lõi E03)
Xây dựng động cơ phát hiện phương tiện đi ngược chiều trên làn đường một chiều dựa trên góc đối nghịch véc-tơ chuyển động, khoảng cách di chuyển thực tế và thời gian duy trì hành vi.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] **T05:** Xe đứng yên hoặc lùi ngắn dưới ngưỡng ($<40\text{ px}$ hoặc $<1.5\text{ s}$) $\rightarrow$ Số sự kiện bằng 0.
- [ ] **T06:** Xe đi ngược chiều đủ quãng đường và thời gian duy trì $\rightarrow$ Sinh đúng 1 `EventRecord` đi ngược chiều.
- [ ] **T07:** Xe rẽ phải/trái hợp lệ tại nhánh đường cho phép $\rightarrow$ Số sự kiện bằng 0.
- [ ] Bộ kiểm thử `tests/unit/test_wrong_way_rules.py` đạt 100% PASS.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-001, AIT-003.
- **Blocks:** AIT-007, AIT-008.
- **Ước lượng:** 1.5 ngày công.

