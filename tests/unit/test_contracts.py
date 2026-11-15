"""
Kiểm thử Đơn vị: Hợp đồng Dữ liệu Chuẩn (Contracts Unit Tests)
"""
import pytest
from processing.contracts.frame_record import FrameRecord
from processing.contracts.detection_record import DetectionRecord, DetectionBatch
from processing.contracts.track_record import TrackRecord, TrajectoryPoint
from processing.contracts.event_record import EventRecord, EventType, ReviewStatus, EvidenceStatus


def test_frame_record_valid():
    """Bản ghi frame hợp lệ giữ đúng định danh, sequence và độ phân giải."""
    record = FrameRecord(
        schema_version="1.0",
        run_id="run-001",
        camera_id="cam-01",
        stream_epoch=1,
        frame_sequence=120,
        source_timestamp=4.80,
        time_base="1/25",
        width=1920,
        height=1080
    )
    assert record.run_id == "run-001"
    assert record.frame_sequence == 120
    assert record.width == 1920


def test_frame_record_invalid_dimensions():
    """Kích thước ảnh không dương phải bị schema từ chối."""
    with pytest.raises(Exception):
        # Cả chiều rộng width và chiều cao height phải lớn hơn 0.
        FrameRecord(
            run_id="run-001",
            camera_id="cam-01",
            frame_sequence=1,
            source_timestamp=0.04,
            width=0,
            height=-10
        )


def test_detection_record_valid():
    """Schema chấp nhận detection có lớp, bbox và confidence hợp lệ."""
    det = DetectionRecord(
        class_id=0,
        class_name="motorcycle",
        confidence=0.88,
        bbox_xyxy=(100.0, 200.0, 150.0, 300.0),
        bbox_norm=(0.1, 0.2, 0.15, 0.3)
    )
    assert det.class_name == "motorcycle"
    assert 0.0 <= det.confidence <= 1.0


def test_event_record_dedup_key():
    """Sự kiện mới có trạng thái chờ duyệt/bằng chứng và giữ khóa chống trùng."""
    event = EventRecord(
        event_id="evt-100",
        run_id="run-001",
        camera_id="cam-01",
        stream_epoch=1,
        event_type=EventType.RED_LIGHT_VIOLATION,
        passage_id="psg-01",
        track_id=10,
        vehicle_class="car",
        start_timestamp=2.0,
        crossing_timestamp=2.5,
        confirmed_timestamp=3.5,
        light_state_at_crossing="red",
        dedup_key="run-001:cam-01:1:psg-01:red_light:1"
    )
    assert event.review_status == ReviewStatus.PENDING
    assert event.evidence_status == EvidenceStatus.PENDING
    assert "red_light" in event.dedup_key

