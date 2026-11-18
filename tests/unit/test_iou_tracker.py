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


def _det(class_name, class_id, bbox=(10, 10, 30, 30), confidence=0.9):
    """Detection tùy lớp/vị trí để mô phỏng detector đổi nhãn trên cùng một xe."""
    x1, y1, x2, y2 = bbox
    return DetectionRecord(class_id=class_id, class_name=class_name, confidence=confidence,
                           bbox_xyxy=bbox, bbox_norm=(x1 / 100, y1 / 100, x2 / 100, y2 / 100))


def test_vehicle_label_flicker_keeps_same_track_id():
    """car <-> truck trên cùng hộp bao không được sinh track mới (gây đếm trùng)."""
    tracker = IoUTracker()
    labels = [("car", 1), ("truck", 3), ("car", 1), ("truck", 3), ("car", 1)]
    for index, (name, class_id) in enumerate(labels):
        tracks = tracker.update([_det(name, class_id)], index, index / 25)
    assert len(tracks) == 1
    assert tracks[0].track_id == 1
    # Đa số phiếu là car nên nhãn của track ổn định là car.
    assert (tracks[0].class_name, tracks[0].class_id) == ("car", 1)


def test_track_label_follows_majority_vote():
    """Khi lớp mới chiếm đa số, nhãn track chuyển theo nhưng ID giữ nguyên."""
    tracker = IoUTracker()
    tracker.update([_det("car", 1)], 0, 0.0)
    for index in range(1, 4):
        tracks = tracker.update([_det("truck", 3)], index, index / 25)
    assert tracks[0].track_id == 1
    assert tracks[0].class_name == "truck"


def test_person_is_not_merged_into_vehicle_track():
    """Người đi bộ chồng lên xe vẫn là đối tượng riêng."""
    tracker = IoUTracker()
    tracker.update([_det("car", 1)], 0, 0.0)
    tracks = tracker.update([_det("person", 4)], 1, 0.04)
    by_class = {track.class_name: track for track in tracks}
    assert by_class["car"].state == "lost"
    assert by_class["person"].track_id == 2


def test_confidence_thresholds_are_configurable():
    """Ngưỡng tạo track không còn cố định 0.5."""
    weak = _det("car", 1, confidence=0.4)
    assert IoUTracker().update([weak], 0, 0.0) == []
    tracks = IoUTracker(high_conf_threshold=0.3, low_conf_threshold=0.1).update([weak], 0, 0.0)
    assert len(tracks) == 1


def test_invalid_confidence_thresholds_are_rejected():
    """low_conf_threshold không được lớn hơn high_conf_threshold."""
    import pytest

    with pytest.raises(ValueError):
        IoUTracker(high_conf_threshold=0.2, low_conf_threshold=0.5)
