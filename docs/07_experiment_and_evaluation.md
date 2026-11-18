# Giao thức Thực nghiệm và Đánh giá (Experiments & Evaluation Protocol)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Trạng thái:** Toàn bộ thí nghiệm đang ở trạng thái **Chưa thực hiện (Unexecuted)** do hệ thống đang trong giai đoạn khởi tạo nền tảng.

---

## 1. Nguyên tắc Thực nghiệm Độc lập và Khoa học

Mọi kết luận trong đồ án phải được xây dựng trên bằng chứng thực nghiệm có đối chứng, có khả năng tái lập và kiểm chứng độc lập. Các nguyên tắc bắt buộc gồm:
1. **Phân tách tầng đánh giá:** Độ chính xác của mô hình phát hiện đối tượng ($mAP$) không đồng nhất với độ chính xác của bộ theo dõi ($HOTA/IDF1$), và càng không đồng nhất với độ chính xác phát hiện vi phạm của Event Engine ($Precision/Recall/F1$). Mỗi tầng được đo lường bằng tập chỉ số chuyên biệt riêng.
2. **Khóa tập kiểm thử:** Không sử dụng tập kiểm thử (Test Set) để tinh chỉnh ngưỡng tin cậy, điều chỉnh tham số hình học hoặc căn chỉnh trọng số. Mọi tinh chỉnh phải thực hiện trên tập thẩm định (Validation Set).
3. **Ghép cặp sự kiện 1-1 (One-to-One Event Matching):** Khi đánh giá Event Engine, mỗi sự kiện phát hiện được ghép cặp với tối đa một sự kiện nhãn chuẩn (Ground Truth) trong cùng một cửa sổ thời gian $[\Delta t_{min}, \Delta t_{max}]$ và cùng một đối tượng phương tiện.

---

## 2. Danh mục 12 Thí nghiệm Nghiên cứu (E01 – E12)

### Bảng Tổng hợp Danh mục Thí nghiệm

| Mã | Tên thí nghiệm & Câu hỏi nghiên cứu | Đối tượng biến đổi | Chỉ số đo lường chính (Primary Metrics) | Vai trò trong đồ án |
|---|---|---|---|---|
| **E01** | Trọng số có sẵn (Pretrained) so với Tinh chỉnh (Fine-tune) miền mục tiêu | Pretrained COCO vs. Fine-tuned trên dữ liệu Việt Nam | Precision, Recall, mAP@50, mAP@50-95 theo 5 lớp | Nền tảng Perception |
| **E02** | So sánh thuật toán theo dõi ByteTrack vs. BoT-SORT trên cùng Detections | Thuật toán Tracker (giữ cố định chuỗi Detections) | HOTA, MOTA, IDF1, ID Switches, Tracking FPS | Nền tảng Tracking |
| **E03** | Quy tắc vượt đỏ/ngược chiều tức thời so với Xác nhận theo Dòng thời gian | Quy tắc nhận diện vi phạm (Single-frame vs. Multi-frame Temporal) | Event Precision, Event Recall, Event F1, False Alarms/Hour | **Nghiên cứu Cốt lõi** |
| **E04** | Đánh giá Cơ chế Chống trùng lặp theo Lượt xe (Passage Dedup) | Bật/Tắt module Dedup và khôi phục liên kết | Tỷ lệ hồ sơ trùng lặp, Recall sự kiện, Tỷ lệ gộp nhầm xe | **Nghiên cứu Cốt lõi** |
| **E05** | Nhận diện Mũ bảo hiểm: Frame đơn $\rightarrow$ Liên kết Người-Xe $\rightarrow$ Thời gian | Cấp độ suy diễn mũ bảo hiểm | Accuracy, Association Rate, Event F1 cùng đơn vị | Hướng Bổ sung |
| **E06** | Pipeline Nhận diện Biển số xe: Raw OCR $\rightarrow$ Định dạng $\rightarrow$ Đa khung hình | Các giai đoạn hậu xử lý và hợp nhất thông tin biển số | Exact Match Rate, Character Error Rate (CER), Coverage | Tính năng Bổ trợ |
| **E07** | Nhận diện Vi phạm Sai làn: Quy tắc Vùng cấu hình vs. Mô hình Phân đoạn Làn | Phương pháp xác định làn đường | Lane Assignment Accuracy, Event F1 vi phạm sai làn | Nghiên cứu Mở rộng |
| **E08** | Khảo sát Đánh đổi Kích thước Mô hình, Độ phân giải và Tần số Sampling | Model size (Nano/Small/Medium), Resolution (640/1280), Sampling stride | mAP, Pipeline Latency (p50/p95), VRAM/RAM, FPS toàn trình | Tối ưu Runtime |
| **E09** | Độ ổn định Hệ thống: Video Offline so với Luồng RTSP Phát lại có Mô phỏng Gián đoạn | Chế độ nguồn dữ liệu (File stream vs. Network RTSP) | Event Consistency, Latency jitter, Frame drop rate, Khả năng hồi phục | Đánh giá Vận hành |
| **E10** | Đo lường Tọa độ Mét qua Homography và Ước lượng Tốc độ có Đối chứng | Hệ tọa độ pixel ảnh vs. Hệ tọa độ mặt phẳng đường thực địa | Reprojection Error (mét), Speed MAE / RMSE / Bias | Nghiên cứu Hình học |
| **E11** | Đối sánh Hiệu năng Runtime: PyTorch FP32 vs. ONNX Runtime vs. TensorRT (FP16/INT8) | Execution Engine và mức lượng tử hóa | Model Inference Latency (ms), Pipeline Throughput, mAP sai lệch | Tối ưu Hiệu năng |
| **E12** | Đánh giá Truyền hình ảnh WebRTC và Độ lệch Đồng bộ Lớp phủ AI (Overlay Skew) | Số lượng kết nối xem đồng thời và băng thông mạng | Glass-to-Glass Latency, Overlay Temporal Skew (ms), CPU usage | Tối ưu Giao diện |

---

### Giao thức Chi tiết cho Hai Thí nghiệm Nghiên cứu Cốt lõi

#### Giao thức Chi tiết E03: Xác nhận sự kiện theo Thời gian (Temporal Event Confirmation)
- **Đặt vấn đề:** Việc chỉ dựa vào một khung hình đơn lẻ khi bounding box của xe chạm vào vạch dừng dễ sinh ra báo động giả (False Positives) do:
  1. Bounding box bị rung lắc (jitter) khi xe đang dừng sát vạch.
  2. Xe đã vượt qua vạch dừng khi đèn còn xanh, nhưng bị ùn tắc dừng lại giữa ngã tư đến khi đèn chuyển sang đỏ.
  3. Phương tiện mới xuất hiện lần đầu trong khung hình ngay sau vạch dừng mà không có lịch sử di chuyển trước đó.
- **Giả thuyết nghiên cứu:** Cơ chế xác nhận theo dòng thời gian (Temporal Event Engine) theo dõi lịch sử quỹ đạo trước vạch dừng, ghi nhận chính xác thời điểm giao cắt vạch $\Delta t_{crossing}$ và trạng thái tín hiệu đèn tại đúng thời điểm đó, sẽ giảm thiểu tỷ lệ báo động giả trên 80% so với phương pháp phát hiện theo khung hình tức thời, trong khi vẫn duy trì Event Recall $\ge 90\%$.
- **Biến khảo sát:**
  - *Phương án Baseline (A):* Báo động vi phạm ngay khi tâm/đáy bounding box nằm trong vùng vi phạm tại khung hình có trạng thái đèn đỏ.
  - *Phương án Đề xuất (B):* Bắt buộc có lịch sử quỹ đạo tối thiểu $k$ khung hình trước vạch dừng; xác định đường giao cắt với đoạn vạch hữu hạn; trạng thái đèn được chốt tại thời điểm cắt vạch; duy trì quan sát sau vạch tối thiểu $m$ khung hình để xác nhận.
- **Tập dữ liệu:** Phân đoạn video thử nghiệm chứa tối thiểu 50 trường hợp xe vượt đỏ thật, 50 trường hợp xe dừng sát vạch khi đèn đỏ, và 30 trường hợp xe đi qua lúc đèn xanh nhưng tắc lại giữa giao lộ.
- **Tiêu chí nghiệm thu:** Event F1 của phương án B cao hơn phương án A ít nhất 15% tuyệt đối; số vụ báo động giả giảm ít nhất 70%.

#### Giao thức Chi tiết E04: Chống trùng lặp theo Lượt xe (Passage Deduplication)
- **Đặt vấn đề:** Trong điều kiện giao thông đông đúc, việc một phương tiện bị nhảy ID (ID switch) hoặc bị mất dấu tạm thời trong 1–2 giây rồi nhận diện lại với ID mới là rất phổ biến. Nếu hệ thống gắn sự kiện vi phạm trực tiếp vào Track ID, một xe vi phạm sẽ bị tạo ra 2 hoặc 3 hồ sơ xử lý trùng lặp, gây sai lệch nghiêm trọng cho cơ sở dữ liệu và người kiểm duyệt.
- **Giả thuyết nghiên cứu:** Quản lý đối tượng theo khái niệm Lượt xe qua trạm/ngã tư (`Passage`) kết hợp khóa chống trùng lặp đa thuộc tính (`run_id`, `camera_id`, `passage_id`, `event_type`, `crossing_occurrence`) sẽ triệt tiêu các bản ghi trùng lặp do đứt gãy tracking mà không làm bỏ sót các phương tiện đi sát nhau.
- **Chỉ số đo:**
  - Duplicate Event Rate: Số hồ sơ vi phạm thừa / Tổng số hồ sơ vi phạm thực tế.
  - Missed Event Rate (False Negative): Tỷ lệ phương tiện đi sát nhau bị gộp nhầm thành một lượt xe.

---

## 3. Danh mục 24 Ca Kiểm thử Tiêu chuẩn (T01 – T24)

| Mã | Tên ca kiểm thử | Tình huống đầu vào | Hành vi & Kết quả kỳ vọng | Tầng kiểm thử |
|---|---|---|---|---|
| **T01** | Cắt vạch đúng chiều khi đèn đỏ | Xe có quỹ đạo hợp lệ, cắt vạch dừng đúng chiều trong khoảng thời gian đèn đỏ | Tạo đúng 1 sự kiện vi phạm vượt đèn đỏ, sinh đủ ảnh chụp và clip bằng chứng | Unit / Integration |
| **T02** | Cắt vạch lúc đèn xanh sau đó đèn chuyển đỏ | Xe vượt qua vạch lúc đèn xanh, đèn chuyển đỏ khi xe đang ở giữa giao lộ | **KHÔNG** tạo sự kiện vi phạm vượt đèn đỏ cho lần cắt vạch này | Unit Logic |
| **T03** | Dừng sát vạch và rung lắc bounding box | Xe dừng hẳn trước vạch dừng nhưng box dao động nhẹ đè lên biên vạch | **KHÔNG** tạo sự kiện vi phạm; loại bỏ nhiễu dao động | Unit Logic |
| **T04** | Xuất hiện sau vạch dừng hoặc đèn không xác định | Phương tiện xuất hiện lần đầu ở vị trí đã qua vạch dừng hoặc đèn ở trạng thái unknown | Không tạo sự kiện; ghi nhận cảnh báo thiếu lịch sử quan sát | Unit Logic |
| **T05** | Đứng yên hoặc lùi ngắn dưới ngưỡng trong làn một chiều | Xe máy dừng đỗ hoặc nhích lùi nhẹ một đoạn $<1$ mét trong làn một chiều | **KHÔNG** tạo sự kiện đi ngược chiều | Unit Logic |
| **T06** | Đi ngược chiều đủ điều kiện khoảng cách và thời gian | Xe di chuyển ngược hướng quy định một quãng $>3$ mét trong thời gian $>1.5$ giây | Tạo đúng 1 sự kiện nghi vấn đi ngược chiều kèm véc-tơ quỹ đạo | Unit / Integration |
| **T07** | Xe rẽ hợp lệ tại nhánh đường cho phép | Xe chuyển hướng tại khu vực góc rẽ theo đúng phân luồng | **KHÔNG** tạo sự kiện đi ngược chiều | Unit Logic |
| **T08** | Xe vi phạm bị mất dấu và đổi Track ID giữa chừng | Xe đang vi phạm vượt đỏ, bị xe tải che khuất 10 khung hình sau đó xuất hiện với Track ID mới | Hệ thống gắn kết đúng vào cùng một Passage, **KHÔNG** sinh ra 2 hồ sơ vi phạm | Integration |
| **T09** | Hai phương tiện đi sát nhau cùng loại vi phạm | Hai xe máy vượt đèn đỏ song song cách nhau chỉ 0.5 mét | Tạo đúng 2 hồ sơ sự kiện độc lập cho 2 phương tiện riêng biệt; không dùng cooldown chung | Integration |
| **T10** | Xe máy có người lái đội mũ, người ngồi sau không đội mũ | Xe máy chở 2 người: người phía trước có mũ bảo hiểm, người phía sau không đội | Tạo hồ sơ vi phạm không đội mũ bảo hiểm cho người ngồi sau; phân định đúng người và xe | Unit / Integration |
| **T11** | Người đi bộ đi bộ gần xe máy | Người đi bộ đứng gần hoặc đi ngang qua xe máy đang dừng | Không liên kết nhầm người đi bộ thành hành khách trên xe máy | Unit Logic |
| **T12** | Xử lý video với tốc độ biến thiên hoặc sampling ngắt quãng | Chạy video ở chế độ giải mã nhanh (fast processing) hoặc sampling cách khung hình | Mốc thời gian `source_timestamp` của sự kiện hoàn toàn nhất quán; clip cắt đúng biên độ | Integration |
| **T13** | Phương tiện lấn mép làn hoặc chuyển làn hợp lệ | Xe ô tô đè nhẹ mép vạch làn phân cách khi đang chuyển làn có tín hiệu xi-nhan | Không báo động sai làn bừa bãi; chỉ kích hoạt khi duy trì đi sai làn trên đoạn đường quy định | Unit Logic |
| **T14** | Biển số xe bị mờ, cong vênh hoặc ngoài quy chuẩn | Ảnh crop biển số có chất lượng mờ hoặc ký tự lạ ngoài định dạng chuẩn | Giữ nguyên chuỗi OCR thô (`raw_text`), gán cờ `low_confidence`, không tự tiện sửa ký tự | Unit Logic |
| **T15** | Điểm hiệu chỉnh mặt đường bị suy biến (Collinear Points) | Người dùng chọn 4 điểm hiệu chỉnh thẳng hàng hoặc tọa độ không hợp lệ | Hệ thống báo lỗi validation hình học, từ chối áp dụng phép biến đổi homography | Unit Logic |
| **T16** | Kiểm tra hồi quy khi lượng tử hóa mô hình sang INT8 | So sánh ma trận dự đoán của mô hình PyTorch FP32 và mô hình TensorRT INT8 | Phát hiện sự suy giảm mAP nếu vượt quá ngưỡng cho phép ($>2\%$), ngăn chặn triển khai lỗi | Model Regression |
| **T17** | Khung tham chiếu ảnh tạm thời (`frame_ref`) bị hết hạn | Tác vụ tạo clip yêu cầu truy cập khung hình cũ đã bị dọn dẹp khỏi bộ đệm vòng | Trả về mã lỗi rõ ràng `FRAME_EXPIRED`, không gây crash hệ thống hoặc dùng nhầm khung hình khác | Integration |
| **T18** | Khung hình đến lệch thứ tự hoặc bị gửi lặp lại (Redelivery) | Hàng đợi truyền tin gửi lại một khung hình cũ do mạng gián đoạn | Hệ thống kiểm tra `frame_sequence`, loại bỏ khung hình trùng, đảm bảo thứ tự thời gian tăng dần | Integration |
| **T19** | Luồng RTSP bị ngắt kết nối và tự động phục hồi | Mô phỏng ngắt kết nối RTSP trong 5 giây sau đó kết nối lại | Hệ thống khởi tạo một `stream_epoch` mới, không nối ghép quỹ đạo sai lầm qua khoảng thời gian mất kết nối | Integration |
| **T20** | Độ trễ truyền thông điệp metadata và hiển thị lớp phủ (Overlay) | Bounding box gửi qua WebSocket đến trình duyệt sau video stream 500 ms | Trình duyệt chỉ vẽ lớp phủ lên khung hình có đúng timestamp tương ứng, không vẽ box lên khung hình hiện tại | Frontend Integration |
| **T21** | Kiểm thử tải cao với nhiều camera và người dùng đồng thời | Hệ thống tiếp nhận đồng thời 4 luồng video và 10 kết nối xem WebRTC | Bộ đệm backpressure hoạt động an toàn, không rò rỉ bộ nhớ (memory leak), CPU không bị nghẽn chết | Load Testing |
| **T22** | Cơ sở dữ liệu hoặc kho lưu trữ media tạm thời không thể ghi | Ngắt kết nối PostgreSQL hoặc làm đầy ổ đĩa trong lúc tạo bằng chứng | Hệ thống chuyển sự kiện vào hàng đợi thử lại (retry queue) có giới hạn, đánh dấu trạng thái lỗi rõ ràng | Fault Tolerance |
| **T23** | Kiểm tra phân quyền truy cập API và kho bằng chứng | Người dùng với vai trò `Viewer` cố gắng thực hiện hành động duyệt vi phạm hoặc xóa cấu hình | Máy chủ trả về mã lỗi `403 Forbidden`, ghi nhật ký bảo mật | Security Testing |
| **T24** | Chạy lặp lại nhiều lần trên cùng một tệp video nguồn | Thực hiện 2 phiên phân tích (`run_id_1`, `run_id_2`) trên cùng một video tệp | Thống kê lưu lượng tổng hợp không bị cộng dồn trùng lặp; phân định rõ ràng kết quả theo từng run | Integration |

