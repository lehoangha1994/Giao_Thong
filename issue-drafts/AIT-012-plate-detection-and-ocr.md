# AIT-012 [OCR] Nhận diện Biển số xe và Trích xuất Ký tự OCR theo Quy chuẩn Việt Nam

- **Type:** feature / research
- **Area:** perception
- **Priority:** P1
- **Milestone:** M2 (Tuần 11–12)
- **Traceability:** FR12; E06; T14
- **Nguồn:** Đề cương v3.1 Mục 3.1 & Mục 4; `docs/03_research_and_references.md`; `docs/05_ai_model_design.md`.

## 1. Bối cảnh và Mục tiêu (Thí nghiệm E06)
Tự động phát hiện vùng biển số (License Plate), cắt ảnh, thực hiện OCR đọc ký tự và kiểm tra định dạng theo quy chuẩn giao thông Việt Nam (Thông tư 24/2023/TT-BCA). Hợp nhất kết quả từ nhiều khung hình để tăng độ chính xác.

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Nhận diện được biển số 1 dòng (ô tô) và biển số 2 dòng (xe máy).
- [ ] **T14:** Khi biển số bị mờ hoặc có ký tự lạ ngoài định dạng $\rightarrow$ Giữ nguyên chuỗi ký tự thô `raw_text`, không ép buộc regex sửa ký tự thiếu căn cứ; gán cờ `format_valid = False`.
- [ ] Đo lường các chỉ số Exact Match, Character Error Rate (CER) và Coverage tại thí nghiệm E06.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-002, AIT-003.
- **Blocks:** Không có.
- **Ước lượng:** 2 ngày công.

