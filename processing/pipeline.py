"""Điều phối pipeline offline bằng các thành phần có thể thay thế và kiểm thử.

Luồng mặc định gồm đọc video, detection, tracking và đếm qua vạch. Rule vi phạm
chỉ chạy khi được truyền vào; tạo bằng chứng và lưu DB thuộc callback của worker.
Mỗi instance dành cho một run/epoch để tránh dùng lại trạng thái của rule cũ.
"""

from math import isfinite
from typing import Any, Callable, Dict, Iterable, Optional, Protocol, Sequence, Tuple

import numpy as np

from ai.detection.base import BaseDetector
from ai.tracking.base import BaseTracker
from processing.contracts import FrameAnalysis, FrameRecord, PipelineResult, TrackRecord
from processing.event_engine.base_rule import BaseEventRule
from processing.event_engine.deduplication import EventDeduplicator
from processing.passage.counter import PassageCounter
from processing.passage.line_crossing import LineCrossingDetector
from processing.passage.passage_manager import PassageManager


class VideoSource(Protocol):
    """Giao diện nguồn tối thiểu; nguồn thật và nguồn giả lập cùng dùng được."""

    def open(self) -> Dict[str, Any]:
        """Mở nguồn và trả metadata, ví dụ FPS, kích thước và tổng số frame."""
        ...

    def read_frames(self, stride: int = 1) -> Iterable[Tuple[FrameRecord, np.ndarray]]:
        """Sinh từng frame kèm định danh và thời gian nguồn, không nạp cả video."""
        ...

    def close(self) -> None:
        """Giải phóng nguồn, kể cả khi xử lý hoặc ghi kết quả thất bại."""
        ...


# Callback nhận dữ liệu từng frame; pipeline không biết SQLAlchemy hay FastAPI.
FrameCallback = Callable[[FrameAnalysis, np.ndarray], None]
ProgressCallback = Callable[[float], None]
ContextProvider = Callable[[FrameRecord, np.ndarray], Dict[str, Any]]
VEHICLE_CLASSES = frozenset({"motorcycle", "car", "bus", "truck"})


class ProcessingPipeline:
    """Nối các bước phân tích cho một nguồn, giữ thứ tự và cô lập trạng thái."""

    def __init__(
        self,
        source: VideoSource,
        detector: BaseDetector,
        tracker: BaseTracker,
        *,
        counting_lines: Sequence[LineCrossingDetector] = (),
        rules: Sequence[BaseEventRule] = (),
        stride: int = 1,
        context_provider: Optional[ContextProvider] = None,
    ):
        """Nhận các adapter đã cấu hình; model được nạp bởi nơi khởi tạo pipeline.

        Vạch dùng tọa độ pixel ảnh gốc. Có thể gắn ``applied_classes`` cho từng
        vạch; mặc định chỉ đếm bốn nhóm xe. Tiến độ callback dùng đơn vị phần trăm.
        """
        if isinstance(stride, bool) or not isinstance(stride, int) or stride < 1:
            raise ValueError("stride phải là số nguyên dương.")
        line_ids = [line.line_id for line in counting_lines]
        if len(line_ids) != len(set(line_ids)):
            raise ValueError("Mỗi vạch đếm phải có line_id duy nhất.")
        self.source = source
        self.detector = detector
        self.tracker = tracker
        self.counting_lines = tuple(counting_lines)
        self.rules = tuple(rules)
        self.stride = stride
        self.context_provider = context_provider
        self._has_run = False

    def run(
        self,
        on_frame: Optional[FrameCallback] = None,
        on_progress: Optional[ProgressCallback] = None,
    ) -> PipelineResult:
        """Chạy tuần tự; lỗi adapter/callback được chuyển cho worker quản lý run.

        Nguồn luôn được đóng. Frame lặp, đảo thứ tự hoặc khác run/camera/epoch bị
        từ chối trước khi tác động vào tracker hay số đếm. Chỉ tổng kết được giữ
        trong RAM; chi tiết từng frame được chuyển ngay qua ``on_frame``.
        """
        if self._has_run:
            raise RuntimeError("Mỗi ProcessingPipeline chỉ dùng cho một run; hãy tạo instance mới.")
        self._has_run = True
        frames_processed = 0
        events_generated = 0
        identity = None
        previous_frame = None
        passage_manager = None
        counter = None
        deduplicator = EventDeduplicator()

        try:
            # Reset tracker trước khi đọc nguồn để ID/quỹ đạo không lọt từ run cũ.
            self.tracker.reset()
            source_metadata = self.source.open()
            total_frames = source_metadata.get("total_frames", 0)
            if on_progress is not None:
                on_progress(0.0)

            for frame_record, image in self.source.read_frames(stride=self.stride):
                self._validate_frame(frame_record, image, identity, previous_frame)
                if identity is None:
                    identity = self._frame_identity(frame_record)
                    passage_manager = PassageManager(frame_record.run_id)
                    counter = PassageCounter(*identity)

                # Perception chỉ làm việc với ảnh; thời gian chuẩn vẫn từ FrameRecord.
                detections = self.detector.detect(image)
                tracks = self.tracker.update(
                    detections,
                    frame_sequence=frame_record.frame_sequence,
                    source_timestamp=frame_record.source_timestamp,
                )
                active_tracks = self._prepare_tracks(tracks, frame_record, passage_manager)
                self._count_crossings(active_tracks, counter)

                # Context có thể cung cấp trạng thái đèn; mặc định không chạy rule nào.
                context = (
                    self.context_provider(frame_record, image)
                    if self.context_provider is not None
                    else {}
                )
                candidates = []
                for rule in self.rules:
                    candidates.extend(
                        rule.evaluate(
                            tracks=active_tracks,
                            current_frame_seq=frame_record.frame_sequence,
                            current_source_ts=frame_record.source_timestamp,
                            context=context,
                        )
                    )
                for event in candidates:
                    if (event.run_id, event.camera_id, event.stream_epoch) != identity:
                        raise ValueError("Rule trả sự kiện thuộc run/camera/epoch khác nguồn.")
                # Chỉ loại trùng dedup_key ở tầng điều phối. Cooldown theo hành vi
                # thuộc rule để không làm mất loại sự kiện khác của cùng lượt xe.
                events = deduplicator.filter_events(candidates, min_interval_per_passage_sec=0.0)
                analysis = FrameAnalysis(
                    frame=frame_record,
                    detections=detections,
                    tracks=tracks,
                    events=events,
                )
                if on_frame is not None:
                    on_frame(analysis, image)

                frames_processed += 1
                events_generated += len(events)
                previous_frame = frame_record
                if on_progress is not None and total_frames:
                    # Giữ 100% cho lúc đã đọc hết nguồn và callback đã hoàn tất.
                    progress = min(99.0, 100.0 * (frame_record.frame_sequence + 1) / total_frames)
                    on_progress(progress)

            if frames_processed == 0:
                raise ValueError("Nguồn video không có khung hình đọc được.")
            if on_progress is not None:
                on_progress(100.0)
            return PipelineResult(
                frames_processed=frames_processed,
                source_metadata=source_metadata,
                counts=counter.get_summary(),
                events_generated=events_generated,
            )
        finally:
            self.source.close()

    @staticmethod
    def _frame_identity(record: FrameRecord) -> Tuple[str, str, int]:
        """Lấy phạm vi trạng thái; epoch mới phải dùng một pipeline mới."""
        return record.run_id, record.camera_id, record.stream_epoch

    def _validate_frame(self, record, image, identity, previous_frame) -> None:
        """Chặn sai phạm vi, thứ tự, thời gian hoặc kích thước ngay tại nguồn."""
        if identity is not None and self._frame_identity(record) != identity:
            raise ValueError("Không được trộn run/camera/epoch trong cùng pipeline.")
        if not isfinite(record.source_timestamp):
            raise ValueError("source_timestamp phải hữu hạn.")
        if previous_frame is not None:
            if record.frame_sequence <= previous_frame.frame_sequence:
                raise ValueError("frame_sequence phải tăng; nguồn có frame lặp hoặc đảo thứ tự.")
            if record.source_timestamp < previous_frame.source_timestamp:
                raise ValueError("source_timestamp không được chạy lùi trong cùng epoch.")
        if not isinstance(image, np.ndarray) or image.ndim < 2:
            raise ValueError("Ảnh đầu vào phải là mảng NumPy có chiều cao và chiều rộng.")
        if image.shape[:2] != (record.height, record.width):
            raise ValueError("Kích thước ảnh không khớp FrameRecord.")

    @staticmethod
    def _prepare_tracks(tracks, frame_record, passage_manager) -> list[TrackRecord]:
        """Gắn passage cho quan sát hiện tại; track lost không kích hoạt đếm/rule."""
        active_tracks = []
        for track in tracks:
            if track.state != "active" or track.frames_lost > 0:
                continue
            if track.trajectory:
                current = track.trajectory[-1]
                if (
                    current.frame_sequence != frame_record.frame_sequence
                    or current.source_timestamp != frame_record.source_timestamp
                ):
                    raise ValueError("Track active phải chứa quan sát của frame hiện tại.")
            if track.passage_id is None:
                track.passage_id = passage_manager.get_or_create_passage(
                    track_id=track.track_id,
                    vehicle_class=track.class_name,
                    current_point=track.representative_point,
                    source_timestamp=frame_record.source_timestamp,
                )
            active_tracks.append(track)
        return active_tracks

    def _count_crossings(self, tracks, counter) -> None:
        """Đếm cắt vạch hữu hạn: mỗi lượt xe tối đa một lần trên mỗi vạch."""
        for track in tracks:
            if len(track.trajectory) < 2:
                continue
            previous, current = track.trajectory[-2:]
            if previous.frame_sequence >= current.frame_sequence:
                raise ValueError("Hai quan sát cuối của track phải theo thứ tự thời gian.")
            for line in self.counting_lines:
                allowed_classes = getattr(line, "applied_classes", VEHICLE_CLASSES)
                if track.class_name not in allowed_classes:
                    continue
                crossed, direction = line.check_crossing(previous.point, current.point)
                if crossed and direction in {"inbound", "outbound"}:
                    counter.register_crossing(
                        passage_id=track.passage_id,
                        line_id=line.line_id,
                        direction=direction,
                        vehicle_class=track.class_name,
                    )
