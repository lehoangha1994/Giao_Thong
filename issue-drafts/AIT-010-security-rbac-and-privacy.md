# AIT-010 [SECURITY] Kiểm soát Truy cập Phân quyền RBAC và Bảo vệ Quyền Riêng tư Biển số xe

- **Type:** security
- **Area:** backend
- **Priority:** P1
- **Milestone:** M2
- **Traceability:** FR17; T23
- **Source of Truth:** Đề cương v3.1 Mục 3.1; docs/14_security_privacy_and_responsible_ai.md; docs/13_api_and_interface_contracts.md

---

## 1. Context
Hệ thống giám sát giao thông xử lý thông tin cá nhân nhạy cảm (biển số xe, hình ảnh người tham gia giao thông). Cần cơ chế kiểm soát truy cập dựa trên vai trò (RBAC: Admin, Operator, Viewer), xác thực token an toàn và chính sách bảo vệ dữ liệu riêng tư (làm mờ biển số đối với người xem không có thẩm quyền).

## 2. Objective
Tích hợp xác thực JWT, phân quyền RBAC vào các API endpoint nhạy cảm, và cơ chế ẩn/làm mờ thông tin cá nhân theo chính sách quyền riêng tư.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1; docs/14_security_privacy_and_responsible_ai.md; docs/13_api_and_interface_contracts.md
- **Mã yêu cầu (FR/E/T):** `FR17; T23`
- **Thành phần kiến trúc:** area:backend

## 4. Scope

### In Scope
- Xác thực người dùng qua JWT bearer token.
- Phân quyền theo vai trò: Admin (toàn quyền cấu hình camera, run), Operator (xem và duyệt sự kiện), Viewer (chỉ xem thống kê tổng hợp).
- Che giấu thông tin biển số xe đầy đủ đối với vai trò không được cấp phép.
- T23: Chặn các truy cập trái quyền vào file bằng chứng và API tạo run.

### Out of Scope
- Không tích hợp SSO cấp doanh nghiệp (LDAP/OAuth2 Google) trong phạm vi đồ án.
- Không mã hóa video lưu trữ ở mức phần cứng.

## 5. Technical Requirements
- FastAPI Security OAuth2PasswordBearer kết hợp PyJWT và passlib bcrypt.
- Middleware kiểm tra role trên từng router.
- Bảo vệ thư mục storage: file bằng chứng chỉ tải được khi có token hợp lệ.
- Log nhật ký kiểm toán (Audit Log) ghi nhận người duyệt, thời gian và địa chỉ IP.

## 6. Implementation Plan
1. Thêm bảng UserModel và Role enum trong backend/db/models.py.
2. Viết module xác thực auth.py với hàm create_access_token và get_current_user.
3. Gắn dependencies Depends(get_current_active_user) vào các endpoint trong main.py.
4. Viết tests kiểm thử truy cập hợp lệ và trái quyền (T23).

## 7. Deliverables
- `backend/core/security.py`
- `backend/api/auth.py`
- `tests/integration/test_security_rbac.py`

## 8. Acceptance Criteria
- [ ] Truy cập endpoint bảo vệ mà không có token -> trả về 401 Unauthorized.
- [ ] Tài khoản vai trò Viewer cố gắng gọi POST /review -> trả về 403 Forbidden.
- [ ] Operator và Admin đăng nhập thành công nhận JWT token hợp lệ.
- [ ] T23: Kiểm tra server ngăn chặn toàn bộ các hành vi vượt quyền truy xuất bằng chứng.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/integration/test_security_rbac.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-009
- **Blocks:** Không có
- **Related issues:** AIT-010

## 11. Risks and Edge Cases
Lộ secret key mã hóa JWT; bắt buộc đọc SECRET_KEY từ biến môi trường, không hardcode trong mã nguồn.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `docs/14_security_privacy_and_responsible_ai.md`

## 13. Definition of Done
- [ ] RBAC hoạt động đầy đủ trên các nhóm API.
- [ ] Không hardcode secret hoặc mật khẩu mẫu.
- [ ] Kiểm thử bảo mật pass.

## 14. Completion Evidence
Báo cáo kiểm thử RBAC và nhật ký phân quyền API.
