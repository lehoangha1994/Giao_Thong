# Cấu hình ứng dụng và camera

`schemas.py` mô tả dữ liệu hợp lệ; `loader.py` nạp và hợp nhất cấu hình. API,
worker và script dùng chung hai hàm `load_app_config()` và `load_camera_config()`.
Package cấu hình không phụ thuộc FastAPI, SQLAlchemy hay mô hình AI.

## Thứ tự ưu tiên

Giá trị mặc định trong schema → `app_config.yaml` → `.env` ở gốc dự án → biến
môi trường của tiến trình → đối số `overrides` dạng dictionary lồng nhau.
Ghi đè một trường không xóa các trường khác trong cùng nhánh. Khóa không có
trong schema bị từ chối để phát hiện lỗi gõ tên.

Loader chỉ đọc `.env`, không thay đổi `os.environ`. Mọi đường dẫn tương đối,
kể cả SQLite, được giải quyết theo `PROJECT_ROOT`, độc lập thư mục đang đứng.
`storage.runs_dir` và `storage.models_dir` mặc định đi theo `storage.root_dir`;
model được chọn riêng bằng `pipeline.model_path`. Khóa API và DSN cơ sở dữ liệu
không được đưa vào `model_dump()` để hạn chế lọt bí mật vào snapshot.

```python
from configs.loader import load_app_config, load_camera_config

app_config = load_app_config(overrides={"pipeline": {"sampling_stride": 2}})
camera = load_camera_config("configs/camera_templates/intersection_sample.yaml")
```

## Hệ tọa độ và đơn vị

Camera mẫu dùng `coordinate_system: pixel_xyxy`. Điểm là `[x, y]`; bbox là
`[x1, y1, x2, y2]`, tất cả theo `resolution`. Pipeline cần từ chối video khác
độ phân giải hoặc thực hiện phép đổi tọa độ được ghi nhận rõ. Hướng di chuyển
là vector trong ảnh, không phải tọa độ mét trên mặt đường.

`min_distance_pixels` của vùng ngược chiều là ngưỡng thử nghiệm theo camera.
Chỉ thêm ngưỡng mét khi có dữ liệu hiệu chỉnh và phép biến đổi đã kiểm chứng.
Thời gian dùng giây nguồn; `sampling_stride` là số frame lấy mẫu, không thay
thế timestamp nguồn.

## Trạng thái của bản khung

Loader kiểm tra kiểu, miền giá trị, hướng khác không, vùng nằm trong ảnh và
tham chiếu ID vạch. Loader không đánh giá chất lượng cách vẽ ROI hay chứng minh
độ chính xác của thuật toán. `tracker_type: iou` phản ánh tracker đang có;
ByteTrack tham chiếu được bổ sung ở bước thực nghiệm sau. Các tham số evidence
chuẩn bị cho việc tích hợp, không tự kích hoạt một bộ dựng clip đủ ngữ cảnh.
