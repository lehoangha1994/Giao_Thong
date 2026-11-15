# Tầng xử lý video

`pipeline.py` nối các adapter theo thứ tự: nguồn → detector → tracker → lượt xe và đếm → rule được cấu hình → callback kết quả. Pipeline không nhập FastAPI, SQLAlchemy hoặc ghi DB. Worker ở tầng backend nhận kết quả để lưu trữ và cập nhật vòng đời tác vụ.

## Quy ước dữ liệu

- Mỗi pipeline chỉ xử lý một `run_id`, `camera_id` và `stream_epoch`. Tạo instance mới khi bắt đầu phiên/epoch khác.
- `FrameRecord` mang thời gian nguồn theo giây và kích thước ảnh. `frame_sequence` phải tăng; timestamp không được chạy lùi.
- Tọa độ vạch và quỹ đạo là pixel ảnh gốc. Cấu hình camera phải khớp độ phân giải nguồn hoặc được chuyển đổi trước khi đưa vào pipeline.
- `FrameAnalysis` giữ `FrameRecord` cùng detections, tracks và events của frame. `PipelineResult` chỉ giữ tổng kết để tránh giữ toàn bộ video trong RAM.
- Track `lost` có thể được trả về trong kết quả theo dõi nhưng không kích hoạt đếm hoặc rule như một quan sát mới.

## Trách nhiệm và trạng thái hiện tại

Pipeline mặc định thực hiện perception và đếm qua vạch. Detector phải được nạp checkpoint trước khi chạy. Có thể truyền nguồn/detector/tracker giả lập để kiểm thử luồng điều phối mà không cần GPU.

`rules` mặc định rỗng. `context_provider(frame_record, image)` là điểm nối nhận diện trạng thái đèn hoặc ngữ cảnh khác khi triển khai nghiệp vụ. Pipeline chỉ loại sự kiện trùng `dedup_key`; việc xác nhận hành vi và cooldown phải được kiểm thử tại từng rule.

`on_frame(analysis, image)` là điểm nối lưu observation, tạo bằng chứng và ghi sự kiện. Callback chạy đồng bộ; lỗi được truyền cho worker, nguồn vẫn được đóng. Chỉ cấu hình callback này chưa chứng minh đã có chức năng bằng chứng hoặc luồng duyệt hoàn chỉnh.

`on_progress(percent)` nhận phần trăm trong khoảng 0–100. 100 chỉ được phát sau khi nguồn kết thúc và mọi callback frame đã hoàn tất. Worker quản lý `queued → processing → completed/failed` và lưu `RunMetadata`.

## Giới hạn cần giữ rõ

PassageManager hiện gắn passage theo track ID; chưa tự nối track sau đổi ID. Bộ đếm hiện giữ trạng thái trong RAM, nên bảo đảm sau restart cần được bổ sung tại tầng lưu trữ. Các rule vi phạm và evidence builder hiện có cần hoàn thiện, kiểm thử riêng trước khi bật trong pipeline thực tế.
