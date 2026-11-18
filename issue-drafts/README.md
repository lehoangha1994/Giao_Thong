# Bản nháp issue (AIT-001 … AIT-018)

Mỗi file trong thư mục này là nội dung gốc của một issue GitHub, được sinh theo prompt [03](../prompts/traffic-ai/03-github-issue-engineering.md). Bản nháp là nguồn để tạo hoặc cập nhật issue; khi nội dung issue thay đổi, sửa bản nháp trước rồi đồng bộ lên GitHub.

- Danh mục đầy đủ (milestone, ưu tiên, phụ thuộc, ước lượng): [docs/project-management/issue-catalog.md](../docs/project-management/issue-catalog.md)
- Ánh xạ bản nháp → số issue GitHub: [docs/project-management/draft-to-github.json](../docs/project-management/draft-to-github.json) (đồng bộ lần cuối 15/11/2026)
- Quy tắc quản lý issue (DoR, DoD, nhãn, liên kết PR): [docs/project-management/README.md](../docs/project-management/README.md)

## Quy ước đặt tên

`AIT-NNN-ten-ngan-bang-tieng-anh.md`. Mã `AIT-NNN` không tái sử dụng, kể cả khi issue bị hủy. Tiêu đề issue bắt đầu bằng nhóm việc trong ngoặc vuông, ví dụ `[EVENT]`, `[TRACKING]`, `[BACKEND]`.

## Cấu trúc bắt buộc của một bản nháp

Mọi bản nháp có đủ 14 mục, theo đúng thứ tự:

1. Context · 2. Objective · 3. Source of Truth · 4. Scope (In/Out) · 5. Technical Requirements · 6. Implementation Plan · 7. Deliverables · 8. Acceptance Criteria · 9. Verification and Testing · 10. Dependencies · 11. Risks and Edge Cases · 12. Documentation Requirements · 13. Definition of Done · 14. Completion Evidence

Mục 3 phải dẫn tới tài liệu cụ thể trong `docs/` và mã yêu cầu (FRxx, Exx, Txx). Mục 8 phải kiểm chứng được bằng test, lệnh hoặc số đo; không dùng mô tả cảm tính.

## Danh sách theo milestone

| Milestone | Bản nháp |
|---|---|
| M1 (tuần 1–8) | [AIT-001](AIT-001-contracts-and-time-base.md) · [AIT-002](AIT-002-yolo-detector-adapter.md) · [AIT-003](AIT-003-bytetrack-tracking-adapter.md) · [AIT-004](AIT-004-finite-line-crossing-and-passage-counter.md) · [AIT-005](AIT-005-red-light-violation-engine.md) · [AIT-006](AIT-006-wrong-way-violation-engine.md) · [AIT-007](AIT-007-passage-deduplication.md) · [AIT-008](AIT-008-evidence-builder-and-clip-generation.md) · [AIT-009](AIT-009-backend-api-and-review-workflow.md) |
| M2 (tuần 9–16) | [AIT-010](AIT-010-security-rbac-and-privacy.md) · [AIT-011](AIT-011-helmet-detection-and-association.md) · [AIT-012](AIT-012-plate-detection-and-ocr.md) · [AIT-013](AIT-013-lane-violation-engine.md) · [AIT-014](AIT-014-rtsp-streaming-and-recovery.md) · [AIT-016](AIT-016-traffic-heatmap-and-analytics.md) |
| M3 (tuần 17–24) | [AIT-015](AIT-015-homography-and-speed-estimation.md) · [AIT-017](AIT-017-tensorrt-and-model-regression.md) · [AIT-018](AIT-018-docker-compose-and-webrtc-streaming.md) |
