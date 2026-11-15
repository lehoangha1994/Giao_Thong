"""Kiểm tra baseline IoU tôn trọng cấu hình mất dấu và giới hạn lịch sử."""

from ai.tracking.iou_tracker import IoUTracker
from processing.contracts import DetectionRecord


def detection():
    """Detection cố định giúp tách kiểm tra vòng đời khỏi độ chính xác detector."""
    return DetectionRecord(class_id=1, class_name="car", confidence=0.9,
                           bbox_xyxy=(10, 10, 30, 30), bbox_norm=(0.1, 0.1, 0.3, 0.3))


def test_configured_lost_buffer_is_used():
    """Ngưỡng mất dấu do caller chọn phải có tác dụng thực sự."""
    tracker = IoUTracker(max_lost_frames=1)
    tracker.update([detection()], 0, 0.0)
    assert tracker.update([], 1, 0.04)[0].state == "lost"
    assert tracker.update([], 2, 0.08) == []


def test_track_history_is_bounded():
    """Xe tồn tại lâu không làm lịch sử tăng vô hạn trong RAM."""
    tracker = IoUTracker(history_size=3)
    for index in range(10):
        tracks = tracker.update([detection()], index, index / 25)
    assert len(tracks[0].trajectory) == 3
    assert tracks[0].trajectory[0].frame_sequence == 7
