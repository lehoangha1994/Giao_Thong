"""
Kiểm thử Đơn vị: Cơ chế Chống Trùng lặp Sự kiện (T08, T09)
"""
import pytest
from processing.event_engine.deduplication import EventDeduplicator
from processing.contracts.event_record import EventRecord, EventType


def create_mock_event(event_id: str, passage_id: str, ts: float) -> EventRecord:
    """Tạo hồ sơ đã gán passage; helper này không mô phỏng thuật toán đổi track ID."""
    return EventRecord(
        event_id=event_id,
        run_id="run-dedup",
        camera_id="cam-01",
        stream_epoch=1,
        event_type=EventType.RED_LIGHT_VIOLATION,
        passage_id=passage_id,
        track_id=1,
        vehicle_class="motorcycle",
        start_timestamp=ts - 1.0,
        crossing_timestamp=ts - 0.5,
        confirmed_timestamp=ts,
        dedup_key=f"run-dedup:cam-01:1:{passage_id}:red_light:1"
    )


def test_t08_id_switch_deduplication():
    """
    Kiểm tra phần lọc T08 với hai event được gán sẵn cùng passage/dedup_key.
    Test chưa gọi PassageManager và chưa chứng minh tự liên kết track sau mất dấu.
    """
    deduplicator = EventDeduplicator()

    # Sự kiện đầu tiên của passage PSG_001
    evt1 = create_mock_event("EVT_01", "PSG_001", 10.0)
    accepted_1 = deduplicator.filter_events([evt1])
    assert len(accepted_1) == 1

    # Sự kiện lặp cùng passage PSG_001; helper hiện vẫn dùng cùng track ID.
    evt2 = create_mock_event("EVT_02", "PSG_001", 10.5)
    accepted_2 = deduplicator.filter_events([evt2])
    # Bị triệt tiêu hoàn toàn!
    assert len(accepted_2) == 0


def test_t09_two_adjacent_vehicles_not_merged():
    """
    T09: Hai phương tiện đi sát nhau (2 passage_id khác nhau) cùng vi phạm gần như đồng thời
    Kỳ vọng: Không bị gộp bởi cooldown chung -> CẢ HAI đều được tạo hồ sơ sự kiện độc lập!
    """
    deduplicator = EventDeduplicator()

    # Xe A vi phạm tại t=10.0s
    evt_A = create_mock_event("EVT_A", "PSG_VEHICLE_A", 10.0)
    # Xe B vi phạm song song tại t=10.1s
    evt_B = create_mock_event("EVT_B", "PSG_VEHICLE_B", 10.1)

    accepted = deduplicator.filter_events([evt_A, evt_B], min_interval_per_passage_sec=5.0)

    # Cả 2 xe đều được tạo hồ sơ vi phạm riêng biệt!
    assert len(accepted) == 2
    assert {e.passage_id for e in accepted} == {"PSG_VEHICLE_A", "PSG_VEHICLE_B"}

