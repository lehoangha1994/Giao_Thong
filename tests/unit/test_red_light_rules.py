"""
Kiểm thử Đơn vị: Quy tắc Nghi vấn Vượt Đèn Đỏ (T01 – T04)
Kiểm tra một số ca synthetic; chưa bao phủ mất dấu, lùi sau cắt vạch hoặc ảnh đèn thật.
"""
import json
import pytest
from processing.passage.line_crossing import LineCrossingDetector
from processing.event_engine.red_light_engine import RedLightEngine
from processing.contracts.track_record import TrackRecord, TrajectoryPoint


@pytest.fixture
def fixtures_data():
    """Đọc quỹ đạo gán trước để thử logic rule độc lập với detector/tracker."""
    with open("tests/fixtures/synthetic_tracks.json", "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def stop_line():
    """Tạo vạch pixel có hướng inbound từ trên xuống trong ảnh fixture."""
    # Vạch dừng ngang tại y=500, từ x=200 đến x=1000
    return LineCrossingDetector(
        line_id="STOP_LINE_TEST",
        p1=(200.0, 500.0),
        p2=(1000.0, 500.0),
        direction_vector=(0.0, 1.0)
    )


def build_track_from_fixture(raw_track: dict) -> TrackRecord:
    """Chuyển JSON fixture thành track; passage đã được helper gán sẵn."""
    trajectory = []
    for step in raw_track["trajectory"]:
        trajectory.append(
            TrajectoryPoint(
                frame_sequence=step["seq"],
                source_timestamp=step["ts"],
                point=tuple(step["point"]),
                bbox_xyxy=tuple(step["bbox"])
            )
        )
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


def test_t01_red_light_valid(fixtures_data, stop_line):
    """
    T01: Cắt vạch đúng chiều khi đèn đỏ, có đủ lịch sử quan sát trước vạch
    Kỳ vọng: Tạo đúng 1 sự kiện nghi vấn vượt đèn đỏ sau cửa sổ xác nhận.
    """
    engine = RedLightEngine(
        run_id="run-t01",
        camera_id="cam-01",
        stream_epoch=1,
        stop_line=stop_line,
        min_history_frames=3,
        confirmation_window_sec=1.0
    )

    track = build_track_from_fixture(fixtures_data["t01_red_light_valid"])
    
    # Bước 1: Khi xe vừa cắt qua vạch lúc t=2.6s (đèn đỏ)
    eval_tracks = [TrackRecord(**{**track.model_dump(), "trajectory": track.trajectory[:4]})]
    events_step1 = engine.evaluate(
        tracks=eval_tracks,
        current_frame_seq=65,
        current_source_ts=2.6,
        context={"traffic_light_state": "red"}
    )
    # Chưa tạo ngay vì cần cửa sổ xác nhận (confirmation window)
    assert len(events_step1) == 0

    # Bước 2: Sau 1.4 giây (t=4.0s > 2.6s + 1.0s)
    events_step2 = engine.evaluate(
        tracks=[track],
        current_frame_seq=100,
        current_source_ts=4.0,
        context={"traffic_light_state": "red"}
    )
    # Tạo đúng 1 sự kiện vi phạm
    assert len(events_step2) == 1
    event = events_step2[0]
    assert event.event_type == "red_light_violation"
    assert event.light_state_at_crossing == "red"
    assert event.crossing_timestamp == 2.6


def test_t02_green_then_red(fixtures_data, stop_line):
    """
    T02: Phản ví dụ xe cắt vạch lúc đèn XANH, sau đó đèn chuyển sang ĐỎ khi xe đang ở giữa ngã tư
    Kỳ vọng: KHÔNG tạo sự kiện vi phạm vượt đèn đỏ cho lần cắt vạch này!
    """
    engine = RedLightEngine(
        run_id="run-t02",
        camera_id="cam-01",
        stream_epoch=1,
        stop_line=stop_line
    )

    track = build_track_from_fixture(fixtures_data["t02_green_then_red"])

    # Tại mốc crossing (t=0.8s), đèn đang XANH
    engine.evaluate(
        tracks=[TrackRecord(**{**track.model_dump(), "trajectory": track.trajectory[:3]})],
        current_frame_seq=20,
        current_source_ts=0.8,
        context={"traffic_light_state": "green"}
    )

    # Sau đó tới t=2.0s, đèn chuyển sang ĐỎ
    events = engine.evaluate(
        tracks=[track],
        current_frame_seq=50,
        current_source_ts=2.0,
        context={"traffic_light_state": "red"}
    )

    # Số lượng sự kiện vượt đèn đỏ bắt buộc phải bằng 0!
    assert len(events) == 0


def test_t03_stopped_jitter(fixtures_data, stop_line):
    """
    T03: Phản ví dụ xe dừng hẳn sát vạch, bounding box rung lắc nhẹ
    Kỳ vọng: Không có giao cắt hợp lệ qua vạch -> KHÔNG tạo sự kiện!
    """
    engine = RedLightEngine(
        run_id="run-t03",
        camera_id="cam-01",
        stream_epoch=1,
        stop_line=stop_line
    )

    track = build_track_from_fixture(fixtures_data["t03_stopped_jitter"])
    events = engine.evaluate(
        tracks=[track],
        current_frame_seq=60,
        current_source_ts=2.4,
        context={"traffic_light_state": "red"}
    )
    assert len(events) == 0


def test_t04_appeared_after_line_or_unknown_light(fixtures_data, stop_line):
    """
    T04: Phản ví dụ xe xuất hiện đột ngột sau vạch dừng hoặc đèn tín hiệu unknown
    Kỳ vọng: Thiếu căn cứ lịch sử quan sát -> KHÔNG tạo sự kiện!
    """
    engine = RedLightEngine(
        run_id="run-t04",
        camera_id="cam-01",
        stream_epoch=1,
        stop_line=stop_line,
        min_history_frames=3
    )

    track = build_track_from_fixture(fixtures_data["t04_appeared_after_line"])
    events = engine.evaluate(
        tracks=[track],
        current_frame_seq=75,
        current_source_ts=3.0,
        context={"traffic_light_state": "red"}
    )
    assert len(events) == 0

