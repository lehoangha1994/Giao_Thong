# Đánh giá chất lượng sự kiện

`events.py` là công cụ đánh giá độc lập với pipeline. Nó tính số TP/FP/FN,
Precision, Recall và F1 từ nhãn chuẩn và dự đoán, rồi trả danh sách các cặp
đã ghép để đối chiếu. Công cụ này chưa cung cấp số đo chất lượng trên video thật.

Mỗi đầu vào là mảng JSON. Một bản ghi có sáu trường bắt buộc:

```json
{
  "event_id": "truth-001",
  "source_id": "clip-001",
  "camera_id": "camera-01",
  "event_type": "red_light_violation",
  "passage_id": "annotated-vehicle-01",
  "crossing_timestamp": 12.4
}
```

`crossing_timestamp` là giây từ nguồn video, không phải thời gian hệ thống.
`source_id` phải ổn định qua các run. `event_id` phải duy nhất trong mỗi mảng;
nhãn và dự đoán có thể dùng các mã sự kiện khác nhau.

**Phải đối chiếu định danh trước khi đánh giá:** `passage_id` ở đây là mã
đối tượng chuẩn dùng chung giữa nhãn và dự đoán. Track ID hoặc passage ID do
pipeline tự sinh chưa mặc nhiên khớp với ID do người gán nhãn đặt. Cần xây dựng
và lưu bảng ánh xạ từ quan sát/quỹ đạo độc lập; không gán ID dựa vào việc biết
trước dự đoán có vi phạm đúng hay không. Nếu một dự đoán không đối chiếu được,
giữ ID riêng của nó để nó được tính FP, thay vì xóa khỏi đầu vào.

Hai sự kiện chỉ ghép khi cùng nguồn, camera, loại và đối tượng, với sai lệch
thời gian không vượt ngưỡng. Phép ghép một-một tối đa số cặp rồi tối thiểu tổng
sai lệch thời gian; thứ tự mảng đầu vào không làm thay đổi kết quả. Dự đoán dư
được tính FP; nhãn còn lại là FN. Mẫu số bằng 0 trả 0.0, kèm số lượng để tránh
hiểu nhầm trường hợp không có sự kiện là chất lượng đã được chứng minh.

Ví dụ chạy từ thư mục gốc dự án, với dữ liệu **giả lập** đã kèm:

```powershell
python -m scripts.evaluate_events --ground-truth evaluation/examples/synthetic_truth.json --predictions evaluation/examples/synthetic_predictions.json --tolerance-seconds 1 --output storage/experiments/synthetic-event-metrics.json
```

Thêm `--observation-hours` khi có tổng thời gian quan sát thực để tính FP/giờ.
Công cụ không tự suy ra thời lượng từ khoảng cách giữa các sự kiện. Kết quả
chưa bao gồm đo riêng tỷ lệ trùng, gộp nhầm, latency hoặc khoảng tin cậy; các
chỉ số đó cần nhãn/giao thức bổ sung và phải báo cả mẫu số.
