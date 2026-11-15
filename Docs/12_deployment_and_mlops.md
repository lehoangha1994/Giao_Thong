# Triển khai Vận hành và MLOps (Deployment & MLOps Guide)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Lưu ý:** Đây là tài liệu thiết kế kiến trúc triển khai container hóa cho Milestone 3.

---

## 1. Kiến trúc Đóng gói Đa Dịch vụ (Multi-Service Architecture)

Hệ thống được đóng gói thành các dịch vụ độc lập thông qua Docker Compose, cho phép linh hoạt triển khai trên môi trường máy chủ chỉ có CPU hoặc máy chủ tăng tốc GPU:

```mermaid
flowchart TD
    subgraph Client["Trình duyệt / Người dùng"]
        UI["Web Frontend\n(Nginx :80)"]
    end

    subgraph InternalNetwork["Mạng Nội bộ Docker (traffic-ai-net)"]
        API["FastAPI Backend\n(:8000)"]
        Worker["Pipeline AI Worker\n(GPU / CPU)"]
        DB[("PostgreSQL 16\n(:5432)")]
        Streaming["MediaMTX RTSP/WebRTC\n(:8554 / :8889)"]
        Broker["Redis Streams / RabbitMQ\n(:6379 / :5672)"]
    end

    UI --> API
    UI --> Streaming
    API --> DB
    API --> Broker
    Worker --> Broker
    Worker --> DB
    Worker --> Streaming
```

---

## 2. Đặc tả Cấu hình Docker Compose

### 2.1 Cấu hình Chạy trên Máy CPU (`deploy/docker-compose.cpu.yml`)
Dành cho môi trường kiểm thử chức năng và máy chủ không trang bị card đồ họa rời:
```yaml
version: '3.8'

networks:
  traffic-ai-net:
    driver: bridge

volumes:
  pgdata:
  storage_media:
  model_checkpoints:

services:
  postgres:
    image: postgres:16-alpine
    container_name: traffic_postgres
    restart: always
    environment:
      POSTGRES_USER: ${POSTGRES_USER:-traffic_user}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-traffic_secure_pass}
      POSTGRES_DB: ${POSTGRES_DB:-traffic_ai_db}
    volumes:
      - pgdata:/var/lib/postgresql/data
    networks:
      - traffic-ai-net
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-traffic_user} -d ${POSTGRES_DB:-traffic_ai_db}"]
      interval: 5s
      timeout: 5s
      retries: 5

  backend-api:
    build:
      context: ..
      dockerfile: deploy/Dockerfile.api
    container_name: traffic_backend_api
    restart: always
    depends_on:
      postgres:
        condition: service_healthy
    environment:
      - APP_ENV=production
      - DATABASE_URL=postgresql://${POSTGRES_USER:-traffic_user}:${POSTGRES_PASSWORD:-traffic_secure_pass}@postgres:5432/${POSTGRES_DB:-traffic_ai_db}
      - STORAGE_ROOT=/app/storage
    volumes:
      - storage_media:/app/storage
      - model_checkpoints:/app/models
    ports:
      - "8000:8000"
    networks:
      - traffic-ai-net

  pipeline-worker:
    build:
      context: ..
      dockerfile: deploy/Dockerfile.worker
    container_name: traffic_pipeline_worker
    restart: always
    depends_on:
      postgres:
        condition: service_healthy
      backend-api:
        condition: service_started
    environment:
      - APP_ENV=production
      - DEFAULT_DEVICE=cpu
      - DATABASE_URL=postgresql://${POSTGRES_USER:-traffic_user}:${POSTGRES_PASSWORD:-traffic_secure_pass}@postgres:5432/${POSTGRES_DB:-traffic_ai_db}
      - STORAGE_ROOT=/app/storage
    volumes:
      - storage_media:/app/storage
      - model_checkpoints:/app/models
    networks:
      - traffic-ai-net
```

### 2.2 Cấu hình Chạy trên Máy GPU (`deploy/docker-compose.gpu.yml`)
Kích hoạt NVIDIA Container Toolkit để cho phép dịch vụ `pipeline-worker` truy cập trực tiếp phần cứng GPU:
```yaml
# Kế thừa toàn bộ cấu hình từ docker-compose.cpu.yml và bổ sung:
services:
  pipeline-worker:
    environment:
      - DEFAULT_DEVICE=cuda
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
```

---

## 3. Quản lý Cơ sở dữ liệu và Migration (Database Migration Strategy)

- **Công cụ điều phối:** Sử dụng Alembic để kiểm soát lịch sử thay đổi của cơ sở dữ liệu.
- **Quy tắc di chuyển:**
  - Mọi thay đổi cấu trúc bảng biểu (`models.py`) bắt buộc phải tạo tệp di chuyển tương ứng (`alembic revision --autogenerate -m "mo_ta"`).
  - Trước khi khởi chạy ứng dụng chính thức, lệnh áp dụng di chuyển được thực thi thủ công hoặc qua script khởi động:
    ```bash
    alembic upgrade head
    ```
  - Mọi bản nâng cấp phải có hàm `downgrade()` tương ứng để cho phép quay lui (rollback) an toàn trong trường hợp xảy ra sự cố.

---

## 4. Quản lý Vòng đời Mô hình AI và Tái lập Thực nghiệm (MLOps Lifecycle)

1. **Phiên bản hóa Trọng số Mô hình (Model Versioning):**
   - Mỗi tệp checkpoint (`.pt`, `.onnx`, `.engine`) được đặt tên theo quy chuẩn: `<model_name>_<version>_<input_size>_<precision>.<ext>` (ví dụ: `yolov8s_v1.0_640_fp16.engine`).
   - Tệp checkpoint được lưu kèm tệp siêu dữ liệu `.json` chứa mã hash SHA-256, ngày xuất bản và danh mục nhãn huấn luyện (`class_names`).
2. **Khóa Cấu hình theo Phiên chạy (Run Immutability):**
   - Khi một phiên phân tích (`run_id`) được kích hoạt, toàn bộ thông số cấu hình camera (ROI, tọa độ vạch dừng, danh mục đèn), mã phiên bản mô hình phát hiện và bộ theo dõi được sao chép và gắn cố định vào bản ghi phiên chạy trong DB.
   - Việc người dùng chỉnh sửa cấu hình camera sau đó sẽ tạo ra một phiên bản cấu hình mới (`config_version + 1`), hoàn toàn không làm thay đổi kết quả của các phiên chạy đã hoàn thành trong quá khứ.

---

## 5. Chiến lược Sao lưu và Phục hồi Sự cố (Backup & Disaster Recovery)

- **Sao lưu Cơ sở dữ liệu:** Định kỳ hàng ngày sao lưu tự động cấu trúc bảng và toàn bộ bản ghi sự kiện qua tiện ích `pg_dump`:
  ```bash
  pg_dump -U traffic_user -d traffic_ai_db -Fc > /backups/traffic_backup_$(date +%Y%m%d).dump
  ```
- **Sao lưu Kho Bằng chứng:** Thư mục lưu trữ media (`storage/runs/`) được đồng bộ hóa sang ổ đĩa thứ cấp hoặc hệ thống lưu trữ mạng (NAS/S3-compatible).
- **Phục hồi (Recovery):**
  ```bash
  pg_restore -U traffic_user -d traffic_ai_db -c /backups/traffic_backup_YYYYMMDD.dump
  ```

