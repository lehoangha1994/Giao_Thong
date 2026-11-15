# AIT-016 [ANALYTICS] Xây dựng Bản đồ Nhiệt Mật độ Giao thông Heatmap và Xuất Báo cáo

- **Type:** feature
- **Area:** analytics
- **Priority:** P2
- **Milestone:** M2
- **Traceability:** FR16, FR20; T24
- **Source of Truth:** Đề cương v3.1 Mục 3.1; Docs/01_requirements.md; Docs/13_api_and_interface_contracts.md

---

## 1. Context
Bên cạnh việc phát hiện vi phạm, hệ thống cần cung cấp các công cụ phân tích bức tranh giao thông tổng thể: bản đồ nhiệt (Heatmap) thể hiện các điểm nóng thường xuyên ùn tắc hoặc tập trung mật độ cao, và tính năng xuất báo cáo thống kê phục vụ công tác điều phối giao thông.

## 2. Objective
Xây dựng engine tích lũy mật độ phương tiện theo lưới không gian, xuất ảnh lớp phủ Heatmap và API xuất báo cáo thống kê định dạng CSV/Excel/PDF.

## 3. Source of Truth
- **Tài liệu nguồn:** `Đề cương v3.1 Mục 3.1`
- **Mục / Chương:** Đề cương v3.1 Mục 3.1; Docs/01_requirements.md; Docs/13_api_and_interface_contracts.md
- **Mã yêu cầu (FR/E/T):** `FR16, FR20; T24`
- **Thành phần kiến trúc:** area:analytics

## 4. Scope

### In Scope
- Tích lũy vị trí phương tiện trên lưới không gian 2D theo thời gian quan sát hợp lệ.
- Tạo ảnh Heatmap màu (dùng bảng màu Colormap JET/TURBO) phủ lên ảnh nền giao lộ.
- T24: Chuẩn hóa đại lượng tích lũy: phân biệt giữa số lượt xe xuất hiện và thời gian hiện diện trung bình; tránh cộng dồn sai khi thay đổi bước sampling hoặc chạy nhiều run.
- Endpoint xuất dữ liệu thống kê lưu lượng và vi phạm ra file CSV/Excel.

### Out of Scope
- Không dự báo kẹt xe bằng AI dự báo chuỗi thời gian phức tạp.
- Không tích hợp GIS bản đồ số quốc gia.

## 5. Technical Requirements
- Lưới mật độ (density grid) chuẩn hóa độc lập với độ phân giải hiển thị.
- Mẫu số dùng để tính mật độ trung bình là tổng thời gian quan sát hợp lệ (valid observation duration).
- API GET /runs/{run_id}/heatmap trả về ảnh PNG lớp phủ trong suốt (transparent overlay).
- API GET /reports/export xuất CSV chuẩn UTF-8.

## 6. Implementation Plan
1. Xây dựng processing/analytics/heatmap.py.
2. Cài đặt thuật toán tích lũy Gaussian kernel density trên lưới 2D.
3. Thêm endpoint xuất báo cáo CSV và ảnh Heatmap trong backend/api/main.py.
4. Viết tests/unit/test_heatmap_analytics.py kiểm tra T24.

## 7. Deliverables
- `processing/analytics/heatmap.py`
- `backend/services/report_service.py`
- `tests/unit/test_heatmap_analytics.py`

## 8. Acceptance Criteria
- [ ] Xuất ra ảnh Heatmap thể hiện rõ vệt di chuyển chính của các dòng phương tiện.
- [ ] T24: Khi thay đổi sampling rate (ví dụ từ 30fps sang 15fps): bản đồ nhiệt mật độ chuẩn hóa không bị sai lệch gấp đôi.
- [ ] Tệp CSV xuất ra mở được trên Excel với đúng định dạng cột và tiếng Việt có dấu.
- [ ] Unit tests pass.

## 9. Verification and Testing
- **Phương thức kiểm chứng:** Chạy pytest tests/unit/test_heatmap_analytics.py -v
- **Tầng kiểm thử:** Unit Test, Contract Test, Regression Test
- **Kịch bản kiểm thử:** Khảo sát các ca biên, ngoại lệ dữ liệu và bất biến thời gian

## 10. Dependencies
- **Depends on:** AIT-004, AIT-009
- **Blocks:** Không có
- **Related issues:** AIT-016

## 11. Risks and Edge Cases
Xe đỗ cố định trong thời gian dài làm bão hòa cực đại một điểm trên heatmap; cần ngưỡng cutoff thời gian tích lũy tối đa cho một xe.

## 12. Documentation Requirements
Cần cập nhật các tài liệu sau khi hoàn thành:
- `Docs/01_requirements.md`
- `Docs/13_api_and_interface_contracts.md`

## 13. Definition of Done
- [ ] Module Heatmap và Report xuất bản chính xác.
- [ ] Ca kiểm thử T24 pass.
- [ ] Unit tests pass.

## 14. Completion Evidence
Ảnh Heatmap mẫu và file CSV báo cáo thống kê trích xuất từ phiên chạy mẫu.
