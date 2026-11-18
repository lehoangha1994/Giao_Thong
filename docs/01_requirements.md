# Tài Liệu Yêu Cầu Hệ Thống

> **AI Based Intelligent Traffic Monitoring and Analysis System**
>
> Phiên bản: 0.1 (giai đoạn thiết kế) | Cập nhật: 13/11/2026 | Trạng thái: Chưa có code

---

## 1. Quy Ước Tài Liệu

| Ký hiệu | Ý nghĩa |
|---|---|
| **FR** | Functional Requirement – Yêu cầu chức năng |
| **NFR** | Non-Functional Requirement – Yêu cầu phi chức năng |
| **E** | Experiment – Thí nghiệm kiểm chứng |
| **M1/M2/M3** | Milestone 1/2/3 |
| **[Chưa triển khai]** | Trạng thái mặc định của tất cả FR |

---

## 2. Yêu Cầu Chức Năng (Functional Requirements)

### FR01 – Nhập Video và Metadata

| Trường | Nội dung |
|---|---|
| **Mã** | FR01 |
| **Tên** | Nhập video và metadata camera |
| **Mô tả** | Hệ thống cho phép người dùng upload file video (MP4, AVI) kèm metadata camera (camera_id, vị trí, fps, độ phân giải, thời điểm bắt đầu ghi hình). Metadata được lưu vào cơ sở dữ liệu và gắn với run phân tích. |
| **Điều kiện áp dụng** | Video từ camera cố định, codec phổ biến (H.264, H.265), độ phân giải tối thiểu 720p |
| **Acceptance Criteria** | - Upload file video thành công, lưu được vào storage <br> - Metadata được parse và lưu vào DB <br> - Hệ thống trả về run_id sau khi tạo run <br> - File corrupt hoặc codec không hỗ trợ trả về lỗi rõ ràng |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Test cases** | TC-FR01-01: Upload MP4 hợp lệ → thành công; TC-FR01-02: Upload file không phải video → lỗi 400; TC-FR01-03: Upload thiếu metadata bắt buộc → lỗi validation |

---

### FR02 – Kết Nối RTSP Stream

| Trường | Nội dung |
|---|---|
| **Mã** | FR02 |
| **Tên** | Kết nối luồng video RTSP |
| **Mô tả** | Hệ thống kết nối tới URL RTSP của camera IP, đọc luồng video và xử lý phân tích theo thời gian thực. Credentials RTSP được lưu mã hóa, không hiển thị plaintext. |
| **Điều kiện áp dụng** | Camera IP hỗ trợ RTSP, mạng nội bộ ổn định |
| **Acceptance Criteria** | - Kết nối thành công tới RTSP URL hợp lệ <br> - Credentials không xuất hiện trong log <br> - Khi mất kết nối, hệ thống tự reconnect sau 5s <br> - Giới hạn 1 stream đồng thời (phạm vi M2) |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 |
| **Test cases** | TC-FR02-01: Kết nối RTSP hợp lệ; TC-FR02-02: URL RTSP sai → lỗi rõ ràng; TC-FR02-03: Mất kết nối → tự reconnect |

---

### FR03 – Cấu Hình ROI, Vạch Đếm, Làn Đường, Vùng Đèn

| Trường | Nội dung |
|---|---|
| **Mã** | FR03 |
| **Tên** | Cấu hình vùng quan tâm và geometry |
| **Mô tả** | Cho phép admin vẽ trực tiếp trên ảnh preview của camera: (a) ROI – vùng quan tâm, chỉ phân tích trong vùng này; (b) Counting lines – vạch đếm phương tiện có hướng; (c) Stop lines – vạch dừng cho phát hiện vi phạm đèn đỏ; (d) Lane boundaries – ranh giới làn đường; (e) Traffic light zones – vùng chứa đèn tín hiệu để crop và nhận diện. Cấu hình lưu dạng YAML/JSON theo versioning. |
| **Điều kiện áp dụng** | Ảnh preview camera sẵn có, admin đã đăng nhập |
| **Acceptance Criteria** | - Có thể vẽ polygon ROI trên ảnh <br> - Có thể vẽ polyline counting lines với nhãn hướng A/B <br> - Có thể vẽ stop line và traffic light zone <br> - Lưu config với version tăng dần <br> - Load lại config cũ đúng geometry |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Test cases** | TC-FR03-01: Vẽ và lưu ROI; TC-FR03-02: Vẽ counting line 2 hướng; TC-FR03-03: Load config version cũ |

---

### FR04 – Phát Hiện Phương Tiện

| Trường | Nội dung |
|---|---|
| **Mã** | FR04 |
| **Tên** | Nhận diện và phân loại phương tiện |
| **Mô tả** | Pipeline phát hiện phương tiện trong từng frame video, phân loại thành các lớp: xe máy (motorcycle), ô tô (car), xe buýt (bus), xe tải (truck), người đi bộ (person). Chỉ phát hiện trong vùng ROI đã cấu hình. Trả về bounding box, class, confidence score. |
| **Điều kiện áp dụng** | Video ban ngày, góc camera cố định, model đã được load |
| **Acceptance Criteria** | - Phát hiện được 5 loại phương tiện nêu trên <br> - Confidence threshold có thể cấu hình (mặc định 0.5) <br> - Chỉ phát hiện trong ROI <br> - Thời gian inference < 100ms/frame trên GPU (mục tiêu, chưa đo) |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Thí nghiệm liên quan** | E01 (benchmark detection model) |
| **Test cases** | TC-FR04-01: Input frame có xe → trả về bbox đúng lớp; TC-FR04-02: Frame trống → không có detection; TC-FR04-03: Object ngoài ROI → không detect |

---

### FR05 – Tracking và Quỹ Đạo

| Trường | Nội dung |
|---|---|
| **Mã** | FR05 |
| **Tên** | Theo dõi phương tiện qua nhiều frame |
| **Mô tả** | Gán track_id ổn định cho từng phương tiện qua nhiều frame liên tiếp. Lưu quỹ đạo (trajectory) gồm danh sách (frame_id, bbox_center, timestamp). Track_id phải ổn định kể cả khi phương tiện bị che khuất ngắn (≤ 30 frame). |
| **Điều kiện áp dụng** | FR04 đã chạy, có detection output |
| **Acceptance Criteria** | - Mỗi phương tiện có track_id duy nhất trong run <br> - Re-identification sau occlusion ngắn (≤ 30 frame) <br> - Trajectory lưu đầy đủ cho các event detection |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Thí nghiệm liên quan** | E02 (tracker comparison: ByteTrack vs BoT-SORT) |
| **Test cases** | TC-FR05-01: Track xe qua 100 frame → track_id ổn định; TC-FR05-02: Xe bị khuất 25 frame → giữ track_id; TC-FR05-03: 2 xe giao nhau → không hoán đổi track_id |

---

### FR06 – Đếm Lượt Phương Tiện

| Trường | Nội dung |
|---|---|
| **Mã** | FR06 |
| **Tên** | Đếm lượt phương tiện qua vạch đếm |
| **Mô tả** | Ghi nhận khi track_id của phương tiện đi qua counting line đã cấu hình. Phân biệt hướng A→B và B→A. Thống kê theo loại phương tiện và theo khoảng thời gian. Chống đếm trùng (1 phương tiện chỉ được đếm 1 lần cho mỗi lần đi qua vạch). |
| **Điều kiện áp dụng** | FR05 đã chạy, FR03 đã cấu hình counting lines |
| **Acceptance Criteria** | - Đếm đúng số lượt mỗi hướng <br> - Phân loại đúng theo class phương tiện <br> - Không đếm trùng (idempotency per passage) <br> - Thống kê có thể truy vấn theo khoảng thời gian |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Test cases** | TC-FR06-01: 10 xe qua vạch → đếm đủ 10; TC-FR06-02: Xe chạy qua lại 3 lần → đếm 3 lần riêng biệt; TC-FR06-03: Thống kê lọc theo khoảng thời gian |

---

### FR07 – Nhận Diện Trạng Thái Đèn Tín Hiệu

| Trường | Nội dung |
|---|---|
| **Mã** | FR07 |
| **Tên** | Nhận diện trạng thái đèn giao thông |
| **Mô tả** | Crop vùng đèn tín hiệu (đã cấu hình trong FR03), phân loại trạng thái: đỏ / vàng / xanh / unknown. Trả về trạng thái cho mỗi frame. Lưu lịch sử chuyển đổi trạng thái đèn theo thời gian. |
| **Điều kiện áp dụng** | FR03 đã cấu hình traffic light zone, đèn nhìn thấy rõ ràng |
| **Acceptance Criteria** | - Phân loại đúng đỏ/vàng/xanh với độ chính xác ≥ 85% trên video test ban ngày <br> - Trả về "unknown" khi không xác định được <br> - Lưu lịch sử transition (đỏ→xanh, v.v.) |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Thí nghiệm liên quan** | E03 (đánh giá phát hiện vi phạm) |
| **Test cases** | TC-FR07-01: Frame đèn đỏ → trả về "red"; TC-FR07-02: Đèn bị che khuất → "unknown"; TC-FR07-03: Chuyển đèn đỏ→xanh → ghi nhận transition |

---

### FR08 – Phát Hiện Vượt Đèn Đỏ

| Trường | Nội dung |
|---|---|
| **Mã** | FR08 |
| **Tên** | Phát hiện vi phạm vượt đèn đỏ |
| **Mô tả** | Phát hiện phương tiện qua vạch dừng (stop line) trong khoảng thời gian đèn ở trạng thái "đỏ". Tạo hồ sơ sự kiện gồm: track_id, timestamp, frame số, trạng thái đèn tại thời điểm vi phạm, bounding box, thumbnail. |
| **Điều kiện áp dụng** | FR05, FR06, FR07 đang chạy; FR03 đã cấu hình stop line và traffic light zone |
| **Acceptance Criteria** | - Phát hiện đúng vi phạm (phương tiện qua stop line khi đèn đỏ) <br> - Không tạo false positive khi đèn xanh <br> - Hồ sơ sự kiện đủ metadata <br> - 1 track_id chỉ tạo 1 sự kiện cho 1 lần vượt đèn |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Thí nghiệm liên quan** | E03, E04 |
| **Test cases** | TC-FR08-01: Xe qua vạch khi đèn đỏ → tạo sự kiện; TC-FR08-02: Xe qua vạch khi đèn xanh → không tạo sự kiện; TC-FR08-03: Xe qua vạch 2 lần đèn đỏ → 2 sự kiện riêng |

---

### FR09 – Phát Hiện Đi Ngược Chiều

| Trường | Nội dung |
|---|---|
| **Mã** | FR09 |
| **Tên** | Phát hiện vi phạm đi ngược chiều |
| **Mô tả** | Phát hiện phương tiện có hướng di chuyển ngược với hướng quy định đã cấu hình. Dựa trên trajectory của track, tính vector hướng di chuyển và so sánh với hướng được phép trong mỗi làn. Tạo hồ sơ sự kiện khi phát hiện. |
| **Điều kiện áp dụng** | FR05 đang chạy, FR03 đã cấu hình lane directions |
| **Acceptance Criteria** | - Phát hiện đúng phương tiện đi ngược chiều dựa trên hướng trajectory <br> - Không false positive khi xe quay đầu ở giao lộ theo quy định <br> - Hồ sơ sự kiện có trajectory snippet và thumbnail |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 |
| **Thí nghiệm liên quan** | E03, E04 |
| **Test cases** | TC-FR09-01: Xe đi ngược chiều → sự kiện; TC-FR09-02: Xe quay đầu hợp lệ → không sự kiện |

---

### FR10 – Phát Hiện Sai Làn

| Trường | Nội dung |
|---|---|
| **Mã** | FR10 |
| **Tên** | Phát hiện vi phạm sai làn đường |
| **Mô tả** | Phát hiện phương tiện đi sai làn quy định. Dựa trên bbox center của phương tiện và ranh giới làn đã cấu hình. Phân loại: xe máy vào làn ô tô, ô tô vào làn xe máy, v.v. Tạo hồ sơ sự kiện khi phương tiện di chuyển liên tục trong làn sai trong khoảng thời gian tối thiểu (tránh false positive khi vượt làn). |
| **Điều kiện áp dụng** | FR05, FR03 (lane boundaries) đang chạy |
| **Acceptance Criteria** | - Phát hiện đúng loại phương tiện đi sai làn <br> - Chỉ tạo sự kiện khi di chuyển trong làn sai ≥ 2s liên tục <br> - Không false positive khi xe chuyển làn hợp lệ |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 |
| **Test cases** | TC-FR10-01: Xe máy vào làn ô tô 3s → sự kiện; TC-FR10-02: Xe chuyển làn vượt xe → không sự kiện |

---

### FR11 – Mũ Bảo Hiểm và Liên Kết Người-Xe

| Trường | Nội dung |
|---|---|
| **Mã** | FR11 |
| **Tên** | Nhận diện mũ bảo hiểm và liên kết người lái với xe máy |
| **Mô tả** | Với mỗi xe máy được track, xác định vùng người lái và phân loại có/không đội mũ bảo hiểm. Liên kết track người với track xe máy. Tạo sự kiện nghi vi phạm khi phát hiện không đội mũ. |
| **Điều kiện áp dụng** | FR04, FR05 đang chạy; xe máy ở khoảng cách đủ gần để nhìn rõ người lái |
| **Acceptance Criteria** | - Phân loại có/không mũ bảo hiểm <br> - Liên kết người → xe máy đúng track_id <br> - Hồ sơ có crop ảnh người lái |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 |
| **Thí nghiệm liên quan** | E05 |
| **Test cases** | TC-FR11-01: Xe máy có người không mũ → sự kiện; TC-FR11-02: Xe máy có mũ → không sự kiện |

---

### FR12 – OCR Biển Số Xe

| Trường | Nội dung |
|---|---|
| **Mã** | FR12 |
| **Tên** | Nhận dạng ký tự biển số xe Việt Nam |
| **Mô tả** | Với phương tiện liên quan đến sự kiện vi phạm, crop vùng biển số, áp dụng OCR để nhận dạng ký tự. Hỗ trợ định dạng biển số VN (ví dụ: 29A-12345, 51G1-23456). Thực hiện multi-frame fusion: nhận diện nhiều frame và chọn kết quả tin cậy nhất. |
| **Điều kiện áp dụng** | Biển số nhìn thấy rõ, không bị che khuất, đủ độ phân giải |
| **Acceptance Criteria** | - Nhận dạng đúng biển số định dạng VN <br> - Multi-frame fusion: trả về kết quả tin cậy nhất từ ≥ 3 frame <br> - Confidence score kèm theo mỗi kết quả <br> - Lưu kết quả vào hồ sơ sự kiện |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 |
| **Thí nghiệm liên quan** | E06 |
| **Test cases** | TC-FR12-01: Biển số rõ → OCR đúng; TC-FR12-02: Biển số mờ → confidence thấp, ghi nhận; TC-FR12-03: Multi-frame → kết quả fusion |

---

### FR13 – Passage và Chống Trùng Lặp Hồ Sơ

| Trường | Nội dung |
|---|---|
| **Mã** | FR13 |
| **Tên** | Ghi nhận passage và chống tạo hồ sơ trùng |
| **Mô tả** | Mỗi lần phương tiện đi qua counting line tạo một "passage record" với passage_id duy nhất. Khi tạo hồ sơ sự kiện vi phạm, kiểm tra xem passage này đã có sự kiện cùng loại chưa. Nếu pipeline retry (lỗi, restart), không tạo sự kiện duplicate. |
| **Điều kiện áp dụng** | FR06 đang chạy |
| **Acceptance Criteria** | - Mỗi passage có ID duy nhất (UUID) <br> - Retry pipeline cùng run_id không tạo passage trùng <br> - Sự kiện vi phạm liên kết với passage_id |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 |
| **Test cases** | TC-FR13-01: Run lại cùng video → không tạo passage trùng; TC-FR13-02: 2 xe qua vạch → 2 passage khác nhau |

---

### FR14 – Tạo Bằng Chứng (Evidence/Clip)

| Trường | Nội dung |
|---|---|
| **Mã** | FR14 |
| **Tên** | Tự động tạo và lưu bằng chứng vi phạm |
| **Mô tả** | Với mỗi sự kiện nghi vi phạm, tự động trích xuất và lưu: (a) thumbnail ảnh chụp tại thời điểm vi phạm, (b) clip video ngắn (3-10s xung quanh thời điểm vi phạm), (c) ảnh biển số (nếu có). Bằng chứng được lưu trong file storage và liên kết với sự kiện qua event_id. |
| **Điều kiện áp dụng** | Sự kiện vi phạm đã được tạo |
| **Acceptance Criteria** | - Thumbnail rõ nét, có bounding box overlay <br> - Clip bao gồm ≥ 2s trước và ≥ 1s sau thời điểm vi phạm <br> - File path được lưu vào DB <br> - File không bị ghi đè khi retry (idempotency) |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M1 (cơ bản), M2 (hoàn chỉnh) |
| **Test cases** | TC-FR14-01: Sự kiện vi phạm → clip được tạo; TC-FR14-02: Retry không ghi đè clip cũ |

---

### FR15 – Giao Diện Duyệt Cảnh Báo

| Trường | Nội dung |
|---|---|
| **Mã** | FR15 |
| **Tên** | Giao diện xem xét và duyệt sự kiện |
| **Mô tả** | Giao diện web cho phép operator: xem danh sách sự kiện chờ duyệt; click vào sự kiện để xem chi tiết (ảnh, clip, metadata, biển số); thực hiện duyệt (Confirmed) hoặc bác bỏ (Dismissed) với lý do; xem lịch sử duyệt. |
| **Điều kiện áp dụng** | FR14 đã tạo evidence; operator đã đăng nhập |
| **Acceptance Criteria** | - Danh sách sự kiện có filter theo loại vi phạm, thời gian, trạng thái <br> - Xem clip/ảnh trực tiếp trong giao diện <br> - Lưu quyết định duyệt với reviewer_id và timestamp <br> - Idempotent: duyệt lại cùng sự kiện → ghi đè quyết định, không tạo record mới |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 |
| **Test cases** | TC-FR15-01: Xem danh sách, filter; TC-FR15-02: Duyệt confirmed → trạng thái cập nhật; TC-FR15-03: Duyệt lại → ghi đè |

---

### FR16 – Thống Kê và Xuất Báo Cáo

| Trường | Nội dung |
|---|---|
| **Mã** | FR16 |
| **Tên** | Thống kê lưu lượng và xuất báo cáo |
| **Mô tả** | Cung cấp thống kê lưu lượng (tổng lượt xe theo loại, hướng, khoảng thời gian), thống kê vi phạm (theo loại, tỷ lệ xác nhận). Xuất báo cáo định dạng CSV và PDF. Hiển thị biểu đồ trực quan trên dashboard. |
| **Điều kiện áp dụng** | Có dữ liệu passage và sự kiện |
| **Acceptance Criteria** | - Thống kê theo ngày, giờ, loại xe <br> - Biểu đồ hiển thị trên dashboard <br> - Xuất CSV đúng định dạng <br> - Xuất PDF có bảng và biểu đồ |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 (cơ bản), M3 (đầy đủ) |
| **Test cases** | TC-FR16-01: Thống kê theo ngày → đúng số; TC-FR16-02: Xuất CSV; TC-FR16-03: Xuất PDF |

---

### FR17 – Quản Lý Tài Khoản và Phân Quyền

| Trường | Nội dung |
|---|---|
| **Mã** | FR17 |
| **Tên** | Quản lý tài khoản và phân quyền truy cập |
| **Mô tả** | Hệ thống có 2 role: Operator (xem camera, duyệt sự kiện, xem thống kê cơ bản) và Admin (toàn quyền). Admin tạo/vô hiệu hóa tài khoản. Xác thực qua JWT. Mật khẩu lưu hash (bcrypt). |
| **Điều kiện áp dụng** | Người dùng truy cập giao diện web |
| **Acceptance Criteria** | - Đăng nhập trả về JWT <br> - API kiểm tra role trước khi thực thi <br> - Operator không gọi được API admin <br> - Mật khẩu không lưu plaintext |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 |
| **Test cases** | TC-FR17-01: Đăng nhập đúng → JWT; TC-FR17-02: Operator gọi admin API → 403; TC-FR17-03: Mật khẩu sai → 401 |

---

### FR18 – Quản Lý Model và Run

| Trường | Nội dung |
|---|---|
| **Mã** | FR18 |
| **Tên** | Quản lý model AI và cấu hình run |
| **Mô tả** | Admin có thể upload model weights mới, cấu hình tham số (confidence threshold, model path, tracker config). Mỗi run gắn với config_version cụ thể. Lưu lịch sử run (thời gian bắt đầu, kết thúc, trạng thái, số sự kiện tìm thấy). |
| **Điều kiện áp dụng** | Admin đã đăng nhập |
| **Acceptance Criteria** | - Upload và register model weights thành công <br> - Run gắn với config_version không thay đổi sau khi start <br> - Lịch sử run có thể xem lại <br> - Có thể cancel run đang chạy |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M2 (cơ bản), M3 (đầy đủ) |
| **Test cases** | TC-FR18-01: Upload model → register; TC-FR18-02: Xem lịch sử run; TC-FR18-03: Cancel run |

---

### FR19 – Geometry và Ước Lượng Tốc Độ

| Trường | Nội dung |
|---|---|
| **Mã** | FR19 |
| **Tên** | Hiệu chỉnh homography và ước lượng tốc độ |
| **Mô tả** | Sử dụng homography matrix (tính từ điểm tham chiếu trên mặt đường) để chuyển đổi tọa độ pixel sang mét thực tế. Từ đó ước lượng vận tốc phương tiện. Chỉ dùng cho demo/nghiên cứu, không dùng cho xử phạt. |
| **Điều kiện áp dụng** | Có điểm tham chiếu đo thực trên mặt đường; đây là tính năng nghiên cứu |
| **Acceptance Criteria** | - Tính được homography matrix từ ≥ 4 điểm tham chiếu <br> - Ước lượng tốc độ với sai số ≤ 15% trong điều kiện lý tưởng <br> - Ghi rõ trong UI: "Ước lượng – không dùng cho xử phạt" |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M3 |
| **Thí nghiệm liên quan** | E10 |
| **Test cases** | TC-FR19-01: Tính homography từ 4 điểm; TC-FR19-02: Ước lượng tốc độ xe đã biết trước |

---

### FR20 – Heatmap Mật Độ

| Trường | Nội dung |
|---|---|
| **Mã** | FR20 |
| **Tên** | Bản đồ nhiệt phân bố phương tiện |
| **Mô tả** | Tạo heatmap thể hiện mật độ phương tiện trên khung hình theo thời gian. Có thể lọc theo loại phương tiện và khoảng thời gian. Hiển thị trên dashboard dạng overlay lên ảnh camera. |
| **Điều kiện áp dụng** | Có dữ liệu trajectory từ FR05 |
| **Acceptance Criteria** | - Heatmap render trên ảnh camera <br> - Lọc được theo loại xe và khoảng thời gian <br> - Xuất được heatmap dạng ảnh PNG |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M3 |
| **Test cases** | TC-FR20-01: Render heatmap; TC-FR20-02: Filter theo loại xe |

---

### FR21 – Runtime và Container

| Trường | Nội dung |
|---|---|
| **Mã** | FR21 |
| **Tên** | Đóng gói Docker và hỗ trợ CPU/GPU |
| **Mô tả** | Đóng gói toàn bộ hệ thống bằng Docker Compose. Có 2 profile: CPU (cho môi trường không có GPU) và GPU (NVIDIA CUDA). README hướng dẫn cài đặt chi tiết. |
| **Điều kiện áp dụng** | Docker và Docker Compose đã cài trên máy chủ |
| **Acceptance Criteria** | - `docker compose up` khởi động thành công toàn bộ hệ thống <br> - Profile GPU dùng NVIDIA runtime <br> - Profile CPU chạy được không cần GPU <br> - `.env.example` đầy đủ các biến cần thiết |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M3 |
| **Test cases** | TC-FR21-01: CPU profile khởi động; TC-FR21-02: GPU profile với NVIDIA runtime |

---

### FR22 – WebRTC Streaming

| Trường | Nội dung |
|---|---|
| **Mã** | FR22 |
| **Tên** | Stream video phân tích qua WebRTC |
| **Mô tả** | Stream video đã được overlay (bounding box, track, trạng thái đèn) từ pipeline xử lý tới trình duyệt qua WebRTC. Sử dụng MediaMTX làm media server. Độ trễ mục tiêu < 2s. |
| **Điều kiện áp dụng** | Pipeline đang chạy real-time (FR02); MediaMTX đã cài đặt |
| **Acceptance Criteria** | - Video overlay stream được trong trình duyệt Chrome/Firefox <br> - Độ trễ < 2s trong mạng LAN <br> - Tự động reconnect khi mất kết nối |
| **Trạng thái** | Chưa triển khai |
| **Milestone** | M3 |
| **Thí nghiệm liên quan** | E12 |
| **Test cases** | TC-FR22-01: Mở stream trong trình duyệt; TC-FR22-02: Đo latency |

---

## 3. Yêu Cầu Phi Chức Năng (Non-Functional Requirements)

### NFR01 – Hiệu Năng Pipeline

| Trường | Nội dung |
|---|---|
| **Mã** | NFR01 |
| **Tên** | Độ trễ pipeline |
| **Mô tả** | Thời gian xử lý toàn bộ pipeline (detection + tracking + event rules + evidence) cho 1 frame không vượt quá 2 giây trên máy có GPU NVIDIA |
| **Điều kiện** | Máy có GPU NVIDIA, cấu hình chưa xác định |
| **Mục tiêu** | M3 (chưa đo tại thời điểm tạo tài liệu) |
| **Thí nghiệm** | E08 (profiling), E11 (TensorRT optimization) |

### NFR02 – Idempotency

| Trường | Nội dung |
|---|---|
| **Mã** | NFR02 |
| **Tên** | Idempotency của pipeline |
| **Mô tả** | Chạy lại pipeline với cùng run_id và cùng video không được tạo thêm sự kiện hay passage trùng. Hệ thống kiểm tra trùng lặp trước khi insert. |
| **Liên quan** | FR13, FR08, FR09 |

### NFR03 – Tái Lập Kết Quả

| Trường | Nội dung |
|---|---|
| **Mã** | NFR03 |
| **Tên** | Reproducibility |
| **Mô tả** | Cùng run_id + cùng config_version + cùng video → cùng kết quả detection/tracking/event. Không dùng random seed không cố định trong pipeline inference. |
| **Liên quan** | FR18 |

### NFR04 – Bảo Mật Cơ Bản

| Trường | Nội dung |
|---|---|
| **Mã** | NFR04 |
| **Tên** | Bảo mật tối thiểu |
| **Mô tả** | (a) RTSP credentials không xuất hiện trong log hay API response; (b) File storage giới hạn trong PROJECT_ROOT; (c) JWT token có thời hạn; (d) Path traversal không được phép khi đọc evidence files |
| **Liên quan** | FR02, FR14, FR17 |

---

## 4. Ma Trận FR → Thí Nghiệm → Milestone

| FR | Thí nghiệm liên quan | Milestone |
|---|---|---|
| FR01 | – | M1 |
| FR02 | E12 | M2 |
| FR03 | – | M1 |
| FR04 | E01 | M1 |
| FR05 | E02 | M1 |
| FR06 | E02 | M1 |
| FR07 | E03 | M1 |
| FR08 | E03, E04 | M1 |
| FR09 | E03, E04 | M1 |
| FR10 | E04 | M2 |
| FR11 | E05 | M2 |
| FR12 | E06 | M2 |
| FR13 | – | M2 |
| FR14 | – | M1–M2 |
| FR15 | – | M2 |
| FR16 | – | M2–M3 |
| FR17 | – | M2 |
| FR18 | – | M2–M3 |
| FR19 | E10 | M3 |
| FR20 | – | M3 |
| FR21 | E08, E11 | M3 |
| FR22 | E12 | M3 |

**Danh sách thí nghiệm (E01–E12):**

| Mã | Tên thí nghiệm | Mục đích |
|---|---|---|
| E01 | Detection model benchmark | So sánh YOLO variants: pretrained vs fine-tune |
| E02 | Tracker comparison | ByteTrack vs BoT-SORT trên dữ liệu giao thông VN |
| E03 | Event rule evaluation | Đánh giá precision/recall phát hiện vi phạm |
| E04 | Edge case study | Phân tích các trường hợp biên (đèn vàng, xe chồng lên nhau) |
| E05 | Helmet detection | Phát hiện mũ bảo hiểm và liên kết người-xe |
| E06 | OCR benchmark | PaddleOCR vs EasyOCR trên biển số VN |
| E07 | Data annotation pipeline | Pipeline gán nhãn hiệu quả |
| E08 | Pipeline profiling | Profiling bottleneck hiệu năng |
| E09 | False positive analysis | Phân tích nguồn gốc false positive |
| E10 | Homography calibration | Kiểm chứng độ chính xác homography |
| E11 | TensorRT optimization | Tối ưu inference với TensorRT |
| E12 | WebRTC latency test | Đo latency và chất lượng stream |

---

*Tài liệu này thuộc giai đoạn Prompt 01 – thiết kế tài liệu nền tảng. Trạng thái: Chưa có code.*
