# Các lệnh thao tác dự án

Chạy từ gốc repository bằng Python trong môi trường dự án. Cách đơn giản nhất là dùng `run.bat` (Windows) hoặc `./run.sh` (Linux/macOS) ở gốc repository: chúng tự chuẩn bị `.venv` rồi gọi các lệnh dưới đây qua menu.

| Lệnh | Vai trò | Đầu vào cần có |
|---|---|---|
| python -m scripts.check_env | Kiểm tra Python, thư viện, CUDA, cấu hình và checkpoint; chỉ đọc | Không cần model hay dữ liệu |
| python -m scripts.serve_api --reload | Mở API theo host/port cấu hình | Dependency API và DB hợp lệ |
| python -m scripts.run_offline --help | Xem tham số chạy video/đưa vào queue | Để thực thi cần video, camera config và checkpoint cục bộ |
| python -m backend.workers.run_worker --once | Nhận tối đa một queued run | Cùng cấu hình DB với API |
| python -m scripts.evaluate_events --help | Xem tham số đánh giá sự kiện | JSON nhãn/dự đoán theo schema evaluation |

run_offline dùng chung RunService/RunWorker với API, tránh hai cách triển khai cùng nghiệp vụ. Dùng --enqueue-only khi muốn worker riêng nhận tác vụ. Mặc định chỉ chạy baseline perception/counting; không sinh hồ sơ vi phạm thật ở giai đoạn khung này.

Kết quả sinh ra trong storage; configuration và manifest dữ liệu là phần được quản lý phiên bản. Các chương trình có docstring, --help và lỗi đầu vào rõ ràng.
