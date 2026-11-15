"""
Động cơ Phát hiện Sự kiện Nghi vấn Vượt Đèn Đỏ (Red Light Violation Engine - FR08, E03)
Rule thử nghiệm dựa trên cắt vạch khi đèn đỏ và chờ cửa sổ thời gian.
Chưa kiểm tra diễn biến sau cắt vạch hay timeout mất dấu; không bật mặc định trong
pipeline perception/counting cho tới khi hoàn thiện và đánh giá bằng video thật.
"""
import uuid
from typing import List, Dict, Optional, Tuple
from processing.event_engine.base_rule import BaseEventRule
from processing.contracts.track_record import TrackRecord
from processing.contracts.event_record import EventRecord, EventType, ReviewStatus, EvidenceStatus
from processing.passage.line_crossing import LineCrossingDetector


class RedLightEngine(BaseEventRule):
    """Giữ ứng viên và passage đã báo trong RAM cho một run/camera/epoch."""

    def __init__(
        self,
        run_id: str,
        camera_id: str,
        stream_epoch: int,
        stop_line: LineCrossingDetector,
        min_history_frames: int = 3,
        confirmation_window_sec: float = 1.0
    ):
        """Đặt vạch pixel, số quan sát tối thiểu và thời gian chờ theo giây nguồn."""
        self.run_id = run_id
        self.camera_id = camera_id
        self.stream_epoch = stream_epoch
        self.stop_line = stop_line
        self.min_history_frames = min_history_frames
        self.confirmation_window_sec = confirmation_window_sec

        # Theo dõi các sự kiện đang chờ xác nhận: Dict[passage_id, candidate_info]
        self.pending_candidates: Dict[str, dict] = {}
        # Ghi nhận các passage_id đã từng vi phạm để tránh trùng lặp
        self.violated_passages: set = set()

    def evaluate(
        self,
        tracks: List[TrackRecord],
        current_frame_seq: int,
        current_source_ts: float,
        context: dict
    ) -> List[EventRecord]:
        """
        context phải chứa 'traffic_light_state': trạng thái đèn tại thời điểm hiện tại ('red', 'yellow', 'green', 'unknown')
        """
        current_light_state = context.get("traffic_light_state", "unknown")
        generated_events: List[EventRecord] = []

        # 1. Quét qua các track hoạt động để phát hiện giao cắt vạch mới
        for track in tracks:
            passage_id = track.passage_id or f"PSG_{track.track_id}"
            if passage_id in self.violated_passages:
                continue

            # Cần tối thiểu 2 điểm quỹ đạo để kiểm tra bước di chuyển
            if len(track.trajectory) < 2:
                continue

            prev_pt = track.trajectory[-2].point
            curr_pt = track.trajectory[-1].point

            is_crossed, direction = self.stop_line.check_crossing(prev_pt, curr_pt)
            if is_crossed and direction == "inbound":
                crossing_ts = track.trajectory[-1].source_timestamp

                # T04: Kiểm tra lịch sử quan sát trước vạch
                if len(track.trajectory) < self.min_history_frames:
                    # Xuất hiện quá đột ngột ngay tại/sau vạch, thiếu căn cứ lịch sử -> Bỏ qua
                    continue

                # T04: Nếu trạng thái đèn là unknown -> Thiếu căn cứ kết luận
                if current_light_state == "unknown":
                    continue

                # T02: Trạng thái đèn TẠI THỜI ĐIỂM CẮT VẠCH phải là ĐỎ
                # Nếu lúc cắt vạch đèn đang Xanh (hoặc Vàng), sau đó mới chuyển Đỏ -> KHÔNG vi phạm
                if current_light_state != "red":
                    continue

                # Đủ điều kiện ban đầu: đưa vào danh sách ứng viên chờ xác nhận tiếp sau vạch
                if passage_id not in self.pending_candidates:
                    self.pending_candidates[passage_id] = {
                        "track_id": track.track_id,
                        "vehicle_class": track.class_name,
                        "start_ts": track.trajectory[0].source_timestamp,
                        "crossing_ts": crossing_ts,
                        "light_state_at_crossing": current_light_state,
                        "last_observed_pt": curr_pt
                    }

        # 2. Xử lý các ứng viên đang chờ xác nhận sau cửa sổ thời gian (Temporal Confirmation)
        confirmed_passages = []
        for passage_id, candidate in list(self.pending_candidates.items()):
            time_since_crossing = current_source_ts - candidate["crossing_ts"]

            if time_since_crossing >= self.confirmation_window_sec:
                # Tìm track hiện tại tương ứng
                current_track = next((t for t in tracks if (t.passage_id or f"PSG_{t.track_id}") == passage_id), None)
                
                # Giới hạn hiện tại: mới chờ đủ thời gian, chưa dùng current_track
                # để chứng minh xe tiếp tục qua vạch hoặc hủy khi xe mất dấu/lùi lại.
                confirmed_passages.append(passage_id)
                self.violated_passages.add(passage_id)

                event_id = f"EVT_RED_{self.run_id}_{uuid.uuid4().hex[:8]}"
                dedup_key = f"{self.run_id}:{self.camera_id}:{self.stream_epoch}:{passage_id}:red_light:1"

                event = EventRecord(
                    event_id=event_id,
                    run_id=self.run_id,
                    camera_id=self.camera_id,
                    stream_epoch=self.stream_epoch,
                    event_type=EventType.RED_LIGHT_VIOLATION,
                    passage_id=passage_id,
                    track_id=candidate["track_id"],
                    vehicle_class=candidate["vehicle_class"],
                    start_timestamp=candidate["start_ts"],
                    crossing_timestamp=candidate["crossing_ts"],
                    confirmed_timestamp=current_source_ts,
                    light_state_at_crossing=candidate["light_state_at_crossing"],
                    rule_evidence={
                        "rule_name": "red_light_temporal_v1",
                        "stop_line_id": self.stop_line.line_id,
                        "crossing_time": candidate["crossing_ts"],
                        "light_at_crossing": candidate["light_state_at_crossing"]
                    },
                    dedup_key=dedup_key,
                    review_status=ReviewStatus.PENDING,
                    evidence_status=EvidenceStatus.PENDING
                )
                generated_events.append(event)

        for p_id in confirmed_passages:
            self.pending_candidates.pop(p_id, None)

        return generated_events

