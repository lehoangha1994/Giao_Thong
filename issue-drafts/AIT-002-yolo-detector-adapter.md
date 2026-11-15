# AIT-002 [PERCEPTION] Tích hợp YOLO Detector Adapter và Benchmark Pretrained Trên Video Giao Thông

- **Type:** feature
- **Area:** perception
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR04; E01, E08; T01, T04
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E01); Docs/05_ai_model_design.md; Docs/07_experiment_and_evaluation.md

---

## 1. Context
Tầng nhận thức (Perception) chịu trách nhiệm phát hiện các phương tiện giao thông (xe máy, ô tô, xe buýt, xe tải) và người đi bộ từ các khung hình video. Cần một adapter chuẩn hóa trừu tượng hóa thư viện Ultralytics YOLO để có thể hoán đổi các phiên bản (YOLOv8, YOLOv9, YOLOv11) mà không ảnh hưởng tới đường ống xử lý.

## 2. Objective
Xây dựng YOLO Detector Adapter tuân thủ BaseDetector interface, thực hiện ánh xạ nhãn COCO sang danh mục phương tiện giao thông chuẩn của dự án và chạy benchmark sơ bộ.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E01)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E01); Docs/05_ai_model_design.md; Docs/07_experiment_and_evaluation.md
- **Mã yêu cầu (FR/E/T):** `FR04; E01, E08; T01, T04`
- **Thành phần kiến trúc:** area:perception

## 4. Scope

### In Scope
- Triển khai YOLODetector trong ai/detection/yolo_detector.py kế thừa BaseDetector.
- Ánh xạ nhãn COCO: 0->pedestrian, 1->bicycle, 2->car, 3->motorcycle, 5->bus, 7->truck.
- Hỗ trợ cấu hình device (cpu, cuda), confidence threshold, iou threshold và image size.
- Chuyển đổi kết quả inference thành danh sách DetectionRecord chuẩn.

### Out of Scope
- Không thực hiện fine-tune model trên tập dữ liệu mới trong issue này (thuộc E01 tương lai).
- Không can thiệp vào thuật toán tracking.

## 5. Technical Requirements
- Đầu vào: FrameRecord kèm ảnh numpy ndarray (BGR).
- Đầu ra: List[DetectionRecord] với tọa độ pixel gốc của khung hình.
- Xử lý khi không có phát hiện nào: trả về list rỗng, không ném lỗi.
- Bộ nhớ GPU được giải phóng và batch size phù hợp tài nguyên.

## 6. Implementation Plan
1. Hoàn thiện ai/detection/base.py với abstract method detect(frame: FrameRecord, image: np.ndarray).
2. Hoàn thiện ai/detection/yolo_detector.py sử dụng ultralytics YOLO hoặc giả lập mock khi thiếu weights.
3. Xây dựng bộ ánh xạ nhãn configs/loader.py hỗ trợ custom label mapping.
4. Viết tests/unit/test_yolo_label_mapping.py kiểm tra đúng nhãn và toạ độ.

## 7. Deliverables
- `ai/detection/base.py`
- `ai/detection/yolo_detector.py`
- `tests/unit/test_yolo_label_mapping.py`

## 8. Acceptance Criteria
- [ ] YOLODetector trả về danh sách DetectionRecord với đúng tọa độ bounding box.
- [ ] Các nhãn COCO không liên quan (dog, cat, chair...) bị loại bỏ hoàn toàn.
- [ ] Nhãn xe máy, ô tô, xe tải, xe buýt được ánh xạ chính xác vào enum VehicleClass.
- [ ] Chạy tests/unit/test_yolo_label_mapping.py đạt 100% PASS.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_yolo_label_mapping.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-001
- **Blocks:** AIT-003, AIT-017
- **Related issues:** AIT-002

## 11. Risks and Edge Cases
Thiếu weights pretrained tải tự động khi chạy offline không có mạng; cần fallback sang cơ chế chỉ định đường dẫn checkpoint cục bộ.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/05_ai_model_design.md`
- `Docs/07_experiment_and_evaluation.md`

## 13. Definition of Done
- [ ] Acceptance Criteria hoàn thành.
- [ ] Hỗ trợ cả chế độ mock/offline và chế độ tải model thực tế.
- [ ] Unit tests pass.

## 14. Completion Evidence
Log kiểm thử pytest test_yolo_label_mapping.py và benchmark FPS trên CPU/GPU.
