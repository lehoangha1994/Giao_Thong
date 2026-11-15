# AIT-010 [SECURITY] Kiểm soát Truy cập Phân quyền RBAC và Bảo vệ Quyền Riêng tư Biển số xe

- **Type:** security
- **Area:** security
- **Priority:** P1
- **Milestone:** M2 (Tuần 13–14)
- **Traceability:** FR17; T23
- **Nguồn:** Đề cương v3.1 Mục 3.1; `docs/14_security_privacy_and_responsible_ai.md`.

## 1. Bối cảnh và Mục tiêu
Thiết lập cơ chế xác thực JWT và phân quyền người dùng (RBAC) với 3 vai trò: Viewer, Reviewer, Admin. Bảo vệ dữ liệu nhạy cảm (biển số xe) và ngăn chặn truy cập trái phép vào kho bằng chứng.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] **T23:** Người dùng vai trò Viewer gửi yêu cầu duyệt vi phạm $\rightarrow$ Máy chủ trả về HTTP 403 Forbidden.
- [ ] URL kết nối RTSP chứa mật khẩu không bị rò rỉ trong log hoặc response API.
- [ ] Giới hạn đọc/ghi tệp nghiêm ngặt trong `STORAGE_ROOT`.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-009.
- **Blocks:** Không có.
- **Ước lượng:** 1.5 ngày công.

