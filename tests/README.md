# Kiểm thử

Chạy python -m pytest từ gốc dự án sau khi cài requirements.txt. Các fixture và media nhỏ được tạo trong thư mục tạm, không cần tải checkpoint hoặc video giao thông từ mạng.

- unit/: contracts, quy tắc hình học/sự kiện kế thừa, cấu hình, IoU, ánh xạ nhãn và bộ đánh giá.
- integration/test_pipeline_flow.py: thứ tự xử lý, callback, phạm vi run/camera/epoch, sampling, đóng nguồn khi lỗi.
- integration/test_video_source.py: video CFR AVI tự tạo, metadata, thời gian nguồn qua stride và giải phóng capture.
- integration/test_run_worker.py: snapshot, DB, artifact, đếm, lỗi ổ đĩa, thay đầu vào và ngắt tác vụ.
- integration/test_api_runs.py: HTTP tạo/đọc run và manifest, giới hạn tính năng và health khi DB lỗi.
- integration/test_timestamp_invariance.py: test kế thừa chỉ kiểm tra công thức thời gian; không phải bằng chứng decoder/pipeline.

Test API cần FastAPI; codec video nếu không khả dụng được báo skip rõ. Khi review kết quả phải xem cả số pass/skip. Bộ test synthetic không chứng minh độ chính xác model trên video thực.

Các giới hạn T07/T08 trong test kế thừa được mô tả ngay trong docstring. Chưa có nghiệm thu đầy đủ T01–T24 hoặc báo cáo E01–E12 trên dữ liệu thực; cần bổ sung test khi tích hợp rule/evidence/RBAC.
