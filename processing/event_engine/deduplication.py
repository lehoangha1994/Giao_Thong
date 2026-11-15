"""
Động cơ Chống Trùng lặp Sự kiện (Event Deduplication Engine - FR13, E04)
Lọc khóa sự kiện đã gặp trong RAM; nhận diện cùng lượt xe phải do caller cung cấp.
Cooldown hiện theo passage, chưa tách loại sự kiện. Pipeline baseline dùng khoảng
cooldown bằng 0 để chỉ lọc dedup_key và không làm mất loại sự kiện khác.
"""
from typing import Dict, Set, List
from processing.contracts.event_record import EventRecord


class EventDeduplicator:
    """Giữ trạng thái chống lặp trong một run/epoch; DB cần ràng buộc riêng."""

    def __init__(self):
        """Khởi tạo tập key và mốc thời gian, chưa khôi phục từ lưu trữ lâu dài."""
        # Lưu trữ các dedup_key đã từng được chấp thuận
        self._seen_dedup_keys: Set[str] = set()
        # Cooldown theo từng passage_id độc lập (không áp dụng cooldown toàn cục cho cả giao lộ)
        self._passage_last_event_ts: Dict[str, float] = {}

    def filter_events(self, incoming_events: List[EventRecord], min_interval_per_passage_sec: float = 5.0) -> List[EventRecord]:
        """
        Lọc bỏ các sự kiện trùng lặp.
        - Cùng dedup_key bị loại bỏ; cooldown hiện áp dụng mọi loại trên cùng passage.
        - T09: Hai xe khác nhau (khác passage_id) xảy ra sự kiện cùng thời điểm -> Cả 2 đều được chấp thuận!
        """
        accepted_events: List[EventRecord] = []

        for event in incoming_events:
            # 1. Kiểm tra dedup_key tuyệt đối
            if event.dedup_key in self._seen_dedup_keys:
                continue

            # 2. Kiểm tra cooldown theo từng passage_id riêng biệt (T09)
            last_ts = self._passage_last_event_ts.get(event.passage_id)
            if last_ts is not None and (event.confirmed_timestamp - last_ts) < min_interval_per_passage_sec:
                # Trùng lặp trên cùng 1 lượt xe
                continue

            self._seen_dedup_keys.add(event.dedup_key)
            self._passage_last_event_ts[event.passage_id] = event.confirmed_timestamp
            accepted_events.append(event)

        return accepted_events

