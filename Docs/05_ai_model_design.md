# 05 - Thiết Kế Model AI (Thiết kế/Dự kiến)

> **Trạng thái**: Tài liệu thiết kế - chưa có code triển khai  
> **Phiên bản**: 1.0 | **Ngày**: 2026-11-13  
> **Lưu ý**: Các model, thư viện và tham số là ứng viên - cần xác nhận bằng thực nghiệm (E01-E12)

---

## 1. Tổng Quan Stack AI

Hệ thống sử dụng nhiều module AI độc lập, mỗi module giải quyết một bài toán cụ thể. Các module giao tiếp qua hợp đồng dữ liệu chung (xem `04_system_architecture.md`).

```mermaid
flowchart TD
    FI["Frame Input\n(1920x1080)"] --> RM["ROI Mask\n(Config-driven)"]
    RM --> DET["Object Detector\n(YOLO - ứng viên)"]
    DET --> TRK["Multi-Object Tracker\n(ByteTrack / BoT-SORT)"]
    TRK --> PC["PassageCounter\n(Line Crossing Logic)"]
    TRK --> HM["Homography\n(Geometry)"]
    TRK --> HEL["Helmet Classifier\n(Per-person)"]
    TRK --> OCR["Plate OCR Pipeline\n(FR12)"]
    FI --> TLD["Traffic Light Detector\n(ROI Classifier)"]
    TLD --> EE["EventEngine\n(Rule-based)"]
    PC --> EE
    HM --> EE
    HEL --> EE
    OCR --> EE
```

---

## 2. Phát Hiện Đối Tượng (Object Detection)

### 2.1 Lựa Chọn Model

- **Họ model**: YOLO (ứng viên) - đây là **lựa chọn chưa chốt version**.
- Trước khi fine-tune cần **đo pretrained baseline** (Thực nghiệm E01).
- Các version YOLO cần đánh giá: YOLOv8n/s/m, YOLOv9, YOLO11 (tùy khả năng phần cứng).
- Tiêu chí chọn: mAP trên tập validation, FPS trên máy đích, kích thước model.

### 2.2 Lớp Đối Tượng

5 lớp chính cần nhận diện:

| ID | Tên lớp | Ghi chú |
|----|---------|---------|
| 0 | `motorcycle` | Xe máy, xe gắn máy |
| 1 | `car` | Ô tô con |
| 2 | `bus` | Xe buýt, xe khách |
| 3 | `truck` | Xe tải |
| 4 | `person` | Người đi bộ, người điều khiển xe |

**Lưu ý**: COCO pretrained YOLO có các lớp này sẵn. Nếu fine-tune cần dataset giao thông Việt Nam với 5 lớp trên.

### 2.3 Input/Output Pipeline

```
Input: Frame gốc (1920 × 1080, RGB)
  ↓
ROI Mask (optional): Che vùng không cần xử lý
  ↓
Resize: Theo model size (640×640 hoặc 1280×1280)
  ↓
Normalize: [0, 1] hoặc ImageNet mean/std
  ↓
YOLO Inference
  ↓
NMS (Non-Maximum Suppression)
  ↓
Post-filter: confidence > threshold, lớp trong whitelist
  ↓
Output: List[Detection] với bbox_norm (0-1 scale so với ảnh gốc)
```

**Chính sách ROI**:
- Option A: Áp dụng ROI mask **trước** khi detect (che pixel ngoài vùng quan tâm) → giảm false positive ngoài vùng, nhưng không giảm compute.
- Option B: Detect toàn bộ frame, lọc detection **sau** theo ROI → đơn giản hơn, có thể detect thêm vùng ngoài.
- Quyết định: TBD sau E01. Mặc định Option B cho giai đoạn đầu.

### 2.4 Thực Nghiệm Liên Quan

- **E01**: So sánh YOLO pretrained vs fine-tuned trên dataset giao thông VN.
  - Metric: mAP50, mAP50-95, FPS, precision/recall per class.
  - Input: 500-1000 ảnh labeled per class (cần thu thập).
  - Output: Quyết định model version và cần/không cần fine-tune.

---

## 3. Theo Dõi Đa Đối Tượng (Multi-Object Tracking)

### 3.1 Ứng Viên Tracker

| Tracker | Điểm mạnh | Điểm yếu |
|---------|-----------|----------|
| **ByteTrack** | Nhanh, ổn định, xử lý tốt low-confidence detection | Ít thông tin appearance |
| **BoT-SORT** | Kết hợp motion + appearance, chính xác hơn với occlusion | Phức tạp hơn, cần feature extractor |

Cần **E02** để so sánh hai tracker trên dataset giao thông VN.

### 3.2 Adapter Pattern

Để so sánh tracker dễ dàng và tránh lock-in, dùng adapter pattern:

```python
# Thiết kế dự kiến - chưa triển khai
class TrackerBase:
    """Abstract base class cho mọi tracker."""
    
    def update(
        self,
        detections: List[Detection],
        frame_record: FrameRecord
    ) -> List[Track]:
        """
        Input: List[Detection] từ PerceptionWorker
        Output: List[Track] với track_id nhất quán
        """
        raise NotImplementedError
    
    def reset(self) -> None:
        """Reset state - gọi khi bắt đầu epoch mới."""
        raise NotImplementedError
```

Cả ByteTrack và BoT-SORT đều implement `TrackerBase`. Pipeline gọi qua interface này, không phụ thuộc implementation cụ thể.

### 3.3 State Per Epoch

- State của tracker được khởi tạo khi bắt đầu `(camera_id, stream_epoch)`.
- Khi reconnect RTSP hoặc restart → `stream_epoch` tăng → gọi `tracker.reset()` → tạo state mới.
- **Không** chuyển track_id qua epoch: track cũ được đánh dấu `lost`, track mới có ID mới.

### 3.4 Xử Lý Mất Dấu (Track Loss)

```
frames_lost = 0: Đang thấy đối tượng (detected in current frame)
frames_lost = 1..N: Chưa thấy, nhưng track vẫn được giữ trong buffer
frames_lost > MAX_LOST: Track bị đánh dấu "lost" và xóa khỏi active tracks
```

- `MAX_LOST` = cấu hình được (ví dụ 30 frames = 1.2 giây ở 25fps).
- Track bị "lost" vẫn được lưu trong lịch sử để phân tích quỹ đạo.
- Event Engine chỉ xử lý track đang **active** (frames_lost = 0) trừ trường hợp đặc biệt.

### 3.5 Điểm Đại Diện (Representative Point)

**Luôn dùng bottom-center của bbox làm điểm đại diện trên mặt đường**:

```
representative_point = (
    (bbox.x1 + bbox.x2) / 2,  # x_center
    bbox.y2                     # y_bottom (gần mặt đường nhất)
)
```

**Lý do KHÔNG dùng centroid** (tâm bbox):
- Centroid nằm giữa không khí, không phải trên mặt đường.
- Homography mapping cần điểm trên mặt đường để tính khoảng cách thực.
- Bottom-center gần với điểm tiếp xúc bánh xe / chân người với mặt đường.

### 3.6 Thực Nghiệm Liên Quan

- **E02**: So sánh ByteTrack vs BoT-SORT.
  - Metric: MOTA, MOTP, ID Switch rate, FPS.
  - Điều kiện: cùng detector, cùng dataset video giao thông.
  - Output: Quyết định tracker mặc định.

---

## 4. Nhận Diện Đèn Giao Thông (FR07)

### 4.1 Thiết Kế Tổng Quan

Mỗi đèn giao thông trong cấu hình camera có:
- **ROI pixel**: Vùng ảnh chứa đèn (hình chữ nhật, cấu hình thủ công).
- **Luồng áp dụng**: Đèn này kiểm soát luồng xe nào (ví dụ: `["lane_1", "lane_2"]`).
- **Classifier**: Phân lớp trạng thái đèn trong ROI.

### 4.2 Phân Lớp Trạng Thái

| Trạng thái | Mô tả |
|-----------|-------|
| `red` | Đèn đỏ đang sáng rõ |
| `yellow` | Đèn vàng đang sáng rõ |
| `green` | Đèn xanh đang sáng rõ |
| `unknown` | Không xác định (đèn tắt, mờ, chuyển trạng thái) |

### 4.3 Window Smoothing

Chuyển trạng thái đèn thường có vài frame không rõ ràng → dùng window smoothing:

```
light_state = majority_vote(last_K_frames)
# K = 5 (ví dụ), có thể cấu hình
# Nếu không có majority → "unknown"
```

**Quan trọng - KHÔNG suy trạng thái đèn từ chuyển động xe**:
- Xe dừng lại KHÔNG có nghĩa là đèn đỏ.
- Xe chạy KHÔNG có nghĩa là đèn xanh.
- Chỉ dùng ROI classifier trực tiếp từ ảnh đèn.

### 4.4 Trạng Thái Tại crossing_ts

Khi phát hiện xe vượt vạch, **trạng thái đèn phải lấy tại `crossing_ts`**, không phải `confirmed_ts`:

```
# ĐÚNG
light_at_crossing = light_state_history[crossing_frame]

# SAI - không dùng
light_at_confirmed = light_state_history[confirmed_frame]
```

Lý do: `confirmed_ts` có thể cách `crossing_ts` vài giây (thời gian thu thập bằng chứng). Trong thời gian đó đèn có thể đã chuyển màu.

---

## 5. Phát Hiện Sự Kiện (Event Detection)

### 5.1 Vượt Đèn Đỏ (FR08)

**Điều kiện bắt buộc** (tất cả phải thỏa mãn):
1. Xe **cắt qua đoạn vạch hữu hạn** đúng chiều (không phải đi song song vạch).
2. Xe có **lịch sử theo dõi > N frames** trước khi cắt vạch (N cấu hình được, ví dụ 10).
3. Đèn giao thông kiểm soát luồng đó **đang đỏ tại `crossing_ts`**.
4. Xe **không xuất hiện đột ngột** sau vạch (phải thấy xe tiếp cận từ trước).

**Phản ví dụ bắt buộc** (các trường hợp KHÔNG được báo vi phạm):

| Tình huống | Lý do không báo |
|-----------|----------------|
| Xe qua lúc đèn xanh, sau đó đèn chuyển đỏ | Đèn tại crossing_ts = xanh → không vi phạm |
| Xe đứng rung sát vạch nhưng không cắt qua | Không có crossing event |
| Xe đột ngột xuất hiện sau vạch (không có lịch sử) | Thiếu lịch sử > N frames → bỏ qua |
| Xe rẽ hợp lệ từ làn rẽ riêng | Không trong luồng kiểm soát của đèn |

**Luồng xử lý**:
```
1. PassageCounter xác nhận crossing event → tạo Passage
2. EventEngine tra cứu:
   - light_state_at(crossing_ts) → phải là "red"
   - track.frames_before_crossing > N → phải đủ lịch sử
   - track đã ở phía trước vạch trước crossing → đúng chiều
3. Nếu tất cả thỏa → tạo Event(event_type="red_light_violation")
4. EvidenceBuilder thu thập frames quanh crossing_ts
```

### 5.2 Đi Ngược Chiều (FR09)

**Điều kiện bắt buộc**:
1. Quỹ đạo của xe có **hướng đối nghịch** với hướng quy định (cấu hình per-lane).
2. Góc quỹ đạo khác hướng quy định > θ độ (θ cấu hình được, ví dụ > 150°).
3. Dịch chuyển tích lũy > **D mét** trong vùng ngược chiều (D cấu hình được, ví dụ 5m).
4. Duy trì hành vi > **T giây** (T cấu hình được, ví dụ 2s) để tránh false positive khi rẽ.
5. Xe nằm trong vùng áp dụng quy tắc (cấu hình per-camera).

**Phản ví dụ bắt buộc**:

| Tình huống | Lý do không báo |
|-----------|----------------|
| Xe đứng yên | Không có dịch chuyển |
| Xe lùi ngắn < D mét | Dịch chuyển không đủ |
| Xe rẽ hợp lệ | Thời gian trong vùng ngược chiều < T giây |
| Xe ở ngoài vùng áp dụng | Không trong vùng config |

**Lưu ý**: Cần kiểm tra `frames_lost` - track bị gián đoạn nhiều có thể gây lỗi tính quỹ đạo.

### 5.3 Sai Làn (FR10)

- Phát hiện xe chạy ra ngoài làn được phép (theo cấu hình làn + lớp xe).
- Cần phân biệt: thay đổi làn hợp lệ vs vi phạm làn.
- Chi tiết rule: TBD trong E03.

---

## 6. Nhận Diện Mũ Bảo Hiểm (FR11)

### 6.1 Pipeline

```
1. Với mỗi "person" detection trong frame:
   a. Classify: helmet / no_helmet / unknown
   b. Link person → vehicle (motorcycle) gần nhất
   
2. Linking criteria (ví dụ):
   - Khoảng cách không gian: person bbox overlap hoặc near motorcycle bbox
   - Thời gian: person và motorcycle xuất hiện cùng lúc / liên tiếp
   - Track ID nhất quán qua nhiều frame
   
3. Kết quả: Per-track motorcycle → helmet_status (helmet/no_helmet/unknown)
```

### 6.2 Xử Lý Trường Hợp Bất Định

**Quy tắc**: Khi đầu người khuất, nhỏ, mờ, hoặc bị che → phân lớp là **`unknown`**, KHÔNG mặc định là `no_helmet`.

| Tình huống | Nhãn đúng | Lý do |
|-----------|----------|-------|
| Thấy rõ mũ | `helmet` | Confident |
| Không có mũ trên đầu | `no_helmet` | Confident |
| Đầu bị che/mờ/pixel nhỏ | `unknown` | Không đủ bằng chứng |
| Ngoài vùng ảnh | `unknown` | Không nhìn thấy |

**Chính sách báo vi phạm**: Chỉ báo khi `no_helmet` được xác nhận trong ít nhất M frames liên tiếp (M cấu hình được). `unknown` không được tính là vi phạm.

### 6.3 Thực Nghiệm Liên Quan

- **E04**: Đánh giá helmet classifier.
  - Cần dataset ảnh người cưỡi xe máy với/không mũ.
  - Metric: precision/recall cho no_helmet class.

---

## 7. OCR Biển Số Xe (FR12)

### 7.1 Pipeline Đầy Đủ

```
Frame
  ↓
[1] detect_plate: Phát hiện vùng biển số (bounding box)
  ↓
[2] crop: Cắt vùng biển số ra
  ↓
[3] preprocess: Tăng contrast, denoise, deskew
  ↓
[4] OCR: Nhận dạng ký tự → raw_text
  ↓
[5] rank_candidates: Nếu có nhiều candidate (confidence scores)
  ↓
[6] multi_frame_fusion: Tổng hợp kết quả từ nhiều frame → best_text
  ↓
Output: PlateResult {crop_image, raw_text, confidence, timestamp, rule_version}
```

### 7.2 Ứng Viên OCR

| Thư viện | Điểm mạnh | Điểm yếu |
|---------|-----------|----------|
| **PaddleOCR** | Hỗ trợ nhiều ngôn ngữ, chính xác cao | Nặng hơn |
| **EasyOCR** | Dễ dùng, nhiều ngôn ngữ | Có thể chậm hơn |

Cần **E06** để so sánh chất lượng trên biển số Việt Nam.

### 7.3 Dữ Liệu Lưu Trữ

Cho mỗi lần đọc biển số:
```json
{
  "plate_id": "plate-...",
  "event_id": "evt-...",
  "crop_image": "runs/.../evidence/plate-crop-001.jpg",
  "raw_text": "51A-123.45",
  "confidence": 0.87,
  "timestamp": 50.000,
  "rule_version": "v1.0",
  "frame_candidates": ["51A-123.45", "51A-123.45", "51A-12345"],
  "fusion_method": "majority_vote"
}
```

### 7.4 Quy Tắc Từ Chối

| Trường hợp | Xử lý |
|-----------|-------|
| Confidence < threshold (ví dụ 0.6) | Từ chối, không lưu raw_text |
| Biển số quá nhỏ (< 50px height) | Từ chối, đánh dấu `unreadable` |
| Chỉ 1 frame, nhiều nhiễu | Yêu cầu multi-frame fusion |

**QUAN TRỌNG - Quy tắc nghiêm cấm**: 
- **KHÔNG** ép regex thay ký tự thiếu bằng suy đoán không có bằng chứng. Ví dụ: đọc được "51A-1_3.45" (có ký tự mờ) → KHÔNG tự điền thành "51A-123.45" dựa trên regex.
- Nếu ký tự không rõ → giữ nguyên `raw_text` với ký tự không chắc, ghi nhận `confidence` thấp.

### 7.5 Multi-Frame Fusion

Khi xe xuất hiện nhiều frame → tổng hợp nhiều lần đọc:
1. Thu thập tất cả `raw_text` từ N frame tốt nhất (top N theo quality).
2. Voting: chọn text xuất hiện nhiều nhất (majority vote).
3. Nếu hòa (tie) → chọn theo confidence cao nhất.
4. Nếu tất cả confidence < threshold → `unreadable`.

---

## 8. Homography và Ước Lượng Tốc Độ (FR19)

### 8.1 Homography Calibration

Homography là phép biến đổi từ tọa độ ảnh (pixel) sang tọa độ thực (mét) trên mặt đường.

**Quy trình hiệu chỉnh** (cấu hình thủ công per-camera):
1. Chọn N điểm đặc trưng trên mặt đường trong ảnh (ví dụ: góc vạch kẻ đường, cột mốc).
2. Đo khoảng cách thực tế giữa các điểm đó (thước dây hoặc bản đồ).
3. Fit homography matrix H từ cặp (pixel_point, real_point) dùng OpenCV `findHomography`.
4. **Kiểm tra độc lập**: Dùng các điểm MỚI (không dùng trong fit) để verify H.

### 8.2 Điểm Quan Trọng

```
# CHỈ dùng bottom-center làm điểm mặt đường
pixel_point = track.representative_point  # = bottom-center bbox

# KHÔNG dùng:
# - centroid bbox (nằm giữa không khí)
# - top-center bbox (nóc phương tiện)
```

### 8.3 Ước Lượng Tốc Độ

```
speed_estimation:
  1. Lấy 2 điểm quỹ đạo cách nhau Δt giây
  2. Transform cả 2 sang tọa độ thực bằng H
  3. Tính khoảng cách Euclidean D (mét)
  4. speed = D / Δt (m/s) → km/h

Điều kiện đáng tin cậy:
  - track phải ổn định (frames_lost = 0 trong khoảng Δt)
  - bottom-center phải nằm trong vùng calibration
  - Góc camera phải thỏa mãn góc tối thiểu với mặt đường
```

### 8.4 Giới Hạn Và Cảnh Báo

> **Cảnh báo quan trọng**: Nếu thiếu chuẩn độc lập (independent validation points), ước lượng tốc độ chỉ dùng cho **demo/minh họa**, KHÔNG dùng để kết luận về độ chính xác tốc độ.

| Điều kiện | Mức độ tin cậy |
|-----------|---------------|
| Có ≥ 4 điểm fit + ≥ 2 điểm validate độc lập | Có thể báo cáo với sai số ước tính |
| Thiếu validation độc lập | Demo only - ghi rõ trong UI |
| Camera góc nghiêng > X° | Homography kém chính xác |

### 8.5 Thực Nghiệm Liên Quan

- **E10**: Kiểm tra độ chính xác homography bằng vật thể tham chiếu đo thực.
  - Input: Video với vật thể kích thước biết trước.
  - Output: Sai số ước lượng khoảng cách và tốc độ.

---

## 9. Tóm Tắt Thực Nghiệm AI

| Mã | Mô tả | Quyết định cần đưa ra |
|----|-------|----------------------|
| E01 | YOLO pretrained vs fine-tune | Chọn model version + cần/không fine-tune |
| E02 | ByteTrack vs BoT-SORT | Chọn tracker mặc định |
| E03 | Đánh giá event rules | Tune threshold, giảm false positive |
| E04 | Helmet classifier | Độ chính xác, threshold |
| E06 | PaddleOCR vs EasyOCR | Chọn OCR engine cho biển số VN |
| E08 | Tối ưu inference speed | TensorRT / ONNX / batch size |
| E10 | Homography validation | Độ chính xác tốc độ ước lượng |
| E11 | Real-time performance | Profiling pipeline end-to-end |

---

## 10. Nguyên Tắc Chung Cho Mọi Model AI

1. **Không ép kết quả**: Nếu model không chắc → trả về `unknown`/`unreadable`, KHÔNG ép thành kết quả có vẻ hợp lý.
2. **Lưu version**: Mọi inference đều ghi `model_version` vào kết quả để có thể tái lập.
3. **Confidence threshold**: Mọi model đều có threshold cấu hình được, kết quả dưới threshold bị loại.
4. **Multi-frame confirmation**: Sự kiện quan trọng (vi phạm) phải được xác nhận qua nhiều frame.
5. **Độc lập validation**: Thực nghiệm phải có validation set không dùng trong training/tuning.
