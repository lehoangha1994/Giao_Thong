# AIT-004 [PASSAGE] Xây dựng LineCrossing Hữu hạn và Bộ đếm Lưu lượng Phương tiện Bền vững

- **Type:** feature
- **Area:** passage
- **Priority:** P0
- **Milestone:** M1 (Tuần 5–6)
- **Traceability:** FR06, FR13; T12
- **Nguồn:** Đề cương v3.1 Mục 3.1; `docs/04_system_architecture.md`; `docs/11_testing_strategy.md`.

## 1. Bối cảnh và Mục tiêu
Đếm số lượt phương tiện qua vạch theo từng làn và nhóm phương tiện. Bộ đếm phải dựa trên giao cắt đoạn vạch hữu hạn hai chiều, có khóa bền vững để retry hoặc đổi ID không làm tăng số đếm.

## 2. Phạm vi Công việc
- Xây dựng thuật toán `LineCrossingDetector` kiểm tra giao cắt đoạn thẳng hữu hạn $AB$ và $CD$.
- Xây dựng `PassageCounter` với khóa bền vững `(run_id, camera_id, epoch, passage_id, line_id, direction, occurrence)`.
- Phân tách số đếm theo 4 nhóm phương tiện (xe máy, ô tô, xe buýt, xe tải).

## 3. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Giao cắt ngoài đoạn mút của vạch bị từ chối chính xác (không đếm sai).
- [ ] Ghi nhận đúng hướng di chuyển: `inbound` vs `outbound`.
- [ ] Bộ kiểm thử `tests/unit/test_line_crossing.py` đạt 100% PASS.
- [ ] Gọi hàm `register_crossing` 2 lần với cùng thông số chỉ làm tăng số đếm đúng 1 lần (Idempotency).

## 4. Phụ thuộc và Tiến độ
- **Depends on:** AIT-001, AIT-003.
- **Blocks:** AIT-005, AIT-009.
- **Ước lượng:** 1 ngày công.

