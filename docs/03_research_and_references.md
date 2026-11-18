# Tổng quan Nghiên cứu và Tài liệu Tham khảo (Research & References)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Lưu ý kiểm chứng:** Mọi liên kết, phiên bản thư viện và chỉ số công bố dưới đây được tổng hợp từ tài liệu học thuật và mã nguồn mở; cần được kiểm chứng lại tại thời điểm cài đặt thực tế trên môi trường đích.

---

## 1. Nghiên cứu Mô hình Phát hiện Đối tượng (Object Detection)

### 1.1 Họ mô hình YOLO (You Only Look Once)
- **Ultralytics YOLOv8 / YOLOv9 / YOLOv11:**
  - *Mô tả:* Kiến trúc mạng nơ-ron một giai đoạn (single-stage detector) dựa trên Backbone CSPDarknet / C2f / C3k2, hỗ trợ phát hiện đa quy mô thông qua PANet / BiFPN.
  - *Giấy phép mã nguồn:* AGPL-3.0 (bản Ultralytics mã nguồn mở) / Commercial License (nếu sử dụng cho mục đích thương mại độc quyền). Trong phạm vi đồ án học thuật, mã nguồn mở AGPL-3.0 là hợp lệ.
  - *Đánh giá mức độ phù hợp:* Rất cao. Cung cấp sẵn các biến thể từ Nano (`yolov8n`), Small (`yolov8s`) đến Medium/Large, cho phép linh hoạt cân bằng tốc độ (FPS) và độ chính xác tùy thuộc vào phần cứng có GPU hay chỉ có CPU.
  - *Tình trạng kiểm chứng:* Đã xác nhận kiến trúc trên tài liệu kỹ thuật; hiệu năng thực tế trên tập dữ liệu giao thông Việt Nam sẽ được đo lường tại thí nghiệm E01 và E08.

### 1.2 RT-DETR (Real-Time DEtection TRansformer)
- *Mô tả:* Mô hình phát hiện đối tượng dựa trên kiến trúc Transformer thời gian thực đầu tiên, loại bỏ hoàn toàn cơ chế Non-Maximum Suppression (NMS).
- *Giấy phép mã nguồn:* Apache-2.0.
- *Đánh giá:* Ứng viên đối chứng tiềm năng cho M3 nếu yêu cầu độ chính xác cao trên các đối tượng bị che khuất một phần.

---

## 2. Nghiên cứu Mô hình Theo dõi Đa Đối tượng (Multi-Object Tracking - MOT)

### 2.1 ByteTrack (Zhang et al., ECCV 2022)
- *Paper:* "ByteTrack: Multi-Object Tracking by Associating Every Detection Box"
- *Nguyên lý hoạt động:* Tận dụng cả các bounding box có điểm tin cậy thấp (low-score detection boxes) thay vì loại bỏ chúng ngay, giúp giảm thiểu hiện tượng đứt gãy quỹ đạo (trajectory fragmentation) và mất dấu khi phương tiện bị che khuất tạm thời hoặc đi vào vùng tối.
- *Giấy phép mã nguồn:* MIT License.
- *Đánh giá mức độ phù hợp:* Lựa chọn baseline số 1 cho hệ thống theo dõi giao thông cố định nhờ tốc độ tính toán cực nhanh (không dùng mạng ReID nặng) và khả năng duy trì ID ổn định.

### 2.2 BoT-SORT (Aharon et al., 2022)
- *Paper:* "BoT-SORT: Robust Associations Multi-Pedestrian Tracker"
- *Nguyên lý hoạt động:* Tích hợp bộ bù chuyển động camera (Camera Motion Compensation - CMC) dựa trên biến đổi affine và kết hợp đặc trưng hình ảnh Re-Identification (ReID) sâu.
- *Giấy phép mã nguồn:* MIT License.
- *Đánh giá mức độ phù hợp:* Ứng viên so sánh trực tiếp với ByteTrack trong thí nghiệm E02. Trong điều kiện camera cố định tại ngã tư, việc đánh giá xem BoT-SORT có thực sự vượt trội hơn ByteTrack để bù đắp cho chi phí tính toán tăng thêm hay không là một câu hỏi nghiên cứu quan trọng.

---

## 3. Nghiên cứu Nhận diện Biển số xe & OCR

### 3.1 PaddleOCR (Baidu)
- *Mô tả:* Hệ thống OCR đa ngôn ngữ dựa trên mô hình phát hiện văn bản DBNet (Real-time Scene Text Detection with Differentiable Binarization) và mô hình nhận diện ký tự SVTR / CRNN.
- *Giấy phép mã nguồn:* Apache-2.0.
- *Đặc điểm biển số Việt Nam:* Biển số xe máy (2 dòng, ví dụ `29-H1 / 123.45`) và biển số ô tô (1 dòng hoặc 2 dòng hình chữ nhật / vuông). Cần cơ chế tiền xử lý nắn chỉnh góc nghiêng (perspective transform) và hậu xử lý ghép nối ký tự theo đúng trật tự đọc.

### 3.2 EasyOCR (JaidedAI)
- *Mô tả:* Thư viện OCR Python dựa trên PyTorch, sử dụng CRAFT phát hiện vùng ký tự và CRNN/ResNet nhận diện văn bản.
- *Giấy phép mã nguồn:* Apache-2.0.
- *Đánh giá:* Dễ tích hợp trực tiếp trong code Python, phù hợp cho kiểm thử nhanh.

---

## 4. Quy chuẩn Kỹ thuật và Cơ sở Pháp lý Giao thông Đường bộ Việt Nam

Để các thuật toán phát hiện vi phạm phản ánh chính xác nghiệp vụ thực tế, hệ thống tham chiếu các văn bản quy phạm pháp luật hiện hành của Việt Nam:

1. **Quy chuẩn kỹ thuật quốc gia về báo hiệu đường bộ (QCVN 41:2019/BGTVT):**
   - Quy định về kích thước, màu sắc và ý nghĩa của tín hiệu đèn giao thông (Đỏ, Vàng, Xanh).
   - Quy định về vạch kẻ đường: Vạch dừng xe (Vạch 7.1), vạch phân chia các làn xe cùng chiều (vạch nét liền, vạch nét đứt), vạch tim đường phân chia hai chiều xe chạy ngược nhau (Vạch 1.1, Vạch 1.2).
2. **Nghị định 100/2019/NĐ-CP & Nghị định 123/2021/NĐ-CP:**
   - Quy định xử phạt vi phạm hành chính trong lĩnh vực giao thông đường bộ và đường sắt.
   - Định nghĩa hành vi không chấp hành hiệu lệnh của đèn tín hiệu giao thông (vượt đèn đỏ, vượt đèn vàng).
   - Định nghĩa hành vi đi ngược chiều của đường một chiều, đi ngược chiều trên đường có biển "Cấm đi ngược chiều".
   - Định nghĩa hành vi không đội mũ bảo hiểm cho người đi mô tô, xe gắn máy hoặc đội mũ bảo hiểm không cài quai đúng quy cách.
3. **Thông tư số 24/2023/TT-BCA của Bộ Công an:**
   - Quy định về cấp, thu hồi đăng ký, biển số xe cơ giới; cấu trúc và quy cách các ký tự trên biển số xe định danh tại Việt Nam.

---

## 5. Tài liệu Kỹ thuật Nền tảng Hạ tầng & Frameworks

| Thành phần | Công nghệ / Thư viện | Giấy phép | Vai trò trong hệ thống |
|---|---|---|---|
| Ngôn ngữ chính | Python 3.10+ | PSF | Phát triển toàn bộ pipeline AI và backend |
| Thị giác máy tính | OpenCV (opencv-python) 4.8+ | Apache-2.0 | Giải mã video, xử lý ảnh, biến đổi hình học |
| Học sâu (Deep Learning) | PyTorch 2.0+ | Modified BSD | Môi trường tính toán tensor và suy luận mô hình |
| Tối ưu suy luận | ONNX Runtime / TensorRT | MIT / Proprietary | Tối ưu hóa tốc độ suy luận mô hình trên GPU/CPU |
| Web Backend | FastAPI 0.100+ | MIT | Xây dựng RESTful API và quản lý WebSocket |
| ORM & Cơ sở dữ liệu | SQLAlchemy 2.0+ / PostgreSQL 15+ | MIT / PostgreSQL License | Quản trị dữ liệu quan hệ, metadata, logs |
| Video Streaming | MediaMTX (trước là rtsp-simple-server) | MIT | Máy chủ chuyển tiếp RTSP sang WebRTC độ trễ thấp |
| Hàng đợi tác vụ | RabbitMQ / Redis Streams | MPL 2.0 / BSD-3-Clause | Hàng đợi công việc và truyền thông điệp bất đồng bộ |

---

## 6. Bộ Dữ liệu Tham khảo (Reference Datasets)

1. **COCO (Common Objects in Context):** 80 lớp đối tượng, dùng cho trọng số khởi tạo phát hiện người (`person`), xe máy (`motorcycle`), ô tô (`car`), xe buýt (`bus`), xe tải (`truck`).
2. **VisDrone Dataset:** Bộ dữ liệu quan sát từ flycam/góc cao, hữu ích trong việc tham khảo góc nhìn camera giao thông gắn trên cột cao.
3. **Bộ dữ liệu thu thập nội bộ (Internal Traffic Dataset):** Tập dữ liệu video thực tế thu thập tại Việt Nam, phục vụ trực tiếp cho việc huấn luyện tinh chỉnh (fine-tune) và đánh giá độc lập (E01–E12).

