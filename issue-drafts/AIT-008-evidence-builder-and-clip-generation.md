# AIT-008 [EVIDENCE] Đóng gói Hồ sơ Bằng chứng: Ảnh Chú thích, Crop và Clip Ngữ cảnh

- **Type:** feature
- **Area:** evidence
- **Priority:** P0
- **Milestone:** M1
- **Traceability:** FR14; T12, T17, T22
- **Source of Truth:** Đề cương v3.1 Mục 3.1; docs/01_requirements.md; docs/04_system_architecture.md

---

## 1. Context
Hồ sơ vi phạm gửi cho người vận hành duyệt phải có đầy đủ chứng cứ pháp lý trực quan: (1) Ảnh toàn cảnh có vẽ bounding box, vạch dừng, đèn tín hiệu và quỹ đạo; (2) Ảnh cắt phóng to phương tiện vi phạm; (3) Đoạn video clip ngữ cảnh ghi nhận diễn biến trước và sau vi phạm (thường 5-7 giây).

## 2. Objective
Xây dựng EvidenceBuilder lấy khung hình từ bộ đệm tuần hoàn FrameBuffer, tạo ảnh chú thích, ảnh crop và trích xuất video clip MP4 lưu vào kho lưu trữ có quản lý.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1; docs/01_requirements.md; docs/04_system_architecture.md
- **Mã yêu cầu (FR/E/T):** `FR14; T12, T17, T22`
- **Thành phần kiến trúc:** area:evidence

## 4. Scope

### In Scope
- Quản lý bộ đệm khung hình tuần hoàn RingFrameBuffer trong bộ nhớ.
- Trích xuất ảnh thời điểm vi phạm (keyframe), vẽ chú thích lớp phủ (overlay annotations).
- Crop ảnh phương tiện vi phạm kèm lề biên an toàn.
- Ghi video clip ngữ cảnh (trước 2 giây, sau 3 giây) ra định dạng MP4 H.264 qua OpenCV VideoWriter.
- Cập nhật đường dẫn file và trạng thái evidence_status trong EventRecord.

### Out of Scope
- Không truyền phát WebRTC trong module này (thuộc M3).
- Không nhận diện biển số OCR (thuộc AIT-012).

## 5. Technical Requirements
- Bắt lỗi an toàn khi ghi đĩa hoặc hết dung lượng (T22): retry có giới hạn, đánh dấu evidence_status='failed', không làm sập tiến trình pipeline.
- T17: Khi khung hình yêu cầu đã bị đẩy ra khỏi FrameBuffer (expired): ghi nhận lỗi rõ ràng FrameBufferExpiredError, lưu ảnh tĩnh thay thế.
- T12: Đoạn clip trích xuất đúng khoảng thời gian nguồn [t_event - pre, t_event + post], không vượt quá thời lượng video nguồn.
- Lưu file theo cấu trúc phân cấp: storage/evidence/{run_id}/{event_id}/.

## 6. Implementation Plan
1. Rà soát và hoàn thiện processing/source/frame_buffer.py.
2. Hoàn thiện processing/evidence/builder.py với các hàm render_annotation, crop_vehicle, build_clip.
3. Xử lý cơ chế retry và quản lý thư mục đích an toàn.
4. Viết tests/integration/test_timestamp_invariance.py và tests cho frame buffer.

## 7. Deliverables
- `processing/source/frame_buffer.py`
- `processing/evidence/builder.py`
- `tests/integration/test_timestamp_invariance.py`

## 8. Acceptance Criteria
- [ ] Khi có sự kiện vi phạm: sinh đầy đủ 3 tệp (full_annotated.jpg, vehicle_crop.jpg, context_clip.mp4).
- [ ] Video clip có thể mở và phát bình thường bằng các trình phát đa phương tiện tiêu chuẩn.
- [ ] T17: Khi frame_ref hết hạn: trả về mã lỗi rõ ràng, không truy cập con trỏ rác.
- [ ] T22: Lỗi I/O ổ đĩa: bắt ngoại lệ an toàn, cập nhật evidence_status='failed', ghi log chi tiết.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/integration/test_timestamp_invariance.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-005, AIT-006, AIT-007
- **Blocks:** AIT-009
- **Related issues:** AIT-008

## 11. Risks and Edge Cases
Ghi video MP4 thời gian thực bằng VideoWriter trên CPU có thể gây nghẽn I/O làm chậm pipeline; cần thiết kế ghi bất đồng bộ (async worker thread).

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `docs/01_requirements.md`
- `docs/04_system_architecture.md`

## 13. Definition of Done
- [ ] EvidenceBuilder tạo đủ ảnh tĩnh và video clip.
- [ ] Cơ chế xử lý ngoại lệ I/O đạt yêu cầu.
- [ ] Kiểm thử tích hợp pass.

## 14. Completion Evidence
Mẫu hồ sơ bằng chứng (ảnh + clip MP4) được trích xuất thành công và kiểm tra tính toàn vẹn.
