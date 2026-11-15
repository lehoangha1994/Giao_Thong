# Quản lý dữ liệu giao thông

Thư mục này giữ danh mục và phân chia dữ liệu để người khác lấy đúng video,
kiểm tra nguồn gốc và chạy lại thí nghiệm. Video, ảnh và dữ liệu nhận dạng được
lưu trong kho dữ liệu riêng hoặc `storage/`; không đưa chúng vào lịch sử Git.

`manifest.csv` hiện chỉ có dòng tiêu đề: **chưa có dữ liệu thật được đăng ký**.
Mỗi video cần một `source_id` ổn định qua các lần chạy. Đường dẫn tương đối
được tính từ thư mục gốc dự án; mã SHA-256 giúp phát hiện video bị thay đổi.

| Cột | Ý nghĩa |
|---|---|
| `source_id`, `camera_id` | Mã clip và camera; không thay bằng run_id. |
| `recording_group_id` | Mã phiên quay gốc; các đoạn cắt cùng phiên ở cùng split. |
| `relative_path`, `label_path` | Đường dẫn video và nhãn; tránh tên chứa danh tính. |
| `split` | `train`, `val` hoặc `test`, theo danh sách trong `splits/`. |
| `duration_seconds`, `fps`, `width`, `height` | Metadata đo từ video; FPS trung bình không thay thế PTS. |
| `sha256` | Hash nội dung video dùng trong lần thực nghiệm. |
| `license_or_consent` | Quyền sử dụng hoặc căn cứ đồng ý thu thập. |
| `notes` | Điều kiện sáng, che khuất, các khoảng ignore và giới hạn. |

Đăng ký và khóa split trước khi tinh chỉnh ngưỡng. Tập test phải gồm cả cảnh
bình thường để đo báo nhầm/giờ. Không lấy kết quả duyệt trên ứng dụng làm
ground truth nếu chưa được rà soát độc lập.
