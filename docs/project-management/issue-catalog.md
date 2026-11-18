# Danh mục Toàn bộ Issue Dự án (Issue Catalog)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **Chế độ:** GITHUB_SYNCED (Đã đồng bộ trực tiếp lên GitHub Issues)  
> **Repository:** [lehoangha1994/Giao_Thong](https://github.com/lehoangha1994/Giao_Thong)  
> **Cập nhật:** 15/11/2026  
> **Quy mô nhân sự:** 1 kỹ sư (TEAM_SIZE = 1)  

---

| Mã Draft | GitHub Issue | Tiêu đề Issue | Milestone | Ưu tiên | Trạng thái | Ước lượng | Truy vết FR / E / T | Phụ thuộc (Depends on) | Bản nháp nội bộ |
|---|---|---|---|---|---|---|---|---|---|
| **AIT-001** | [#1](https://github.com/lehoangha1994/Giao_Thong/issues/1) | [CONTRACT] Chuẩn hóa Schema FrameRecord, Detection, Track, Event và Time Contract | M1 | P0 | **Ready** | 1.0 ngày | FR01, FR18; T12 | Không có | [AIT-001.md](../../issue-drafts/AIT-001-contracts-and-time-base.md) |
| **AIT-002** | [#2](https://github.com/lehoangha1994/Giao_Thong/issues/2) | [PERCEPTION] Tích hợp YOLO Detector Adapter và Benchmark Pretrained Trên Video Giao Thông | M1 | P0 | **Ready** | 1.5 ngày | FR04; E01, E08; T01, T04 | AIT-001 | [AIT-002.md](../../issue-drafts/AIT-002-yolo-detector-adapter.md) |
| **AIT-003** | [#3](https://github.com/lehoangha1994/Giao_Thong/issues/3) | [TRACKING] Adapter ByteTrack vs BoT-SORT trên Cùng Detection Batch | M1 | P0 | Backlog | 1.5 ngày | FR05; E02; T08 | AIT-001, AIT-002 | [AIT-003.md](../../issue-drafts/AIT-003-bytetrack-tracking-adapter.md) |
| **AIT-004** | [#4](https://github.com/lehoangha1994/Giao_Thong/issues/4) | [PASSAGE] Xây dựng LineCrossing Hữu hạn và Bộ đếm Lưu lượng Phương tiện Bền vững | M1 | P0 | Backlog | 1.0 ngày | FR06, FR13; T12 | AIT-001, AIT-003 | [AIT-004.md](../../issue-drafts/AIT-004-finite-line-crossing-and-passage-counter.md) |
| **AIT-005** | [#5](https://github.com/lehoangha1994/Giao_Thong/issues/5) | [EVENT] Động cơ Phát hiện Nghi vấn Vượt Đèn Đỏ theo Dòng Thời gian | M1 | P0 | Backlog | 2.0 ngày | FR07, FR08; E03; T01–T04 | AIT-001, AIT-003, AIT-004 | [AIT-005.md](../../issue-drafts/AIT-005-red-light-violation-engine.md) |
| **AIT-006** | [#6](https://github.com/lehoangha1994/Giao_Thong/issues/6) | [EVENT] Động cơ Phát hiện Nghi vấn Đi Ngược Chiều theo Quỹ đạo | M1 | P0 | Backlog | 1.5 ngày | FR09; E03; T05–T07 | AIT-001, AIT-003 | [AIT-006.md](../../issue-drafts/AIT-006-wrong-way-violation-engine.md) |
| **AIT-007** | [#7](https://github.com/lehoangha1994/Giao_Thong/issues/7) | [DEDUP] Cơ chế Chống Trùng lặp Sự kiện theo Lượt xe và Bảo vệ Số đếm | M1 | P0 | Backlog | 1.0 ngày | FR13; E04; T08, T09, T18 | AIT-005, AIT-006 | [AIT-007.md](../../issue-drafts/AIT-007-passage-deduplication.md) |
| **AIT-008** | [#8](https://github.com/lehoangha1994/Giao_Thong/issues/8) | [EVIDENCE] Đóng gói Hồ sơ Bằng chứng: Ảnh Chú thích, Crop và Clip Ngữ cảnh | M1 | P0 | Backlog | 1.5 ngày | FR14; T12, T17, T22 | AIT-005, AIT-006, AIT-007 | [AIT-008.md](../../issue-drafts/AIT-008-evidence-builder-and-clip-generation.md) |
| **AIT-009** | [#9](https://github.com/lehoangha1994/Giao_Thong/issues/9) | [BACKEND] Xây dựng REST API Tra cứu Phiên, Sự kiện và Kiểm duyệt Vi phạm | M1 | P0 | Backlog | 2.0 ngày | FR15, FR16, FR18 | AIT-001, AIT-004, AIT-007, AIT-008 | [AIT-009.md](../../issue-drafts/AIT-009-backend-api-and-review-workflow.md) |
| **AIT-010** | [#10](https://github.com/lehoangha1994/Giao_Thong/issues/10) | [SECURITY] Kiểm soát Truy cập Phân quyền RBAC và Bảo vệ Quyền Riêng tư Biển số xe | M2 | P1 | Backlog | 1.5 ngày | FR17; T23 | AIT-009 | [AIT-010.md](../../issue-drafts/AIT-010-security-rbac-and-privacy.md) |
| **AIT-011** | [#11](https://github.com/lehoangha1994/Giao_Thong/issues/11) | [HELMET] Nhận diện Mũ Bảo hiểm và Liên kết Người với Phương tiện | M2 | P1 | Backlog | 2.0 ngày | FR11; E05; T10, T11 | AIT-002, AIT-003 | [AIT-011.md](../../issue-drafts/AIT-011-helmet-detection-and-association.md) |
| **AIT-012** | [#12](https://github.com/lehoangha1994/Giao_Thong/issues/12) | [OCR] Nhận diện Biển số xe và Trích xuất Ký tự OCR theo Quy chuẩn Việt Nam | M2 | P1 | Backlog | 2.0 ngày | FR12; E06; T14 | AIT-002, AIT-003 | [AIT-012.md](../../issue-drafts/AIT-012-plate-detection-and-ocr.md) |
| **AIT-013** | [#13](https://github.com/lehoangha1994/Giao_Thong/issues/13) | [LANE] Phát hiện Sự kiện Nghi vấn Đi Sai Làn đường theo Quy tắc Cấu hình | M2 | P1 | Backlog | 1.5 ngày | FR10; E07; T13 | AIT-003, AIT-004 | [AIT-013.md](../../issue-drafts/AIT-013-lane-violation-engine.md) |
| **AIT-014** | [#14](https://github.com/lehoangha1994/Giao_Thong/issues/14) | [STREAMING] Kết nối Luồng RTSP Trực tiếp với Cơ chế Tự Phục hồi và Epoch Mới | M2 | P1 | Backlog | 2.0 ngày | FR02; E09; T19, T21 | AIT-001, AIT-003 | [AIT-014.md](../../issue-drafts/AIT-014-rtsp-streaming-and-recovery.md) |
| **AIT-015** | [#15](https://github.com/lehoangha1994/Giao_Thong/issues/15) | [GEOMETRY] Hiệu chỉnh Mặt đường qua Homography và Ước lượng Tốc độ có Điều kiện | M3 | P2 | Backlog | 2.0 ngày | FR19; E10; T15 | AIT-003 | [AIT-015.md](../../issue-drafts/AIT-015-homography-and-speed-estimation.md) |
| **AIT-016** | [#16](https://github.com/lehoangha1994/Giao_Thong/issues/16) | [ANALYTICS] Xây dựng Bản đồ Nhiệt Mật độ Giao thông Heatmap và Xuất Báo cáo | M2 | P2 | Backlog | 1.5 ngày | FR16, FR20; T24 | AIT-004, AIT-009 | [AIT-016.md](../../issue-drafts/AIT-016-traffic-heatmap-and-analytics.md) |
| **AIT-017** | [#17](https://github.com/lehoangha1994/Giao_Thong/issues/17) | [RUNTIME] Tối ưu hóa Suy luận TensorRT FP16/INT8 và Kiểm tra Hồi quy Mô hình | M3 | P2 | Backlog | 2.0 ngày | FR21; E08, E11; T16 | AIT-002 | [AIT-017.md](../../issue-drafts/AIT-017-tensorrt-and-model-regression.md) |
| **AIT-018** | [#18](https://github.com/lehoangha1994/Giao_Thong/issues/18) | [DEPLOY] Đóng gói Hệ thống Đa Dịch vụ qua Docker Compose và Streaming WebRTC | M3 | P2 | Backlog | 2.0 ngày | FR21, FR22; E12; T20 | AIT-009, AIT-014, AIT-017 | [AIT-018.md](../../issue-drafts/AIT-018-docker-compose-and-webrtc-streaming.md) |
