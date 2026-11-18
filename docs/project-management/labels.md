# Quy ước Nhãn Quản lý (Labels Specification)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **Cập nhật:** 13/11/2026  

---

## 1. Nhóm Nhãn Phân loại (Type Labels)
- `type:feature`: Xây dựng tính năng nghiệp vụ hoặc kỹ thuật mới.
- `type:research`: Hoạt động nghiên cứu, khảo sát dữ liệu hoặc thực nghiệm (E01–E12).
- `type:test`: Viết mã kiểm thử hoặc xây dựng dữ liệu giả lập (T01–T24).
- `type:security`: An toàn thông tin, kiểm soát truy cập, bảo vệ dữ liệu nhạy cảm.
- `type:optimization`: Tối ưu hóa hiệu năng, giảm độ trễ, lượng tử hóa mô hình.
- `type:deployment`: Đóng gói container, cấu hình hạ tầng vận hành.

## 2. Nhóm Nhãn Khu vực Chức năng (Area Labels)
- `area:contracts`: Hợp đồng dữ liệu Pydantic, schema API.
- `area:perception`: Mô hình phát hiện đối tượng, phân loại, OCR.
- `area:tracking`: Thuật toán theo dõi đa đối tượng ByteTrack/BoT-SORT.
- `area:passage`: Bộ đếm lưu lượng, cắt vạch dừng hai chiều.
- `area:event-engine`: Động cơ quy tắc phát hiện vi phạm và chống trùng lặp.
- `area:evidence`: Tạo ảnh chú thích, crop và trích xuất video clip ngữ cảnh.
- `area:backend`: Máy chủ FastAPI, cơ sở dữ liệu PostgreSQL, worker.
- `area:geometry`: Ma trận homography, tọa độ thực địa, tốc độ.
- `area:streaming`: Luồng video trực tiếp RTSP và WebRTC.

## 3. Nhóm Nhãn Mức độ Ưu tiên (Priority Labels)
- `priority:P0`: Tối quan trọng, nằm trên đường găng (Blocker), bắt buộc cho Milestone 1.
- `priority:P1`: Quan trọng, phục vụ mở rộng nghiệp vụ và hoàn thiện Milestone 2.
- `priority:P2`: Nâng cao, tối ưu hóa và nghiên cứu mở rộng trong Milestone 3.

## 4. Nhóm Nhãn Trạng thái Tiến độ (Status Labels)
- `status:backlog`: Chưa sẵn sàng triển khai hoặc đang chờ phụ thuộc.
- `status:ready`: Đầy đủ đặc tả, không bị chặn, sẵn sàng để bắt đầu làm.
- `status:in-progress`: Đang trong quá trình viết mã hoặc chạy kiểm thử.
- `status:blocked`: Bị chặn bởi thiếu dữ liệu, thiếu phần cứng hoặc phụ thuộc chưa hoàn thành.
- `status:done`: Đạt 100% tiêu chí chấp nhận (DoD) và kiểm thử liên quan đã PASS.

