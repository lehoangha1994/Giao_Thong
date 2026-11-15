# AIT-013 [LANE] Phát hiện Sự kiện Nghi vấn Đi Sai Làn đường theo Quy tắc Cấu hình

- **Type:** feature / research
- **Area:** event-engine
- **Priority:** P1
- **Milestone:** M2 (Tuần 13–14)
- **Traceability:** FR10; E07; T13
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/05_ai_model_design.md`; `docs/11_testing_strategy.md`.

## 1. Bối cảnh và Mục tiêu (Thí nghiệm E07)
Phát hiện phương tiện đi sai làn đường quy định (ví dụ: xe máy đi vào làn dành riêng cho ô tô hoặc xe tải đi vào làn xe con). Phân biệt rõ giữa hành vi đi sai làn duy trì với trường hợp chuyển làn hợp lệ hoặc đè nhẹ mép vạch.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Gán đúng phương tiện vào làn đường dựa trên đa giác vùng cấu hình (`roi_polygons`).
- [ ] **T13:** Phương tiện đè mép vạch làn phân cách khi đang chuyển làn hợp lệ $\rightarrow$ Không kích hoạt báo động sai làn.
- [ ] Chỉ kích hoạt sự kiện vi phạm khi phương tiện duy trì di chuyển trong làn cấm trên một đoạn đường tối thiểu $>15\text{ m}$ hoặc thời gian $>3.0\text{ s}$.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-003, AIT-004.
- **Blocks:** Không có.
- **Ước lượng:** 1.5 ngày công.

