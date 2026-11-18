# Chiến lược Kiểm thử Hệ thống Toàn diện (Testing Strategy)

> **Dự án:** Hệ thống giám sát và phân tích giao thông thông minh ứng dụng AI  
> **English Title:** AI Based Intelligent Traffic Monitoring and Analysis System  
> **Phiên bản:** 1.0 (Giai đoạn Đặc tả & Thiết kế)  
> **Ngày cập nhật:** 13/11/2026  
> **Mục tiêu:** Định nghĩa chiến lược kiểm thử đa tầng, quy chuẩn fixtures, và ma trận bao phủ đầy đủ 24 ca kiểm thử tiêu chuẩn (T01 – T24).

---

## 1. Kim tự tháp Kiểm thử (Testing Pyramid)

Hệ thống áp dụng mô hình kim tự tháp kiểm thử phần mềm kết hợp kiểm thử chuyên biệt cho hệ thống Trí tuệ Nhân tạo:

```text
         / \
        /   \      E2E System Tests (Video thật, toàn bộ dịch vụ DB + API + Worker)
       /-----\
      /       \    Integration Tests (VideoSource -> Pipeline -> Storage -> DB)
     /---------\
    /           \  Model Regression Tests (So sánh đầu ra mô hình FP32 vs INT8)
   /-------------\
  /               \ Unit Tests (Logic hình học, cắt vạch, state machine, contracts)
 /-----------------\
```

1. **Tầng 1: Kiểm thử Đơn vị Logic (Unit Tests - Nền tảng):**
   - Không yêu cầu card đồ họa GPU, không yêu cầu dịch vụ cơ sở dữ liệu thật chạy ngầm, không đọc video tệp nặng.
   - Sử dụng các fixtures giả lập (`synthetic_tracks.json`, `light_timelines.json`) để kiểm chứng độ chính xác toán học và tính đúng đắn của máy trạng thái logic.
   - Tốc độ thực thi: Toàn bộ bộ kiểm thử đơn vị phải hoàn thành trong thời gian dưới 10 giây.
2. **Tầng 2: Kiểm thử Hồi quy Mô hình (Model Regression Tests):**
   - Đảm bảo việc chuyển đổi hoặc lượng tử hóa mô hình (PyTorch $\rightarrow$ ONNX $\rightarrow$ TensorRT) không làm suy giảm độ chính xác vượt ngưỡng sai lệch cho phép ($<2\%$).
3. **Tầng 3: Kiểm thử Tích hợp (Integration Tests):**
   - Kiểm tra tương tác giữa các module: Nạp video tệp $\rightarrow$ Bộ đệm khung hình $\rightarrow$ Xây dựng clip bằng chứng $\rightarrow$ Ghi dữ liệu vào PostgreSQL qua SQLAlchemy.
4. **Tầng 4: Kiểm thử Hệ thống Toàn trình (End-to-End Tests):**
   - Khởi chạy toàn bộ hệ thống API, Worker và Database; gửi yêu cầu phân tích video qua HTTP API, kiểm tra tiến trình và xác nhận kết quả trả về.

---

## 2. Dữ liệu Giả lập (Synthetic Fixtures) và Cơ chế Tái lập

Để đảm bảo các ca kiểm thử T01–T09 có thể chạy tự động trong môi trường CI/CD (GitHub Actions hoặc máy phát triển) mà không phụ thuộc vào video thực tế:
- **`synthetic_tracks.json`:** Định nghĩa chuỗi tọa độ bounding box của phương tiện qua từng khung hình:
  - *Kịch bản xe vượt đỏ:* Tọa độ di chuyển từ $y=300$ đến $y=700$, cắt qua vạch dừng tại $y=500$ ở khung hình thứ $100$ ($t = 4.0\text{ s}$), trong khi timeline đèn đỏ từ $t = 3.0\text{ s}$ đến $t = 15.0\text{ s}$.
  - *Kịch bản xe qua lúc xanh rồi đèn đỏ:* Tọa độ cắt vạch tại $t = 2.5\text{ s}$ (đèn xanh), đến $t = 3.0\text{ s}$ đèn chuyển sang đỏ trong khi xe đang ở $y=600$.
  - *Kịch bản xe rung lắc sát vạch:* Tọa độ dao động tuần hoàn trong khoảng $y \in [490, 498]$ trước vạch dừng $y=500$, không có giao cắt đoạn thẳng hợp lệ.
  - *Kịch bản hai xe đi sát nhau:* Hai chuỗi tọa độ có cùng vận tốc và hướng đi nhưng có $x_1 = 200, x_2 = 260$, khoảng cách ngang độc lập.
- **`light_timelines.json`:** Định nghĩa các mốc thời gian chuyển màu đèn chuẩn xác.

---

## 3. Ma trận Phân bổ 24 Ca Kiểm thử Tiêu chuẩn (T01 – T24)

| Mã | Tên ca kiểm thử | Tầng thực thi | Fixture / Dữ liệu yêu cầu | Điều kiện PASS |
|---|---|---|---|---|
| **T01** | Cắt vạch đúng chiều khi đèn đỏ | Unit / Integration | Synthetic track + Light timeline | Sinh đúng 1 `EventRecord` loại `red_light_violation`; `crossing_timestamp` đúng sai số $<0.1\text{ s}$; clip bằng chứng được đánh dấu hợp lệ. |
| **T02** | Cắt vạch lúc đèn xanh sau đó chuyển đỏ | Unit Logic | Synthetic track (qua lúc xanh) | Số lượng sự kiện vượt đèn đỏ bằng `0`. |
| **T03** | Dừng sát vạch, box rung lắc | Unit Logic | Synthetic track (dao động trước vạch) | Số lượng sự kiện vượt đèn đỏ bằng `0`. |
| **T04** | Xuất hiện sau vạch hoặc đèn unknown | Unit Logic | Track bắt đầu sau vạch dừng | Số lượng sự kiện bằng `0`; ghi nhận log cảnh báo thiếu lịch sử quỹ đạo. |
| **T05** | Đứng yên hoặc lùi ngắn dưới ngưỡng | Unit Logic | Quỹ đạo lùi $<1.0\text{ m}$ trong làn một chiều | Số lượng sự kiện đi ngược chiều bằng `0`. |
| **T06** | Đi ngược chiều đủ điều kiện | Unit / Integration | Quỹ đạo ngược hướng $>3.0\text{ m}$, duy trì $>1.5\text{ s}$ | Sinh đúng 1 `EventRecord` loại `wrong_way`; có vector hướng và quãng đường di chuyển. |
| **T07** | Xe rẽ hợp lệ tại góc cho phép | Unit Logic | Quỹ đạo rẽ trong vùng rẽ quy định | Số lượng sự kiện đi ngược chiều bằng `0`. |
| **T08** | Mất dấu, đổi Track ID giữa chừng | Integration | Track 1 kết thúc, Track 2 xuất hiện cùng vị trí | Cả hai track được gán cùng 1 `passage_id`; chỉ tạo duy nhất 1 hồ sơ vi phạm. |
| **T09** | Hai xe đi sát nhau cùng vi phạm | Integration | Hai track song song cách nhau $<1.0\text{ m}$ | Tạo đúng 2 hồ sơ sự kiện độc lập với 2 `passage_id` khác nhau. |
| **T10** | Lái xe có mũ, người sau không mũ | Unit Logic | Synthetic person boxes gắn kèm xe máy | Tạo 1 sự kiện vi phạm không đội mũ cho hành khách; không báo vi phạm cho người lái. |
| **T11** | Người đi bộ gần xe máy | Unit Logic | Person box nằm ngoài vùng yên xe máy | Không liên kết người đi bộ vào xe máy; không sinh cảnh báo sai. |
| **T12** | Nhất quán thời gian nguồn khi đổi tốc độ | Integration | Video clip mẫu xử lý ở 1x FPS và 5x FPS | Mọi mốc thời gian `source_timestamp` của sự kiện giữa 2 lần chạy sai lệch $<1\text{ ms}$. |
| **T13** | Sát biên làn và chuyển làn hợp lệ | Unit Logic | Bounding box đè mép vạch làn phân cách | Không kích hoạt vi phạm sai làn nếu thời gian đè vạch $<2.0\text{ s}$ khi đang chuyển làn. |
| **T14** | Biển số mờ, ngoài định dạng chuẩn | Unit Logic | Ảnh biển số nhân tạo có nhiễu mờ | Trường `raw_text` giữ nguyên chuỗi OCR nhận được; cờ `format_valid = False`; không sinh lỗi ngoại lệ. |
| **T15** | Điểm hiệu chỉnh mặt đường suy biến | Unit Logic | 4 điểm tọa độ thẳng hàng trên ảnh | Hàm tính ma trận homography ném ngoại lệ `DegenerateGeometryError`; từ chối chuyển đổi mét. |
| **T16** | Kiểm tra hồi quy lượng tử hóa INT8 | Model Regression | 100 ảnh kiểm thử chuẩn + Checkpoint FP32 & INT8 | Điểm số mAP@50 giữa FP32 và INT8 không suy giảm quá $2.0\%$. |
| **T17** | Frame reference bị hết hạn trong buffer | Integration | Khung hình yêu cầu đã bị ghi đè trong RingBuffer | Trả về thông báo lỗi có cấu trúc `FRAME_BUFFER_EXPIRED`; không crash chương trình. |
| **T18** | Khung hình gửi lệch thứ tự thời gian | Integration | Đưa vào khung hình $seq=10$, sau đó $seq=8$ | Pipeline phát hiện khung hình đến muộn, ghi log cảnh báo và bỏ qua an toàn. |
| **T19** | Phục hồi kết nối RTSP và sinh epoch mới | Integration | Giả lập ngắt kết nối mạng 3 giây | Pipeline tự kết nối lại, tăng `stream_epoch` lên 1 đơn vị, reset bộ đệm theo dõi an toàn. |
| **T20** | Đồng bộ lớp phủ AI với video stream | Frontend / Contract | Timestamp metadata và timestamp khung hình hiển thị | Trình duyệt chỉ hiển thị bounding box khi timestamp lệch không quá $100\text{ ms}$. |
| **T21** | Tải cao đa luồng và áp lực bộ nhớ | Load Testing | Chạy 4 worker luồng liên tục trong 10 phút | Bộ nhớ RAM duy trì ổn định, không xuất hiện hiện tượng rò rỉ rác bộ nhớ (Memory Leak). |
| **T22** | Lỗi lưu trữ khi ghi clip bằng chứng | Fault Tolerance | Giả lập thư mục lưu trữ chỉ đọc (Read-only storage) | Trạng thái bằng chứng được đánh dấu `EVIDENCE_CREATION_FAILED`; sự kiện vi phạm vẫn được lưu an toàn vào DB. |
| **T23** | Kiểm tra phân quyền truy cập API | Security Integration | Gọi API duyệt vi phạm bằng token người xem thường | Máy chủ trả về HTTP status `403 Forbidden`. |
| **T24** | Chạy lặp lại nhiều run trên cùng video | Integration | Chạy 2 run phân tích liên tiếp trên cùng 1 video | Bảng thống kê lưu lượng tổng hợp phân tách đúng theo từng `run_id`, không cộng dồn hai lần. |

---

## 4. Quy tắc Định danh và Phân loại Kết quả Kiểm thử (Pass / Fail / Skip)

Khi chạy kiểm thử tự động bằng lệnh `pytest`:
- **PASS:** Tất cả các điều kiện khẳng định (assertions) đều thỏa mãn, không có lỗi ngoại lệ ngoài dự kiến.
- **FAIL:** Có ít nhất một điều kiện khẳng định không đạt hoặc phát sinh ngoại lệ không được kiểm soát. Lỗi này chặn quy trình đóng gói.
- **SKIP (Bỏ qua có lý do):** Chỉ được phép áp dụng khi môi trường thực thi thiếu phần cứng đặc thù (ví dụ: kiểm thử T16 yêu cầu GPU NVIDIA, khi chạy trên máy CPU-only sẽ được đánh dấu `@pytest.mark.skipif(not torch.cuda.is_available(), reason="Requires NVIDIA GPU")`).
> [!IMPORTANT]
> Tuyệt đối không được đánh đồng trạng thái `SKIP` với trạng thái `PASS`. Mọi ca kiểm thử bị bỏ qua phải được liệt kê rõ ràng trong báo cáo kiểm thử cùng nguyên nhân kỹ thuật.

