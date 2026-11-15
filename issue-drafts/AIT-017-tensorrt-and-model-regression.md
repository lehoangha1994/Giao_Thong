# AIT-017 [RUNTIME] Tối ưu hóa Suy luận TensorRT FP16/INT8 và Kiểm tra Hồi quy Mô hình

- **Type:** optimization / research
- **Area:** runtime
- **Priority:** P2
- **Milestone:** M3 (Tuần 19–20)
- **Traceability:** FR21; E08, E11; T16
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/07_experiment_and_evaluation.md`.

## 1. Bối cảnh và Mục tiêu (Thí nghiệm E11)
Chuyển đổi mô hình PyTorch FP32 sang ONNX Runtime và TensorRT FP16 / INT8 nhằm tăng tốc độ xử lý khung hình trên phần cứng GPU NVIDIA. Thiết lập quy trình kiểm tra hồi quy để đảm bảo việc lượng tử hóa không làm giảm độ chính xác vượt mức cho phép.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Xuất mô hình YOLO thành công sang định dạng TensorRT Engine trên môi trường đích.
- [ ] **T16:** So sánh ma trận dự đoán giữa mô hình gốc FP32 và mô hình lượng tử hóa INT8 trên 100 ảnh kiểm thử $\rightarrow$ Độ suy giảm mAP@50 không vượt quá $2.0\%$.
- [ ] Đo lường độ trễ suy luận p50/p95 (ms) và mức tiêu thụ VRAM tại thí nghiệm E11.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-002.
- **Blocks:** AIT-018.
- **Ước lượng:** 2 ngày công.

