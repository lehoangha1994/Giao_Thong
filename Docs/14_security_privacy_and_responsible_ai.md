# An ninh, Quyền riêng tư và Trí tuệ Nhân tạo Có trách nhiệm (Security, Privacy & Responsible AI)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Nguyên tắc cốt lõi:** Trí tuệ Nhân tạo đóng vai trò trợ lý hỗ trợ con người ra quyết định (Decision-Support System); con người chịu trách nhiệm pháp lý cao nhất đối với mọi quyết định xử phạt vi phạm.

---

## 1. Trí tuệ Nhân tạo Có trách nhiệm (Responsible AI Principles)

### 1.1 Khẳng định Giới hạn Đầu ra của Hệ thống
- Hệ thống **TUYỆT ĐỐI KHÔNG** tự động ban hành quyết định xử phạt vi phạm hành chính đối với bất kỳ chủ phương tiện nào.
- Toàn bộ kết quả phát hiện của mô hình AI chỉ được phân loại là **Hồ sơ sự kiện nghi vấn vi phạm (Suspected Violation Records)** và được chuyển vào danh sách chờ con người kiểm duyệt (`Pending Human Review`).
- Mọi quyết định phê duyệt chính thức phải do cán bộ có thẩm quyền thực hiện sau khi đã xem xét đầy đủ ảnh bằng chứng, video ngữ cảnh và nhật ký vận hành.

### 1.2 Minh bạch Thuật toán và Truy vết Quyết định (Explainability & Auditability)
- Khi một sự kiện vi phạm được phát hiện, hệ thống phải lưu trữ toàn bộ các bằng chứng kỹ thuật hỗ trợ giải thích lý do thuật toán kích hoạt:
  1. Tọa độ và vận tốc của phương tiện tại từng khung hình trước và sau vạch dừng.
  2. Thời điểm chính xác phương tiện cắt qua vạch dừng (`crossing_timestamp`).
  3. Trạng thái tín hiệu đèn tại thời điểm cắt vạch kèm ảnh cắt vùng đèn tín hiệu tương ứng.
  4. Mã phiên bản mô hình AI (`model_version`) và mã cấu hình camera (`config_version`).
- Khi người duyệt thay đổi trạng thái sự kiện (Chấp thuận hoặc Bác bỏ), hệ thống bắt buộc ghi lại danh tính người duyệt, thời gian duyệt và lý do bác bỏ (nếu có). Kết quả dự đoán ban đầu của AI được bảo toàn nguyên vẹn trong cơ sở dữ liệu để phục vụ kiểm toán sau này.

---

## 2. Bảo vệ Quyền Riêng tư và Dữ liệu Nhạy cảm (Privacy & Data Protection)

### 2.1 Xử lý Khuôn mặt và Biển số xe Cá nhân
- **Khuôn mặt người đi đường:** Trong phạm vi giám sát giao thông vĩ mô, khuôn mặt của người điều khiển phương tiện và người đi bộ không phải là đối tượng nhận diện phục vụ xử phạt. Hệ thống khuyến nghị áp dụng bộ lọc làm mờ tự động (auto-blurring) đối với vùng khuôn mặt khi xuất dữ liệu ra bên ngoài hoặc trình diễn công cộng.
- **Biển số xe:** Biển số xe được coi là dữ liệu định danh cá nhân nhạy cảm theo quy định pháp luật Việt Nam. Dữ liệu này chỉ được trích xuất phục vụ kiểm tra chéo trong cơ sở dữ liệu nội bộ có phân quyền; không được công khai trên các môi trường mạng mở hoặc đẩy lên các nền tảng đám mây công cộng không có mã hóa.

### 2.2 Chính sách Lưu trữ và Hủy bỏ Dữ liệu (Data Retention & Purging)
- Video gốc độ dài lớn chỉ được lưu trữ tạm thời trong bộ đệm xoay vòng (Ring Buffer) tối đa 7 ngày phục vụ việc trích xuất bằng chứng.
- Sau 7 ngày, video gốc sẽ tự động được dọn dẹp để giải phóng dung lượng ổ cứng.
- Chỉ những đoạn clip ngắn (5–10 giây) gắn liền với các hồ sơ sự kiện vi phạm đã được phê duyệt mới được lưu trữ lâu dài theo chính sách lưu trữ hồ sơ nghiệp vụ.

---

## 3. An toàn Thông tin và Bảo mật Hạ tầng (Security Architecture)

### 3.1 Bảo mật Luồng Camera RTSP và Thông tin Xác thực (Secrets Management)
- Tuyệt đối **KHÔNG** ghi nhận địa chỉ URL luồng RTSP có chứa tài khoản và mật khẩu dạng văn bản thô (plain-text) vào tệp mã nguồn Git, tệp nhật ký ứng dụng (Application Logs) hoặc cơ sở dữ liệu.
- Mật khẩu kết nối RTSP và chuỗi kết nối cơ sở dữ liệu (`DATABASE_URL`) bắt buộc phải được truyền thông qua biến môi trường bảo mật (`.env` hoặc Docker Secrets).

### 3.2 Phòng chống Tấn công Tải lên Tệp (Upload Security & Path Traversal)
- Tệp video tải lên hệ thống được kiểm tra nghiêm ngặt về định dạng tệp (magic bytes), kích thước tối đa (không vượt quá 2 GB) và mã hóa tên tệp bằng chuỗi ngẫu nhiên UUID.
- Toàn bộ thao tác đọc/ghi tệp được ràng buộc chặt chẽ trong phạm vi thư mục gốc `STORAGE_ROOT`, ngăn chặn hoàn toàn nguy cơ tấn công leo thang thư mục (Path Traversal / `../`).

### 3.3 Phân quyền Truy cập Người dùng (Role-Based Access Control - RBAC - FR17)
Hệ thống phân định 3 nhóm vai trò cơ bản:
1. **Viewer (Người xem):** Chỉ có quyền xem luồng video trực tiếp, xem số liệu thống kê lưu lượng tổng hợp và xem danh sách hồ sơ vi phạm ở chế độ chỉ đọc.
2. **Reviewer (Cán bộ Kiểm duyệt):** Có đầy đủ quyền của Viewer, bổ sung quyền phê duyệt hoặc bác bỏ các hồ sơ nghi vấn vi phạm (FR15), xuất báo cáo thống kê (FR16).
3. **Administrator (Quản trị viên Hệ thống):** Toàn quyền cấu hình camera (vẽ vạch, chia làn, chỉnh đèn - FR03), quản lý tài khoản người dùng, xem nhật ký kiểm toán hệ thống và khởi động lại các worker.

