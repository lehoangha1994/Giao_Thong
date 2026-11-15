# Phân chia dữ liệu

Mỗi dòng không bắt đầu bằng `#` trong các tệp `.txt` là một `source_id` đã có
trong manifest. Các tệp hiện chỉ có chú thích và chưa đăng ký video thật.

- Chia theo camera hoặc phiên quay (`recording_group_id`) tùy câu hỏi nghiên cứu.
- Các đoạn cắt từ cùng video/phiên quay phải ở cùng tập để tránh rò rỉ dữ liệu.
- Không chia ngẫu nhiên các frame liền kề sang train và test.
- Lưu phiên bản danh sách khi khóa test; ghi rõ giao thức trong báo cáo.
