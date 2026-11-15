# Hợp đồng Giao diện và API (API & Interface Contracts)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Ghi chú chuẩn hóa:** Mã `run_id` được sử dụng thống nhất trên toàn bộ giao diện REST API và ánh xạ trực tiếp đến khóa chính `processing_run_id` trong cơ sở dữ liệu.

---

## 1. Quy chuẩn Chung của RESTful API

- **Giao thức:** HTTP/1.1 hoặc HTTP/2 kết hợp bảo mật TLS (HTTPS).
- **Định dạng dữ liệu:** JSON (Content-Type: `application/json; charset=utf-8`).
- **Quy chuẩn mã thời gian:** Thời gian lịch chuẩn ISO 8601 (`YYYY-MM-DDTHH:MM:SS.sssZ`). Riêng mốc thời gian video nguồn (`source_timestamp`) là số thực (float) tính bằng giây kể từ đầu video.
- **Tiêu đề Yêu cầu (Request Headers):**
  - `Authorization`: `Bearer <jwt_token>` (áp dụng cho các endpoint có bảo vệ - FR17).
  - `Idempotency-Key`: Chuỗi UUID duy nhất truyền kèm các tác vụ ghi (POST/PUT) nhạy cảm nhằm ngăn chặn việc thực thi lặp lại do lỗi mạng.

---

## 2. Danh mục Điểm cuối API Chi tiết (API Endpoints Specification)

### 2.1 Quản lý Phiên Phân tích (Runs Management)

#### `POST /api/v1/runs` — Khởi tạo Phiên Phân tích Video Mới
Tiếp nhận yêu cầu phân tích video tệp hoặc luồng RTSP, khởi tạo tiến trình xử lý bất đồng bộ và trả về mã tác vụ ngay lập tức (không chặn kết nối HTTP).

- **Body Yêu cầu:**
  ```json
  {
    "camera_id": "CAM_INTERSECTION_01",
    "source_type": "file",
    "source_path": "storage/uploads/video_sample_01.mp4",
    "config_id": "CFG_CAM01_V2",
    "model_name": "yolov8s",
    "tracker_type": "bytetrack",
    "enable_evidence_generation": true
  }
  ```
- **Phản hồi Thành công (`202 Accepted`):**
  ```json
  {
    "status": "success",
    "data": {
      "run_id": "RUN_20261113_0800_001",
      "status": "queued",
      "created_at": "2026-11-13T08:00:00.000Z",
      "message": "Phiên phân tích đã được đưa vào hàng đợi xử lý"
    }
  }
  ```

#### `GET /api/v1/runs/{run_id}` — Tra cứu Tiến độ Phiên Phân tích
- **Phản hồi Thành công (`200 OK`):**
  ```json
  {
    "status": "success",
    "data": {
      "run_id": "RUN_20261113_0800_001",
      "camera_id": "CAM_INTERSECTION_01",
      "status": "processing",
      "progress_percent": 65.4,
      "frames_processed": 1962,
      "total_frames": 3000,
      "elapsed_time_sec": 48.2,
      "current_fps": 40.7,
      "events_detected_count": 14,
      "total_passages_counted": 128
    }
  }
  ```

---

### 2.2 Quản lý Bộ đếm Lưu lượng và Sự kiện Vi phạm

#### `GET /api/v1/runs/{run_id}/counts` — Truy vấn Thống kê Lưu lượng Phương tiện (FR06)
- **Phản hồi Thành công (`200 OK`):**
  ```json
  {
    "status": "success",
    "data": {
      "run_id": "RUN_20261113_0800_001",
      "counting_lines": [
        {
          "line_id": "LINE_STOP_LANE_01",
          "direction": "inbound",
          "breakdown": {
            "motorcycle": 98,
            "car": 24,
            "bus": 3,
            "truck": 3,
            "total": 128
          }
        }
      ]
    }
  }
  ```

#### `GET /api/v1/runs/{run_id}/events` — Danh sách Sự kiện Nghi vấn Vi phạm
- **Tham số Truy vấn:** `event_type`, `review_status`, `page=1`, `page_size=20`.
- **Phản hồi Thành công (`200 OK`):**
  ```json
  {
    "status": "success",
    "pagination": {
      "page": 1,
      "page_size": 20,
      "total_items": 14,
      "total_pages": 1
    },
    "data": [
      {
        "event_id": "EVT_20261113_001",
        "run_id": "RUN_20261113_0800_001",
        "camera_id": "CAM_INTERSECTION_01",
        "event_type": "red_light_violation",
        "passage_id": "PSG_042",
        "vehicle_class": "motorcycle",
        "confidence": 0.92,
        "source_timestamp": 32.16,
        "light_state_at_crossing": "red",
        "review_status": "pending",
        "evidence_status": "ready",
        "evidence_urls": {
          "annotated_image": "/api/v1/evidence/EVT_20261113_001/annotated.jpg",
          "crop_image": "/api/v1/evidence/EVT_20261113_001/crop.jpg",
          "video_clip": "/api/v1/evidence/EVT_20261113_001/clip.mp4"
        }
      }
    ]
  }
  ```

---

### 2.3 Luồng Phê duyệt Hồ sơ Bằng chứng (Human-in-the-Loop Review - FR15)

#### `POST /api/v1/events/{event_id}/review` — Cập nhật Quyết định Phê duyệt
- **Header:** `Idempotency-Key: c9b22a01-4475-4d7a-8d14-3a7263b61011`
- **Body Yêu cầu:**
  ```json
  {
    "decision": "approved",
    "rejection_reason": null,
    "reviewed_by": "officer_nguyen_van_a",
    "notes": "Xe máy cố tình vượt khi đèn đỏ đã bật được 4 giây, bằng chứng rõ ràng."
  }
  ```
- **Phản hồi Thành công (`200 OK`):**
  ```json
  {
    "status": "success",
    "data": {
      "event_id": "EVT_20261113_001",
      "review_status": "approved",
      "reviewed_at": "2026-11-13T08:15:30.000Z",
      "reviewed_by": "officer_nguyen_van_a"
    }
  }
  ```

---

## 3. Đặc tả Mã Lỗi Chuẩn hóa (Error Code Contract)

Hệ thống trả về cấu trúc lỗi JSON nhất quán cho mọi tình huống ngoại lệ:
```json
{
  "status": "error",
  "error_code": "ERR_CROSSING_LINE_INVALID",
  "message": "Tọa độ vạch dừng không hợp lệ hoặc nằm ngoài khung hình quan sát",
  "details": {
    "line_id": "LINE_01",
    "point_a": [2100, 500],
    "frame_resolution": [1920, 1080]
  }
}
```

Bảng phân loại mã HTTP tiêu chuẩn:
- `400 Bad Request`: Tham số cấu hình hoặc yêu cầu không đúng định dạng.
- `401 Unauthorized`: Chưa truyền token hoặc token xác thực hết hạn.
- `403 Forbidden`: Người dùng không có quyền thực hiện hành động kiểm duyệt (FR17).
- `404 Not Found`: Không tìm thấy bản ghi `run_id` hoặc `event_id`.
- `409 Conflict`: Vi phạm tính duy nhất do trùng lặp `Idempotency-Key` hoặc xung đột phiên bản cấu hình.
- `422 Unprocessable Entity`: Dữ liệu JSON hợp lệ về cú pháp nhưng vi phạm quy tắc nghiệp vụ.
- `500 Internal Server Error`: Lỗi phát sinh ngoài dự kiến phía máy chủ.

