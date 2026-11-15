"""Giao diện rule tùy chọn; pipeline baseline chưa bật các rule vi phạm thử nghiệm."""

from abc import ABC, abstractmethod
from typing import List, Optional
from processing.contracts.track_record import TrackRecord
from processing.contracts.event_record import EventRecord


class BaseEventRule(ABC):
    """Lớp cơ sở cho các quy tắc phát hiện vi phạm giao thông"""

    @abstractmethod
    def evaluate(
        self,
        tracks: List[TrackRecord],
        current_frame_seq: int,
        current_source_ts: float,
        context: dict
    ) -> List[EventRecord]:
        """Đánh giá các track hiện tại và sinh danh sách EventRecord nghi vấn vi phạm mới"""
        pass

