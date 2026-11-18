<p align="center">
  <img src="assets/banner.svg" alt="Traffic AI Monitoring Banner" width="100%" />
</p>

<p align="center">
  <img src="assets/logo.svg" alt="Traffic AI Logo" width="110" style="border-radius: 24px;" />
</p>

<h1 align="center">HỆ THỐNG GIÁM SÁT VÀ PHÂN TÍCH GIAO THÔNG THÔNG MINH ỨNG DỤNG AI</h1>
<p align="center">
  <em>AI Based Intelligent Traffic Monitoring and Analysis System</em>
</p>

<p align="center">
  <strong>Giải pháp thị giác máy tính và đường ống trí tuệ nhân tạo toàn diện cho giao thông đô thị Việt Nam: Tự động phân tích video camera cố định, phát hiện phương tiện đa lớp, theo dõi quỹ đạo, đếm lưu lượng qua vạch hữu hạn, phát hiện nghi vấn vi phạm (vượt đèn đỏ, đi ngược chiều, sai làn) và đóng gói hồ sơ bằng chứng hỗ trợ con người kiểm duyệt.</strong>
</p>

<p align="center">
  <a href="https://github.com/lehoangha1994/Giao_Thong/stargazers"><img src="https://img.shields.io/badge/STATUS-DEVELOPING%20M1-0E4A63?style=for-the-badge&logo=git&logoColor=white" alt="Status" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/PYTHON-3.12%20%7C%203.13-1E8FA8?style=for-the-badge&logo=python&logoColor=white" alt="Python" /></a>
  <a href="https://docs.ultralytics.com/"><img src="https://img.shields.io/badge/DETECTION-ULTRALYTICS%20YOLO-F28C1B?style=for-the-badge&logo=yolo&logoColor=white" alt="YOLO" /></a>
  <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/BACKEND-FASTAPI-0E4A63?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/LICENSE-ALL%20RIGHTS%20RESERVED-FFB547?style=for-the-badge&logo=open-source-initiative&logoColor=0E4A63" alt="License" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/FR%20Covered-22%20Requirements-0E4A63?style=flat-square" alt="FR" />
  <img src="https://img.shields.io/badge/Research%20Experiments-12%20Studies-1E8FA8?style=flat-square" alt="Experiments" />
  <img src="https://img.shields.io/badge/Test%20Plan-T01%E2%80%93T24-F28C1B?style=flat-square" alt="Tests" />
  <img src="https://img.shields.io/badge/GitHub%20Issues-18%20Tracked-3BB8C3?style=flat-square" alt="Issues" />
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-grey?style=flat-square&logo=linux" alt="Platform" />
</p>

---

> [!IMPORTANT]
> **THÔNG BÁO BẢN QUYỀN TOÀN PHẦN (ALL RIGHTS RESERVED):**  
> Bản quyền © 2026 thuộc về **LÊ HOÀNG HÀ**. Toàn bộ mã nguồn, thiết kế kiến trúc, sơ đồ kỹ thuật và tài liệu trong kho lưu trữ này là tài sản độc quyền của tác giả và được bảo hộ theo luật sở hữu trí tuệ. Nghiêm cấm sao chép, nhân bản, sửa đổi, phân phối lại hoặc thương mại hóa dưới mọi hình thức mà không có sự chấp thuận bằng văn bản của tác giả. Việc truy cập kho lưu trữ này chỉ nhằm mục đích tham khảo học thuật. Chi tiết xem tại [LICENSE](LICENSE).

---

## 📑 Mục Lục

- [1. Điểm Nổi Bật Của Hệ Thống](#1-điểm-nổi-bật-của-hệ-thống)
- [2. Kiến Trúc Đường Ống Xử Lý (Pipeline Architecture)](#2-kiến-trúc-đường-ống-xử-lý-pipeline-architecture)
- [3. Sơ Đồ Kỹ Thuật Chuyên Sâu](#3-sơ-đồ-kỹ-thuật-chuyên-sâu)
  - [3.1 Quy Trình Kiểm Duyệt Sự Kiện Vi Phạm (Sequence Diagram)](#31-quy-trình-kiểm-duyệt-sự-kiện-vi-phạm-sequence-diagram)
  - [3.2 Vòng Đời Trạng Thái Sự Kiện (State Diagram)](#32-vòng-đời-trạng-thái-sự-kiện-state-diagram)
  - [3.3 Hợp Đồng Dữ Liệu Cốt Lõi Pydantic (Class Diagram)](#33-hợp-đồng-dữ-liệu-cốt-lõi-pydantic-class-diagram)
  - [3.4 Lộ Trình Triển Khai Ba Cột Mốc (Roadmap)](#34-lộ-trình-triển-khai-ba-cột-mốc-roadmap)
- [4. Danh Mục Công Việc GitHub Issues](#4-danh-mục-công-việc-github-issues)
- [5. Bảng Chi Tiết Thành Phần Hệ Thống](#5-bảng-chi-tiết-thành-phần-hệ-thống)
- [6. Hướng Dẫn Cài Đặt & Sử Dụng](#6-hướng-dẫn-cài-đặt--sử-dụng)
- [7. Cấu Trúc Thư Mục Repository](#7-cấu-trúc-thư-mục-repository)
- [8. Thông Tin Tác Giả](#8-thông-tin-tác-giả)

---

## 1. Điểm Nổi Bật Của Hệ Thống

> [!NOTE]
> Các mục dưới đây mô tả **mục tiêu thiết kế** kèm **hiện trạng đã kiểm chứng**. Chất lượng trên video giao thông thật (mAP, IDF1, Event F1) **chưa được đo**; nguồn ghi nhận chính thức là [Docs/implementation-status.md](Docs/implementation-status.md).

<table>
  <tr>
    <td width="33%" align="top">
      <h3>🎯 Nhận Thức Đa Đối Tượng</h3>
      Adapter <strong>Ultralytics YOLO</strong> (YOLOv8/YOLO11, chọn checkpoint qua cấu hình) ánh xạ nhãn theo <em>tên lớp</em> của checkpoint về 4 nhóm xe (xe máy, ô tô, xe buýt, xe tải) cùng người đi bộ.<br/><sub>Hiện trạng: adapter và ánh xạ nhãn đã có test; chưa benchmark trên video Việt Nam.</sub>
    </td>
    <td width="33%" align="top">
      <h3>🔄 Theo Dõi &amp; Đếm Lượt Chuẩn Xác</h3>
      Baseline <strong>IoUTracker</strong> hai ngưỡng độ tin cậy (chịu được detector đổi nhãn car/truck/bus) kết hợp giao cắt đoạn thẳng hữu hạn <strong>LineCrossing</strong>; mỗi lượt xe (Passage) chỉ được đếm một lần trên mỗi vạch, kể cả khi rung quanh vạch.<br/><sub>Hiện trạng: chưa tích hợp ByteTrack/BoT-SORT tham chiếu; chưa tự nối lượt xe khi đổi track ID.</sub>
    </td>
    <td width="33%" align="top">
      <h3>🚦 Bắt Vi Phạm Theo Crossing Time</h3>
      Rule vượt đèn đỏ xét trạng thái đèn tại <strong>thời điểm cắt vạch dừng (crossing timestamp)</strong>, nên xe qua vạch lúc đèn xanh rồi đèn mới chuyển đỏ không bị gắn nghi vấn.<br/><sub>Hiện trạng: rule thử nghiệm, đúng trên kịch bản synthetic; chưa kiểm tra diễn biến sau vạch, chưa bật trong worker.</sub>
    </td>
  </tr>
  <tr>
    <td width="33%" align="top">
      <h3>🛡️ Chống Trùng Lặp Thông Minh</h3>
      <strong>EventDeduplicator</strong> khóa sự kiện theo <code>dedup_key</code> của lượt xe; hai xe khác nhau vi phạm cùng lúc vẫn được giữ riêng.<br/><sub>Hiện trạng: khóa trong RAM theo run; chưa có ràng buộc DB chống trùng khi retry.</sub>
    </td>
    <td width="33%" align="top">
      <h3>📸 Đóng Gói Bằng Chứng Toàn Diện</h3>
      Thiết kế hồ sơ 3 thành phần: ảnh toàn cảnh có chú thích (Overlay), ảnh cắt phương tiện (Crop) và clip ngữ cảnh lấy từ bộ đệm tuần hoàn.<br/><sub>Hiện trạng: <code>EvidenceBuilder</code> thử nghiệm, FPS cố định, chưa nối worker/API.</sub>
    </td>
    <td width="33%" align="top">
      <h3>👥 Luồng Duyệt Con Người (Human-in-the-Loop)</h3>
      Hệ thống <strong>không tự ý phạt tự động</strong>: mọi sự kiện chỉ là <em>nghi vấn</em> chờ người vận hành duyệt hoặc bác bỏ kèm lý do.<br/><sub>Hiện trạng: endpoint duyệt prototype, chưa xác thực/RBAC, chưa lưu lịch sử duyệt; giao diện web là bản mô phỏng.</sub>
    </td>
  </tr>
</table>

---

## 2. Kiến Trúc Đường Ống Xử Lý (Pipeline Architecture)

<p align="center">
  <img src="assets/workflow.svg" alt="Traffic AI End-to-End Workflow" width="100%" />
</p>

Hệ thống được thiết kế theo nguyên lý phân tách trách nhiệm (Separation of Concerns), dữ liệu luân chuyển một chiều giữa các module độc lập thông qua hợp đồng dữ liệu chuẩn hóa. Sơ đồ thể hiện **kiến trúc mục tiêu**; worker hiện chạy nhánh đọc video → YOLO → IoUTracker → đếm qua vạch → DB:

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#0E4A63','primaryTextColor':'#FFFFFF','primaryBorderColor':'#3BB8C3','lineColor':'#F28C1B','secondaryColor':'#082A38','tertiaryColor':'#0E4A63','edgeLabelBackground':'#0E4A63','textColor':'#FFFFFF'}}}%%
flowchart TD
    subgraph Ingest["1. Video Ingest Layer"]
        A["Nguồn Video: Tệp MP4 / Luồng RTSP"] --> B["Trích xuất Frame & Gán source_timestamp"]
        B --> C["Ring FrameBuffer (Bộ đệm tuần hoàn)"]
    end

    subgraph Perception["2. Perception & Tracking Layer"]
        B --> D["YOLO Detector Adapter (Xe máy, Ô tô, Tải, Buýt)"]
        D --> E["ByteTrack / IoU MOT Adapter"]
        E --> F["Duy trì Quỹ đạo & Vector Vận tốc TrackRecord"]
        B --> G["Traffic Light ROI Classifier (Đỏ, Vàng, Xanh, Unknown)"]
    end

    subgraph Logic["3. Event & Passage Engine"]
        F --> H["Finite LineCrossing (Cắt vạch dừng hai chiều)"]
        H --> I["PassageCounter (Tăng số đếm lưu lượng)"]
        H & G --> J{"Kiểm Tra Vượt Đèn Đỏ\n(Light Color tại Crossing?)"}
        F --> K{"Kiểm Tra Ngược Chiều\n(Góc Vector lệch ≥ 135°?)"}
        J -- "Đèn Đỏ & Qua Vạch" --> L["Sinh Sự Kiện Nghi Vấn Vượt Đỏ"]
        K -- "Đi Ngược Hướng" --> M["Sinh Sự Kiện Nghi Vấn Ngược Chiều"]
        L & M --> N["Passage Deduplicator (Chống Trùng Lặp Sự Kiện)"]
    end

    subgraph Evidence["4. Evidence & Storage Layer"]
        N --> O["EvidenceBuilder"]
        C -.-> O
        O --> P["Hồ Sơ: Ảnh Chú Thích + Ảnh Crop + Clip MP4 5–7s"]
        P --> Q[("Cơ Sở Dữ Liệu SQLite / PostgreSQL")]
        I --> Q
    end

    subgraph Delivery["5. Review & Application Layer"]
        Q --> R["FastAPI REST Backend"]
        R --> S["Web UI Kiểm Duyệt Vi Phạm (Duyệt / Hủy)"]
        R --> T["Bản Đồ Nhiệt Heatmap & Báo Cáo CSV/PDF"]
    end
```

---

## 3. Sơ Đồ Kỹ Thuật Chuyên Sâu

### 3.1 Quy Trình Kiểm Duyệt Sự Kiện Vi Phạm (Sequence Diagram)
Sơ đồ minh họa tương tác hoàn chỉnh giữa Video Stream, Đường ống AI, Bộ tạo bằng chứng, Cơ sở dữ liệu và Người vận hành:

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#0E4A63','primaryTextColor':'#FFFFFF','primaryBorderColor':'#3BB8C3','lineColor':'#F28C1B','secondaryColor':'#082A38','tertiaryColor':'#0E4A63','edgeLabelBackground':'#0E4A63','textColor':'#FFFFFF'}}}%%
sequenceDiagram
    autonumber
    actor Operator as 👮 Người Vận Hành (Traffic Operator)
    participant Pipeline as ⚙️ Processing Pipeline
    participant Rules as 🚦 Event Rules & Dedup
    participant Builder as 📸 Evidence Builder
    participant DB as 🗄️ Database & Storage
    participant API as 🌐 FastAPI Server

    Pipeline->>Rules: Gửi TrackRecord + Crossing Timestamp + Light State
    Rules->>Rules: Đối chiếu trạng thái đèn tại mốc Crossing (Đỏ)
    Rules->>Rules: Kiểm tra Dedup Key (camera, epoch, passage, type)
    alt Sự kiện hợp lệ và chưa từng xuất hiện
        Rules->>Builder: Kích hoạt tạo bằng chứng (event_id, time window)
        Builder->>Builder: Trích xuất FrameBuffer, vẽ BBox, cắt Clip 5–7s
        Builder->>DB: Lưu file ảnh, clip MP4 và EventRecord (review_status='pending')
        DB-->>API: Cập nhật sự kiện mới vào hàng đợi
        Operator->>API: Mở màn hình duyệt, gọi GET /events?status=pending
        API-->>Operator: Trả về danh sách kèm ảnh crop và link video clip
        Operator->>Operator: Xem lại clip ngữ cảnh và đánh giá bằng chứng
        Operator->>API: Gửi quyết định POST /events/{id}/review (confirmed, note="Xe vượt rõ ràng")
        API->>DB: Cập nhật review_status='confirmed', lưu audit log (reviewer, timestamp)
        DB-->>Operator: Xác nhận duyệt thành công, đưa vào báo cáo thống kê
    else Bị trùng lặp hoặc cắt vạch lúc đèn xanh
        Rules-->>Pipeline: Bỏ qua, không tạo sự kiện rác
    end
```

### 3.2 Vòng Đời Trạng Thái Sự Kiện (State Diagram)
Quản lý trạng thái độc lập giữa khâu nhận diện, khâu tạo bằng chứng và khâu kiểm duyệt của con người:

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#0E4A63','primaryTextColor':'#FFFFFF','primaryBorderColor':'#3BB8C3','lineColor':'#F28C1B','secondaryColor':'#082A38','tertiaryColor':'#0E4A63','edgeLabelBackground':'#0E4A63','textColor':'#FFFFFF'}}}%%
stateDiagram-v2
    [*] --> Detected: Phát hiện vi phạm tại điểm Crossing
    
    state Detected {
        [*] --> DedupChecking: Kiểm tra khóa chống trùng
        DedupChecking --> Dropped: Trùng lặp lượt xe (Duplicate)
        DedupChecking --> PendingEvidence: Hợp lệ (New Event)
    }

    state EvidenceBuilding {
        PendingEvidence --> RenderingClip: Trích xuất FrameBuffer
        RenderingClip --> EvidenceReady: Ghi file ảnh & clip MP4 thành công
        RenderingClip --> EvidenceFailed: Lỗi I/O ổ đĩa hoặc tràn buffer (T22, T17)
    }

    state HumanReview {
        EvidenceReady --> UnderReview: Người vận hành mở xem hồ sơ
        UnderReview --> Confirmed: Xác nhận vi phạm (Đủ chứng cứ)
        UnderReview --> Dismissed: Bác bỏ sự kiện (Xe ưu tiên / Biển số mờ)
    }

    Confirmed --> Archived: Lưu vào báo cáo xử lý chính thức
    Dismissed --> Archived: Lưu vết kiểm toán (Audit Trail)
    Dropped --> [*]
    Archived --> [*]
```

### 3.3 Hợp Đồng Dữ Liệu Cốt Lõi Pydantic (Class Diagram)
Các cấu trúc thực thể dữ liệu chuẩn hóa bất biến trên toàn hệ thống trong `processing/contracts/`:

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#0E4A63','primaryTextColor':'#FFFFFF','primaryBorderColor':'#3BB8C3','lineColor':'#F28C1B','secondaryColor':'#082A38','tertiaryColor':'#0E4A63','edgeLabelBackground':'#0E4A63','textColor':'#FFFFFF'}}}%%
classDiagram
    class FrameRecord {
        +str schema_version
        +str run_id
        +str camera_id
        +int stream_epoch
        +int frame_sequence
        +int source_timestamp
        +str time_base
        +int width
        +int height
        +str frame_ref
        +validate_dimensions()
    }

    class DetectionRecord {
        +str detection_id
        +int frame_sequence
        +int source_timestamp
        +int class_id
        +str class_name
        +float confidence
        +List~float~ bbox_xyxy
        +validate_bbox()
    }

    class TrackRecord {
        +int track_id
        +List~float~ current_bbox
        +List~Point~ trajectory
        +List~float~ velocity_vector
        +str state
        +int missed_frames
    }

    class EventRecord {
        +str event_id
        +str event_type
        +str run_id
        +str camera_id
        +int track_id
        +str passage_id
        +int crossing_timestamp
        +str review_status
        +str evidence_status
        +dict metadata
    }

    FrameRecord "1" --> "*" DetectionRecord : chứa các phát hiện
    DetectionRecord "*" --> "1" TrackRecord : liên kết theo vết
    TrackRecord "1" --> "*" EventRecord : tạo ra sự kiện nghi vấn
```

### 3.4 Lộ Trình Triển Khai Ba Cột Mốc (Roadmap)

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#0E4A63','primaryTextColor':'#FFFFFF','primaryBorderColor':'#3BB8C3','lineColor':'#F28C1B','secondaryColor':'#082A38','tertiaryColor':'#0E4A63','edgeLabelBackground':'#0E4A63','textColor':'#FFFFFF'}}}%%
flowchart LR
    subgraph M1["MILESTONE 1 (Tuần 1–8)\nNền Tảng Cốt Lõi & Bằng Chứng"]
        direction TB
        M1_1["#1 AIT-001: Schema & Time Contract"]
        M1_2["#2 AIT-002: YOLO Detector Adapter"]
        M1_3["#3 AIT-003: ByteTrack Tracking Adapter"]
        M1_4["#4 AIT-004: LineCrossing & Passage Counter"]
        M1_5["#5 AIT-005: Vượt Đèn Đỏ theo Crossing Time"]
        M1_6["#6 AIT-006: Đi Ngược Chiều theo Quỹ Đạo"]
        M1_7["#7 AIT-007: Khử Trùng Lặp theo Lượt Xe"]
        M1_8["#8 AIT-008: Đóng Gói Bằng Chứng (Ảnh/Clip)"]
        M1_9["#9 AIT-009: REST API Tra Cứu & Kiểm Duyệt"]
        M1_1 --> M1_2 --> M1_3 --> M1_4 --> M1_5 & M1_6 --> M1_7 --> M1_8 --> M1_9
    end

    subgraph M2["MILESTONE 2 (Tuần 9–16)\nNghiệp Vụ Mở Rộng & Web UI"]
        direction TB
        M2_1["#10 AIT-010: Phân Quyền RBAC & Quyền Riêng Tư"]
        M2_2["#11 AIT-011: Nhận Diện Mũ Bảo Hiểm & Liên Kết"]
        M2_3["#12 AIT-012: Nhận Diện Biển Số & OCR Chuẩn VN"]
        M2_4["#13 AIT-013: Phát Hiện Đi Sai Làn Đường"]
        M2_5["#14 AIT-014: Luồng RTSP & Tự Phục Hồi Epoch"]
        M2_6["#16 AIT-016: Bản Đồ Nhiệt Heatmap & Báo Cáo"]
    end

    subgraph M3["MILESTONE 3 (Tuần 17–24)\nNghiệm Thu, Tối Ưu & Đóng Gói"]
        direction TB
        M3_1["#15 AIT-015: Homography Mặt Đường & Ước Lượng Tốc Độ"]
        M3_2["#17 AIT-017: Tối Ưu Hóa TensorRT & Hồi Quy Model"]
        M3_3["#18 AIT-018: Đóng Gói Docker Compose & WebRTC Streaming"]
    end

    M1 ==> M2 ==> M3
```

---

## 4. Danh Mục Công Việc GitHub Issues

Toàn bộ **18 gói công việc (Issues)** đã được khởi tạo trực tiếp trên kho lưu trữ GitHub và phân bổ theo 3 Milestones:

| Draft ID | GitHub Issue | Tiêu Đề Gói Công Việc | Milestone | Ưu Tiên | Trạng Thái | Truy Vết Đặc Tả |
|:---:|:---:|---|:---:|:---:|:---:|:---:|
| `AIT-001` | [#1](https://github.com/lehoangha1994/Giao_Thong/issues/1) | **[CONTRACT]** Chuẩn hóa Schema FrameRecord, Detection, Track, Event và Time Contract | M1 | `P0` (Blocker) | `status:ready` | `FR01`, `FR18`; `T12` |
| `AIT-002` | [#2](https://github.com/lehoangha1994/Giao_Thong/issues/2) | **[PERCEPTION]** Tích hợp YOLO Detector Adapter và Benchmark Pretrained Trên Video Giao Thông | M1 | `P0` (Blocker) | `status:ready` | `FR04`; `E01`, `E08`; `T01`, `T04` |
| `AIT-003` | [#3](https://github.com/lehoangha1994/Giao_Thong/issues/3) | **[TRACKING]** Adapter ByteTrack vs BoT-SORT trên Cùng Detection Batch | M1 | `P0` (Blocker) | `status:backlog` | `FR05`; `E02`; `T08` |
| `AIT-004` | [#4](https://github.com/lehoangha1994/Giao_Thong/issues/4) | **[PASSAGE]** Xây dựng LineCrossing Hữu hạn và Bộ đếm Lưu lượng Phương tiện Bền vững | M1 | `P0` (Blocker) | `status:backlog` | `FR06`, `FR13`; `T12` |
| `AIT-005` | [#5](https://github.com/lehoangha1994/Giao_Thong/issues/5) | **[EVENT]** Động cơ Phát hiện Nghi vấn Vượt Đèn Đỏ theo Dòng Thời gian | M1 | `P0` (Blocker) | `status:backlog` | `FR07`, `FR08`; `E03`; `T01`–`T04` |
| `AIT-006` | [#6](https://github.com/lehoangha1994/Giao_Thong/issues/6) | **[EVENT]** Động cơ Phát hiện Nghi vấn Đi Ngược Chiều theo Quỹ đạo | M1 | `P0` (Blocker) | `status:backlog` | `FR09`; `E03`; `T05`–`T07` |
| `AIT-007` | [#7](https://github.com/lehoangha1994/Giao_Thong/issues/7) | **[DEDUP]** Cơ chế Chống Trùng lặp Sự kiện theo Lượt xe và Bảo vệ Số đếm | M1 | `P0` (Blocker) | `status:backlog` | `FR13`; `E04`; `T08`, `T09`, `T18` |
| `AIT-008` | [#8](https://github.com/lehoangha1994/Giao_Thong/issues/8) | **[EVIDENCE]** Đóng gói Hồ sơ Bằng chứng: Ảnh Chú thích, Crop và Clip Ngữ cảnh | M1 | `P0` (Blocker) | `status:backlog` | `FR14`; `T12`, `T17`, `T22` |
| `AIT-009` | [#9](https://github.com/lehoangha1994/Giao_Thong/issues/9) | **[BACKEND]** Xây dựng REST API Tra cứu Phiên, Sự kiện và Kiểm duyệt Vi phạm | M1 | `P0` (Blocker) | `status:backlog` | `FR15`, `FR16`, `FR18` |
| `AIT-010` | [#10](https://github.com/lehoangha1994/Giao_Thong/issues/10) | **[SECURITY]** Kiểm soát Truy cập Phân quyền RBAC và Bảo vệ Quyền Riêng tư Biển số xe | M2 | `P1` (High) | `status:backlog` | `FR17`; `T23` |
| `AIT-011` | [#11](https://github.com/lehoangha1994/Giao_Thong/issues/11) | **[HELMET]** Nhận diện Mũ Bảo hiểm và Liên kết Người với Phương tiện | M2 | `P1` (High) | `status:backlog` | `FR11`; `E05`; `T10`, `T11` |
| `AIT-012` | [#12](https://github.com/lehoangha1994/Giao_Thong/issues/12) | **[OCR]** Nhận diện Biển số xe và Trích xuất Ký tự OCR theo Quy chuẩn Việt Nam | M2 | `P1` (High) | `status:backlog` | `FR12`; `E06`; `T14` |
| `AIT-013` | [#13](https://github.com/lehoangha1994/Giao_Thong/issues/13) | **[LANE]** Phát hiện Sự kiện Nghi vấn Đi Sai Làn đường theo Quy tắc Cấu hình | M2 | `P1` (High) | `status:backlog` | `FR10`; `E07`; `T13` |
| `AIT-014` | [#14](https://github.com/lehoangha1994/Giao_Thong/issues/14) | **[STREAMING]** Kết nối Luồng RTSP Trực tiếp với Cơ chế Tự Phục hồi và Epoch Mới | M2 | `P1` (High) | `status:backlog` | `FR02`; `E09`; `T19`, `T21` |
| `AIT-015` | [#15](https://github.com/lehoangha1994/Giao_Thong/issues/15) | **[GEOMETRY]** Hiệu chỉnh Mặt đường qua Homography và Ước lượng Tốc độ có Điều kiện | M3 | `P2` (Medium) | `status:backlog` | `FR19`; `E10`; `T15` |
| `AIT-016` | [#16](https://github.com/lehoangha1994/Giao_Thong/issues/16) | **[ANALYTICS]** Xây dựng Bản đồ Nhiệt Mật độ Giao thông Heatmap và Xuất Báo cáo | M2 | `P2` (Medium) | `status:backlog` | `FR16`, `FR20`; `T24` |
| `AIT-017` | [#17](https://github.com/lehoangha1994/Giao_Thong/issues/17) | **[RUNTIME]** Tối ưu hóa Suy luận TensorRT FP16/INT8 và Kiểm tra Hồi quy Mô hình | M3 | `P2` (Medium) | `status:backlog` | `FR21`; `E08`, `E11`; `T16` |
| `AIT-018` | [#18](https://github.com/lehoangha1994/Giao_Thong/issues/18) | **[DEPLOY]** Đóng gói Hệ thống Đa Dịch vụ qua Docker Compose và Streaming WebRTC | M3 | `P2` (Medium) | `status:backlog` | `FR21`, `FR22`; `E12`; `T20` |

---

## 5. Bảng Chi Tiết Thành Phần Hệ Thống

<details>
<summary><strong>🔍 Nhấn vào đây để xem chi tiết Danh mục API Endpoints &amp; Mã Nguồn</strong></summary>

### Danh mục REST API (FastAPI)

Bảng dưới là các endpoint **đã có trong mã nguồn** ([backend/api/main.py](backend/api/main.py)). API hiện **chưa có xác thực/phân quyền** nên chỉ chạy ở `127.0.0.1` cho phát triển.

| Phương Thức | Endpoint URI | Mô Tả Chức Năng | Hiện trạng |
|:---:|---|---|:---:|
| `GET` | `/health` | Kiểm tra tình trạng API và cơ sở dữ liệu | Đã có |
| `POST` | `/api/v1/runs` | Khóa cấu hình và đưa phiên phân tích video offline vào hàng đợi (worker chạy riêng) | Đã có, chỉ `source_type=file` |
| `GET` | `/api/v1/runs/{run_id}` | Trạng thái, tiến độ và lỗi của phiên | Đã có |
| `GET` | `/api/v1/runs/{run_id}/manifest` | Snapshot cấu hình, hash video/checkpoint/mã nguồn phục vụ tái lập | Đã có |
| `GET` | `/api/v1/runs/{run_id}/counts` | Bảng đếm lưu lượng theo vạch, hướng và lớp xe | Đã có |
| `GET` | `/api/v1/runs/{run_id}/events` | Sự kiện nghi vấn của phiên, lọc theo `event_type`, `review_status` | Đã có |
| `POST` | `/api/v1/events/{event_id}/review` | Ghi quyết định `approved` / `dismissed` | Prototype, chưa auth |

Các endpoint trong lộ trình (chưa có): tra cứu sự kiện toàn hệ thống, tải/stream file bằng chứng, xuất báo cáo CSV/Excel, phân quyền Operator/Admin (AIT-009, AIT-010, AIT-016).

### Hiện Trạng Đánh Giá Khoa Học (12 Thí Nghiệm E01–E12)
- **E01 (Mô hình YOLO):** Đã có adapter và ánh xạ nhãn; đang chờ bộ trọng số và tập dữ liệu kiểm thử đường phố Việt Nam.
- **E02 (Bộ theo dõi):** Đã có baseline IoUTracker; chưa tích hợp và so sánh ByteTrack/BoT-SORT tham chiếu.
- **E03 (Quy tắc sự kiện theo thời gian):** RedLightEngine và WrongWayEngine là rule thử nghiệm, unit test pass trên kịch bản synthetic. Đây là kiểm thử logic, **không phải** Event F1 trên video thật.
- **E04 (Chống trùng lặp theo lượt xe):** EventDeduplicator và bộ đếm một lượt/vạch có unit test synthetic; chưa đo tỷ lệ trùng trên video thật.
- **E05–E12:** Đang trong lộ trình nghiên cứu của Milestone 2 và Milestone 3.

</details>

---

## 6. Hướng Dẫn Cài Đặt & Sử Dụng

### Yêu Cầu Phần Cứng & Môi Trường
- **Hệ điều hành:** Windows 10/11 (64-bit) hoặc Ubuntu 22.04 / 24.04 LTS.
- **Python:** Khuyến nghị **Python 3.12** hoặc 3.13 (đáp ứng ràng buộc thư viện số học).
- **Phần cứng:** CPU tối thiểu 4 cores, RAM 8GB (chạy CPU mode); Khuyến nghị GPU NVIDIA GTX 1660 / RTX 3060 trở lên nếu bật tăng tốc CUDA/TensorRT.

> [!TIP]
> Hệ thống hỗ trợ hoàn toàn chế độ chạy kiểm thử giả lập (Synthetic Testing) ngay cả trên các dòng máy tính xách tay văn phòng không trang bị GPU rời.

### Các Bước Cài Đặt Từng Bước

**Bước 1: Khởi tạo môi trường ảo và cài đặt thư viện**
```powershell
# Di chuyển vào thư mục dự án
cd "Giao_Thong"

# Tạo môi trường ảo Python
python -m venv .venv

# Kích hoạt môi trường ảo (Windows PowerShell)
.\.venv\Scripts\Activate.ps1
# Hoặc trên Linux/macOS: source .venv/bin/activate

# Cài đặt toàn bộ dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**Bước 2: Thiết lập biến môi trường**
```powershell
# Sao chép tệp cấu hình mẫu
Copy-Item .env.example .env
```

> [!WARNING]
> Luôn thay giá trị mẫu của `API_SECRET_KEY` bằng chuỗi ngẫu nhiên riêng và không dùng giá trị mặc định khi triển khai trên môi trường sản xuất. Luôn đảm bảo tệp `.env` nằm trong danh mục được `.gitignore` bảo vệ.

**Bước 3: Chạy bộ kiểm thử tự động (Pytest)**
```powershell
# Chạy toàn bộ các unit test và integration test
python -m pytest -v
```

**Bước 4: Chạy thử nghiệm phân tích video offline (CLI)**
```powershell
python -m scripts.run_offline --video storage/uploads/sample_traffic.mp4 --checkpoint storage/models/yolov8n.pt --camera-config configs/camera_templates/intersection_sample.yaml
```

**Bước 5: Khởi động máy chủ API và worker**
```powershell
# Terminal 1: máy chủ FastAPI (chỉ nhận và tra cứu run, không chạy inference)
python -m scripts.serve_api --port 8000

# Terminal 2: worker nhận run trong hàng đợi và chạy pipeline
python -m backend.workers.run_worker
```
Truy cập tài liệu API tự động tại: `http://localhost:8000/docs`<br/>
Giao diện web hiện là **bản mô phỏng bố cục** chưa gọi API: mở trực tiếp `frontend/index.html` (xem [frontend/README.md](frontend/README.md)).

---

## 7. Cấu Trúc Thư Mục Repository

```text
📦 Giao_Thong/
├── 📂 .github/                   # Cấu hình quản trị GitHub
│   ├── 📂 ISSUE_TEMPLATE/        # Issue forms (task, bug, research proposal)
│   └── 📄 PULL_REQUEST_TEMPLATE.md
├── 📂 ai/                        # Các module nhận thức AI & Computer Vision
│   ├── 📂 detection/             # Adapter phát hiện đối tượng YOLO
│   ├── 📂 tracking/              # Baseline IoUTracker (+ lớp tương thích ByteTrack)
│   └── 📂 traffic_light/         # Bộ phân loại màu đèn giao thông
├── 📂 assets/                    # Tài nguyên đồ họa vector động (SMIL)
│   ├── 🖼️ banner.svg             # Banner nhận diện thương hiệu
│   ├── 🖼️ logo.svg               # Logo biểu trưng Traffic AI
│   ├── 🖼️ workflow.svg           # Sơ đồ động luồng đường ống xử lý
│   └── 🖼️ signature.svg          # Thẻ chữ ký số tác giả Lê Hoàng Hà
├── 📂 backend/                   # Máy chủ ứng dụng & lưu trữ dữ liệu
│   ├── 📂 api/                   # FastAPI routes, schemas và dependencies
│   ├── 📂 db/                    # SQLAlchemy database models và session
│   ├── 📂 services/              # Nghiệp vụ phiên chạy (RunService)
│   └── 📂 workers/               # Tiến trình xử lý nền (RunWorker)
├── 📂 configs/                   # Cấu hình YAML và camera ngã tư
├── 📂 datasets/                  # Danh mục dữ liệu và tập split (train/val/test)
├── 📂 Docs/                      # 18 tài liệu thiết kế & quản trị chi tiết
├── 📂 evaluation/                # Công cụ đánh giá khoa học chỉ số F1/mAP
├── 📂 frontend/                  # Bản mô phỏng giao diện kiểm duyệt (chưa nối API)
├── 📂 issue-drafts/              # 18 bản nháp chi tiết chuẩn 14 đề mục
├── 📂 processing/                # Lõi xử lý video, cắt vạch và bằng chứng
│   ├── 📂 contracts/             # Pydantic schemas (Frame, Track, Event)
│   ├── 📂 event_engine/          # Động cơ vi phạm (Vượt đỏ, Ngược chiều, Dedup)
│   ├── 📂 evidence/              # Đóng gói ảnh crop và video clip MP4
│   ├── 📂 passage/               # Cắt vạch dừng LineCrossing và đếm xe
│   └── 📂 source/                # Video reader và Ring FrameBuffer
├── 📂 scripts/                   # Điểm vào thực thi dòng lệnh (CLI, API, Offline)
├── 📂 tests/                     # Unit + integration test Pytest (synthetic)
├── 📄 .env.example               # Mẫu cấu hình môi trường chuẩn
├── 📄 .gitignore                 # Bộ lọc loại trừ tệp nhạy cảm và binary nặng
├── 📄 LICENSE                    # Giấy phép bản quyền toàn phần All Rights Reserved
├── 📄 pyproject.toml             # Cấu hình dự án và công cụ đóng gói
├── 📄 README.md                  # Tài liệu giới thiệu dự án
└── 📄 requirements.txt           # Danh mục thư viện Python bắt buộc
```

---

## 8. Thông Tin Tác Giả

<div align="center">
  <img src="assets/logo.svg" alt="Traffic AI Emblem" width="75" />
  <br />
  <h2 style="margin-bottom: 4px; letter-spacing: 1.5px;">LÊ HOÀNG HÀ</h2>
  <p><strong>Tác Giả</strong></p>

  <p>
    <a href="https://github.com/lehoangha1994"><img src="https://img.shields.io/badge/GitHub-lehoangha1994-0E4A63?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>
    <a href="https://github.com/lehoangha1994"><img src="https://img.shields.io/badge/Portfolio-L%C3%AA%20Ho%C3%A0ng%20H%C3%A0-1E8FA8?style=for-the-badge&logo=aboutdotme&logoColor=white" alt="Portfolio" /></a>
    <a href="https://www.tiktok.com"><img src="https://img.shields.io/badge/TikTok-L%C3%AA%20Ho%C3%A0ng%20H%C3%A0-F28C1B?style=for-the-badge&logo=tiktok&logoColor=white" alt="TikTok" /></a>
  </p>

  <br />
  <img src="assets/signature.svg" alt="Chữ ký tác giả Lê Hoàng Hà" width="440" />
  <br />
  <p style="font-size: 13px; color: #6B8B99; margin-top: 12px;">
    Bản quyền © 2026 <strong>LÊ HOÀNG HÀ</strong>. Toàn bộ các quyền được bảo lưu (All Rights Reserved).
  </p>
</div>
