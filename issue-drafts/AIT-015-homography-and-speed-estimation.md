# AIT-015 [GEOMETRY] Hiệu chỉnh Mặt đường qua Homography và Ước lượng Tốc độ có Điều kiện

- **Type:** feature / research
- **Area:** geometry
- **Priority:** P2
- **Milestone:** M3 (Tuần 17–18)
- **Traceability:** FR19; E10; T15
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/05_ai_model_design.md`; `docs/07_experiment_and_evaluation.md`.

## 1. Bối cảnh và Mục tiêu (Thí nghiệm E10)
Thiết lập ma trận biến đổi phối cảnh 2D (Homography Matrix) giữa mặt phẳng ảnh camera ($u, v$) và mặt phẳng đường thực địa ($X, Y$ tính bằng mét). Ước lượng vận tốc di chuyển phục vụ phân tích lưu lượng giao thông (không dùng để xử phạt quá tốc độ khi thiếu thiết bị đo chuẩn đối chứng).

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Tính toán ma trận biến đổi từ tối thiểu 4 điểm đo thực địa trên mặt đường.
- [ ] **T15:** Khi các điểm hiệu chỉnh bị suy biến (thẳng hàng hoặc không đồng phẳng) $\rightarrow$ Hệ thống phát hiện và từ chối áp dụng, thông báo lỗi `DegenerateGeometryError`.
- [ ] Điểm tính toán bắt buộc là điểm tiếp xúc mặt đường (chính giữa đáy hộp bao), tuyệt đối không dùng tâm bounding box hoặc nóc xe để chiếu homography.
- [ ] Đo lường sai số hình học (Reprojection Error) tại thí nghiệm E10.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-003.
- **Blocks:** Không có.
- **Ước lượng:** 2 ngày công.

