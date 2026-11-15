# AIT-015 [GEOMETRY] Hiệu chỉnh Mặt đường qua Homography và Ước lượng Tốc độ có Điều kiện

- **Type:** research
- **Area:** geometry
- **Priority:** P2
- **Milestone:** M3
- **Traceability:** FR19; E10; T15
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E10); Docs/05_ai_model_design.md; Docs/07_experiment_and_evaluation.md

---

## 1. Context
Để ước lượng tốc độ phương tiện từ video camera cố định, cần ánh xạ tọa độ pixel (u, v) trên ảnh về tọa độ thực địa phẳng mét (X, Y) thông qua ma trận biến đổi phối cảnh 2D (Homography Matrix). Đây là bài toán có điều kiện tiên quyết nghiêm ngặt về hình học mặt phẳng.

## 2. Objective
Xây dựng công cụ hiệu chỉnh ma trận Homography từ 4 điểm chuẩn thực địa, chuyển đổi quỹ đạo sang mét và ước lượng vận tốc tức thời/trung bình có kiểm soát sai số.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E10)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E10); Docs/05_ai_model_design.md; Docs/07_experiment_and_evaluation.md
- **Mã yêu cầu (FR/E/T):** `FR19; E10; T15`
- **Thành phần kiến trúc:** area:geometry

## 4. Scope

### In Scope
- Tính toán ma trận Homography H 3x3 từ 4 cặp điểm chuẩn (pixel <-> meters).
- Chuyển đổi điểm tiếp đất (bottom-center) của phương tiện sang tọa độ mét (X, Y).
- Tính toán vận tốc v = delta_s / delta_t (km/h) dựa trên source_timestamp.
- T15: Kiểm tra tính suy biến của ma trận: khi 4 điểm đồng tuyến hoặc mặt đường không phẳng, hệ thống từ chối tính toán và ghi nhận lý do.

### Out of Scope
- Không dùng tốc độ ước lượng để ra quyết định xử phạt quá tốc độ chính thức (vì camera thông thường chưa qua kiểm định đo lường chuẩn quốc gia).
- Không áp dụng khi camera di chuyển hoặc thay đổi góc quay mà chưa căn chỉnh lại.

## 5. Technical Requirements
- Lọc nhiễu vận tốc bằng bộ lọc Kalman 1D hoặc trung bình trượt.
- Tính toán chỉ số sai số kiểm tra độc lập (re-projection error).
- Báo cáo vận tốc kèm khoảng tin cậy (confidence interval).

## 6. Implementation Plan
1. Xây dựng processing/geometry/homography.py với OpenCV findHomography và perspectiveTransform.
2. Cài đặt hàm validate_calibration_points kiểm tra suy biến hình học (T15).
3. Xây dựng module ước lượng tốc độ speed_estimator.py.
4. Viết tests/unit/test_homography_speed.py.

## 7. Deliverables
- `processing/geometry/homography.py`
- `processing/geometry/speed_estimator.py`
- `tests/unit/test_homography_speed.py`

## 8. Acceptance Criteria
- [ ] Chuyển đổi chính xác tọa độ pixel sang mét trên hình chữ nhật mẫu (sai số re-projection < 5%).
- [ ] T15: Khi 4 điểm chuẩn bị suy biến (thẳng hàng hoặc trùng nhau): hệ thống từ chối ma trận, ném ngoại lệ DegenerateGeometryError.
- [ ] Ước lượng vận tốc xe chạy đều khớp với ground truth trong kịch bản tổng hợp.
- [ ] Unit tests pass.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_homography_speed.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-003
- **Blocks:** Không có
- **Related issues:** AIT-015

## 11. Risks and Edge Cases
Mặt đường dốc hoặc gồ ghề vi phạm giả định mặt phẳng (planar assumption); cần ghi chú rõ giới hạn hình học trong báo cáo.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/05_ai_model_design.md`
- `Docs/07_experiment_and_evaluation.md`

## 13. Definition of Done
- [ ] Module hình học và ước lượng tốc độ hoàn chỉnh.
- [ ] Ca kiểm thử T15 pass.
- [ ] Báo cáo giới hạn kỹ thuật được cập nhật.

## 14. Completion Evidence
Báo cáo thực nghiệm E10 đánh giá sai số ước lượng tốc độ trên dữ liệu mô phỏng.
