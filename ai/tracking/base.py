"""Giao diện tracker, dùng frame_sequence và timestamp nguồn để giữ quỹ đạo."""

from abc import ABC, abstractmethod
from typing import List
from processing.contracts.detection_record import DetectionRecord
from processing.contracts.track_record import TrackRecord


class BaseTracker(ABC):
    """Lớp trừu tượng cho các thuật toán theo dõi đa đối tượng (MOT)"""

    @abstractmethod
    def reset(self) -> None:
        """Khởi tạo lại trạng thái của tracker (áp dụng khi stream epoch mới)"""
        pass

    @abstractmethod
    def update(
        self,
        detections: List[DetectionRecord],
        frame_sequence: int,
        source_timestamp: float
    ) -> List[TrackRecord]:
        """Cập nhật trạng thái quỹ đạo từ danh sách detection của khung hình hiện tại"""
        pass

