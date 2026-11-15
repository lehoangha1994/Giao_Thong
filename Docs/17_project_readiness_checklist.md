# Bảng Kiểm tra Tính Sẵn sàng của Dự án (Project Readiness Checklist)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Bàn giao Đặc tả Kỹ thuật - Kết thúc Prompt 01)  
> **Ngày cập nhật:** 13/11/2026  
> **Mục tiêu:** Đánh giá tính hoàn thiện của hồ sơ thiết kế, kiểm tra chéo các yêu cầu FR/E/T, xác định các điểm nghẽn (Blockers) thực tế, và xác định điều kiện tiên quyết để chuyển giao sang giai đoạn triển khai mã nguồn (Prompt 02).

---

## 1. Bảng Đánh giá Mức độ Sẵn sàng Theo Hạng mục (Readiness Matrix)

| Hạng mục | Tiêu chí đánh giá | Trạng thái hiện tại | Mức độ ảnh hưởng | Chủ thể quyết định | Bằng chứng / Tệp đối chiếu |
|---|---|---|---|---|---|
| **Hồ sơ Thiết kế Kỹ thuật** | Hoàn thiện đủ 18 tệp tài liệu đặc tả Markdown (`docs/00` – `docs/17`) | **SẴN SÀNG (100%)** | Không có | Technical Lead | Đã tạo đầy đủ trong thư mục `Docs/` |
| **Ma trận Truy vết Yêu cầu** | Lập chỉ mục đủ 22 FR, 12 E, 24 T trong bảng CSV máy đọc được | **SẴN SÀNG (100%)** | Không có | Technical Lead | `docs/requirements-traceability.csv` |
| **Sổ Hiện trạng Dự án** | Ghi nhận trung thực hiện trạng mã nguồn và các chức năng | **SẴN SÀNG (100%)** | Không có | Technical Lead | `docs/implementation-status.md` |
| **Dữ liệu Video Thử nghiệm** | Video camera cố định ban ngày có đủ quyền sử dụng tại Việt Nam | **CHƯA SẴN SÀNG** | **Chặn luồng E2E** | Người thực hiện / Giảng viên | Cần thu thập tối thiểu 2–3 clip MP4 ngắn (1–2 phút) |
| **Dữ liệu Gán nhãn Chuẩn** | Nhãn bounding box và timeline đèn cho video thử nghiệm | **CHƯA CÓ** | **Chặn E01, E03** | Người thực hiện | Tạm thời dùng fixtures giả lập (`synthetic_tracks`) |
| **Mô hình Trọng số AI** | Checkpoint mô hình YOLO phát hiện 5 nhóm đối tượng giao thông | **CHƯA TẢI VỀ** | Chặn nhận diện thật | Kỹ sư AI | Tải checkpoint `yolov8n.pt` / `yolov8s.pt` khởi tạo |
| **Cơ sở Dữ liệu PostgreSQL** | Cài đặt và cấu hình dịch vụ DB cục bộ hoặc qua Docker | **CHƯA KHỞI CHẠY** | Chặn lưu trữ lâu dài | Kỹ sư Backend | Cần chạy lệnh cài đặt hoặc `docker compose` |
| **Môi trường Thực thi Python** | Cài đặt Python 3.10+, PyTorch, OpenCV, FastAPI | **CHƯA THIẾT LẬP** | **Chặn chạy mã nguồn** | Kỹ sư Hệ thống | Cần tạo môi trường `.venv` và cài thư viện |

---

## 2. Kiểm toán Tính Nhất quán Chéo (Cross-Document Audit)

Đã thực hiện đối chiếu chéo giữa các tài liệu thiết kế:
1. **Tính nhất quán về Định danh:**
   - Mã `run_id` được sử dụng thống nhất xuyên suốt từ `FrameRecord` (trong `docs/04_system_architecture.md`), tham số API (trong `docs/13_api_and_interface_contracts.md`) đến khóa chính cơ sở dữ liệu `processing_run_id` (trong `docs/12_deployment_and_mlops.md`).
2. **Tính nhất quán về Phạm vi 22 Yêu cầu Chức năng (FR01 – FR22):**
   - Không có yêu cầu nào bị bỏ sót hoặc tự ý loại bỏ. Toàn bộ 22 FR được phân bổ minh bạch vào 3 cột mốc M1 (10 FRs cốt lõi), M2 (8 FRs nghiệp vụ & UI) và M3 (4 FRs tối ưu hóa).
3. **Tính nhất quán về 12 Thí nghiệm Nghiên cứu (E01 – E12):**
   - Xác định rõ hai câu hỏi nghiên cứu cốt lõi của đồ án là **E03 (Xác nhận sự kiện theo thời gian)** và **E04 (Chống trùng lặp theo lượt xe)**. Các thí nghiệm khác đóng vai trò đối chứng kỹ thuật.
4. **Tính nhất quán về 24 Ca Kiểm thử Tiêu chuẩn (T01 – T24):**
   - Tất cả 24 ca kiểm thử đều có định nghĩa điều kiện đầu vào, hành vi kỳ vọng và tầng kiểm thử tương ứng tại `docs/11_testing_strategy.md`.

---

## 3. Các Điểm nghẽn Cần Khai thông (Critical Blockers)

1. **Blocker B01 (Thiếu Môi trường Python khả dụng trên máy host):**
   - *Mô tả:* Lệnh `python` trên máy host hiện tại trỏ đến WindowsApps stub chưa được cấu hình đường dẫn thực tế hoặc bị hạn chế sandbox.
   - *Biện pháp:* Cần xác định vị trí cài đặt Python thật hoặc khởi tạo môi trường Python 3.10/3.11 trên máy đích.
2. **Blocker B02 (Chưa có Video giao thông mẫu ban ngày):**
   - *Mô tả:* Chưa có tệp video thực tế trong thư mục dự án để chạy kiểm thử nhận diện hình ảnh thật.
   - *Biện pháp giảm thiểu:* Sử dụng dữ liệu quỹ đạo giả lập (`fixtures/synthetic_tracks.json`) để xây dựng và kiểm chứng toàn bộ logic của Event Engine, bộ đếm lượt xe và hợp đồng dữ liệu trong giai đoạn đầu của Prompt 02.

---

## 4. Kết luận Đánh giá và Chuyển giao (Handoff to Prompt 02)

Bộ hồ sơ thiết kế và đặc tả kỹ thuật (Prompt 01) đã **HOÀN THÀNH 100%** và đạt độ chi tiết cao, sẵn sàng làm cơ sở pháp lý và kỹ thuật cho giai đoạn viết mã nguồn nền tảng (Prompt 02).

**Điểm bắt đầu cụ thể cho Prompt 02 (Ready Task):**
- **Đầu ra mục tiêu:** Khởi tạo codebase nền tảng M1:
  1. Xây dựng module hợp đồng dữ liệu Pydantic (`processing/contracts/frame_record.py` và `event_record.py`).
  2. Xây dựng module logic cắt vạch dừng hai chiều (`processing/passage/line_crossing.py`).
  3. Xây dựng động cơ phát hiện vượt đèn đỏ theo dòng thời gian (`processing/event_engine/red_light_engine.py`).
  4. Chạy bộ kiểm thử đơn vị tự động chứng minh vượt qua các ca phản ví dụ bắt buộc: **T01** (vượt đỏ thật), **T02** (qua lúc xanh rồi đỏ), **T03** (rung lắc sát vạch), **T04** (thiếu lịch sử quan sát).

