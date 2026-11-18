# Lộ trình Triển khai Dự án (Implementation Roadmap)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Lập kế hoạch)  
> **Ngày cập nhật:** 13/11/2026  
> **Quy mô nhân sự:** 1 kỹ sư (TEAM_SIZE = 1)  
> **Lộ trình chuẩn tham chiếu:** 24 tuần, chia thành 3 cột mốc (Milestones M1 – M3)  

---

## 1. Tổng quan Kiến trúc Ba Cột mốc (M1 – M3)

Lộ trình được thiết kế theo nguyên tắc hoàn thiện từng lát cắt chức năng hoàn chỉnh từ đầu đến cuối (End-to-End Vertical Slice), ưu tiên luồng xử lý chạy được sớm, có thể minh họa và giải thích rõ ràng trước hội đồng, thay vì xây dựng dàn trải không có điểm kết thúc.

```mermaid
flowchart LR
    subgraph M1["Milestone 1 (Tuần 1–8)\nNỀN TẢNG CỐT LÕI"]
        A1["Cấu hình & Dữ liệu"] --> A2["Perception & Tracking"]
        A2 --> A3["Đếm xe & Đèn giao thông"]
        A3 --> A4["Vượt đỏ & Ngược chiều"]
        A4 --> A5["Evidence & API Tối thiểu"]
    end
    
    subgraph M2["Milestone 2 (Tuần 9–16)\nNGHIỆP VỤ & NÂNG CAO"]
        B1["Mũ bảo hiểm & OCR"] --> B2["Sai làn đường"]
        B2 --> B3["Giao diện Duyệt hồ sơ"]
        B3 --> B4["Analytics & RTSP"]
    end
    
    subgraph M3["Milestone 3 (Tuần 17–24)\nTỐI ƯU & NGHIỆM THU"]
        C1["Hình học & Tốc độ"] --> C2["Tối ưu hóa TensorRT"]
        C2 --> C3["Đóng gói Docker"]
        C3 --> C4["Thực nghiệm E01–E12 & Khóa luận"]
    end

    M1 --> M2 --> M3
```

---

## 2. Chi tiết Từng Cột mốc (Milestone Details)

### 2.1 Milestone 1 (M1: Tuần 1 – Tuần 8) — Xây dựng Nền tảng và Luồng Xử lý Cốt lõi
- **Mục tiêu cốt lõi:** Thiết lập kiến trúc dự án, hoàn thiện hợp đồng dữ liệu chuẩn, giải mã video và trích xuất timestamp nguồn chính xác; tích hợp mô hình phát hiện đối tượng YOLO và bộ theo dõi ByteTrack; xây dựng bộ đếm lượt xe qua vạch (`PassageCounter`); phát hiện 2 sự kiện vi phạm trọng tâm: **Nghi vấn vượt đèn đỏ (FR08)** và **Nghi vấn đi ngược chiều (FR09)**; lưu trữ hồ sơ bằng chứng (ảnh + clip) và cung cấp REST API tối thiểu để truy vấn kết quả.
- **Phân bổ theo tuần:**
  - *Tuần 1–2:* Khởi tạo repository, môi trường ảo, các hợp đồng dữ liệu Pydantic (`FrameRecord`, `EventRecord`), thiết lập khung kiểm thử Pytest và các kịch bản kiểm thử giả lập (Synthetic Fixtures).
  - *Tuần 3–4:* Xây dựng module đọc video offline (`VideoSource`), quản lý `source_timestamp` (PTS); tích hợp adapter cho bộ phát hiện YOLO và bộ theo dõi ByteTrack/BoT-SORT; kiểm thử thông lượng khung hình.
  - *Tuần 5–6:* Xây dựng logic phân loại màu đèn theo vùng ROI; xây dựng thuật toán cắt vạch hữu hạn hai chiều (`LineCrossing`) và bộ đếm bền vững; hoàn thiện logic phát hiện vượt đèn đỏ và đi ngược chiều theo dòng thời gian (E03).
  - *Tuần 7–8:* Tích hợp cơ chế chống trùng lặp sự kiện theo lượt xe (E04); đóng gói hồ sơ bằng chứng (`EvidenceBuilder`); xây dựng API tra cứu phiên chạy, danh sách sự kiện và bộ đếm; hoàn thành kiểm thử T01–T09, T12.
- **Tiêu chí Hoàn thành (Definition of Done - DoD M1):**
  - [ ] Nạp một tệp video MP4 giao thông ban ngày bất kỳ và xuất ra danh sách số lượt xe qua vạch phân loại theo 4 nhóm phương tiện.
  - [ ] Phát hiện chính xác trường hợp xe vượt đèn đỏ thật, ghi nhận đúng mốc thời gian cắt vạch và sinh đầy đủ ảnh chụp kèm video clip bằng chứng 5–7 giây.
  - [ ] Các ca kiểm thử logic T01–T04 (vượt đỏ, qua lúc xanh, rung lắc sát vạch, thiếu lịch sử) và T05–T07 (ngược chiều, rẽ hợp lệ) đều vượt qua kiểm tra tự động.
  - [ ] REST API trả về kết quả đúng cấu trúc JSON đã đặc tả.

### 2.2 Milestone 2 (M2: Tuần 9 – Tuần 16) — Mở rộng Nghiệp vụ, Giao diện Kiểm duyệt và Luồng Trực tiếp
- **Mục tiêu cốt lõi:** Bổ sung các tính năng phát hiện vi phạm thứ cấp (mũ bảo hiểm, đi sai làn, đọc biển số xe); kết nối luồng camera trực tiếp qua RTSP có khả năng tự phục hồi kết nối; xây dựng giao diện người dùng Web (Frontend) phục vụ người giám sát duyệt hồ sơ vi phạm và xem biểu đồ phân tích lưu lượng.
- **Nội dung công việc:**
  - *Tuần 9–10:* Phát hiện người không đội mũ bảo hiểm (FR11) và thuật toán liên kết người ngồi với xe máy; kiểm thử T10, T11.
  - *Tuần 11–12:* Tích hợp pipeline phát hiện biển số và OCR ký tự (FR12); xây dựng bộ kiểm tra quy chuẩn biển số Việt Nam; kiểm thử T14.
  - *Tuần 13–14:* Xây dựng quy tắc phát hiện vi phạm sai làn đường (FR10, T13); kết nối luồng camera mạng RTSP với cơ chế phục hồi và sinh epoch mới (FR02, T19).
  - *Tuần 15–16:* Xây dựng giao diện Web UI tối thiểu: màn hình cấu hình vạch/ROI, màn hình duyệt hồ sơ vi phạm (Phê duyệt / Bác bỏ / Ghi chú - FR15), và bản đồ nhiệt mật độ giao thông Heatmap (FR20).
- **Tiêu chí Hoàn thành (DoD M2):**
  - [ ] Người dùng có thể xem video trực tiếp từ camera, cấu hình vạch dừng trên giao diện web.
  - [ ] Luồng duyệt hồ sơ vi phạm hoạt động hoàn chỉnh: người dùng xem ảnh/clip, nhấn "Duyệt" hoặc "Hủy", hệ thống cập nhật trạng thái và ghi nhận danh tính người duyệt.

### 2.3 Milestone 3 (M3: Tuần 17 – Tuần 24) — Tối ưu hóa Runtime, Đóng gói Hệ thống và Nghiệm thu Đồ án
- **Mục tiêu cốt lõi:** Hiệu chỉnh mặt phẳng đường qua ma trận phối cảnh (Homography) và ước lượng vận tốc có điều kiện; tối ưu hóa tốc độ xử lý bằng TensorRT / ONNX Runtime; đóng gói triển khai toàn bộ hệ thống bằng Docker Compose; thực hiện đầy đủ 12 thí nghiệm đánh giá khoa học (E01–E12) và hoàn thiện báo cáo khóa luận tốt nghiệp.
- **Nội dung công việc:**
  - *Tuần 17–18:* Hiệu chỉnh tọa độ mét mặt đường (FR19); ước lượng tốc độ phương tiện và kiểm thử suy biến hình học (T15, E10).
  - *Tuần 19–20:* Tối ưu hóa mô hình suy luận sang TensorRT FP16 / INT8 (FR21); kiểm tra hồi quy chất lượng mô hình (T16, E11).
  - *Tuần 21–22:* Tích hợp MediaMTX truyền hình ảnh WebRTC độ trễ thấp có đồng bộ lớp phủ AI (FR22, T20, E12); cấu hình Dockerfile và Docker Compose đa dịch vụ.
  - *Tuần 23–24:* Chạy toàn bộ 12 thí nghiệm E01–E12 trên tập dữ liệu kiểm thử độc lập; tổng hợp số liệu, biểu đồ khoa học; viết báo cáo khóa luận và chuẩn bị kịch bản trình diễn (Live Demo).

---

## 3. Kế hoạch Ưu tiên Rút gọn 12 Tuần (Prioritized 12-Week Fast-Track)

Trong trường hợp thời hạn bảo vệ thực tế bị rút ngắn xuống còn 12 tuần dành cho 1 kỹ sư:
- **Phạm vi Cam kết Bảo vệ (Target Defense Scope):**
  - Tập trung hoàn thiện 100% nội dung Milestone 1 (Video Ingest $\rightarrow$ Detection $\rightarrow$ Tracking $\rightarrow$ Đếm xe $\rightarrow$ Vượt đèn đỏ $\rightarrow$ Đi ngược chiều $\rightarrow$ Bằng chứng $\rightarrow$ Database/API).
  - Bổ sung giao diện duyệt hồ sơ tối thiểu (FR15) và hỗ trợ kết nối RTSP cơ bản (FR02) từ Milestone 2.
  - Tập trung thực nghiệm vào hai câu hỏi khoa học cốt lõi: **E03 (Xác nhận sự kiện theo thời gian)** và **E04 (Chống trùng lặp theo lượt xe)**.
- **Các hạng mục Chuyển sang Hướng phát triển Tương lai (Future Work):**
  - OCR biển số xe nâng cao, nhận diện mũ bảo hiểm trên tập dữ liệu phức tạp, biến đổi homography đo tốc độ và tối ưu hóa TensorRT INT8 được giữ lại trong backlog với trạng thái nghiên cứu mở rộng, không đưa vào cam kết nghiệm thu bắt buộc.

