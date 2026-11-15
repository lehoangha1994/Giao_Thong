# AIT-017 [RUNTIME] Tối ưu hóa Suy luận TensorRT FP16/INT8 và Kiểm tra Hồi quy Mô hình

- **Type:** optimization
- **Area:** perception
- **Priority:** P2
- **Milestone:** M3
- **Traceability:** FR21; E08, E11; T16
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E08, E11); Docs/12_deployment_and_mlops.md; Docs/07_experiment_and_evaluation.md

---

## 1. Context
Để phục vụ xử lý thời gian thực trên các thiết bị biên (Edge AI như NVIDIA Jetson) hoặc máy chủ GPU, mô hình phát hiện đối tượng cần được tối ưu hóa runtime thông qua chuyển đổi sang ONNX và TensorRT (FP16 / INT8). Quá trình lượng tử hóa có thể gây suy giảm chất lượng phát hiện, do đó bắt buộc phải có quy trình kiểm tra hồi quy chất lượng (Regression Test).

## 2. Objective
Thiết lập pipeline export mô hình YOLO sang ONNX và TensorRT engine, thực hiện benchmark tốc độ suy luận (latency, FPS, VRAM) và kiểm định hồi quy mAP không bị suy giảm quá ngưỡng cho phép.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E08, E11)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E08, E11); Docs/12_deployment_and_mlops.md; Docs/07_experiment_and_evaluation.md
- **Mã yêu cầu (FR/E/T):** `FR21; E08, E11; T16`
- **Thành phần kiến trúc:** area:perception

## 4. Scope

### In Scope
- Export mô hình PyTorch (.pt) sang ONNX và TensorRT engine (.engine).
- Benchmark so sánh tốc độ trên cùng phần cứng: PyTorch FP32 vs ONNX Runtime vs TensorRT FP16.
- T16: Đo độ lệch dự đoán giữa mô hình gốc và mô hình lượng tử hóa trên cùng tập ảnh kiểm thử; phát hiện sai khác hồi quy trước khi chọn engine triển khai.
- Fallback an toàn sang ONNX Runtime hoặc PyTorch CPU khi môi trường không có GPU NVIDIA.

### Out of Scope
- Không bắt buộc lượng tử hóa INT8 nếu không có bộ hiệu chuẩn calibration dataset đầy đủ.
- Không can thiệp vào kiến trúc tầng sâu của model.

## 5. Technical Requirements
- Chỉ số đo lường: Latency p50, p95 (ms), Throughput (FPS), GPU VRAM (MB).
- Tiêu chuẩn hồi quy: mAP50 của TensorRT FP16 không giảm quá 1.0% so với PyTorch FP32.
- Mọi tham số export (input resolution, dynamic batching) phải được cấu hình hóa.

## 6. Implementation Plan
1. Xây dựng scripts/export_tensorrt.py hỗ trợ export và benchmark.
2. Cài đặt adapter TensorRTDetector trong ai/detection/tensorrt_detector.py.
3. Xây dựng bộ so sánh hồi quy dự đoán trong evaluation/regression.py.
4. Viết tests/integration/test_model_regression.py kiểm tra T16.

## 7. Deliverables
- `scripts/export_tensorrt.py`
- `evaluation/regression.py`
- `tests/integration/test_model_regression.py`

## 8. Acceptance Criteria
- [ ] Xuất thành công mô hình sang định dạng ONNX hợp lệ.
- [ ] T16: Bộ kiểm tra hồi quy phát hiện và cảnh báo chính xác khi kết quả dự đoán của model lượng tử hóa bị trôi lệch so với bản gốc.
- [ ] Tốc độ suy luận của TensorRT FP16 tăng tối thiểu 1.5x so với PyTorch FP32 trên GPU tương thích.
- [ ] Unit/Integration tests pass.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/integration/test_model_regression.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-002
- **Blocks:** AIT-018
- **Related issues:** AIT-017

## 11. Risks and Edge Cases
Môi trường máy phát triển của một số thành viên không có GPU NVIDIA; cần đảm bảo pipeline kiểm thử có mock hoặc fallback sang ONNX CPU.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/12_deployment_and_mlops.md`
- `Docs/07_experiment_and_evaluation.md`

## 13. Definition of Done
- [ ] Quy trình export và benchmark hoạt động.
- [ ] Ca kiểm tra hồi quy T16 được thực hiện.
- [ ] Báo cáo số liệu E11 được ghi nhận trung thực.

## 14. Completion Evidence
Báo cáo thực nghiệm E11 so sánh PyTorch FP32 vs ONNX vs TensorRT (FPS, Latency, mAP).
