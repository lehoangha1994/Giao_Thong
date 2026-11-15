# Backend và worker

Backend quản lý vòng đời tác vụ, persistence và API. Mã phân tích video nằm trong processing; API không thực hiện inference trong request.

## Thành phần

- api/main.py: tạo run, đọc trạng thái/manifest/counts/events, duyệt thử nghiệm, health DB.
- api/schemas.py: request/response đúng năng lực đang hỗ trợ.
- services/run_service.py: kiểm tra file và checkpoint, lưu snapshot/hash, tạo queued.
- workers/run_worker.py: claim queued bằng cập nhật có điều kiện, gọi pipeline, lưu kết quả.
- db/models.py: ProcessingRun, RunManifest, TrafficEvent, PassageCountRecord.
- db/session.py: cấu hình chung và session cho từng request/tác vụ.

## Vòng đời

queued → processing → completed hoặc failed. Run chỉ được claim một lần; mỗi lần chạy lại tạo run_id mới. Ctrl+C trong worker đánh dấu failed trước khi thoát. Nếu tiến trình bị tắt cưỡng bức/mất điện, run có thể còn processing; cơ chế heartbeat/recovery chưa được triển khai.

RunManifest là bảng bổ sung nên init_db chỉ tạo bảng còn thiếu, không xóa hay đổi cột dữ liệu cũ. Những thay đổi schema tiếp theo phải được triển khai bằng migration có phiên bản; create_all không thay thế migration.

## Artifact và transaction

Worker dùng camera/app snapshot thay vì đọc lại YAML. Hash video/checkpoint và dấu vết mã được kiểm tra trước thực thi. Manifest ghi môi trường enqueue; execution.json ghi môi trường worker thực tế.

Chi tiết frame được ghi JSONL từng dòng; tổng đếm và trạng thái completed được commit trong một transaction DB. Artifact có thể được ghi trước transaction cuối; chỉ coi run thành công khi DB báo completed. File .partial/failure.json chỉ ra phiên dang dở hoặc thất bại.

## Phạm vi hiện tại

Worker mặc định chỉ nhận source_type=file, tracker iou, perception/counting. Cấu hình ROI/đèn/ngược chiều được kiểm tra nhưng chưa áp dụng trong đường chạy này. Callback và rule interface dành cho tích hợp tiếp theo.

Review API là prototype chưa có đăng nhập, RBAC, history hoặc idempotency hoàn chỉnh. Nó chưa phục vụ nghiệm thu phân quyền. Evidence chưa có endpoint media. Mặc định chạy localhost để phát triển.

## Lệnh

```powershell
python -m scripts.serve_api --reload
python -m backend.workers.run_worker --once
python -m scripts.run_offline --help
```
