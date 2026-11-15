# AIT-001 [CONTRACT] Chuẩn hóa Schema FrameRecord, Detection, Track, Event và Time Contract

- **Type:** feature
- **Area:** contracts
- **Priority:** P0 (Blocker)
- **Milestone:** M1 (Tuần 1–2)
- **Traceability:** FR01, FR18; T12
- **Nguồn:** Đề cương v3.1 Mục 3.1; `docs/04_system_architecture.md`; `docs/13_api_and_interface_contracts.md`.

## 1. Bối cảnh và Mục tiêu
Hệ thống xử lý video giao thông cần một hợp đồng dữ liệu chuẩn hóa, nghiêm ngặt giữa các tầng: Video Ingest $\rightarrow$ Perception $\rightarrow$ Tracking $\rightarrow$ Event Engine $\rightarrow$ Storage/API. Các trường dữ liệu `run_id`, `camera_id`, `stream_epoch`, `frame_sequence`, `source_timestamp` phải được thống nhất kiểu dữ liệu và ý nghĩa vật lý.

## 2. Phạm vi Công việc
- Định nghĩa các lớp Pydantic: `FrameRecord`, `DetectionRecord`, `TrackRecord`, `EventRecord`.
- Đảm bảo `run_id` ánh xạ thống nhất với `processing_run_id` trong cơ sở dữ liệu.
- Định nghĩa mốc thời gian nguồn `source_timestamp` độc lập hoàn toàn với thời gian thực thi của CPU.

## 3. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Schema `FrameRecord` chứa đủ 10 trường bắt buộc; ném lỗi khi kích thước ảnh $\le 0$.
- [ ] Schema `EventRecord` hỗ trợ đầy đủ các trạng thái `review_status` và `evidence_status` độc lập.
- [ ] Chạy bộ kiểm thử `tests/unit/test_contracts.py` đạt 100% PASS.
- [ ] T12: `source_timestamp` bất biến khi thay đổi tốc độ xử lý hoặc bước sampling.

## 4. Phụ thuộc và Tiến độ
- **Depends on:** Không có (Việc khởi đầu).
- **Blocks:** AIT-002, AIT-003, AIT-004, AIT-005.
- **Ước lượng:** 1 ngày công.

