# 04 - Kiến Trúc Hệ Thống (Thiết kế/Dự kiến)

> **Trạng thái**: Tài liệu thiết kế - chưa có code triển khai  
> **Phiên bản**: 1.0 | **Ngày**: 2026-11-13  
> **Tác giả**: Senior AI Engineer - AI Traffic Monitoring System

---

## 1. Tổng Quan Kiến Trúc

Hệ thống được thiết kế theo mô hình **pipeline xử lý tuần tự có state**, nơi mỗi thành phần đảm nhiệm một trách nhiệm duy nhất (Single Responsibility). Dữ liệu di chuyển từ nguồn video → xử lý nhận thức → phát hiện sự kiện → lưu trữ bằng chứng → phục vụ API và UI.

Triết lý thiết kế:
- **Decoupled**: Các module giao tiếp qua hợp đồng dữ liệu (data contracts), không phụ thuộc implementation nội bộ.
- **Stateful per epoch**: Mỗi cặp `(camera_id, stream_epoch)` có state riêng biệt. Khi kết nối lại (reconnect RTSP, restart), tạo epoch mới hoàn toàn.
- **Evidence-first**: Mọi sự kiện phải có bằng chứng (ảnh/clip) trước khi trình người dùng duyệt.
- **Review-gated**: Hệ thống **không tự động xử phạt** - mọi vi phạm phải qua bước duyệt thủ công.

---

## 2. Sơ Đồ Kiến Trúc Tổng Thể

```mermaid
flowchart TD
    VS["VideoSource\n(MP4/RTSP)"] --> FD["FrameDecoder\n(OpenCV)"]
    FD --> PW["PerceptionWorker\n(YOLO Detection)"]
    PW --> TE["TrackingEngine\n(ByteTrack/BoT-SORT)"]
    TE --> PC["PassageCounter\n(Line Crossing)"]
    TE --> EE["EventEngine\n(RedLight/WrongWay/...)"]
    PC --> EB["EvidenceBuilder\n(Image/Clip)"]
    EE --> EB
    EB --> DB[("PostgreSQL\nMetadata")]
    EB --> FS[("FileStorage\nMedia")]
    DB --> API["FastAPI\nServer"]
    FS --> API
    API --> UI["Web UI\n(Review/Analytics)"]
    API --> WS["WebSocket\nOverlay Stream"]
```

### 2.1 Luồng Dữ Liệu Chính

| Bước | Module | Input | Output | Ghi chú |
|------|--------|-------|--------|---------|
| 1 | VideoSource | URL/Path | FrameRecord thô | Hỗ trợ MP4, AVI, RTSP |
| 2 | FrameDecoder | FrameRecord thô | FrameRecord chuẩn hóa | Gắn metadata thời gian |
| 3 | PerceptionWorker | FrameRecord + Config | List[Detection] | YOLO inference + ROI filter |
| 4 | TrackingEngine | List[Detection] | List[Track] | Duy trì track_id liên tục |
| 5a | PassageCounter | List[Track] + Lines | List[Passage] | FR06/FR13 |
| 5b | EventEngine | List[Track] + Passages | List[Event] | FR08/FR09/FR10/FR11 |
| 6 | EvidenceBuilder | Event + FrameQueue | Evidence (image/clip) | FR14 |
| 7 | Storage | Evidence | DB record + File | PostgreSQL + FileSystem |
| 8 | FastAPI | DB query | JSON response | REST API |

---

## 3. Hợp Đồng Dữ Liệu (Data Contracts)

Tất cả hợp đồng dữ liệu dưới đây là **thiết kế dự kiến** và có thể điều chỉnh trong quá trình triển khai.

### 3.1 FrameRecord

Đại diện cho một frame video đã được decode và gắn metadata đầy đủ.

| Trường | Kiểu | Mô tả |
|--------|------|-------|
| `schema_version` | str | Phiên bản schema, dùng để migration |
| `run_id` | str | ID của lần chạy xử lý (= `processing_run_id` trong DB) |
| `camera_id` | str | Định danh camera vật lý |
| `stream_epoch` | int | Epoch của stream (tăng mỗi khi reconnect/restart) |
| `frame_sequence` | int | Số thứ tự frame trong epoch hiện tại (bắt đầu từ 0) |
| `source_timestamp` | float | Thời điểm trong nguồn video, tính bằng giây (không phải wall-clock) |
| `time_base` | str | Đơn vị thời gian của nguồn, ví dụ `"1/25"` = 25fps |
| `width` | int | Chiều rộng frame (pixel) |
| `height` | int | Chiều cao frame (pixel) |
| `frame_ref` | str | Đường dẫn tương đối đến ảnh frame đã lưu (nếu có) |

**Ví dụ JSON FrameRecord** _(Minh họa - không phải dữ liệu thực)_:
```json
{
  "schema_version": "1.0",
  "run_id": "run-20261113-cam01-001",
  "camera_id": "cam-intersection-01",
  "stream_epoch": 1,
  "frame_sequence": 1250,
  "source_timestamp": 50.000,
  "time_base": "1/25",
  "width": 1920,
  "height": 1080,
  "frame_ref": "runs/run-20261113-cam01-001/frames/001250.jpg"
}
```

### 3.2 Detection

Kết quả nhận diện đối tượng từ một frame.

| Trường | Kiểu | Mô tả |
|--------|------|-------|
| `class_id` | int | Mã lớp đối tượng (0=motorcycle, 1=car, 2=bus, 3=truck, 4=person) |
| `class_name` | str | Tên lớp đối tượng |
| `bbox_norm` | list[float] | Bounding box chuẩn hóa [x1, y1, x2, y2] trong khoảng [0, 1] |
| `confidence` | float | Điểm tin cậy từ model (0.0 - 1.0) |
| `model_version` | str | Phiên bản model đã dùng để detect |
| `coordinate_system` | str | Hệ tọa độ, mặc định `"normalized_xyxy"` |

**Lưu ý quan trọng**: `bbox_norm` sử dụng tọa độ chuẩn hóa (0-1) thay vì pixel tuyệt đối, để đảm bảo tính độc lập với resolution nguồn. Khi cần tọa độ pixel, nhân `x` với `width` và `y` với `height` từ FrameRecord.

### 3.3 Track

Thông tin theo dõi một đối tượng qua nhiều frame liên tiếp.

| Trường | Kiểu | Mô tả |
|--------|------|-------|
| `track_id` | str | ID duy nhất cho một track trong một epoch |
| `class_id` | int | Lớp đối tượng (nhất quán trong suốt track) |
| `representative_point` | tuple[float, float] | Điểm đại diện trên mặt đường: **bottom-center** của bbox (x_center, y_bottom), tọa độ normalized |
| `bbox_norm` | list[float] | Bounding box tại frame hiện tại |
| `quality` | float | Chất lượng track (0.0 - 1.0), dùng trong ByteTrack/BoT-SORT |
| `frames_lost` | int | Số frame liên tiếp không thấy đối tượng (0 = đang thấy) |
| `trajectory` | list[tuple] | Lịch sử representative_point, dùng cho phân tích hướng |

**Lý do dùng bottom-center**: Điểm bottom-center gần với điểm tiếp xúc của đối tượng với mặt đường, giúp ánh xạ homography chính xác hơn so với centroid (tâm bbox) hay top-center (nóc phương tiện).

### 3.4 Event

Hồ sơ một sự kiện nghi vi phạm đã được phát hiện.

| Trường | Kiểu | Mô tả |
|--------|------|-------|
| `event_id` | str | ID duy nhất sự kiện, format: `evt-{date}-{seq}` |
| `run_id` | str | ID lần chạy xử lý |
| `camera_id` | str | Camera phát hiện |
| `stream_epoch` | int | Epoch stream tại thời điểm sự kiện |
| `event_type` | str | Loại vi phạm: `red_light_violation`, `wrong_way`, `lane_violation`, v.v. |
| `passage_id` | str | ID lần xe qua vạch tương ứng (FR13 chống trùng) |
| `start_ts` | float | Thời điểm xe bắt đầu tiếp cận (giây, source_timestamp) |
| `crossing_ts` | float | Thời điểm xe cắt vạch (giây, source_timestamp) |
| `confirmed_ts` | float | Thời điểm đủ bằng chứng để confirm (có thể sau crossing_ts) |
| `end_ts` | float | Thời điểm kết thúc theo dõi sự kiện |
| `light_state_at_crossing` | str | Trạng thái đèn **tại thời điểm crossing_ts** (không phải confirmed_ts) |
| `rule_evidence` | dict | Dữ liệu chi tiết theo rule: frame list, trajectory, góc, v.v. |
| `dedup_key` | str | Khóa chống trùng: `{run_id}:{passage_id}:{event_type}:{epoch}` |
| `review_status` | str | Trạng thái duyệt: `pending` → `confirmed` hoặc `dismissed` |
| `evidence_ref` | dict | Tham chiếu đến bằng chứng: `{"image": "...", "clip": "..."}` |

**Ví dụ JSON Event** _(Minh họa - không phải dữ liệu thực)_:
```json
{
  "event_id": "evt-20261113-001",
  "run_id": "run-20261113-cam01-001",
  "camera_id": "cam-intersection-01",
  "stream_epoch": 1,
  "event_type": "red_light_violation",
  "passage_id": "pass-001",
  "start_ts": 48.200,
  "crossing_ts": 50.000,
  "confirmed_ts": 51.500,
  "end_ts": 53.000,
  "light_state_at_crossing": "red",
  "rule_evidence": {
    "frames_before_crossing": 45,
    "trajectory_length_m": 12.5,
    "light_state_history": ["red", "red", "red", "red", "red"]
  },
  "dedup_key": "run-20261113-cam01-001:pass-001:red_light_violation:1",
  "review_status": "pending",
  "evidence_ref": {
    "image": "runs/run-20261113-cam01-001/evidence/evt-001-crossing.jpg",
    "clip": "runs/run-20261113-cam01-001/evidence/evt-001-clip.mp4"
  }
}
```

---

## 4. Quản Lý State (Ownership)

### 4.1 State Per Epoch

**TrackingEngine** và **EventEngine** duy trì state riêng biệt cho mỗi cặp `(camera_id, stream_epoch)`:

```
State key = (camera_id, stream_epoch)

TrackingEngine.state[key] = {
    active_tracks: Dict[track_id, Track],
    next_track_id: int,
    frame_count: int
}

EventEngine.state[key] = {
    pending_passages: Dict[passage_id, PassageState],
    confirmed_events: List[event_id],
    light_state_history: Deque[LightState]
}
```

**Quy tắc epoch**: Khi xảy ra reconnect RTSP hoặc restart pipeline:
1. `stream_epoch` tăng lên 1 (không bao giờ giảm).
2. Tạo state mới hoàn toàn cho epoch mới.
3. **Không** nối state từ epoch cũ sang epoch mới (track_id cũ không tiếp tục).
4. Ghi log khoảng thời gian bị gián đoạn vào DB.

**Lý do**: Việc nối state cross-epoch tiềm ẩn nhiều lỗi (track ID collision, timestamp discontinuity). Đơn giản hóa bằng cách coi mỗi epoch là một luồng độc lập.

### 4.2 PassageCounter và Chống Trùng (FR13)

- Mỗi lần xe được xác nhận vượt qua vạch đếm, tạo một `Passage` với `passage_id` duy nhất.
- `passage_id` được tạo từ: `{run_id}:{track_id}:{line_id}:{crossing_frame}`.
- EventEngine dùng `passage_id` làm khóa để liên kết sự kiện - một passage chỉ tạo tối đa một event cho mỗi loại vi phạm.
- `dedup_key` trong Event đảm bảo retry không tạo bản ghi trùng.

---

## 5. Quản Lý Queue và Buffer

### 5.1 Frame Buffer

- **Giới hạn**: Frame buffer có kích thước tối đa (cấu hình được, ví dụ 60-120 frames).
- **Online mode (RTSP)**: Khi buffer đầy, bỏ frame cũ nhất có kiểm soát. Ghi log số frame bị bỏ và khoảng thời gian tương ứng vào metadata run.
- **Offline mode (video file)**: Không bỏ frame. Đọc theo chính sách sampling (ví dụ: mỗi N frame hoặc theo FPS mục tiêu).

### 5.2 Frame Reference TTL

- `frame_ref` trong FrameRecord trỏ đến file ảnh tạm. File này có TTL (thời gian sống) là T giây sau khi Evidence Builder xử lý xong.
- Sau TTL, file tạm bị xóa. Evidence Builder phải hoàn thành trước TTL.
- Frame được đánh dấu là ảnh "bằng chứng" (evidence image) thì được giữ lâu dài trong FileStorage.

### 5.3 EvidenceBuilder Queue và Retry

- EvidenceBuilder nhận Event từ hàng đợi.
- Retry tối đa **3 lần** cho mỗi event nếu thất bại (lỗi IO, timeout).
- Sau 3 lần thất bại, event chuyển vào **Dead Letter Queue**.
- Dead Letter Queue được log và cảnh báo người vận hành.
- `evidence_status` trong DB: `pending` → `generating` → `ready` / `failed`.

### 5.4 Dead Letter Queue

- Lưu event không thể xử lý sau số lần retry tối đa.
- Có thể retry thủ công từ giao diện quản trị.
- Không block pipeline chính - xử lý bất đồng bộ.

---

## 6. Chế Độ Offline vs Online

### 6.1 Offline Mode (Video Upload - FR01)

| Khía cạnh | Xử lý |
|-----------|-------|
| Nguồn | File video MP4/AVI được upload trước |
| Sampling | Đọc từng frame theo FPS cấu hình, có thể skip frame để tăng tốc |
| Checkpoint | Lưu checkpoint định kỳ mỗi N frames để có thể resume nếu crash |
| Frame buffer | Không giới hạn chặt (bounded bởi RAM), không bỏ frame |
| Thời gian xử lý | Chấp nhận chậm hơn realtime |
| Progress | Báo cáo % tiến độ theo số frame |
| Restart | Có thể resume từ checkpoint gần nhất |

### 6.2 Online Mode (RTSP - FR02)

| Khía cạnh | Xử lý |
|-----------|-------|
| Nguồn | Stream RTSP từ camera |
| Sampling | Xử lý realtime, bỏ frame có kiểm soát nếu pipeline chậm |
| Frame drop | Ghi log frame bị bỏ (frame_sequence, source_timestamp) |
| Reconnect | Phát hiện mất kết nối, reconnect tự động, tạo epoch mới |
| Latency | Mục tiêu < 2s delay (NFR01, chưa đo) |
| Health check | Heartbeat định kỳ, cảnh báo nếu quá nhiều frame bị drop |

---

## 7. Sơ Đồ Triển Khai (Dự Kiến)

```mermaid
flowchart TD
    subgraph "Docker Compose - CPU/GPU"
        subgraph "Pipeline Container"
            PL["Pipeline Worker\npython -m processing.pipeline.orchestrator"]
        end
        subgraph "API Container"
            API["FastAPI Server\npython -m backend.api.main"]
        end
        subgraph "Storage"
            PG[("PostgreSQL\n5432")]
            FS["File Storage\n/data/runs/"]
        end
        subgraph "Frontend Container"
            UI["Web UI\nNginx / React"]
        end
    end
    PL --> PG
    PL --> FS
    API --> PG
    API --> FS
    UI --> API
```

---

## 8. Quyết Định Kiến Trúc Quan Trọng

| Quyết định | Lựa chọn | Lý do |
|-----------|----------|-------|
| Web framework | FastAPI (đề xuất) | Async native, OpenAPI tự động, dễ validate Pydantic |
| Database | PostgreSQL | ACID, hỗ trợ JSON fields (rule_evidence), mature ecosystem |
| File storage | Local filesystem (đề xuất) | Đơn giản cho scope đồ án; có thể mở rộng sang S3-compatible |
| Detection model | YOLO (ứng viên) | Chưa chốt version - cần E01 đo pretrained |
| Tracking | ByteTrack / BoT-SORT | Cần E02 để so sánh |
| OCR | PaddleOCR / EasyOCR | Cần E06 để so sánh chất lượng biển số VN |
| Task queue | Chưa chốt | Celery / RQ / simple thread pool - phụ thuộc scale |

---

## 9. Tóm Tắt Điểm Thiết Kế Quan Trọng

1. **Không tự động xử phạt**: Tất cả sự kiện phải qua bước Review thủ công.
2. **Idempotency**: `dedup_key` và `Idempotency-Key` header đảm bảo retry không tạo bản ghi trùng.
3. **State isolation**: Mỗi `(camera_id, stream_epoch)` có state hoàn toàn độc lập.
4. **Evidence trước Review**: Người dùng chỉ thấy sự kiện khi đã có bằng chứng (image/clip).
5. **Config versioning**: Mỗi cấu hình camera có phiên bản - run luôn liên kết với config version cụ thể.
6. **Thời gian là source_timestamp**: Tất cả logic nghiệp vụ dùng thời gian từ nguồn video, không phải wall-clock.
