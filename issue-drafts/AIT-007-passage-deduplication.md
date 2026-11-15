# AIT-007 [DEDUP] Cơ chế Chống Trùng lặp Sự kiện theo Lượt xe và Bảo vệ Số đếm

- **Type:** feature / core-research
- **Area:** event-engine
- **Priority:** P0
- **Milestone:** M1 (Tuần 7–8)
- **Traceability:** FR13; E04; T08, T09, T18
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/04_system_architecture.md`; `docs/07_experiment_and_evaluation.md`.

## 1. Bối cảnh và Mục tiêu (Nghiên cứu Cốt lõi E04)
Khi tracking bị đứt gãy hoặc nhảy ID giữa chừng, một phương tiện vi phạm có thể bị gắn 2 Track ID khác nhau. Hệ thống phải liên kết vào cùng một `passage_id` để không sinh hồ sơ trùng lặp (T08). Đồng thời, cơ chế cooldown không được áp dụng toàn cục để tránh gộp nhầm 2 xe đi sát nhau (T09).

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] **T08:** Cùng một `passage_id` kích hoạt sự kiện vi phạm lần 2 $\rightarrow$ Bị lọc bỏ hoàn toàn, không tạo hồ sơ thứ hai.
- [ ] **T09:** Hai xe đi sát nhau (2 `passage_id` khác nhau) cùng vi phạm song song $\rightarrow$ Cả hai đều được chấp thuận và tạo 2 hồ sơ độc lập.
- [ ] **T18:** Khung hình gửi lặp lại (Redelivery) không làm phát sinh hồ sơ sự kiện thừa.
- [ ] Bộ kiểm thử `tests/unit/test_deduplication.py` đạt 100% PASS.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-005, AIT-006.
- **Blocks:** AIT-008, AIT-009.
- **Ước lượng:** 1 ngày công.

