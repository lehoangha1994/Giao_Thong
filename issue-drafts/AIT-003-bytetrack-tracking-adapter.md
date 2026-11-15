# AIT-003 [TRACKING] Adapter ByteTrack vs BoT-SORT trên Cùng Detection Batch

- **Type:** feature / research
- **Area:** tracking
- **Priority:** P0
- **Milestone:** M1 (Tuần 3–4)
- **Traceability:** FR05; E02; T08
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/05_ai_model_design.md`; `docs/07_experiment_and_evaluation.md`.

## 1. Bối cảnh và Mục tiêu
Duy trì ID và lịch sử quỹ đạo của phương tiện xuyên suốt các khung hình; xử lý hiện tượng che khuất tạm thời bằng cơ chế two-stage association của ByteTrack. Xây dựng adapter dùng chung interface để so sánh với BoT-SORT tại thí nghiệm E02.

## 2. Phạm vi Công việc
- Xây dựng `ByteTrackAdapter` kế thừa `BaseTracker`.
- Điểm đại diện quỹ đạo tính tại điểm chính giữa đáy hộp bao (`bottom_center_point`).
- Duy trì bộ đệm `frames_lost` và chuyển trạng thái `active` $\rightarrow$ `lost` $\rightarrow$ `finished`.

## 3. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Chạy tracking liên tục qua 100 khung hình trên chuỗi detection mẫu.
- [ ] Xử lý hiện tượng mất dấu: duy trì ID cũ nếu phương tiện xuất hiện lại trong vòng 30 khung hình.
- [ ] Hỗ trợ lệnh `reset()` khi khởi tạo `stream_epoch` mới (T19).

## 4. Phụ thuộc và Tiến độ
- **Depends on:** AIT-001, AIT-002.
- **Blocks:** AIT-004, AIT-005, AIT-006.
- **Ước lượng:** 1.5 ngày công.

