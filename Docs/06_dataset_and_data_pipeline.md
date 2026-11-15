# Đặc tả Dữ liệu và Pipeline Dữ liệu (Dataset & Data Pipeline)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Trạng thái:** Thiết kế quy chuẩn (Chưa thu thập dữ liệu quy mô lớn)  

---

## 1. Mục tiêu và Nguyên tắc Quản lý Dữ liệu

Tài liệu này xác định quy chuẩn cấu trúc nhãn, quy trình thu thập, quy định pháp lý về quyền riêng tư, cấu trúc metadata manifest, chiến lược phân chia tập dữ liệu (train/val/test) nhằm chống rò rỉ dữ liệu (data leakage), và cơ chế kiểm soát chất lượng (QA) phục vụ cho toàn bộ quá trình huấn luyện và đánh giá thực nghiệm (E01–E12).

---

## 2. Quy chuẩn Định dạng Nhãn (Annotation Schema)

### 2.1 Định dạng Phát hiện Đối tượng (Object Detection - YOLO Format)
Mỗi ảnh tương ứng với một tệp văn bản `.txt` cùng tên, mỗi dòng chứa thông tin của một đối tượng theo định dạng tọa độ chuẩn hóa $[0.0, 1.0]$:
```text
<class_id> <x_center_norm> <y_center_norm> <width_norm> <height_norm>
```
Bảng mã hóa danh mục đối tượng (5 nhóm cơ bản):

| Class ID | Tên danh mục | Mô tả và quy tắc bao đóng |
|---|---|---|
| `0` | `motorcycle` | Xe máy, xe gắn máy, xe đạp điện, xe máy điện (bao gồm cả người ngồi trên xe nếu nhãn chung xe+người; hoặc đóng riêng tùy mô hình) |
| `1` | `car` | Ô tô con, taxi, xe bán tải nhỏ (dưới 9 chỗ) |
| `2` | `bus` | Xe buýt công cộng, xe khách trên 16 chỗ |
| `3` | `truck` | Xe tải nhẹ, xe tải nặng, xe đầu kéo container |
| `4` | `person` | Người đi bộ, người đi xe đạp, người liên quan trong khu vực giao thông |

### 2.2 Định dạng Nhãn Theo dõi Quỹ đạo (Tracking Ground Truth - MOT Challenge Format)
Phục vụ đánh giá thuật toán theo dõi (E02):
```text
<frame_id>,<track_id>,<x_top_left>,<y_top_left>,<width>,<height>,<conf>,<class_id>,<visibility>
```
- `frame_id`: Số thứ tự khung hình trong video clip (bắt đầu từ 1).
- `track_id`: Định danh duy nhất và liên tục của phương tiện xuyên suốt phiên ghi hình.
- `visibility`: Hệ số nhìn rõ $[0.0, 1.0]$ phản ánh mức độ bị che khuất.

### 2.3 Định dạng Dữ liệu Trạng thái Đèn Tín hiệu Giao thông (Traffic Light Timeline)
Tệp JSON hoặc CSV lưu trữ dòng thời gian thay đổi trạng thái của từng cụm đèn tại nút giao:
```json
{
  "traffic_light_id": "TL_INTERSECTION_01_EAST",
  "camera_id": "CAM_01",
  "timeline": [
    {
      "start_time_sec": 0.0,
      "end_time_sec": 25.4,
      "state": "green",
      "controlled_directions": ["straight", "right"]
    },
    {
      "start_time_sec": 25.4,
      "end_time_sec": 28.4,
      "state": "yellow",
      "controlled_directions": ["straight", "right"]
    },
    {
      "start_time_sec": 28.4,
      "end_time_sec": 58.4,
      "state": "red",
      "controlled_directions": ["straight", "right"]
    }
  ]
}
```

### 2.4 Định dạng Nhãn Sự kiện Vi phạm Nghi vấn (Ground Truth Events)
Dùng để đánh giá độ chính xác của Event Engine (E03, E04):
```json
{
  "ground_truth_event_id": "GT_EVT_20261113_001",
  "video_id": "VID_20261113_0800_CAM01",
  "event_type": "red_light_violation",
  "vehicle_class": "motorcycle",
  "passage_id": "PSG_012",
  "stop_line_crossing_time_sec": 32.16,
  "light_state_at_crossing": "red",
  "confirmed_valid_violation": true,
  "notes": "Xe máy biển 29-X1 vượt vạch dừng sau khi đèn đỏ đã bật được 3.76 giây"
}
```

---

## 3. Nguồn Dữ liệu và Pháp lý Bản quyền (Data Governance)

### 3.1 Dữ liệu Tham khảo Ngoại vi
- **COCO:** Sử dụng trọng số khởi tạo (weights) được cung cấp công khai theo giấy phép Creative Commons Attribution 4.0.
- **BDD100K / VisDrone:** Sử dụng cho các phân tích đối sánh đặc trưng góc quay camera giám sát.

### 3.2 Dữ liệu Thực tế Thu thập tại Việt Nam
- **Địa điểm thu thập:** Các ngã tư giao thông đô thị có lắp đặt camera giám sát cố định hoặc camera ghi hình thử nghiệm với sự đồng ý của đơn vị phụ trách.
- **Quyền riêng tư và Bảo vệ dữ liệu cá nhân (PDPA):**
  - Dữ liệu thu thập tuyệt đối không được sử dụng để bôi nhọ, tiết lộ danh tính cá nhân hoặc công khai danh sách vi phạm khi chưa qua quy trình kiểm duyệt chính thức của cơ quan có thẩm quyền.
  - Video gốc và ảnh crop độ phân giải cao chứa biển số xe chỉ được lưu trữ trong phân vùng an toàn nội bộ (`storage/datasets/raw/`), có phân quyền truy cập nghiêm ngặt.
  - Không cam kết đưa các tệp video thô và ảnh nhận dạng vào kho lưu trữ mã nguồn Git công khai (phải đưa vào `.gitignore`).

---

## 4. Quản lý Siêu dữ liệu qua Tệp Manifest (Dataset Manifest)

Toàn bộ các tệp video và phân đoạn gán nhãn được lập chỉ mục thông qua bảng metadata `datasets/manifest.csv`:

| Cột | Kiểu dữ liệu | Ý nghĩa |
|---|---|---|
| `video_id` | String (Primary Key) | Mã định danh duy nhất của video (ví dụ: `VID_CAM01_20261113_0800`) |
| `source_filename` | String | Tên tệp lưu trữ trong thư mục dữ liệu |
| `camera_id` | String | Định danh camera và nút giao |
| `resolution` | String | Độ phân giải khung hình (ví dụ: `1920x1080`) |
| `source_fps` | Float | Tốc độ khung hình thực tế đo từ metadata video (ví dụ: `25.0`) |
| `duration_sec` | Float | Độ dài video tính bằng giây |
| `weather_condition` | String | Điều kiện thời tiết: `day_clear`, `day_rain`, `night_lighting` |
| `traffic_density` | String | Mật độ giao thông: `low`, `medium`, `high`, `congested` |
| `split` | String | Phân vùng dữ liệu: `train`, `val`, `test` |
| `has_detection_gt` | Boolean | Đã có nhãn phát hiện đối tượng hay chưa |
| `has_tracking_gt` | Boolean | Đã có nhãn theo dõi đa đối tượng hay chưa |
| `has_event_gt` | Boolean | Đã có nhãn sự kiện vi phạm hay chưa |

---

## 5. Chiến lược Phân chia Dữ liệu và Chống Rò rỉ (Split Strategy & Anti-Leakage)

### 5.1 Nguyên tắc Phân chia theo Phiên ghi hình (Video-Level Split)
> [!CAUTION]
> **Quy tắc bất di bất dịch:** Tuyệt đối **KHÔNG** phân chia tập huấn luyện và tập kiểm thử bằng cách xáo trộn ngẫu nhiên các khung hình (frame-level random split) từ cùng một video clip. Việc xáo trộn khung hình sẽ gây hiện tượng rò rỉ dữ liệu nghiêm trọng (Data Leakage) do các khung hình liền kề có độ tương đồng hình thái gần như tuyệt đối, dẫn đến kết quả đánh giá cao ảo trên giấy nhưng thất bại hoàn toàn trên thực tế.

- **Đơn vị phân chia:** Từng phiên video độc lập hoặc các khung giờ quay khác nhau cách nhau ít nhất một ngày.
- **Tỷ lệ phân chia mục tiêu:**
  - **Tập Huấn luyện (Train Set - 70%):** Dùng để tinh chỉnh trọng số mô hình phát hiện (E01).
  - **Tập Thẩm định (Validation Set - 15%):** Dùng để lựa chọn siêu tham số (confidence threshold, NMS IoU threshold, tracking distance threshold).
  - **Tập Kiểm thử Độc lập (Test Set - 15%):** Khóa hoàn toàn trong suốt quá trình phát triển; chỉ được sử dụng một lần duy nhất để báo cáo chỉ số cuối cùng (E01–E12).
- **Dữ liệu Hiệu chuẩn INT8 (E11 Calibration):** Tuyệt đối tách biệt khỏi tập Test; chỉ được lấy từ một tập con không nhãn của tập Train hoặc Validation.

---

## 6. Quy trình Kiểm định Chất lượng Dữ liệu (QA & Data Versioning)

1. **Kiểm tra chéo nhãn (Cross-Validation Annotation):** Đối với các sự kiện tranh chấp (như xe máy chớm chạm vạch khi đèn vàng chuyển đỏ), yêu cầu ghi nhận nhãn phụ và phân loại vào nhóm `ambiguous_case` để phân tích độ nhạy của thuật toán.
2. **Quản lý phiên bản dữ liệu:** Sử dụng mã hash SHA-256 của tệp `manifest.csv` và các tệp nhãn tương ứng để gắn kèm vào mọi nhật ký thực nghiệm (MLOps reproducibility).

