# Hệ thống giám sát và phân tích giao thông ứng dụng AI

Bộ khung cho đồ án tốt nghiệp về phân tích video giao thông, tạo hồ sơ nghi vi phạm và hỗ trợ kiểm duyệt. Cấu trúc được tổ chức theo trách nhiệm để triển khai từng bước và đánh giá bằng dữ liệu thực.

**Trạng thái hiện tại: đang xây dựng nền tảng, chưa hoàn thành M1.** Đường chạy mặc định mới hỗ trợ video offline → detection → IoU tracking → đếm qua vạch → lưu kết quả. Quy tắc vi phạm và bằng chứng là các mô-đun thử nghiệm, chưa tự động nối vào worker. Frontend là giao diện mô phỏng.

## 1. Bắt đầu đọc từ đâu

- [Cây thư mục có chú thích](Docs/09_codebase_structure.md): vai trò từng thư mục và tệp.
- [Hiện trạng triển khai](Docs/implementation-status.md): phân biệt phần đang chạy, phần cần tích hợp và kết quả chưa đo.
- [Pipeline](processing/README.md): cách các bước phối hợp và các điểm mở rộng.
- [Cấu hình](configs/README.md): thứ tự ưu tiên, tọa độ và kiểm tra camera.
- [Backend và worker](backend/README.md): vòng đời run, snapshot và lưu trữ.
- [Dữ liệu](datasets/README.md), [đánh giá](evaluation/README.md), [thí nghiệm](experiments/README.md): cơ sở thực nghiệm của đồ án.

Các tài liệu thiết kế còn lại trong `Docs/` và backlog `issue-drafts/` mô tả mục tiêu sản phẩm. Chúng không thay thế hiện trạng mã nguồn và báo cáo thực nghiệm.

## 2. Kiến trúc và trách nhiệm

```text
API hoặc CLI
    → RunService: kiểm tra tệp, khóa cấu hình và hash, tạo run queued
    → RunWorker: claim run, quản lý tiến độ và lỗi
    → ProcessingPipeline: source → detector → tracker → passage → counting
    → Worker: lưu JSONL/tổng kết và commit số đếm vào DB
```

- `ai/` thực hiện suy luận/theo dõi và dùng các hợp đồng dữ liệu chung.
- `processing/` quản lý thời gian nguồn và logic video, độc lập với FastAPI/SQLAlchemy.
- `backend/` quản lý tác vụ, cơ sở dữ liệu và các API.
- `configs/` kiểm tra cấu hình; `datasets/`, `evaluation/`, `experiments/` phục vụ kiểm chứng.

Mỗi pipeline xử lý một run/camera/epoch. Epoch mới cần instance mới. Các rule và evidence được tích hợp sau bằng giao diện có sẵn, khi đã kiểm tra nghiệp vụ. Baseline hiện tại sử dụng `IoUTracker`; tên `ByteTrackAdapter` cũ chỉ được giữ để tương thích và có cảnh báo.

## 3. Thiết lập môi trường trên Windows

Chuẩn bị Python 3.12 để phù hợp ràng buộc NumPy 1.x hiện có. Chốt môi trường và checkpoint sau khi chạy baseline AI thành công; chưa có lockfile xác nhận toàn bộ môi trường inference.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m pytest
```

Mặc định dùng SQLite cục bộ và CPU. `DATABASE_URL` có thể chọn PostgreSQL khi cần. Loader đọc theo thứ tự: mặc định → YAML → .env → môi trường tiến trình → tham số ghi đè. Mọi đường dẫn tương đối tính từ gốc dự án.

Các dependency bổ sung vào `.test-deps/` trong quá trình chỉnh khung chỉ phục vụ kiểm thử cục bộ, được gitignore; hãy dùng môi trường của dự án khi phát triển.

## 4. Chạy baseline offline

Chuẩn bị video có quyền sử dụng và checkpoint YOLO cục bộ. Điều chỉnh camera YAML theo đúng độ phân giải và vạch của video; tọa độ mẫu không thể dùng cho mọi camera.

```powershell
python -m scripts.run_offline --video storage/uploads/video_sample.mp4 --checkpoint storage/models/yolov8n.pt --camera-config configs/camera_templates/intersection_sample.yaml
```

Lệnh dùng chung service/worker với API. Artifact được lưu vào `storage/runs/<run_id>/`:

| Tệp | Vai trò |
|---|---|
| `manifest.json` | Snapshot cấu hình, hash video/checkpoint, dấu vết mã và môi trường enqueue |
| `execution.json` | Phiên bản thư viện thực tế tại worker và thời gian bắt đầu |
| `observations.jsonl` | Detection/track theo từng frame, có mốc nguồn |
| `summary.json` | Số frame và số đếm tổng kết |
| `failure.json` | Nguyên nhân lỗi nếu run thất bại |

File `.partial` là dữ liệu đang ghi dở. Trạng thái DB là nguồn xác nhận run hoàn tất; không suy ra thành công chỉ vì có file tổng kết. Run thất bại được tạo mới để chạy lại, không cộng dồn vào run cũ.

## 5. Chạy API và worker riêng

Mở hai terminal trong cùng môi trường, cùng cấu hình:

```powershell
python -m scripts.serve_api --reload
```

```powershell
python -m backend.workers.run_worker
```

Swagger: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). API chỉ enqueue; cần worker đang chạy để xử lý. Chạy `--once` nếu chỉ muốn nhận tối đa một run rồi thoát.

Ví dụ request `POST /api/v1/runs`:

```json
{
  "camera_id": "CAM_INTERSECTION_01",
  "source_type": "file",
  "source_path": "storage/uploads/video_sample.mp4",
  "camera_config_path": "configs/camera_templates/intersection_sample.yaml",
  "model_path": "storage/models/yolov8n.pt",
  "tracker_type": "iou",
  "enable_evidence": false
}
```

API hiện có: tạo run, đọc trạng thái/manifest, truy vấn counts/events, duyệt hồ sơ thử nghiệm và health check DB. RTSP và evidence tự động được từ chối rõ trong đường chạy mặc định. Xác thực, phân quyền, lịch sử duyệt, cấp URL media và tích hợp frontend nằm trong giai đoạn phát triển tiếp theo; API mặc định chạy trên localhost.

## 6. Đánh giá và kiểm thử

```powershell
python -m pytest
python -m scripts.evaluate_events --ground-truth evaluation/examples/synthetic_truth.json --predictions evaluation/examples/synthetic_predictions.json --output storage/experiments/synthetic_metrics.json
```

Dữ liệu ví dụ là **synthetic**, dùng kiểm tra cách ghép và xuất chỉ số. Không sử dụng kết quả này để khẳng định độ chính xác trên giao thông thật. ID dự đoán phải được đối chiếu với ID đối tượng trong nhãn trước khi đánh giá.

Bộ test kiểm tra cấu hình, điều phối pipeline, vòng đời worker/API, lưu kết quả/lỗi, nguồn video CFR tự tạo và bộ ghép sự kiện. Một số test kế thừa chỉ kiểm tra tình huống hẹp; giới hạn được ghi trong docstring. Chưa có báo cáo đánh giá detection/tracking/sự kiện trên video giao thông gán nhãn.

## 7. Thứ tự phát triển

1. Khảo sát một video/camera, tạo cấu hình đúng và chạy baseline detection/tracking/counting.
2. Đánh giá detector/tracker; tích hợp ByteTrack tham chiếu để so sánh với IoU.
3. Hoàn thiện xác nhận vượt đỏ, ngược chiều và liên kết lượt xe; đánh giá E03/E04.
4. Hoàn thiện evidence, nối API/giao diện và luồng kiểm duyệt.
5. Triển khai mũ, sai làn, OCR, RTSP và các phần còn lại theo dữ liệu và lộ trình đề cương.

Mọi mô-đun có docstring tiếng Việt mô tả trách nhiệm và đầu vào/đầu ra; các nhánh hình học, thời gian và lưu trữ có comment giải thích ý định.
