# Hướng dẫn Môi trường và Thiết lập (Environment & Setup Guide)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Lưu ý:** Đây là tài liệu quy định môi trường chuẩn. Các lệnh chạy thực tế cần được kiểm chứng sau khi cài đặt mã nguồn nền tảng.

---

## 1. Yêu cầu Hệ thống và Tương thích Phần cứng

Hệ thống được thiết kế hỗ trợ hai môi trường vận hành chính:

### 1.1 Môi trường Phát triển & Kiểm thử Logic (Development Host - CPU Mode)
- **Hệ điều hành:** Windows 10/11 64-bit hoặc Ubuntu Linux 22.04 LTS.
- **CPU:** Tối thiểu 4 nhân vật lý (Intel Core i5 thế hệ 10 hoặc AMD Ryzen 5 tương đương trở lên).
- **RAM:** Tối thiểu 16 GB (khuyến nghị 32 GB để chạy đồng thời PostgreSQL, Worker và Video Decoder).
- **Ổ cứng:** Tối thiểu 30 GB dung lượng trống trên ổ SSD.
- **Mục đích:** Viết mã nguồn, chạy kiểm thử đơn vị (Unit Tests T01–T07, T10–T15), kiểm thử hợp đồng dữ liệu, chạy Event Engine trên dữ liệu giả lập (Synthetic Tracks) mà không yêu cầu card đồ họa rời.

### 1.2 Môi trường Huấn luyện & Thực nghiệm Thời gian thực (Target Hardware - GPU Acceleration)
- **Hệ điều hành:** Ubuntu Linux 22.04 LTS (khuyến nghị cho sản phẩm triển khai thực địa) hoặc Windows 11.
- **GPU:** NVIDIA GPU với Compute Capability $\ge 7.5$ (NVIDIA GeForce RTX 3060 8GB VRAM trở lên; hoặc dòng chuyên dụng RTX 4000 Ada / T4 / A10).
- **NVIDIA Driver:** Phiên bản Driver $\ge 525.60.13$ (Linux) hoặc $\ge 528.33$ (Windows).
- **CUDA Toolkit & cuDNN:** CUDA 11.8 hoặc CUDA 12.1 kết hợp cuDNN 8.9+.
- **Mục đích:** Chạy mô hình phát hiện đối tượng YOLO tốc độ cao ($\ge 25$ FPS trên độ phân giải $1920\times1080$), huấn luyện tinh chỉnh (E01), tối ưu hóa suy luận bằng TensorRT FP16 (E11).

---

## 2. Ma trận Tương thích Thư viện Phần mềm (Software Stack Matrix)

| Tên gói / Thư viện | Phiên bản mục tiêu | Mục đích sử dụng | Trạng thái kiểm chứng |
|---|---|---|---|
| **Python** | 3.10.x hoặc 3.11.x | Ngôn ngữ thực thi chính | Chuẩn công nghiệp ổn định |
| **PyTorch** | 2.1.2 + CUDA 11.8/12.1 | Nền tảng tính toán học sâu | Tương thích chuẩn |
| **Ultralytics** | 8.1.0+ | Framework mô hình YOLO | Cần đo lường trên video mẫu |
| **OpenCV** | 4.8.1.78+ | Giải mã video, xử lý khung hình, homography | Ổn định cao |
| **ByteTrack / BoT-SORT** | Mã nguồn tích hợp | Theo dõi đa đối tượng | Cần đánh giá tại E02 |
| **FastAPI** | 0.109.0+ | RESTful API server bất đồng bộ | Tiêu chuẩn backend AI |
| **Uvicorn** | 0.27.0+ | ASGI Web Server | Ổn định cao |
| **SQLAlchemy** | 2.0.25+ | ORM truy vấn cơ sở dữ liệu quan hệ | Ổn định cao |
| **Alembic** | 1.13.1+ | Quản lý phiên bản di chuyển lược đồ DB (Migration) | Chuẩn PostgreSQL |
| **PostgreSQL** | 15.x hoặc 16.x | Cơ sở dữ liệu chính lưu metadata và vi phạm | Dịch vụ độc lập |
| **Pytest** | 7.4.4+ | Framework kiểm thử tự động toàn diện | Kiểm định chất lượng |
| **Pydantic** | 2.5.3+ | Xác thực dữ liệu và kiểm tra hợp đồng API | Hỗ trợ schema versioning |

---

## 3. Quy trình Thiết lập Môi trường Cục bộ (Step-by-Step Setup)

### Bước 1: Khởi tạo Môi trường Ảo (Virtual Environment)
Khuyến nghị sử dụng Python `venv` hoặc `conda` để cô lập các gói phụ thuộc:

**Trên Windows (PowerShell):**
```powershell
# Chuyển vào thư mục gốc của dự án
cd "G:\Hoc Tap\ComPuter-Vision\Khoa Luan TN\Giao Thong\Giao_Thong"

# Khởi tạo môi trường ảo Python 3.10
python -m venv .venv

# Kích hoạt môi trường ảo
.\.venv\Scripts\Activate.ps1
```

**Trên Linux / macOS (Bash):**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Bước 2: Cài đặt Các Gói Phụ thuộc
Cài đặt PyTorch phù hợp với cấu hình máy:
- **Với máy có GPU CUDA 11.8:**
  ```bash
  pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
  ```
- **Với máy chỉ có CPU:**
  ```bash
  pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
  ```

Cài đặt toàn bộ danh mục thư viện cốt lõi từ tệp yêu cầu:
```bash
pip install -r requirements.txt
```

### Bước 3: Cấu hình Biến Môi trường (.env)
Sao chép tệp cấu hình mẫu và chỉnh sửa các tham số cục bộ:
```powershell
Copy-Item .env.example .env
```
Nội dung tệp cấu hình mẫu `.env.example`:
```env
# ==========================================
# CẤU HÌNH HỆ THỐNG GIAO THÔNG AI (TRAFFIC AI)
# ==========================================

# Môi trường chạy: development / testing / production
APP_ENV=development
LOG_LEVEL=INFO

# Cấu hình Cơ sở dữ liệu PostgreSQL
DATABASE_URL=postgresql://traffic_user:traffic_secure_pass@localhost:5432/traffic_ai_db

# Thư mục Lưu trữ Dữ liệu Media & Checkpoints (Đường dẫn tuyệt đối hoặc tương đối)
STORAGE_ROOT=./storage
RUNS_STORAGE_DIR=./storage/runs
MODELS_CHECKPOINT_DIR=./storage/models

# Cấu hình API Server
API_HOST=0.0.0.0
API_PORT=8000
API_SECRET_KEY=change_this_to_a_random_secure_hex_token_in_production

# Cấu hình Xử lý Video & Worker
DEFAULT_DEVICE=cpu
MAX_CONCURRENT_RUNS=2
FRAME_BUFFER_SIZE=120
EVIDENCE_CLIP_PRE_SECONDS=3.0
EVIDENCE_CLIP_POST_SECONDS=4.0
```

### Bước 4: Khởi tạo Cơ sở dữ liệu và Chạy Migration
Khi dịch vụ PostgreSQL đã được khởi động:
```bash
# Áp dụng các bảng biểu mới nhất qua Alembic
alembic upgrade head
```

---

## 4. Kiểm định Khởi tạo Thành công (Verification Checklist)

Để đảm bảo môi trường đã sẵn sàng trước khi chạy mã nguồn hoặc thực nghiệm:
```powershell
# 1. Kiểm tra phiên bản Python
python --version

# 2. Kiểm tra liên kết PyTorch và nhận diện GPU
python -c "import torch; print('PyTorch Version:', torch.__version__); print('CUDA Available:', torch.cuda.is_available()); print('Device Count:', torch.cuda.device_count() if torch.cuda.is_available() else 'CPU Only')"

# 3. Kiểm tra OpenCV và giải mã Video
python -c "import cv2; print('OpenCV Version:', cv2.__version__)"

# 4. Chạy bộ kiểm thử kiểm tra hợp đồng dữ liệu cơ sở
pytest tests/unit/test_contracts.py -v
```

