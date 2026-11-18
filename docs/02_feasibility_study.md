# Nghiên cứu Khả thi (Feasibility Study)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản tài liệu:** 1.0 (Giai đoạn Thiết kế & Đặc tả)  
> **Ngày cập nhật:** 13/11/2026  
> **Tác giả:** Đội ngũ Kỹ thuật & Nghiên cứu (TEAM_SIZE = 1)  

---

## 1. Mục tiêu và Giới hạn Khảo sát

Tài liệu này đánh giá tính khả thi về mặt kỹ thuật, dữ liệu, phần cứng, chi phí vận hành và rủi ro triển khai cho đồ án tốt nghiệp "Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI". Báo cáo phân biệt rõ ràng giữa:
- **Môi trường máy phát triển/AI coding agent (`execution_host`)** và **Môi trường máy triển khai/thử nghiệm thực tế (`target_hardware`)**.
- **Khả năng lý thuyết** và **năng lực đã được chứng thực bằng thực nghiệm**.

---

## 2. Khả thi Kỹ thuật & Công nghệ (Technical Feasibility)

### 2.1 Hệ sinh thái Xử lý Thị giác Máy tính & Học sâu (Computer Vision & Deep Learning)
- **Framework nền tảng:** Python (>=3.10), PyTorch (>=2.0), OpenCV (>=4.8), NumPy (>=1.24). Đây là hệ sinh thái công nghiệp tiêu chuẩn, có độ ổn định cao, cộng đồng hỗ trợ lớn và tài liệu phong phú.
- **Mô hình Thị giác ứng viên:** Họ mô hình YOLO (Ultralytics YOLOv8/v9/v11). YOLO là họ mô hình cân bằng tối ưu giữa tốc độ suy luận (FPS) và độ chính xác mAP cho các bài toán phát hiện đối tượng thời gian thực trên camera giao thông.
- **Mô hình Theo dõi chuyển động (Multi-Object Tracking):** ByteTrack và BoT-SORT là hai thuật toán mã nguồn mở hàng đầu, có sẵn adapter tích hợp với detection, cho phép theo dõi phương tiện liên tục ngay cả khi bị che khuất một phần.
- **Nhận diện Ký tự quang học (OCR) Biển số xe:** PaddleOCR và EasyOCR là hai giải pháp mã nguồn mở phù hợp cho nhận diện biển số 1 dòng và 2 dòng tại Việt Nam, kết hợp hậu xử lý kiểm tra định dạng theo quy chuẩn giao thông đường bộ Việt Nam.

### 2.2 Kiến trúc Hệ thống Phần mềm
- **Backend API & Xử lý tác vụ:** FastAPI kết hợp mô hình Worker bất đồng bộ. FastAPI hỗ trợ Async I/O, tự động sinh OpenAPI spec, nhẹ và có thông lượng cao.
- **Cơ sở dữ liệu:** PostgreSQL 15/16 lưu trữ metadata, quan hệ bảng biểu, lịch sử vi phạm, nhật ký kiểm duyệt và cấu hình camera. Khi cần mở rộng truy vấn không gian phức tạp, PostGIS có thể kích hoạt mà không phá vỡ schema hiện tại.
- **Lưu trữ Media:** File storage có phân cấp đường dẫn quản lý (`runs/{run_id}/evidence/`), hỗ trợ lưu trữ ảnh crop phương tiện, ảnh toàn cảnh chú thích (annotated) và video clip ngữ cảnh 5–10 giây.
- **Streaming video thời gian thực:** MediaMTX (RTSP/WebRTC) là hướng giải pháp tích hợp cho pha sau (M2/M3) nhằm cung cấp video xem trực tiếp với độ trễ thấp trên trình duyệt web.

---

## 3. Khả thi Dữ liệu (Data Feasibility)

### 3.1 Nhu cầu Dữ liệu & Kịch bản Giao thông Việt Nam
Đặc thù giao thông Việt Nam có mật độ xe máy rất cao (chiếm >70% tổng lưu lượng), khoảng cách di chuyển giữa các xe hẹp, tình trạng lấn làn, vượt vạch dừng, và che khuất diễn ra thường xuyên. Do đó:
- **Dữ liệu công khai quốc tế (COCO, BDD100K, VisDrone):** Có thể dùng cho trọng số khởi tạo (pretrained weights), nhưng không phản ánh đầy đủ góc quay camera giao thông tầm trung tại ngã tư Việt Nam và mật độ xe máy dày đặc.
- **Dữ liệu mục tiêu cần thu thập:** 
  - Video quay từ camera cố định tại các nút giao thông có đèn tín hiệu tại Việt Nam (độ phân giải 1080p, 25–30 FPS).
  - Điều kiện ban ngày thời tiết thuận lợi (giai đoạn M1).
  - Gán nhãn tối thiểu: 5 nhóm đối tượng (xe máy, ô tô, xe buýt, xe tải, người liên quan), timeline trạng thái đèn (xanh, vàng, đỏ), vạch dừng và vùng hiệu lực.

### 3.2 Kế hoạch Thu thập & Pháp lý Bản quyền
- **Quyền sử dụng dữ liệu:** Thu thập video tại các điểm công cộng hoặc phối hợp với đơn vị quản lý có sự cho phép rõ ràng.
- **Bảo mật & Quyền riêng tư:** Thực hiện làm mờ khuôn mặt người đi đường nếu nhìn rõ; biển số xe chỉ lưu phục vụ kiểm duyệt nội bộ trong khuôn khổ nghiên cứu học thuật, không công bố dữ liệu thô ra môi trường công cộng không kiểm soát.

---

## 4. Khả thi Phần cứng & Môi trường Triển khai

### 4.1 Phân định Phần cứng
- **Execution Host (Máy phát triển & AI Agent):** Máy trạm Windows với CPU đa nhân, phục vụ viết mã, phân tích, chạy unit/integration test trên fixtures tổng hợp.
- **Target Hardware (Máy chạy mô hình & Thực nghiệm):** Cần trang bị GPU rời hỗ trợ CUDA (khuyến nghị tối thiểu NVIDIA RTX 3060 6GB/8GB VRAM hoặc tương đương) để chạy suy luận YOLO FP32/FP16 và video decoding mượt mà. Trong trường hợp chạy CPU-only, hệ thống hỗ trợ chế độ sampling giảm tần số khung hình (skip frame/stride sampling) để đảm bảo không bị tràn bộ đệm.

### 4.2 Bộ nhớ & Lưu trữ
- **RAM:** Tối thiểu 16 GB để chạy đồng thời API server, worker pipeline và PostgreSQL.
- **Lưu trữ (Disk):** Tối thiểu 50 GB SSD trống cho dữ liệu video mẫu, cache frames, evidence clips và checkpoints mô hình.

---

## 5. Phân tích Rủi ro & Chiến lược Giảm thiểu (Risk & Mitigation)

| ID | Rủi ro nhận diện | Mức độ | Khả năng | Chiến lược giảm thiểu |
|---|---|---|---|---|
| **R01** | Thiếu video gán nhãn chuẩn giao thông Việt Nam | Cao | Cao | Sử dụng checkpoint pretrained COCO cho baseline ban đầu; xây dựng công cụ gán nhãn tinh gọn; ưu tiên bộ dữ liệu nhỏ 500–1,000 ảnh cho validation/test. |
| **R02** | Độ trễ suy luận AI cao khi chạy trên phần cứng hạn chế | Trung bình | Trung bình | Tách rời luồng streaming và luồng phân tích; áp dụng frame sampling (xử lý 5–10 FPS thay vì 30 FPS); tối ưu hóa ONNX Runtime / TensorRT ở M3. |
| **R03** | Báo động giả vi phạm vượt đèn đỏ do rung lắc bounding box | Cao | Trung bình | Bắt buộc kiểm tra quỹ đạo đa khung hình (temporal confirmation); xe phải cắt qua đoạn vạch hữu hạn đúng chiều và có lịch sử di chuyển trước vạch (T01–T04). |
| **R04** | Trùng lặp sự kiện vi phạm khi ID tracking bị nhảy (ID switch) | Cao | Cao | Thiết kế cơ chế suy diễn Passage ID độc lập với Track ID; áp dụng deduplication key bền vững dựa trên camera, mốc thời gian và vị trí cắt vạch (E04, T08). |
| **R05** | Biển số xe bị mờ, che khuất hoặc góc nghiêng lớn | Cao | Cao | Thiết kế trạng thái `uncertain/rejected` khi confidence OCR thấp; không ép buộc regex sửa ký tự thiếu căn cứ; lưu giữ crop gốc phục vụ người duyệt thủ công (FR12, T14). |

---

## 6. Kế hoạch Kiểm chứng Sớm (Early Validation Plan - Milestone 1)

1. **Tuần 1–2:** Thiết lập môi trường ảo, cấu hình phụ thuộc, hoàn thiện cấu trúc thư mục và các hợp đồng dữ liệu chuẩn (`FrameRecord`, `EventRecord`).
2. **Tuần 3–4:** Xây dựng module đọc video offline (`VideoSource`), trích xuất metadata và timestamp PTS chính xác, chạy kiểm thử logic không cần GPU trên fixture giả lập.
3. **Tuần 5–6:** Đóng gói bộ phát hiện YOLO và tracker ByteTrack với interface chuẩn, đánh giá sơ bộ FPS trên video mẫu ngắn ban ngày.
4. **Tuần 7–8:** Tích hợp bộ đếm lượt qua vạch và Event Engine cho vượt đèn đỏ / đi ngược chiều, sinh hồ sơ bằng chứng mẫu và kiểm tra toàn trình với cơ sở dữ liệu PostgreSQL.

---

## 7. Kết luận Khả thi

Dự án hoàn toàn khả thi trong khuôn khổ đồ án tốt nghiệp với lộ trình 24 tuần (hoặc rút gọn ưu tiên trong 12 tuần) dành cho một kỹ sư (TEAM_SIZE = 1), với điều kiện:
- Tuân thủ nguyên tắc kiến trúc mô-đun hóa, ưu tiên luồng xử lý cốt lõi hoàn chỉnh trước khi mở rộng các tính năng phụ trợ.
- Giữ vững giới hạn phạm vi: Hệ thống đóng vai trò hỗ trợ người giám sát duyệt bằng chứng, không đưa ra quyết định xử phạt tự động độc lập.

