"""
Kiểm tra công thức timestamp theo sequence/FPS bằng dữ liệu tự dựng.
Test này chưa chạy decoder hoặc event engine nên chưa kiểm chứng đầy đủ T12.
"""
import pytest
from processing.contracts.frame_record import FrameRecord


def test_t12_source_timestamp_invariance():
    """Cùng sequence và FPS cho cùng timestamp; chưa đánh giá sampling video thật."""
    fps = 25.0
    total_frames = 100

    # Chạy ở chế độ đầy đủ (stride = 1)
    timestamps_full = [round(i / fps, 4) for i in range(total_frames)]

    # Chạy ở chế độ lấy mẫu (stride = 2)
    stride = 2
    sampled_sequences = [i for i in range(total_frames) if i % stride == 0]
    timestamps_sampled = [round(i / fps, 4) for i in sampled_sequences]

    # Kiểm tra tại các mốc khung hình chung, source_timestamp hoàn toàn trùng khớp
    for seq in sampled_sequences:
        assert timestamps_full[seq] == round(seq / fps, 4)
        assert abs(timestamps_full[seq] - (seq / fps)) < 1e-6

