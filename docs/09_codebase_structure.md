# Cấu trúc mã nguồn có chú thích

Cây dưới mô tả bộ khung hiện có. Chức năng có thư mục hoặc có class chưa đồng nghĩa đã được tích hợp hoặc đánh giá. Xem [hiện trạng](implementation-status.md) để biết điều kiện chạy.

## Cây thư mục

```text
Giao_Thong/
├── ai/                              # Adapter mô hình, độc lập với API/DB
│   ├── detection/
│   │   ├── base.py                  # Giao diện detector cho model thật/fixture
│   │   └── yolo_detector.py         # YOLO cục bộ, ánh xạ nhãn theo model.names
│   ├── tracking/
│   │   ├── base.py                  # Giao diện reset/update theo thời gian nguồn
│   │   ├── iou_tracker.py           # Baseline IoU, lịch sử và tuổi mất dấu hữu hạn
│   │   └── bytetrack_adapter.py     # Import cũ tương thích; chưa là ByteTrack chuẩn
│   └── traffic_light/
│       └── classifier.py           # Baseline HSV, chưa nối worker mặc định
├── processing/                     # Xử lý video và nghiệp vụ, không import backend
│   ├── pipeline.py                 # Điều phối một run/camera/epoch, callback kết quả
│   ├── artifacts.py                # Hash, dấu vết mã, ghi JSON atomic
│   ├── contracts/                  # Hợp đồng dùng chung, không biết ORM/HTTP
│   │   ├── frame_record.py         # Định danh frame, thời gian nguồn, kích thước
│   │   ├── detection_record.py     # Detection và bbox pixel/chuẩn hóa
│   │   ├── track_record.py         # Track, quỹ đạo bottom-center, trạng thái mất dấu
│   │   ├── event_record.py         # Nghi vấn, dedup key, review/evidence status
│   │   └── run_record.py           # RunMetadata, FrameAnalysis, PipelineResult
│   ├── source/
│   │   ├── video_file.py           # Đọc video offline và giữ mốc nguồn
│   │   └── frame_buffer.py         # Buffer RAM giới hạn frame cho evidence thử nghiệm
│   ├── passage/
│   │   ├── line_crossing.py        # Giao cắt đoạn vạch hữu hạn và hướng
│   │   ├── passage_manager.py      # Cấp lượt xe; nối ID còn cần caller
│   │   └── counter.py              # Chống đếm lại trong RAM của một run
│   ├── event_engine/
│   │   ├── base_rule.py            # Giao diện rule, nhận quỹ đạo và context
│   │   ├── red_light_engine.py     # Rule vượt đỏ thử nghiệm, cần hoàn thiện xác nhận
│   │   ├── wrong_way_engine.py     # Rule hướng chuyển động thử nghiệm
│   │   └── deduplication.py        # Loại hồ sơ trùng trong phạm vi state
│   ├── evidence/
│   │   └── builder.py              # Dựng ảnh/clip thử nghiệm, chưa nối worker
│   └── README.md                   # Cách dùng pipeline và giới hạn
├── backend/                        # Điều phối tác vụ và phục vụ dữ liệu
│   ├── api/
│   │   ├── main.py                 # FastAPI: run/manifest/count/event/review/health
│   │   └── schemas.py              # Hợp đồng request/response của API hiện tại
│   ├── services/
│   │   └── run_service.py          # Kiểm tra tệp, snapshot và enqueue run
│   ├── workers/
│   │   └── run_worker.py           # Claim, chạy pipeline, lưu artifact, cập nhật DB
│   ├── db/
│   │   ├── models.py               # Runs, manifests, events và tổng đếm
│   │   └── session.py              # Engine/session từ loader cấu hình chung
│   └── README.md                   # Vòng đời run, lệnh chạy và persistence
├── configs/                        # Cấu hình và quy tắc kiểm tra
│   ├── schemas.py                  # Pydantic cho app, camera, vùng/vạch/đèn
│   ├── loader.py                   # YAML/.env/env/overrides; giải quyết đường dẫn
│   ├── app_config.yaml             # Giá trị mặc định có chú thích đơn vị
│   ├── camera_templates/
│   │   └── intersection_sample.yaml # Mẫu cần hiệu chỉnh theo video thực
│   └── README.md                   # Thứ tự ưu tiên và hệ tọa độ
├── datasets/                       # Chỉ mục dữ liệu; video thô ở storage
│   ├── manifest.csv                # Metadata và nguồn gốc từng video
│   ├── splits/
│   │   ├── train.txt               # ID nguồn dùng huấn luyện
│   │   ├── val.txt                 # ID nguồn chọn tham số
│   │   ├── test.txt                # ID nguồn đánh giá độc lập
│   │   └── README.md               # Tách theo phiên/camera, tránh rò rỉ frame
│   └── README.md                   # Quy trình quản lý dữ liệu
├── evaluation/                     # Đánh giá độc lập với model và web
│   ├── events.py                   # Ghép một-một, TP/FP/FN, P/R/F1
│   ├── examples/                   # JSON synthetic để kiểm tra bộ đánh giá
│   └── README.md                   # Quy ước ID chuẩn, thời gian và mẫu số
├── experiments/                    # Kế hoạch/cấu hình thực nghiệm được version
│   ├── E03_event_rules.yaml        # Các phương án đối chứng, chưa có số đo thật
│   └── README.md                   # Cách lưu artifact và phiên bản thực nghiệm
├── scripts/                        # Các điểm vào từ terminal
│   ├── run_offline.py              # Tạo và chạy một run bằng service/worker chung
│   ├── serve_api.py                # Khởi động API bằng host/port cấu hình
│   ├── evaluate_events.py          # Đọc JSON nhãn/dự đoán và xuất metrics
│   ├── console.py                  # Hiển thị tiếng Việt UTF-8 trên Windows
│   └── README.md                   # Ví dụ lệnh và điều kiện chạy
├── frontend/
│   ├── index.html                  # Giao diện mô phỏng có chú thích tiếng Việt
│   └── README.md                   # Cách xem và kế hoạch nối API thật
├── tests/
│   ├── fixtures/                   # Quỹ đạo và timeline giả lập có kiểm soát
│   ├── unit/                       # Contracts, config, IoU, labels, rules, metrics
│   ├── integration/                # Pipeline, nguồn video, worker và API với DB tạm
│   └── README.md                   # Cách chạy và phạm vi được kiểm chứng
├── docs/                           # Thiết kế, hiện trạng và sơ đồ này
├── issue-drafts/                   # Backlog phát triển các nhóm FR/E/T
├── storage/                        # Video, model, DB, artifact sinh ra; gitignore
├── .env.example                    # Tên biến và giá trị phát triển, không có bí mật thật
├── .gitignore                      # Loại môi trường, media, weights và output khỏi Git
├── pyproject.toml                  # Quy ước tìm và chạy pytest
├── requirements.txt                # Dependency runtime và kiểm thử hiện có
└── README.md                       # Điểm bắt đầu và hướng dẫn chạy
```

Các `__init__.py` khai báo package/export và có docstring mô tả trách nhiệm; chúng không chạy inference hoặc mở nguồn video lúc import.

## Ranh giới phụ thuộc

- Detector/tracker dùng contracts; chúng không gọi API hoặc truy cập DB.
- Pipeline nối adapter và nghiệp vụ, trả kết quả qua callback.
- Worker gọi pipeline và chịu trách nhiệm persistence; API gọi service và đọc DB.
- Bộ đánh giá nhận dữ liệu đã xuất, không lấy quyết định duyệt làm ground truth tự động.

## Quy ước trước khi mở rộng

Mọi khoảng thời gian nghiệp vụ dùng giây từ nguồn video. Tọa độ camera là pixel ở đúng resolution cấu hình. Bbox chuẩn hóa chỉ là biểu diễn khác của cùng ảnh. Ngưỡng mét/tốc độ chỉ được bổ sung khi có calibration và kiểm chứng.

Thêm rule hoặc adapter mới cùng hợp đồng và test phù hợp. Tạo package chức năng khi bắt đầu thực hiện; giữ cấu trúc đủ gọn để đọc và chạy một luồng offline trước.

