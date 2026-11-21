<p align="center">
  <img src="assets/banner.svg" alt="Banner dự án Traffic AI Monitoring (hình minh họa, không phải ảnh sản phẩm)" width="100%" />
</p>

<p align="center">
  <img src="assets/logo.svg" alt="Logo Traffic AI" width="110" style="border-radius: 24px;" />
</p>

<h1 align="center">HỆ THỐNG GIÁM SÁT VÀ PHÂN TÍCH GIAO THÔNG THÔNG MINH ỨNG DỤNG AI</h1>
<p align="center">
  <em>AI Based Intelligent Traffic Monitoring and Analysis System</em>
</p>

<p align="center">
  <strong>Đồ án phân tích video camera giao thông cố định: phát hiện và theo dõi phương tiện, đếm lượt xe qua vạch, tạo hồ sơ sự kiện <em>nghi</em> vi phạm để con người duyệt. Hệ thống không tự xử phạt.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/TR%E1%BA%A0NG%20TH%C3%81I-M1%20%C4%90ANG%20PH%C3%81T%20TRI%E1%BB%82N-0E4A63?style=for-the-badge" alt="Trạng thái: M1 đang phát triển" />
  <img src="https://img.shields.io/badge/PYTHON-3.13%20%C4%91%C3%A3%20ki%E1%BB%83m%20tra-1E8FA8?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.13 đã kiểm tra" />
  <img src="https://img.shields.io/badge/DETECTION-ULTRALYTICS%20YOLO-F28C1B?style=for-the-badge" alt="Ultralytics YOLO" />
  <img src="https://img.shields.io/badge/API-FASTAPI-0E4A63?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/LICENSE-ALL%20RIGHTS%20RESERVED-FFB547?style=for-the-badge" alt="All Rights Reserved" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/FR-22%20y%C3%AAu%20c%E1%BA%A7u-0E4A63?style=flat-square" alt="22 yêu cầu chức năng" />
  <img src="https://img.shields.io/badge/Th%C3%AD%20nghi%E1%BB%87m-E01%E2%80%93E12-1E8FA8?style=flat-square" alt="Thí nghiệm E01–E12" />
  <img src="https://img.shields.io/badge/K%E1%BB%8Bch%20b%E1%BA%A3n%20test-T01%E2%80%93T24-F28C1B?style=flat-square" alt="Kịch bản test T01–T24" />
  <img src="https://img.shields.io/badge/pytest-98%20passed%20(synthetic)-3BB8C3?style=flat-square" alt="98 test pass trên dữ liệu synthetic" />
</p>

---

> [!IMPORTANT]
> **BẢN QUYỀN (ALL RIGHTS RESERVED):** Bản quyền © 2026 thuộc về **LÊ HOÀNG HÀ**. Mã nguồn, thiết kế và tài liệu trong kho này được bảo hộ; không sao chép, sửa đổi, phân phối lại hoặc thương mại hóa khi chưa có chấp thuận bằng văn bản của tác giả. Quyền truy cập kho không đồng nghĩa với được cấp phép. Chi tiết tại [LICENSE](LICENSE).

> [!NOTE]
> **Trạng thái hiện tại (18/11/2026):** dự án đang ở mốc **M1**. Luồng **video offline → YOLO → IoUTracker → đếm qua vạch → SQLite/artifact** đã chạy được qua CLI, API và worker, được kiểm thử bằng dữ liệu synthetic. **Chưa có kết quả đo trên video giao thông thật** (mAP, IDF1, Event F1). Nguồn ghi nhận chính thức: [docs/implementation-status.md](docs/implementation-status.md).

## 📑 Mục Lục

1. [Giới thiệu](#1-giới-thiệu)
2. [Tính năng và trạng thái](#2-tính-năng-và-trạng-thái)
3. [Luồng sử dụng](#3-luồng-sử-dụng)
4. [Kiến trúc](#4-kiến-trúc)
5. [Quickstart](#5-quickstart)
6. [Cấu hình và vận hành](#6-cấu-hình-và-vận-hành)
7. [Dữ liệu và mô hình](#7-dữ-liệu-và-mô-hình)
8. [Thực nghiệm](#8-thực-nghiệm)
9. [Kiểm thử](#9-kiểm-thử)
10. [Cấu trúc repository](#10-cấu-trúc-repository)
11. [Roadmap](#11-roadmap)
12. [Giới hạn và thông tin dự án](#12-giới-hạn-và-thông-tin-dự-án)

---

## 1. Giới thiệu

| | |
|---|---|
| **Bài toán** | Camera giao thông cố định ghi lại rất nhiều video; việc đếm xe và rà soát hành vi nghi vi phạm bằng mắt tốn thời gian và dễ sót. |
| **Người dùng** | Người vận hành/kiểm duyệt dữ liệu giao thông và người nghiên cứu thị giác máy tính. |
| **Đầu vào** | Video quay sẵn từ **một camera cố định, ban ngày, điều kiện thuận lợi** + tệp cấu hình camera (vạch đếm, ROI, đèn, hướng). RTSP và nhiều camera là phần mở rộng (M2–M3). |
| **Đầu ra** | Số đếm lượt xe theo vạch/hướng/loại xe; sự kiện **nghi** vi phạm kèm căn cứ quy tắc; quyết định duyệt của con người; artifact tái lập cho mỗi phiên chạy. |
| **Nguyên tắc** | Dùng **thời gian nguồn video**; mỗi phiên khóa phiên bản model, cấu hình và mã. Mọi sự kiện chỉ là *nghi vấn* chờ người duyệt; điểm tin cậy của detector **không** phải xác suất vi phạm. |

## 2. Tính năng và trạng thái

Mức hoàn thiện dùng bốn bậc: **Chưa triển khai** · **Chạy được trong điều kiện nêu rõ** · **Đã đánh giá** · **Đã tối ưu**. Hiện **chưa FR nào đạt "Đã đánh giá"** vì chưa có dữ liệu thật có nhãn. Ma trận truy vết đầy đủ: [docs/requirements-traceability.csv](docs/requirements-traceability.csv).

| FR | Khả năng hiện có | Mức hoàn thiện | Điều kiện hoặc giới hạn | Bằng chứng |
|:---:|---|:---:|---|---|
| FR01 | Đọc video file, metadata, thời gian nguồn, chặn frame lặp/đảo thứ tự | Chạy được trong điều kiện nêu rõ | Video file offline; kiểm tra bằng AVI tự tạo | [test_video_source.py](tests/integration/test_video_source.py), [test_pipeline_flow.py](tests/integration/test_pipeline_flow.py) |
| FR02 | RTSP, phục hồi kết nối, epoch nguồn | Chưa triển khai | — | [AIT-014](issue-drafts/AIT-014-rtsp-streaming-and-recovery.md) |
| FR03 | Cấu hình camera YAML (ROI, vạch, đèn, vùng ngược chiều) có phiên bản và validation | Chạy được trong điều kiện nêu rõ | Worker hiện **chỉ dùng vạch đếm**; ROI/đèn/vùng ngược chiều mới được kiểm tra hợp lệ | [configs/schemas.py](configs/schemas.py), [test_config_loader.py](tests/unit/test_config_loader.py) |
| FR04 | Adapter YOLO, ánh xạ nhãn theo tên lớp về xe máy/ô tô/buýt/tải/người | Chạy được trong điều kiện nêu rõ | Cần checkpoint cục bộ; chưa đo chất lượng trên video Việt Nam | [yolo_detector.py](ai/detection/yolo_detector.py), [test_yolo_label_mapping.py](tests/unit/test_yolo_label_mapping.py) |
| FR05 | IoUTracker hai ngưỡng tin cậy, ID theo phiên, trạng thái mất dấu, chịu đổi nhãn car/truck/bus | Chạy được trong điều kiện nêu rõ | Baseline; **chưa** tích hợp ByteTrack/BoT-SORT tham chiếu | [iou_tracker.py](ai/tracking/iou_tracker.py), [test_iou_tracker.py](tests/unit/test_iou_tracker.py) |
| FR06 | Đếm lượt xe qua vạch hữu hạn theo hướng và loại; mỗi lượt tối đa một lần/vạch | Chạy được trong điều kiện nêu rõ | Tổng theo cả phiên, **chưa** chia theo khoảng thời gian; chưa đo sai số video thật | [counter.py](processing/passage/counter.py), [test_passage_counter.py](tests/unit/test_passage_counter.py) |
| FR07 | Bộ phân loại màu đèn HSV | Chạy được trong điều kiện nêu rõ | Thử nghiệm, **chưa nối** pipeline mặc định, chưa đánh giá ảnh thật | [classifier.py](ai/traffic_light/classifier.py) |
| FR08 | Rule nghi vượt đỏ xét trạng thái đèn tại mốc cắt vạch | Chạy được trong điều kiện nêu rõ | Module độc lập, **chưa nối worker**; chưa kiểm tra diễn biến sau khi cắt vạch | [red_light_engine.py](processing/event_engine/red_light_engine.py), [test_red_light_rules.py](tests/unit/test_red_light_rules.py) |
| FR09 | Rule nghi ngược chiều theo dịch chuyển và góc quỹ đạo | Chạy được trong điều kiện nêu rõ | Module độc lập, **chưa nối worker**; chưa lọc theo vùng/nhánh rẽ | [wrong_way_engine.py](processing/event_engine/wrong_way_engine.py), [test_wrong_way_rules.py](tests/unit/test_wrong_way_rules.py) |
| FR10 | Nghi sai làn | Chưa triển khai | — | [AIT-013](issue-drafts/AIT-013-lane-violation-engine.md) |
| FR11 | Mũ bảo hiểm từng người, liên kết người–xe | Chưa triển khai | — | [AIT-011](issue-drafts/AIT-011-helmet-detection-and-association.md) |
| FR12 | Biển số, OCR, cơ chế từ chối | Chưa triển khai | — | [AIT-012](issue-drafts/AIT-012-plate-detection-and-ocr.md) |
| FR13 | Lượt xe (passage), chống trùng sự kiện theo `dedup_key` | Chạy được trong điều kiện nêu rõ | Trạng thái trong RAM theo phiên; **chưa** tự nối lượt xe khi đổi track ID | [deduplication.py](processing/event_engine/deduplication.py), [test_deduplication.py](tests/unit/test_deduplication.py) |
| FR14 | Ảnh chú thích, crop, clip từ bộ đệm vòng | Chạy được trong điều kiện nêu rõ | Thử nghiệm, FPS cố định, **chưa nối worker/API**, chưa kiểm tra ghi file | [builder.py](processing/evidence/builder.py) |
| FR15 | Endpoint ghi quyết định `approved`/`dismissed` kèm lý do | Chạy được trong điều kiện nêu rõ | Prototype: **chưa xác thực**, chưa lưu lịch sử duyệt; giao diện web là mô phỏng | [backend/api/main.py](backend/api/main.py) |
| FR16 | API đọc số đếm và sự kiện theo phiên | Chạy được trong điều kiện nêu rõ | Chưa có tra cứu toàn hệ thống, chưa xuất CSV/Excel/PDF; endpoint đọc counts/events **chưa có test HTTP riêng** (số đếm được kiểm tra ở tầng worker/DB) | [backend/api/main.py](backend/api/main.py), [test_run_worker.py](tests/integration/test_run_worker.py) |
| FR17 | Tài khoản, phân quyền tại máy chủ | Chưa triển khai | API chỉ nên chạy ở `127.0.0.1` | [AIT-010](issue-drafts/AIT-010-security-rbac-and-privacy.md) |
| FR18 | Phiên chạy có snapshot cấu hình, hash video/checkpoint/mã, artifact và trạng thái | Chạy được trong điều kiện nêu rõ | Chưa phục hồi khi worker bị tắt đột ngột | [run_worker.py](backend/workers/run_worker.py), [test_run_worker.py](tests/integration/test_run_worker.py) |
| FR19 | Hiệu chỉnh mặt đường, tốc độ có điều kiện | Chưa triển khai | — | [AIT-015](issue-drafts/AIT-015-homography-and-speed-estimation.md) |
| FR20 | Heatmap và phân tích lưu lượng | Chưa triển khai | — | [AIT-016](issue-drafts/AIT-016-traffic-heatmap-and-analytics.md) |
| FR21 | Tối ưu runtime, đóng gói container | Chưa triển khai | Chưa có Dockerfile/Compose | [AIT-017](issue-drafts/AIT-017-tensorrt-and-model-regression.md), [AIT-018](issue-drafts/AIT-018-docker-compose-and-webrtc-streaming.md) |
| FR22 | WebRTC, đồng bộ overlay | Chưa triển khai | — | [AIT-018](issue-drafts/AIT-018-docker-compose-and-webrtc-streaming.md) |

**Quy tắc nghiệp vụ chính** (đúng với phần đã cài đặt):

- **Vượt đỏ:** chỉ xét xe cắt *đoạn vạch hữu hạn* theo đúng chiều, với trạng thái đèn *tại mốc cắt vạch*. Xe qua vạch lúc xanh rồi đèn mới chuyển đỏ không bị gắn nghi vấn cho lần cắt đó; đèn `unknown` hoặc thiếu lịch sử quỹ đạo thì bỏ qua.
- **Đếm lượt, không đếm box hay track ID:** mỗi track được gắn một `passage_id`; một passage chỉ được cộng tối đa một lần trên mỗi vạch, nên xe dừng rung quanh vạch không sinh thêm lượt. Chống trùng *sự kiện* theo lượt xe là cơ chế riêng, khác với idempotency khi tác vụ được thử lại.
- **Định danh phiên:** `run_id` trong pipeline/API và `processing_run_id` trong database là **cùng một mã**.
- **Bằng chứng, dự đoán và quyết định duyệt có trạng thái riêng** (`evidence_status`, `review_status`); lỗi tạo clip được ghi `failed`, không hiển thị như hồ sơ đầy đủ.

## 3. Luồng sử dụng

| Bước | Hiện trạng |
|---|---|
| 1. Chọn nguồn video | ✅ Video file cục bộ (CLI hoặc `POST /api/v1/runs`). RTSP: lộ trình. |
| 2. Cấu hình vùng, vạch và hướng | ✅ Sửa tệp YAML trong [configs/camera_templates/](configs/camera_templates/); chưa có giao diện vẽ. |
| 3. Chạy phân tích | ✅ `scripts.run_offline` hoặc API + worker. |
| 4. Xem kết quả | ✅ `GET /api/v1/runs/{run_id}/counts`, artifact trong `storage/runs/<run_id>/`. |
| 5. Mở hồ sơ sự kiện | 🚧 Worker chưa bật rule vi phạm và evidence nên phiên chạy thật chưa sinh hồ sơ. |
| 6. Duyệt | 🚧 Endpoint prototype có sẵn, chưa xác thực. |
| 7. Thống kê / xuất báo cáo | 🚧 Lộ trình (AIT-016). |

## 4. Kiến trúc

<p align="center">
  <img src="assets/workflow.svg" alt="Sơ đồ kiến trúc mục tiêu sáu giai đoạn của pipeline" width="100%" />
</p>

Hình trên là **kiến trúc mục tiêu**. Sơ đồ dưới tách rõ phần đang chạy trong worker (viền cam), module đã viết nhưng chưa nối (viền xanh) và phần dự kiến (nét đứt):

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#0E4A63','primaryTextColor':'#FFFFFF','primaryBorderColor':'#3BB8C3','lineColor':'#F28C1B','secondaryColor':'#082A38','tertiaryColor':'#0E4A63','edgeLabelBackground':'#0E4A63','textColor':'#FFFFFF'}}}%%
flowchart LR
    subgraph S1["1. Source"]
        A["VideoFileSource<br/>thời gian nguồn"]
        A2["RTSP + epoch"]
    end
    subgraph S2["2. Perception & Tracking"]
        B["YOLODetector"] --> C["IoUTracker"]
        L["Phân loại đèn HSV"]
    end
    subgraph S3["3. Passage & Event"]
        D["LineCrossing +<br/>PassageCounter"]
        E["RedLight / WrongWay<br/>+ EventDeduplicator"]
    end
    subgraph S4["4. Evidence & Storage"]
        F["EvidenceBuilder"]
        G[("SQLite / PostgreSQL<br/>+ storage/runs")]
    end
    subgraph S5["5. API & UI"]
        H["FastAPI + RunWorker"]
        U["Web UI kiểm duyệt"]
    end
    A --> B
    C --> D --> G
    C -.-> E -.-> F -.-> G
    L -.-> E
    G --> H
    H -.-> U
    A2 -.-> B

    classDef running stroke:#F28C1B,stroke-width:3px
    classDef module stroke:#3BB8C3,stroke-width:2px
    classDef planned stroke:#FFB547,stroke-width:1px,stroke-dasharray:5 4
    class A,B,C,D,G,H running
    class E,F,L module
    class A2,U planned
```

Ranh giới thật trong mã: `processing/` không phụ thuộc FastAPI hay SQLAlchemy; pipeline giao tiếp với worker qua callback và contract Pydantic trong [processing/contracts/](processing/contracts/). API **không chạy inference**, chỉ khóa cấu hình và đưa phiên vào hàng đợi trong DB; worker là tiến trình riêng. Các quyết định kiến trúc: [docs/16_architecture_decision_records.md](docs/16_architecture_decision_records.md).

## 5. Quickstart

**Điều kiện tiên quyết:** Windows 10/11 hoặc Linux 64-bit; Python **3.13** (đã kiểm tra với 3.13.9 trên Windows; 3.12 chưa kiểm tra); không bắt buộc GPU. Cấu hình chi tiết: [docs/08_environment_and_setup.md](docs/08_environment_and_setup.md).

### ⚡ Cách nhanh nhất: một file chạy chung

| Hệ điều hành | Cách chạy |
|---|---|
| Windows | Nhấp đúp **`run.bat`**, hoặc gõ `run.bat` trong terminal tại thư mục gốc |
| Linux/macOS | `chmod +x run.sh` (một lần), rồi `./run.sh` |

Lần đầu, file tự tìm Python 3.12+, tạo `.venv`, cài `requirements.txt` (5–15 phút vì torch/ultralytics) và tạo `.env` từ mẫu. Những lần sau chỉ cài lại khi `requirements.txt` thay đổi. Sau đó hiện menu:

```text
1. Kiểm tra môi trường        5. Chạy thử bộ đánh giá (dữ liệu mẫu)
2. Chạy kiểm thử (pytest)     6. Mở giao diện mô phỏng
3. Bật API + worker           7. Cài lại thư viện
4. Phân tích một video        0. Thoát
```

Cũng có thể gọi thẳng một lệnh, ví dụ `run.bat test`, `run.bat api`, `run.bat video --video storage/uploads/clip.mp4`. Xem tất cả bằng `run.bat --help`. Logic nằm trong [run.py](run.py); các bước thủ công bên dưới cho kết quả tương đương.

### Các bước thủ công

**Bước 1: Tạo môi trường và cài dependency**

```powershell
# Windows PowerShell, chạy tại thư mục gốc repository
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

```bash
# Linux/macOS
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
```

> [!WARNING]
> Thay giá trị mẫu `API_SECRET_KEY` trong `.env` bằng chuỗi ngẫu nhiên riêng. Không commit `.env`, video, checkpoint hay dữ liệu nhận dạng (đã chặn trong [.gitignore](.gitignore)).

**Bước 2: Kiểm tra môi trường và chạy kiểm thử** (không cần model, video hay mạng)

```bash
python -m scripts.check_env
```

Lệnh chỉ đọc, liệt kê phiên bản Python/thư viện, thiết bị CPU/CUDA, cấu hình và checkpoint. `[FAIL]` ở một thư viện bắt buộc nghĩa là cần cài lại `requirements.txt`; `[WARN]` (thiếu checkpoint, không có GPU) không chặn test hay API.

```bash
python -m pytest -q
```

Kết quả mong đợi tại lần kiểm tra gần nhất: `98 passed`. Đây là kiểm thử logic trên dữ liệu synthetic.

**Bước 3: Thử bộ đánh giá sự kiện với dữ liệu giả lập kèm sẵn**

```bash
python -m scripts.evaluate_events --ground-truth evaluation/examples/synthetic_truth.json --predictions evaluation/examples/synthetic_predictions.json --tolerance-seconds 1 --output storage/experiments/synthetic-event-metrics.json
```

Kết quả mong đợi: `tp=1, fp=1, fn=0`, `precision=0.5`, `recall=1.0`. Đây là ví dụ để kiểm tra cách tính, **không phải** kết quả thí nghiệm.

**Bước 4: Phân tích một video thật** (cần tự chuẩn bị)

1. Video có quyền sử dụng, đặt trong `storage/uploads/`.
2. Checkpoint YOLO cục bộ, ví dụ `storage/models/yolov8n.pt` (repo **không** tự tải checkpoint).
3. Tệp cấu hình camera có `resolution` **đúng bằng** độ phân giải video và tọa độ vạch theo video đó. Tệp mẫu [intersection_sample.yaml](configs/camera_templates/intersection_sample.yaml) dùng 1920×1080 với tọa độ minh họa.

```bash
python -m scripts.run_offline --video storage/uploads/<video>.mp4 --checkpoint storage/models/yolov8n.pt --camera-config configs/camera_templates/<camera>.yaml
```

Thành công khi lệnh in `{"run_id": "RUN_...", "status": "completed", ...}` và thư mục `storage/runs/<run_id>/` có `manifest.json`, `execution.json`, `observations.jsonl`, `summary.json`. Bước này chưa được chạy trong lần cập nhật README vì repo không kèm video/checkpoint.

**Bước 5: API và worker** (tùy chọn)

```bash
# Terminal 1: API (chỉ nhận/tra cứu phiên, không chạy inference)
python -m scripts.serve_api
# Terminal 2: worker nhận phiên trong hàng đợi
python -m backend.workers.run_worker
```

Tài liệu API tương tác: `http://127.0.0.1:8000/docs`; kiểm tra sống: `GET /health`. Bảng tạo khi khởi động (`create_all`), chưa có migration Alembic. Giao diện [frontend/index.html](frontend/index.html) là **bản mô phỏng bố cục, chưa gọi API** ([frontend/README.md](frontend/README.md)).

<details>
<summary><strong>Danh mục endpoint đã có</strong></summary>

| Phương thức | Endpoint | Chức năng | Hiện trạng |
|:---:|---|---|:---:|
| `GET` | `/health` | Tình trạng API và DB | Đã có |
| `POST` | `/api/v1/runs` | Khóa cấu hình, đưa phiên video offline vào hàng đợi | Chỉ `source_type=file` |
| `GET` | `/api/v1/runs/{run_id}` | Trạng thái, tiến độ, lỗi | Đã có |
| `GET` | `/api/v1/runs/{run_id}/manifest` | Snapshot tái lập | Đã có |
| `GET` | `/api/v1/runs/{run_id}/counts` | Số đếm theo vạch/hướng/loại xe | Đã có |
| `GET` | `/api/v1/runs/{run_id}/events` | Sự kiện nghi vấn, lọc `event_type`, `review_status` | Đã có |
| `POST` | `/api/v1/events/{event_id}/review` | Ghi `approved`/`dismissed` | Prototype, chưa auth |

Đặc tả mục tiêu: [docs/13_api_and_interface_contracts.md](docs/13_api_and_interface_contracts.md).
</details>

## 6. Cấu hình và vận hành

- **Thứ tự ưu tiên cấu hình:** mặc định < [configs/app_config.yaml](configs/app_config.yaml) < `.env` < biến môi trường < tham số dòng lệnh/API. Xem [configs/README.md](configs/README.md).
- **Cấu hình camera** (YAML, có `version`): `roi_polygons`, `counting_lines` (đoạn `p1`–`p2`, `direction_vector` quy ước chiều *inbound*, `applied_classes`), `traffic_lights` (ROI đèn gắn với vạch), `wrong_way_zones`. Tọa độ theo pixel của `resolution`.
- **Đổi cấu hình khi đang chạy:** không hỗ trợ. Mỗi phiên khóa snapshot cấu hình, hash video, checkpoint và mã khi tạo; worker từ chối chạy nếu chúng đổi sau đó. Muốn đổi cấu hình thì tạo phiên mới.
- **Chọn model:** `--checkpoint` (CLI), `model_path`/`model_name` (API) hoặc `MODEL_PATH` trong `.env`. Ngưỡng tin cậy: `DETECTION_CONF_THRESHOLD`; lấy mẫu frame: `SAMPLING_STRIDE` (giữ nguyên thời gian nguồn).
- **Lỗi phổ biến:** độ phân giải video khác cấu hình camera; thiếu checkpoint; chiều `inbound`/`outbound` ngược thực tế do `direction_vector`; phiên kẹt ở `processing` khi worker bị tắt đột ngột. Hướng xử lý: [docs/15_troubleshooting_and_operations.md](docs/15_troubleshooting_and_operations.md).

## 7. Dữ liệu và mô hình

- **Dữ liệu:** [datasets/manifest.csv](datasets/manifest.csv) hiện **chỉ có dòng tiêu đề, chưa đăng ký video thật**; các split trong [datasets/splits/](datasets/splits/) đang trống. Quy ước cột, chia split theo phiên quay gốc và yêu cầu quyền sử dụng: [datasets/README.md](datasets/README.md), [docs/06_dataset_and_data_pipeline.md](docs/06_dataset_and_data_pipeline.md).
- **Không chia sẻ dữ liệu mẫu:** repo không kèm video, ảnh hay dữ liệu nhận dạng; test tự tạo media nhỏ trong thư mục tạm.
- **Mô hình:** chưa có checkpoint fine-tune. Adapter nhận checkpoint Ultralytics cục bộ; lớp được ánh xạ theo **tên lớp** của checkpoint (`motorcycle`, `car`, `bus`, `truck`, `person`), không theo mã COCO cố định. Hash SHA-256 của checkpoint được ghi vào manifest mỗi phiên. Thiết kế: [docs/05_ai_model_design.md](docs/05_ai_model_design.md).
- **Giới hạn camera:** một camera cố định; tọa độ vạch/ROI phải đo lại cho từng góc quay.

## 8. Thực nghiệm

Danh mục và giao thức: [docs/07_experiment_and_evaluation.md](docs/07_experiment_and_evaluation.md), cấu hình trong [experiments/](experiments/). Hướng nghiên cứu chính là **E03** (xác nhận theo thời gian) và **E04** (chống trùng theo lượt xe); **E05** (liên kết người–xe) là hướng bổ sung.

| Thí nghiệm | Dữ liệu/split | Cấu hình và máy | Metric | Kết quả | Artifact/lệnh |
|---|---|---|---|---|---|
| E01 YOLO có sẵn vs fine-tune | Chưa có | — | mAP | Chưa đo | — |
| E02 ByteTrack vs BoT-SORT | Chưa có | — | IDF1, ID switch | Chưa đo | — |
| E03 Rule đơn giản vs xác nhận theo thời gian | Chưa có video gán nhãn | Kế hoạch: [E03_event_rules.yaml](experiments/E03_event_rules.yaml) | Event P/R/F1, FP/giờ | Chưa đo | `scripts.evaluate_events` (đã có công cụ) |
| E04 Bật/tắt chống trùng | Chưa có | — | Hồ sơ dư, gộp nhầm | Chưa đo | — |
| E05–E12 | — | — | — | Chưa thực hiện (M2–M3) | — |

Unit test của rule vượt đỏ, ngược chiều và chống trùng **pass trên kịch bản synthetic**. Đó là kiểm thử logic, không được quy đổi thành Event F1 hay tỷ lệ trùng. Detection, tracking, trạng thái đèn và event là các tầng đánh giá khác nhau; event được ghép một–một theo nguồn, camera, loại, đối tượng và sai lệch thời gian ([evaluation/README.md](evaluation/README.md)).

## 9. Kiểm thử

```bash
python -m pytest -q          # toàn bộ
python -m pytest tests/unit  # chỉ unit test
```

- **Lần chạy gần nhất (18/11/2026, Python 3.13.9, Windows):** `98 passed`, không skip.
- **Phạm vi:** unit (contract, hình học cắt vạch, bộ đếm, IoUTracker, rule sự kiện, chống trùng, cấu hình, ánh xạ nhãn, bộ đánh giá) và integration (pipeline với adapter giả, reader video AVI tự tạo, worker + SQLite tạm, API HTTP). Chi tiết: [tests/README.md](tests/README.md).
- **Không cần** GPU, checkpoint hay video thật. Test API cần FastAPI; test video bị skip có báo lý do nếu thiếu codec.
- **Kịch bản T01–T24:** [docs/11_testing_strategy.md](docs/11_testing_strategy.md). T01–T09, T12, T18 có test synthetic; T17, T22 mới có xử lý lỗi trong mã, chưa nghiệm thu đầy đủ; T10–T11, T13–T16, T19–T21, T23–T24 chưa thực hiện. Chưa có CI tự động.

## 10. Cấu trúc repository

```text
📦 Giao_Thong/
├── 📂 ai/                 # Perception: detection/ (YOLO), tracking/ (IoUTracker), traffic_light/ (HSV thử nghiệm)
├── 📂 processing/         # Lõi xử lý: contracts/, source/, passage/, event_engine/, evidence/, pipeline.py
├── 📂 backend/            # api/ (FastAPI), db/ (SQLAlchemy), services/ (tạo phiên), workers/ (RunWorker)
├── 📂 configs/            # app_config.yaml, camera_templates/, loader và schema Pydantic
├── 📂 evaluation/         # Bộ đánh giá sự kiện TP/FP/FN/P/R/F1 + ví dụ synthetic
├── 📂 experiments/        # Cấu hình thí nghiệm (E03 là kế hoạch, chưa chạy)
├── 📂 datasets/           # manifest.csv và splits/ (chưa có dữ liệu thật)
├── 📂 scripts/            # CLI: check_env, run_offline, serve_api, evaluate_events
├── 📂 tests/              # unit/ và integration/ (pytest, synthetic)
├── 📂 frontend/           # index.html: mô phỏng bố cục giao diện, chưa nối API
├── 📂 docs/               # Tài liệu 00–17, implementation-status, ma trận truy vết, project-management/ (quy tắc issue)
├── 📂 issue-drafts/       # 18 bản nháp issue AIT-001…AIT-018 (xem README trong thư mục)
├── 📂 prompts/            # Prompt 01–04 dựng dự án: generic/ (khung) và traffic-ai/ (riêng đồ án)
├── 📂 assets/             # banner, logo, workflow, chữ ký (SVG)
├── 📂 .github/            # Mẫu issue và pull request (chưa có workflow CI)
├── 📄 run.bat / run.sh    # File chạy chung: tạo .venv, cài thư viện, mở menu (logic trong run.py)
├── 📄 requirements.txt    # Dependency runtime và test
├── 📄 pyproject.toml      # Cấu hình pytest
├── 📄 .env.example        # Biến môi trường mẫu
└── 📄 LICENSE             # All Rights Reserved
```

`storage/` (video, checkpoint, DB SQLite, artifact phiên chạy) được tạo khi chạy và bị loại khỏi Git.

## 11. Roadmap

Roadmap tham khảo **24 tuần**, chi tiết tại [docs/10_implementation_roadmap.md](docs/10_implementation_roadmap.md). Tuần lịch không phản ánh tiến độ thực tế; trạng thái lấy theo mã đã có.

| Mốc | Phạm vi | Đã đạt | Việc tiếp theo |
|---|---|---|---|
| **M1** (tuần 1–8) | Video → hồ sơ, API, baseline E01/E02, E03/E04 nhỏ | Contract, đọc video, YOLO adapter, IoUTracker, đếm qua vạch, worker/API, snapshot tái lập, rule và evidence dạng module | Chọn video + gán nhãn; chạy baseline detector/tracker; nối rule đèn đỏ/ngược chiều và evidence vào worker; tích hợp ByteTrack |
| **M2** (tuần 9–16) | Mũ/liên kết, sai làn, OCR, UI, analytics, RTSP | Chưa bắt đầu | Theo [issue-drafts/](issue-drafts/) AIT-010…AIT-014, AIT-016 |
| **M3** (tuần 17–24) | Hình học/tốc độ, runtime, broker/WebRTC, Compose/CI, đánh giá, báo cáo | Chưa bắt đầu | AIT-015, AIT-017, AIT-018 |

Với nhóm một người, thứ tự ưu tiên là: hoàn tất M1 trên dữ liệu thật (E03/E04) trước, rồi mới mở rộng M2. Các FR chưa làm vẫn nằm trong backlog với trạng thái ở [mục 2](#2-tính-năng-và-trạng-thái). Danh mục công việc, nhãn và mốc: [docs/project-management/](docs/project-management/).

## 12. Giới hạn và thông tin dự án

**Giới hạn đã biết**

- Chỉ nhắm **ban ngày, thời tiết thuận lợi, một camera cố định**; ban đêm, mưa, che khuất nặng và đông đặc chưa được xét.
- Chưa có số đo chất lượng nào trên video thật; mọi kết quả hiện có là kiểm thử logic synthetic.
- Không xử phạt tự động, không định danh xuyên camera, không cảnh báo quá tốc độ.
- API chưa xác thực: chỉ chạy cục bộ (`127.0.0.1`). Các rủi ro và cam kết quyền riêng tư: [docs/14_security_privacy_and_responsible_ai.md](docs/14_security_privacy_and_responsible_ai.md).
- Dữ liệu dùng cho thí nghiệm phải có quyền sử dụng/đồng ý thu thập, ghi trong cột `license_or_consent` của manifest.

**Demo:** chưa có video demo hay ảnh chụp từ ứng dụng thật. Banner và [frontend/index.html](frontend/index.html) là hình **minh họa**.

**Đóng góp:** đây là đồ án cá nhân; mẫu issue/PR nằm trong [.github/](.github/).

**Giấy phép:** All Rights Reserved, xem [LICENSE](LICENSE).

---

<div align="center">
  <img src="assets/logo.svg" alt="Logo Traffic AI" width="75" />
  <h3>LÊ HOÀNG HÀ</h3>
  <p><strong>Tác giả</strong></p>
  <p>
    <a href="https://github.com/lehoangha1994"><img src="https://img.shields.io/badge/GitHub-lehoangha1994-0E4A63?style=for-the-badge&logo=github&logoColor=white" alt="GitHub lehoangha1994" /></a>
  </p>
  <img src="assets/signature.svg" alt="Chữ ký tác giả Lê Hoàng Hà" width="440" />
  <p><sub>Bản quyền © 2026 <strong>LÊ HOÀNG HÀ</strong>. Toàn bộ các quyền được bảo lưu (All Rights Reserved).</sub></p>
</div>
