# AIT-012 [OCR] Nhận diện Biển số xe và Trích xuất Ký tự OCR theo Quy chuẩn Việt Nam

- **Type:** feature
- **Area:** perception
- **Priority:** P1
- **Milestone:** M2
- **Traceability:** FR12; E06; T14
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E06); docs/05_ai_model_design.md; docs/07_experiment_and_evaluation.md

---

## 1. Context
Hồ sơ vi phạm cần trích xuất biển số xe để hỗ trợ người vận hành tra cứu. Biển số xe Việt Nam có cả dạng 1 dòng (ô tô) và 2 dòng (xe máy, ô tô vuông), chất lượng ảnh có thể bị mờ, lóa hoặc góc nghiêng. Hệ thống cần phát hiện vùng biển, nắn chỉnh góc và OCR ký tự mà không được ép regex khi thiếu căn cứ.

## 2. Objective
Xây dựng pipeline License Plate Recognition (LPR) gồm: phát hiện vị trí biển số, căn chỉnh góc (affine/warp), OCR ký tự thô, và kiểm tra định dạng biển số Việt Nam.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E06)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E06); docs/05_ai_model_design.md; docs/07_experiment_and_evaluation.md
- **Mã yêu cầu (FR/E/T):** `FR12; E06; T14`
- **Thành phần kiến trúc:** area:perception

## 4. Scope

### In Scope
- Mô hình phát hiện biển số xe (Plate Detector).
- Tiền xử lý: xoay thẳng, tăng độ tương phản.
- Trích xuất OCR: trả về chuỗi ký tự raw kèm độ tin cậy từng ký tự.
- T14: Biển số mờ, mất góc hoặc không theo mẫu chuẩn: giữ nguyên raw text và gắn cờ thiếu căn cứ, tuyệt đối không ép regex hay bịa ký tự.

### Out of Scope
- Không tra cứu cơ sở dữ liệu đăng kiểm quốc gia (nằm ngoài phạm vi hệ thống).
- Không cam kết đọc được biển số bị bùn đất che lấp hoàn toàn.

## 5. Technical Requirements
- Hỗ trợ cả biển số 1 dòng và 2 dòng.
- Định dạng chuẩn Việt Nam: Mã tỉnh (2 số) + Seri (1-2 chữ/số) + Dãy số (4-5 số).
- Kết hợp kết quả OCR từ nhiều khung hình trong cùng track để chọn ứng viên có độ tin cậy cao nhất (multi-frame voting).
- Lưu ảnh crop biển số vào hồ sơ bằng chứng.

## 6. Implementation Plan
1. Thiết kế ai/detection/plate_detector.py.
2. Tích hợp engine OCR nhẹ (PaddleOCR / EasyOCR / Tesseract).
3. Xây dựng bộ kiểm định quy chuẩn biển số Việt Nam trong ai/ocr/vn_plate_rules.py.
4. Viết tests/unit/test_ocr_plate.py kiểm tra các trường hợp chuẩn và ca biên T14.

## 7. Deliverables
- `ai/detection/plate_detector.py`
- `ai/ocr/vn_plate_rules.py`
- `tests/unit/test_ocr_plate.py`

## 8. Acceptance Criteria
- [ ] Trích xuất đúng biển số rõ nét trên ảnh test chuẩn.
- [ ] T14: Khi biển số mờ hoặc ngoài quy chuẩn, hệ thống lưu raw text kèm cờ unverified, không tự động sửa sai ký tự.
- [ ] Ảnh crop biển số được lưu trữ cùng hồ sơ vi phạm.
- [ ] Unit tests pass.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_ocr_plate.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-002, AIT-003
- **Blocks:** Không có
- **Related issues:** AIT-012

## 11. Risks and Edge Cases
OCR chạy chậm trên CPU gây nghẽn; cần chỉ kích hoạt OCR trên keyframe tại thời điểm cắt vạch vi phạm, không chạy trên mọi frame.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `docs/05_ai_model_design.md`
- `docs/07_experiment_and_evaluation.md`

## 13. Definition of Done
- [ ] Pipeline phát hiện và đọc biển số hoạt động.
- [ ] Ca kiểm thử T14 được xác nhận.
- [ ] Unit tests pass.

## 14. Completion Evidence
Báo cáo thử nghiệm E06 so sánh tỷ lệ nhận diện raw vs quy chuẩn đa khung hình.
