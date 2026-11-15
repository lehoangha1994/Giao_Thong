"""
Kiểm thử Đơn vị: Quy tắc Nghi vấn Đi Ngược Chiều (T05 – T07)
"""
import json
import pytest
from processing.event_engine.wrong_way_engine import WrongWayEngine
from processing.contracts.track_record import TrackRecord, TrajectoryPoint


@pytest.fixture
def fixtures_data():
    """Đọc quỹ đạo synthetic, chưa thay thế nhãn hoặc đánh giá trên video thật."""
    with open("tests/fixtures/synthetic_tracks.json", "r", encoding="utf-8") as f:
        return json.load(f)


def build_track(raw_track: dict) -> TrackRecord:
    """Đóng gói các điểm fixture thành track và một passage xác định trước."""
    trajectory = [
        TrajectoryPoint(
            frame_sequence=step["seq"],
            source_timestamp=step["ts"],
            point=tuple(step["point"]),
            bbox_xyxy=tuple(step["bbox"])
        )
        for step in raw_track["trajectory"]
    ]
    return TrackRecord(
        track_id=raw_track["track_id"],
        class_id=0 if raw_track["vehicle_class"] == "motorcycle" else 1,
        class_name=raw_track["vehicle_class"],
        current_bbox=trajectory[-1].bbox_xyxy,
        representative_point=trajectory[-1].point,
        confidence=0.9,
        trajectory=trajectory,
        passage_id=f"PSG_{raw_track['track_id']}"
    )


def test_t05_wrong_way_short(fixtures_data):
    """
    T05: Xe lùi ngắn hoặc đứng yên dưới ngưỡng khoảng cách/thời gian
    Kỳ vọng: KHÔNG tạo sự kiện đi ngược chiều!
    """
    engine = WrongWayEngine(
        run_id="run-t05",
        camera_id="cam-01",
        stream_epoch=1,
        allowed_direction_vector=(0.0, -1.0), # Chiều cho phép là hướng lên trên (dy âm)
        min_displacement_pixels=40.0,
        min_duration_seconds=1.5
    )

    track = build_track(fixtures_data["t05_wrong_way_short"])
    events = engine.evaluate(
        tracks=[track],
        current_frame_seq=20,
        current_source_ts=0.8,
        context={}
    )
    assert len(events) == 0


def test_t06_wrong_way_valid(fixtures_data):
    """
    T06: Xe di chuyển ngược chiều duy trì đủ khoảng cách (>40px) và thời gian (>1.5s)
    Kỳ vọng: Tạo đúng 1 sự kiện đi ngược chiều kèm số liệu góc và quãng đường.
    """
    engine = WrongWayEngine(
        run_id="run-t06",
        camera_id="cam-01",
        stream_epoch=1,
        allowed_direction_vector=(0.0, -1.0),
        min_displacement_pixels=40.0,
        min_duration_seconds=1.5,
        opposing_angle_threshold_deg=135.0
    )

    track = build_track(fixtures_data["t06_wrong_way_valid"])
    events = engine.evaluate(
        tracks=[track],
        current_frame_seq=70,
        current_source_ts=2.8,
        context={}
    )
    assert len(events) == 1
    event = events[0]
    assert event.event_type == "wrong_way"
    assert event.rule_evidence["displacement_pixels"] > 40.0


def test_t07_valid_turn(fixtures_data):
    """
    Fixture rẽ phải hiện không tạo sự kiện.
    Fixture chỉ có bốn điểm nên bị loại ở ngưỡng lịch sử, chưa thử logic góc rẽ.
    """
    engine = WrongWayEngine(
        run_id="run-t07",
        camera_id="cam-01",
        stream_epoch=1,
        allowed_direction_vector=(0.0, -1.0),
        opposing_angle_threshold_deg=135.0
    )

    track = build_track(fixtures_data["t07_valid_turn"])
    events = engine.evaluate(
        tracks=[track],
        current_frame_seq=40,
        current_source_ts=1.6,
        context={}
    )
    assert len(events) == 0

