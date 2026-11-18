# Hiện trạng triển khai

Cập nhật 15/11/2026 sau khi chỉnh bộ khung. Tài liệu này là nguồn ghi nhận năng lực thực tế; các bản thiết kế/backlog mô tả mục tiêu tiếp theo.

## Đã bổ sung vào bộ khung

- Cấu hình app/camera được kiểm tra bằng Pydantic, loader YAML/.env/env/overrides và đường dẫn theo gốc repository.
- Pipeline offline có adapter, trạng thái riêng theo run/camera/epoch, callback và đếm qua vạch.
- RunService/worker dùng hàng đợi DB, snapshot/hash đầu vào, artifact và trạng thái queued/processing/completed/failed.
- IoUTracker được đặt tên đúng; ByteTrackAdapter cũ chỉ là lớp tương thích, chưa là ByteTrack tham chiếu.
- Danh mục dữ liệu/splits, bộ ghép và đánh giá sự kiện, cấu hình thí nghiệm E03 và CLI.
- Docstring/comment tiếng Việt, README theo mô-đun và cây thư mục có chú thích.
- 18/11/2026: IoUTracker ghép chung các lớp xe (car/truck/bus/motorcycle) và chọn nhãn theo bỏ phiếu để detector đổi nhãn không sinh track/passage mới; ngưỡng độ tin cậy cấu hình được.
- 18/11/2026: PassageCounter đếm mỗi passage tối đa một lần trên mỗi vạch (theo hướng cắt đầu tiên); rung quanh vạch không còn sinh lượt chiều ngược.
- 18/11/2026: observations.jsonl không ghi lặp trajectory ở mỗi frame, kích thước tăng tuyến tính theo số frame/track.
- 18/11/2026: thêm `scripts/check_env.py` (kiểm tra môi trường chỉ đọc); chuẩn hóa thư mục `docs/`, gom prompt vào `prompts/`, thêm README quy tắc issue.

## Mức triển khai các chức năng

| Nhóm | Hiện trạng |
|---|---|
| FR01, FR03 | Có reader và cấu hình có validation; CLI/API/worker được kiểm thử bằng fixture, reader bằng AVI tự tạo |
| FR04 | Adapter YOLO và ánh xạ nhãn đã có; cần checkpoint/video thực và đo chất lượng |
| FR05 | Baseline IoU; chưa tích hợp/đánh giá ByteTrack và BoT-SORT tham chiếu |
| FR06 | Đếm theo vạch/hướng/lớp trong pipeline, lưu DB cuối run; chưa đo sai số video thật |
| FR07 | HSV classifier thử nghiệm, chưa nối mặc định hoặc đánh giá ảnh thật |
| FR08, FR09 | Rule thử nghiệm có test hẹp; cần sửa giới hạn trước khi nối worker |
| FR13 | Chống lặp khóa trong RAM; tự nối track đứt/đổi ID chưa hoàn thiện |
| FR14 | EvidenceBuilder thử nghiệm; chưa nối worker, chưa bảo đảm FPS/độ phủ clip/I/O |
| FR15 | Endpoint duyệt prototype; giao diện còn mô phỏng, chưa có history/auth |
| FR16 | Có API đọc counts/events; chưa có báo cáo xuất đầy đủ |
| FR18 | Snapshot/hash, metadata run, worker và artifact đã có; chưa recovery khi tắt cưỡng bức |
| FR02, FR10–12, FR17, FR19–22 | Còn trong lộ trình: RTSP, sai làn, mũ, OCR, RBAC, hình học, heatmap, runtime, streaming |

Cấu hình ROI/đèn/ngược chiều được kiểm tra nhưng đường chạy mặc định chỉ dùng vạch đếm. Chưa hoàn thành điều kiện nghiệm thu M1 từ video thật đến hồ sơ nghi vi phạm.

## Kiểm chứng hiện có

Bộ pytest gồm test synthetic, pipeline có adapter giả, SQLite/HTTP tạm và reader bằng video CFR tự tạo. Các lệnh và phạm vi xem tests/README.md. Kết quả pytest phải được ghi từ lần chạy thực, không quy đổi tỷ lệ pass thành Event F1.

T12 hiện có test reader thực bổ sung; test công thức kế thừa được ghi rõ giới hạn. T17/T18/T22 trước đây được mô tả là PASS toàn bộ nhưng chưa có nghiệm thu đầy đủ: pipeline mới chặn frame lặp/đảo thứ tự và worker có test lỗi ghi JSON, song chưa chứng minh toàn bộ evidence/DB failure ở từng yêu cầu.

## Thí nghiệm và chất lượng

E01–E12 chưa có báo cáo chất lượng trên video giao thông có nhãn độc lập. Bộ đánh giá mới có ví dụ synthetic để xác minh cách tính TP/FP/FN/P/R/F1. Không công bố Event F1=1.0 hay lỗi chống trùng 0% từ unit test.

## Các bước triển khai tiếp

1. Chọn video/camera, gán nhãn và chạy baseline detector/IoU.
2. Bọc tracker tham chiếu và xây baseline/ablation cho E03/E04.
3. Hoàn thiện xác nhận vượt đỏ, ROI ngược chiều và liên kết lượt xe.
4. Sửa và tích hợp evidence, API media, frontend thật, review history/RBAC.
5. Mở rộng các FR theo điều kiện dữ liệu và đề cương.
