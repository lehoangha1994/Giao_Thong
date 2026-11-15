# AIT-002 [PERCEPTION] Tích hợp YOLO Detector Adapter và Benchmark Pretrained Trên Video Giao Thông

- **Type:** feature
- **Area:** perception
- **Priority:** P0
- **Milestone:** M1 (Tuần 3–4)
- **Traceability:** FR04; E01, E08; T01, T04
- **Nguồn:** Đề cương v3.1 Mục 3.1; `docs/05_ai_model_design.md`; `docs/07_experiment_and_evaluation.md`.

## 1. Bối cảnh và Mục tiêu
Phát hiện chính xác 5 nhóm đối tượng giao thông (xe máy, ô tô, xe buýt, xe tải, người) từ luồng video, lọc theo ngưỡng tin cậy và chuẩn hóa tọa độ hộp bao trước khi chuyển sang bộ theo dõi.

## 2. Phạm vi Công việc
- Xây dựng lớp `YOLODetector` kế thừa `BaseDetector`.
- Ánh xạ các nhãn COCO sang 5 danh mục giao thông chuẩn.
- Báo lỗi rõ ràng `model unavailable` khi thiếu tệp checkpoint; không dùng kết quả giả lập trong luồng sản xuất.

## 3. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Chạy phát hiện trên ảnh/frame mẫu trả về danh sách `DetectionRecord` có tọa độ chuẩn hóa $[0.0, 1.0]$.
- [ ] Xử lý an toàn khi không phát hiện thấy đối tượng nào (trả về danh sách rỗng, không crash).
- [ ] Chuẩn bị kịch bản đo đạc tốc độ suy luận FPS và mAP cho thí nghiệm E01 và E08.

## 4. Phụ thuộc và Tiến độ
- **Depends on:** AIT-001.
- **Blocks:** AIT-003.
- **Ước lượng:** 1.5 ngày công.

