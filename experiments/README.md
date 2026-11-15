# Cấu hình thí nghiệm

Lưu cấu hình và giao thức đối chứng ở đây; kết quả sinh ra đặt trong
`storage/experiments/<experiment_id>/` để không nhầm kết quả với thiết kế.
Tệp mẫu E03 là kế hoạch chưa chạy, không phải báo cáo kết quả.

Mỗi lần thực nghiệm cần ghi: split/manifest và hash dữ liệu, checkpoint/hash,
snapshot cấu hình camera, phiên bản mã, môi trường thư viện, thiết bị và lệnh
thực thi. Khi so sánh quy tắc E03, giữ nguyên nguồn, detections, tracks và cách
ghép với nhãn; chỉ thay thành phần đang khảo sát. Chọn ngưỡng trên validation,
rồi khóa trước khi chạy test cuối.

E03/E04 cần báo P/R/F1, FP/giờ, hồ sơ dư và gộp nhầm theo định nghĩa đã chốt.
Công cụ `evaluation.events` hiện mới tính chỉ số sự kiện và FP/giờ; phần phân
loại lỗi chống trùng và so sánh mô hình sẽ được bổ sung khi có dữ liệu thực.
