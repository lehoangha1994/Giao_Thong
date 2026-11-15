# AIT-016 [ANALYTICS] Xây dựng Bản đồ Nhiệt Mật độ Giao thông Heatmap và Xuất Báo cáo

- **Type:** feature
- **Area:** analytics
- **Priority:** P2
- **Milestone:** M2 (Tuần 15–16)
- **Traceability:** FR16, FR20; T24
- **Nguồn:** Đề cương v3.1 Mục 3.1; `docs/13_api_and_interface_contracts.md`.

## 1. Bối cảnh và Mục tiêu
Phân tích trực quan hóa mật độ giao thông tại ngã tư dưới dạng Bản đồ nhiệt (Traffic Density Heatmap) và cung cấp tính năng xuất báo cáo thống kê lưu lượng (CSV, Excel).

## 2. Tiêu chí Chấp nhận (Acceptance Criteria)
- [ ] Tính toán bản đồ nhiệt dựa trên số lượt xe hoặc thời gian hiện diện trung bình trong từng ô lưới (Grid Cell), không đếm trùng lặp khung hình.
- [ ] **T24:** Khi người dùng chạy lặp lại nhiều run trên cùng một tệp video nguồn $\rightarrow$ Số liệu lưu lượng tổng hợp phân tách đúng theo từng `run_id`, không bị cộng dồn trùng lặp.
- [ ] Hỗ trợ xuất dữ liệu thống kê lưu lượng theo giờ/ngày ra định dạng CSV và Excel.

## 3. Phụ thuộc và Tiến độ
- **Depends on:** AIT-004, AIT-009.
- **Blocks:** Không có.
- **Ước lượng:** 1.5 ngày công.

