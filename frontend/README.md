# Bản thiết kế giao diện giám sát

`index.html` là bản xem trước HTML/Canvas để thống nhất bố cục trước khi xây
dựng giao diện kết nối dữ liệu thật. Xe và đèn được JavaScript mô phỏng; số đếm,
thông số FPS/PTS, hồ sơ, biển số, độ tin cậy và trạng thái hiển thị là mẫu.
Các ảnh bên ngoài chỉ dùng minh họa bố cục, không phải bằng chứng vi phạm.

Trang chưa gọi API, chưa chạy YOLO/tracker, chưa xem camera/video thật và chưa
đọc các file evidence. Nút duyệt chỉ hiện `alert()` và đổi badge; thông báo trong
bản thiết kế không đồng nghĩa đã ghi quyết định vào cơ sở dữ liệu. Tải lại trang
sẽ khởi tạo lại dữ liệu mẫu. Các nút T01/T02 chỉ trình diễn kịch bản trực quan,
không phải bài kiểm thử hoặc bằng chứng cho kết quả thí nghiệm E03.

## Xem trước cục bộ

Có thể mở `index.html` trực tiếp bằng trình duyệt. Để xem qua HTTP, chạy từ
thư mục gốc dự án với môi trường Python đã thiết lập:

```powershell
python -m http.server 8080 --bind 127.0.0.1 --directory frontend
```

Sau đó mở `http://127.0.0.1:8080`. Tailwind, Font Awesome và ảnh minh họa tải
từ dịch vụ bên ngoài, nên cần Internet để trình bày đầy đủ. Máy chủ trên chỉ
phục vụ tệp tĩnh, không khởi chạy backend hay pipeline xử lý.

## Phần cần tích hợp tiếp

- Thêm API client, chọn run và hiển thị tiến độ, trạng thái tải và lỗi thực tế.
- Đọc số đếm/sự kiện từ backend; thống kê và bộ lọc phải có phạm vi run rõ ràng.
- Xem ảnh/clip bằng URL evidence có kiểm tra quyền, thay cho ảnh minh họa.
- Gửi quyết định duyệt đến backend; hiển thị người duyệt và lịch sử lưu thực sự.
- Dùng timestamp nguồn để đồng bộ video và lớp phủ; đo FPS/độ trễ thay vì số mẫu.
- Khi chọn stack frontend chính thức, quản lý thư viện và tài nguyên cục bộ để
  có thể dựng lại giao diện với cùng phiên bản.

Chú thích tiếng Việt trong HTML/JavaScript giải thích trách nhiệm của từng vùng
và hàm, đồng thời đánh dấu rõ đâu là hành vi mô phỏng cần thay bằng tích hợp thật.
