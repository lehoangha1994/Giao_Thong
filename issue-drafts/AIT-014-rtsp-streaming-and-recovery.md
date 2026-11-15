# AIT-014 [STREAMING] Kết nối Luồng RTSP Trực tiếp với Cơ chế Tự Phục hồi và Epoch Mới

- **Type:** feature
- **Area:** streaming
- **Priority:** P1
- **Milestone:** M2
- **Traceability:** FR02; E09; T19, T21
- **Source of Truth:** Đề cương v3.1 Mục 3.1 & Mục 4 (E09); Docs/01_requirements.md; Docs/04_system_architecture.md

---

## 1. Context
Trong môi trường vận hành thực tế, camera giao thông truyền dữ liệu qua mạng thông qua giao thức RTSP. Luồng mạng có thể bị gián đoạn, rớt gói tin hoặc mất kết nối đột ngột. Hệ thống phải có khả năng tự phát hiện đứt kết nối, tự động kết nối lại (auto-reconnect) và cấp phát epoch mới để cô lập trạng thái theo dõi.

## 2. Objective
Xây dựng RTSPVideoSource hỗ trợ kết nối luồng camera mạng, phát hiện gián đoạn, tự phục hồi với exponential backoff và khởi tạo stream_epoch mới để bảo đảm an toàn dữ liệu.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1 & Mục 4 (E09)`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1 & Mục 4 (E09); Docs/01_requirements.md; Docs/04_system_architecture.md
- **Mã yêu cầu (FR/E/T):** `FR02; E09; T19, T21`
- **Thành phần kiến trúc:** area:streaming

## 4. Scope

### In Scope
- Đọc luồng RTSP qua OpenCV / PyAV.
- Phát hiện mất luồng (timeout không nhận được frame mới sau N giây).
- Cơ chế tự kết nối lại có backoff và giới hạn số lần thử.
- T19: Khi kết nối lại thành công, tăng stream_epoch, reset trạng thái tracker cục bộ, không nối track sai qua khoảng mất dữ liệu.

### Out of Scope
- Không cấu hình phần cứng camera IP vật lý.
- Không sửa lỗi đường truyền mạng vật lý của nhà mạng.

## 5. Technical Requirements
- Bộ đệm nhận frame RTSP giới hạn dung lượng để tránh tích lũy độ trễ (latency accumulation).
- T21: Cơ chế drop frame có kiểm soát khi pipeline phân tích chậm hơn tốc độ luồng trực tiếp.
- Ghi nhận mốc thời gian mất kết nối và mốc kết nối lại vào nhật ký hệ thống.

## 6. Implementation Plan
1. Xây dựng processing/source/rtsp_stream.py kế thừa BaseSource.
2. Tích hợp luồng thread riêng giải mã frame (producer-consumer pattern) với queue dung lượng nhỏ.
3. Xử lý sự kiện reconnect và tăng stream_epoch.
4. Viết tests giả lập mất kết nối mạng và kiểm tra epoch mới (T19).

## 7. Deliverables
- `processing/source/rtsp_stream.py`
- `tests/integration/test_rtsp_recovery.py`

## 8. Acceptance Criteria
- [ ] Kết nối thành công luồng RTSP mẫu và đẩy frame vào pipeline.
- [ ] T19: Khi luồng bị ngắt đột ngột: hệ thống không bị crash, tự động thử kết nối lại; khi có luồng trở lại, tăng stream_epoch và xử lý bình thường.
- [ ] Không nối nhầm track ID trước và sau thời điểm mất kết nối.
- [ ] Unit/Integration tests pass.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/integration/test_rtsp_recovery.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-001, AIT-003
- **Blocks:** AIT-018
- **Related issues:** AIT-014

## 11. Risks and Edge Cases
FFmpeg/OpenCV bị treo vô tận khi socket RTSP bị đóng băng; bắt buộc thiết lập timeout tham số kết nối (stimeout/rtsp_transport tcp).

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/01_requirements.md`
- `Docs/15_troubleshooting_and_operations.md`

## 13. Definition of Done
- [ ] Module RTSP tự phục hồi hoạt động ổn định.
- [ ] Ca kiểm thử T19 được xác nhận.
- [ ] Tests pass.

## 14. Completion Evidence
Báo cáo thử nghiệm E09 so sánh luồng offline vs luồng RTSP có gián đoạn giả lập.
