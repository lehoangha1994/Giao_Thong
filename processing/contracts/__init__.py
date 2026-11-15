"""Điểm nhập các hợp đồng dữ liệu dùng chung giữa AI, pipeline và backend."""

from .frame_record import FrameRecord
from .detection_record import DetectionRecord, DetectionBatch
from .track_record import TrackRecord, TrajectoryPoint
from .event_record import EventRecord, EventType, ReviewStatus, EvidenceStatus
from .run_record import FrameAnalysis, PipelineResult, RunMetadata, RunStatus

__all__ = [
    "FrameRecord",
    "DetectionRecord",
    "DetectionBatch",
    "TrackRecord",
    "TrajectoryPoint",
    "EventRecord",
    "EventType",
    "ReviewStatus",
    "EvidenceStatus",
    "FrameAnalysis",
    "PipelineResult",
    "RunMetadata",
    "RunStatus",
]

