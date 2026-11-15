"""
Động cơ Phát hiện Sự kiện Nghi vấn Đi Ngược Chiều (Wrong Way Engine - FR09, E03)
Rule thử nghiệm dùng dịch chuyển đầu/cuối quỹ đạo, góc lệch và thời gian nguồn.
Caller phải chọn đúng ROI/hướng hợp lệ; chưa xét nhánh rẽ hoặc cửa sổ trượt.
Rule chưa được bật trong pipeline perception/counting mặc định.
"""
import uuid
import math
from typing import List, Dict, Optional, Tuple
from processing.event_engine.base_rule import BaseEventRule
from processing.contracts.track_record import TrackRecord
from processing.contracts.event_record import EventRecord, EventType, ReviewStatus, EvidenceStatus


def angle_between_vectors(v1: Tuple[float, float], v2: Tuple[float, float]) -> float:
    """Tính góc giữa hai véc-tơ theo độ [0.0, 180.0]"""
    dot = v1[0] * v2[0] + v1[1] * v2[1]
    mag1 = math.hypot(v1[0], v1[1])
    mag2 = math.hypot(v2[0], v2[1])
    if mag1 == 0 or mag2 == 0:
        return 0.0
    cos_angle = max(-1.0, min(1.0, dot / (mag1 * mag2)))
    return math.degrees(math.acos(cos_angle))


class WrongWayEngine(BaseEventRule):
    """Phân tích một hướng đường trong một run/epoch và giữ passage đã báo trong RAM."""

    def __init__(
        self,
        run_id: str,
        camera_id: str,
        stream_epoch: int,
        allowed_direction_vector: Tuple[float, float] = (0.0, -1.0), # Mặc định chiều lên trên
        min_displacement_pixels: float = 40.0,
        min_duration_seconds: float = 1.5,
        opposing_angle_threshold_deg: float = 135.0
    ):
        """Đặt hướng cho phép, ngưỡng pixel, giây và góc tính bằng độ."""
        self.run_id = run_id
        self.camera_id = camera_id
        self.stream_epoch = stream_epoch
        self.allowed_vector = allowed_direction_vector
        self.min_displacement = min_displacement_pixels
        self.min_duration = min_duration_seconds
        self.opposing_angle_threshold = opposing_angle_threshold_deg
        
        self.violated_passages: set = set()

    def evaluate(
        self,
        tracks: List[TrackRecord],
        current_frame_seq: int,
        current_source_ts: float,
        context: dict
    ) -> List[EventRecord]:
        """Trả sự kiện theo quỹ đạo; context hiện chưa lọc làn/ROI tự động."""
        generated_events: List[EventRecord] = []

        for track in tracks:
            passage_id = track.passage_id or f"PSG_{track.track_id}"
            if passage_id in self.violated_passages:
                continue

            # Cần lịch sử quỹ đạo kéo dài
            if len(track.trajectory) < 5:
                continue

            first_pt = track.trajectory[0].point
            curr_pt = track.trajectory[-1].point
            duration = track.trajectory[-1].source_timestamp - track.trajectory[0].source_timestamp

            # T05: Kiểm tra thời gian duy trì di chuyển
            if duration < self.min_duration:
                continue

            # Tính độ dịch chuyển tổng thể
            dx = curr_pt[0] - first_pt[0]
            dy = curr_pt[1] - first_pt[1]
            displacement = math.hypot(dx, dy)

            # T05: Đứng yên hoặc nhích lùi ngắn dưới ngưỡng -> Bỏ qua
            if displacement < self.min_displacement:
                continue

            move_vector = (dx, dy)
            angle = angle_between_vectors(move_vector, self.allowed_vector)

            # Góc dưới ngưỡng đối nghịch bị bỏ qua; đây chưa phải mô hình nhánh rẽ.
            if angle < self.opposing_angle_threshold:
                continue

            # T06: Thỏa mãn tất cả điều kiện đi ngược chiều duy trì
            self.violated_passages.add(passage_id)
            event_id = f"EVT_WRONG_{self.run_id}_{uuid.uuid4().hex[:8]}"
            dedup_key = f"{self.run_id}:{self.camera_id}:{self.stream_epoch}:{passage_id}:wrong_way:1"

            event = EventRecord(
                event_id=event_id,
                run_id=self.run_id,
                camera_id=self.camera_id,
                stream_epoch=self.stream_epoch,
                event_type=EventType.WRONG_WAY,
                passage_id=passage_id,
                track_id=track.track_id,
                vehicle_class=track.class_name,
                start_timestamp=track.trajectory[0].source_timestamp,
                crossing_timestamp=track.trajectory[len(track.trajectory) // 2].source_timestamp,
                confirmed_timestamp=current_source_ts,
                rule_evidence={
                    "rule_name": "wrong_way_vector_v1",
                    "displacement_pixels": round(displacement, 2),
                    "duration_seconds": round(duration, 2),
                    "opposing_angle_deg": round(angle, 2)
                },
                dedup_key=dedup_key,
                review_status=ReviewStatus.PENDING,
                evidence_status=EvidenceStatus.PENDING
            )
            generated_events.append(event)

        return generated_events

