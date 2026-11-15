# Hồ sơ Quyết định Kiến trúc (Architecture Decision Records - ADR)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Mục tiêu:** Ghi nhận minh bạch các quyết định kiến trúc then chốt, cơ sở lựa chọn, các phương án đối chứng bị loại trừ, và các điều kiện kích hoạt việc xem xét lại quyết định.

---

## Danh mục Quyết định Kiến trúc

- [ADR-001: Lựa chọn Ngôn ngữ Lập trình Chính là Python](#adr-001-lựa-chọn-ngôn-ngữ-lập-trình-chính-là-python)
- [ADR-002: Lựa chọn Cơ sở Dữ liệu Quan hệ PostgreSQL](#adr-002-lựa-chọn-cơ-sở-dữ-liệu-quan-hệ-postgresql)
- [ADR-003: Lựa chọn Họ Mô hình YOLO cho Phát hiện Đối tượng](#adr-003-lựa-chọn-họ-mô-hình-yolo-cho-phát-hiện-đối-tượng)
- [ADR-004: Thuật toán Theo dõi Đa Đối tượng: ByteTrack là Baseline, BoT-SORT là Đối chứng](#adr-004-thuật-toán-theo-dõi-đa-đối-tượng-bytetrack-là-baseline-bot-sort-là-đối-chứng)
- [ADR-005: Lựa chọn Framework FastAPI cho Backend API](#adr-005-lựa-chọn-framework-fastapi-cho-backend-api)
- [ADR-006: Hàng đợi Truyền thông điệp: Đề xuất Redis Streams cho Quy mô Vừa](#adr-006-hàng-đợi-truyền-thông-điệp-đề-xuất-redis-streams-cho-quy-mô-vừa)
- [ADR-007: Lựa chọn MediaMTX cho Truyền dẫn Video RTSP/WebRTC](#adr-007-lựa-chọn-mediamtx-cho-truyền-dẫn-video-rtspwebrtc)

---

### ADR-001: Lựa chọn Ngôn ngữ Lập trình Chính là Python
- **Trạng thái:** **Đã quyết định (Accepted)**
- **Bối cảnh:** Dự án kết hợp giữa các thuật toán Thị giác Máy tính (Deep Learning, OpenCV, PyTorch) và hệ thống Backend quản lý nghiệp vụ, yêu cầu thời gian phát triển nhanh và khả năng tích hợp cao cho một kỹ sư (TEAM_SIZE = 1).
- **Quyết định:** Sử dụng Python phiên bản 3.10+ làm ngôn ngữ lập trình thống nhất cho toàn bộ hệ sinh thái: từ mô hình AI, xử lý video đến backend API.
- **Phương án khác đã xem xét:**
  - *C++:* Tốc độ thực thi rất nhanh nhưng chi phí viết mã cao, thời gian phát triển lâu, thư viện web backend phức tạp.
  - *Golang:* Hiệu năng cao cho backend mạng nhưng hệ sinh thái thư viện Deep Learning/Computer Vision còn non trẻ, thiếu sự tương thích mượt mà với PyTorch.
- **Đánh đổi (Trade-offs):** Tốc độ thực thi của vòng lặp Python chậm hơn C++. Khắc phục bằng cách đẩy các phép toán ma trận nặng xuống tầng C++ tối ưu hóa của OpenCV, NumPy và CUDA.
- **Điều kiện xem xét lại:** Nếu phát hiện nút thắt cổ chai về CPU khi giải mã đa luồng video 4K mà không thể giải quyết bằng multiprocessing.

---

### ADR-002: Lựa chọn Cơ sở Dữ liệu Quan hệ PostgreSQL
- **Trạng thái:** **Đã quyết định (Accepted)**
- **Bối cảnh:** Dữ liệu sự kiện vi phạm, lượt xe qua vạch, lịch sử kiểm duyệt và cấu hình camera có tính quan hệ chặt chẽ, đòi hỏi tính toàn vẹn dữ liệu (ACID) cao để không xảy ra sai lệch trong báo cáo thống kê.
- **Quyết định:** Sử dụng hệ quản trị cơ sở dữ liệu quan hệ PostgreSQL 15/16.
- **Phương án khác đã xem xét:**
  - *SQLite:* Rất nhẹ, dễ cài đặt nhưng không hỗ trợ tốt ghi đồng thời từ nhiều worker tiến trình nền và thiếu các tính năng tìm kiếm nâng cao.
  - *MongoDB (NoSQL):* Linh hoạt về schema nhưng thiếu tính ràng buộc toàn vẹn quan hệ (Foreign Keys) nghiêm ngặt cần thiết cho nghiệp vụ phê duyệt bằng chứng.
- **Đánh đổi:** Yêu cầu cài đặt dịch vụ cơ sở dữ liệu độc lập (hoặc qua Docker) thay vì nhúng trực tiếp như SQLite.
- **Điều kiện xem xét lại:** Không có. PostgreSQL là chuẩn mực công nghiệp đáp ứng hoàn hảo từ quy mô nghiên cứu đến sản xuất.

---

### ADR-003: Lựa chọn Họ Mô hình YOLO cho Phát hiện Đối tượng
- **Trạng thái:** **Đề xuất làm Ứng viên Chính (Proposed Candidate)**
- **Bối cảnh:** Cần một mô hình phát hiện đối tượng có khả năng chạy thời gian thực ($\ge 25$ FPS trên GPU tầm trung hoặc $\ge 10$ FPS trên CPU khi sampling) với độ chính xác mAP cao cho các nhóm xe máy, ô tô, xe tải, xe buýt.
- **Quyết định:** Chọn họ mô hình YOLO (phiên bản Ultralytics YOLOv8/v11) làm kiến trúc cơ sở; tiến hành đo lường hiệu năng mô hình pretrained COCO trước khi quyết định có cần tinh chỉnh (Fine-tune) tại thí nghiệm E01.
- **Phương án khác đã xem xét:**
  - *Faster R-CNN:* Độ chính xác cao nhưng tốc độ suy luận quá chậm (thường $<10$ FPS), không phù hợp cho giám sát thời gian thực.
  - *SSD (Single Shot MultiBox Detector):* Tốc độ nhanh nhưng độ chính xác trên vật thể nhỏ (xe máy ở xa) kém hơn đáng kể so với YOLO hiện đại.
- **Đánh đổi:** Cần quản lý giấy phép bản quyền phù hợp cho môi trường học thuật.
- **Điều kiện xem xét lại:** Sau khi có kết quả thực nghiệm E01 trên tập dữ liệu giao thông Việt Nam.

---

### ADR-004: Thuật toán Theo dõi Đa Đối tượng: ByteTrack là Baseline, BoT-SORT là Đối chứng
- **Trạng thái:** **Đề xuất có Đối chứng (Proposed for Experimentation)**
- **Bối cảnh:** Giao thông Việt Nam có mật độ xe máy rất dày đặc, các phương tiện thường xuyên che khuất lẫn nhau trong thời gian ngắn. Cần một thuật toán tracking duy trì quỹ đạo liên tục mà không gây nghẽn tốc độ xử lý.
- **Quyết định:** Thiết lập ByteTrack làm thuật toán theo dõi mặc định (Baseline); đồng thời xây dựng adapter cho BoT-SORT để tiến hành so sánh đối chứng khoa học trên cùng chuỗi detections tại thí nghiệm E02.
- **Căn cứ:** ByteTrack có chi phí tính toán cực thấp (không dùng mạng ReID nặng), phù hợp cho camera cố định. BoT-SORT mạnh mẽ hơn khi có rung lắc camera nhưng tiêu tốn thêm tài nguyên tính toán.
- **Điều kiện xem xét lại:** Chốt thuật toán chính thức sau khi phân tích các chỉ số HOTA, IDF1 và ID Switches từ thí nghiệm E02.

---

### ADR-005: Lựa chọn Framework FastAPI cho Backend API
- **Trạng thái:** **Đã quyết định (Accepted)**
- **Bối cảnh:** Hệ thống cần cung cấp các REST API cho người dùng tra cứu dữ liệu, kiểm duyệt hồ sơ và truyền thông tin trạng thái qua WebSocket.
- **Quyết định:** Sử dụng FastAPI kết hợp máy chủ ASGI Uvicorn.
- **Phương án khác đã xem xét:**
  - *Flask:* Đơn giản nhưng cơ chế xử lý bất đồng bộ (Async I/O) không phải bản địa; không tự động sinh tài liệu Swagger/OpenAPI.
  - *Django / Django REST Framework:* Quá nặng nề (monolithic), nhiều thành phần không cần thiết cho một dịch vụ xử lý AI.
- **Căn cứ:** FastAPI hỗ trợ Async I/O bản địa, tích hợp chặt chẽ với Pydantic để kiểm tra hợp đồng dữ liệu, và tự động sinh giao diện tương tác Swagger UI (`/docs`).

---

### ADR-006: Hàng đợi Truyền thông điệp: Đề xuất Redis Streams cho Quy mô Vừa
- **Trạng thái:** **Đề xuất Phương án Thay thế (Proposed Alternative)**
- **Bối cảnh:** Trong đề cương ban đầu, RabbitMQ được đề xuất làm message broker. Tuy nhiên với quy mô đồ án 1 người (TEAM_SIZE = 1) và số lượng camera thử nghiệm từ 1 đến 4 luồng, việc duy trì một cụm RabbitMQ nặng (yêu cầu Erlang runtime) có thể gây lãng phí tài nguyên và phức tạp hóa việc cài đặt.
- **Quyết định:** Đề xuất sử dụng Redis Streams làm giải pháp hàng đợi phân tán nhẹ cho Milestone 3; duy trì hàng đợi trong bộ nhớ Python (`asyncio.Queue`) cho Milestone 1 và 2. RabbitMQ vẫn được giữ lại như phương án mở rộng cho hệ sinh thái doanh nghiệp lớn.
- **Điều kiện xem xét lại:** Khi số lượng camera đồng thời vượt quá 8 luồng hoặc khi triển khai trên nhiều máy chủ vật lý phân tán.

---

### ADR-007: Lựa chọn MediaMTX cho Truyền dẫn Video RTSP/WebRTC
- **Trạng thái:** **Hướng Đề xuất Cần Kiểm chứng (Proposed for Validation)**
- **Bối cảnh:** Người dùng cần xem luồng video trực tiếp từ camera trên trình duyệt web với độ trễ thấp ($<500\text{ ms}$). Trình duyệt web hiện đại không hỗ trợ giao thức RTSP trực tiếp.
- **Quyết định:** Sử dụng máy chủ chuyển tiếp mã nguồn mở MediaMTX để nhận luồng RTSP từ camera và chuyển đổi sang giao thức WebRTC (hoặc HLS / WebRTC WHEP) cho trình duyệt.
- **Phương án khác đã xem xét:**
  - *FFmpeg chuyển đổi sang HLS:* Độ trễ cao (thường từ 3–8 giây), không đạt yêu cầu giám sát tức thời.
  - *WebRTC tự xây dựng qua aiortc:* Khó khăn trong việc mở rộng đa kết nối và tốn nhiều tài nguyên CPU máy chủ.
- **Điều kiện xem xét lại:** Sau khi tiến hành đo lường độ trễ và độ lệch đồng bộ lớp phủ AI tại thí nghiệm E12 trong Milestone 3.

