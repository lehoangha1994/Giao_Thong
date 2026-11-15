"""Kiểm tra đường nối pipeline bằng adapter giả lập, không cần GPU hoặc checkpoint.

Các test đi qua nguồn, detector, tracker, đếm, rule và callback thật của pipeline.
Chúng kiểm chứng điều phối và cô lập trạng thái, không đo độ chính xác mô hình AI.
"""

from datetime import timezone

import numpy as np
import pytest

from ai.detection.base import BaseDetector
from ai.tracking.base import BaseTracker
from processing.contracts import (
    DetectionRecord,
    EventRecord,
    EventType,
    FrameRecord,
    RunMetadata,
    TrackRecord,
    TrajectoryPoint,
)
from processing.event_engine.base_rule import BaseEventRule
from processing.passage.line_crossing import LineCrossingDetector
from processing.pipeline import ProcessingPipeline


class MemorySource:
    """Nguồn nhỏ trong RAM để mô phỏng thứ tự, phạm vi và lỗi mở nguồn."""

    def __init__(self, positions=(2, 7, 2, 7), *, fail_open=False):
        """Mã hóa tọa độ y vào pixel đầu tiên để detector giả lập đọc lại."""
        self.records = []
        for seq, y in enumerate(positions):
            record = FrameRecord(
                run_id="run-1",
                camera_id="cam-1",
                stream_epoch=1,
                frame_sequence=seq,
                source_timestamp=seq / 10,
                width=12,
                height=12,
            )
            self.records.append((record, np.full((12, 12, 3), y, dtype=np.uint8)))
        self.closed = False
        self.fail_open = fail_open

    def open(self):
        """Trả metadata nguồn hoặc lỗi giả lập trước khi đọc frame."""
        if self.fail_open:
            raise OSError("không mở được nguồn")
        return {"total_frames": len(self.records), "fps": 10.0, "width": 12, "height": 12}

    def read_frames(self, stride=1):
        """Giữ số sequence gốc khi sampling, giống nguồn video thật."""
        yield from self.records[::stride]

    def close(self):
        """Ghi nhận tài nguyên đã được đóng để kiểm tra cả nhánh lỗi."""
        self.closed = True


class MemoryDetector(BaseDetector):
    """Detector xác định trước một đối tượng, chỉ để thử đường đi dữ liệu."""

    def __init__(self, class_name="motorcycle", *, fail=False):
        """Chọn lớp và khả năng gây lỗi suy luận trong test."""
        self.class_name = class_name
        self.fail = fail
        self.calls = 0

    def load_model(self, model_path, device="cpu"):
        """Adapter giả lập không nạp model; test không tải dữ liệu từ mạng."""

    def detect(self, image, conf_threshold=0.35):
        """Chuyển marker ảnh thành bbox pixel tương ứng."""
        self.calls += 1
        if self.fail:
            raise RuntimeError("lỗi detector")
        y = float(image[0, 0, 0])
        bbox = (3.0, y - 1.0, 5.0, y)
        return [
            DetectionRecord(
                class_id=0 if self.class_name == "motorcycle" else 4,
                class_name=self.class_name,
                confidence=0.9,
                bbox_xyxy=bbox,
                bbox_norm=tuple(value / 12 for value in bbox),
                model_version="synthetic-test-only",
            )
        ]


class MemoryTracker(BaseTracker):
    """Tracker một ID giữ trajectory để thử cắt vạch và reset giữa các run."""

    def __init__(self, *, lost=False):
        """Chuẩn bị lịch sử và bộ đếm reset, có thể trả track mất dấu."""
        self.history = []
        self.reset_calls = 0
        self.lost = lost

    def reset(self):
        """Xóa lịch sử khi pipeline bắt đầu phiên mới."""
        self.reset_calls += 1
        self.history.clear()

    def update(self, detections, frame_sequence, source_timestamp):
        """Đưa observation hiện tại vào một TrackRecord có thể kiểm tra."""
        det = detections[0]
        x1, _, x2, y2 = det.bbox_xyxy
        point = ((x1 + x2) / 2.0, y2)
        self.history.append(
            TrajectoryPoint(
                frame_sequence=frame_sequence,
                source_timestamp=source_timestamp,
                point=point,
                bbox_xyxy=det.bbox_xyxy,
            )
        )
        return [
            TrackRecord(
                track_id=1,
                class_id=det.class_id,
                class_name=det.class_name,
                current_bbox=det.bbox_xyxy,
                representative_point=point,
                confidence=det.confidence,
                state="lost" if self.lost else "active",
                frames_lost=1 if self.lost else 0,
                trajectory=list(self.history),
            )
        ]


class RepeatedRule(BaseEventRule):
    """Rule cố tình trả cùng event key để thử chống ghi lặp ở đường nối."""

    def __init__(self):
        """Giữ context đã nhận để xác minh provider thực sự được gọi."""
        self.contexts = []

    def evaluate(self, tracks, current_frame_seq, current_source_ts, context):
        """Phát sự kiện giả lập, không đại diện cho thuật toán phát hiện thật."""
        self.contexts.append(context)
        track = tracks[0]
        return [
            EventRecord(
                event_id=f"evt-{current_frame_seq}",
                run_id="run-1",
                camera_id="cam-1",
                event_type=EventType.WRONG_WAY,
                passage_id=track.passage_id,
                track_id=track.track_id,
                vehicle_class=track.class_name,
                start_timestamp=0,
                crossing_timestamp=0,
                confirmed_timestamp=current_source_ts,
                dedup_key="run-1:cam-1:1:passage-1:wrong_way:1",
            )
        ]


@pytest.fixture
def line():
    """Vạch ngang có hướng inbound từ y nhỏ sang y lớn."""
    return LineCrossingDetector("line-1", (1.0, 5.0), (10.0, 5.0), (0.0, 1.0))


def test_pipeline_counts_once_per_passage_line_direction_and_streams_results(line):
    """Đi qua lại cùng vạch không làm đếm lặp cùng passage/vạch/hướng."""
    source, detector, tracker = MemorySource(), MemoryDetector(), MemoryTracker()
    analyses, progress = [], []
    result = ProcessingPipeline(source, detector, tracker, counting_lines=[line]).run(
        on_frame=lambda analysis, image: analyses.append(analysis), on_progress=progress.append
    )

    assert result.frames_processed == detector.calls == len(analyses) == 4
    assert result.counts == {
        "line-1": {
            "inbound": {"motorcycle": 1, "total": 1},
            "outbound": {"motorcycle": 1, "total": 1},
        }
    }
    assert tracker.reset_calls == 1
    assert source.closed
    assert len({analysis.tracks[0].passage_id for analysis in analyses}) == 1
    assert analyses[0].frame.run_id == "run-1"
    assert progress[0] == 0.0 and progress[-1] == 100.0
    assert all(0.0 <= value <= 100.0 for value in progress)


def test_pipeline_sampling_keeps_original_sequence_and_source_time():
    """Sampling đi qua pipeline thật và giữ cặp sequence/timestamp từ nguồn."""
    analyses = []
    result = ProcessingPipeline(MemorySource(), MemoryDetector(), MemoryTracker(), stride=2).run(
        on_frame=lambda analysis, image: analyses.append(analysis)
    )
    assert result.frames_processed == 2
    assert [(a.frame.frame_sequence, a.frame.source_timestamp) for a in analyses] == [(0, 0), (2, 0.2)]


def test_pipeline_excludes_people_and_lost_tracks_from_counting(line):
    """Người đi bộ và track không có quan sát mới không làm tăng đếm xe."""
    people = ProcessingPipeline(
        MemorySource(), MemoryDetector("person"), MemoryTracker(), counting_lines=[line]
    ).run()
    lost = ProcessingPipeline(
        MemorySource(), MemoryDetector(), MemoryTracker(lost=True), counting_lines=[line]
    ).run()
    assert people.counts == lost.counts == {}


def test_pipeline_uses_context_and_filters_duplicate_event_keys():
    """Các rule nhận context và chỉ một event được chuyển tới callback cho mỗi key."""
    rule = RepeatedRule()
    analyses = []
    result = ProcessingPipeline(
        MemorySource(), MemoryDetector(), MemoryTracker(), rules=[rule],
        context_provider=lambda frame, image: {"traffic_light_state": "unknown"},
    ).run(on_frame=lambda analysis, image: analyses.append(analysis))
    assert result.events_generated == 1
    assert [len(analysis.events) for analysis in analyses] == [1, 0, 0, 0]
    assert rule.contexts == [{"traffic_light_state": "unknown"}] * 4


@pytest.mark.parametrize("field,value", [("run_id", "other-run"), ("camera_id", "other-cam"), ("stream_epoch", 2)])
def test_pipeline_rejects_mixed_identity_before_second_inference(field, value):
    """Một run/epoch không được tiếp tục sử dụng tracker và bộ đếm của phạm vi khác."""
    source, detector = MemorySource(), MemoryDetector()
    record, image = source.records[1]
    source.records[1] = (record.model_copy(update={field: value}), image)
    with pytest.raises(ValueError, match="run/camera/epoch"):
        ProcessingPipeline(source, detector, MemoryTracker()).run()
    assert detector.calls == 1
    assert source.closed


@pytest.mark.parametrize("field,value", [("frame_sequence", 0), ("source_timestamp", -0.1)])
def test_pipeline_rejects_repeated_sequence_or_backwards_time(field, value):
    """Frame lỗi thứ tự bị chặn trước khi tác động vào trạng thái thuật toán."""
    source, detector = MemorySource(), MemoryDetector()
    record, image = source.records[1]
    source.records[1] = (record.model_copy(update={field: value}), image)
    with pytest.raises(ValueError):
        ProcessingPipeline(source, detector, MemoryTracker()).run()
    assert detector.calls == 1
    assert source.closed


@pytest.mark.parametrize("failure", ["open", "detector", "callback"])
def test_pipeline_closes_source_and_propagates_failures(failure):
    """Worker phải nhận được lỗi thật thay vì một PipelineResult hoàn thành giả."""
    source = MemorySource(fail_open=failure == "open")
    detector = MemoryDetector(fail=failure == "detector")

    def fail_callback(analysis, image):
        """Mô phỏng lỗi ghi DB hoặc artifact sau suy luận."""
        raise OSError("lỗi callback lưu trữ")

    with pytest.raises((OSError, RuntimeError)):
        ProcessingPipeline(source, detector, MemoryTracker()).run(
            on_frame=fail_callback if failure == "callback" else None
        )
    assert source.closed


def test_pipeline_requires_new_instance_but_resets_shared_tracker():
    """Hai run dùng tracker chung vẫn reset, còn một instance không được chạy lại."""
    tracker = MemoryTracker()
    pipeline = ProcessingPipeline(MemorySource(), MemoryDetector(), tracker)
    pipeline.run()
    with pytest.raises(RuntimeError, match="instance mới"):
        pipeline.run()
    result = ProcessingPipeline(MemorySource((2,)), MemoryDetector(), tracker).run()
    assert result.frames_processed == 1
    assert tracker.reset_calls == 2
    assert len(tracker.history) == 1


def test_pipeline_rejects_empty_video_and_invalid_stride():
    """Nguồn rỗng không được đánh dấu hoàn tất; sampling cần bước nguyên dương."""
    source = MemorySource(())
    with pytest.raises(ValueError, match="không có khung hình"):
        ProcessingPipeline(source, MemoryDetector(), MemoryTracker()).run()
    assert source.closed
    for stride in (0, -1, 1.5, True):
        with pytest.raises(ValueError, match="stride"):
            ProcessingPipeline(MemorySource(), MemoryDetector(), MemoryTracker(), stride=stride)


def test_run_metadata_preserves_reproducibility_fields_with_utc_default():
    """Snapshot và hash được xuất JSON để worker lưu mà không phụ thuộc ORM."""
    metadata = RunMetadata(
        run_id="run-1", camera_id="cam-1", source_path="video.mp4",
        config_snapshot={"pipeline": {"sampling_stride": 2}},
        camera_config_snapshot={"version": 1}, checkpoint_sha256="a" * 64,
        code_fingerprint="b" * 64, source_sha256="c" * 64,
        runtime_versions={"python": "test-runtime"},
    )
    payload = metadata.model_dump(mode="json")
    assert metadata.created_at.tzinfo == timezone.utc
    assert payload["checkpoint_sha256"] == "a" * 64
    assert payload["config_snapshot"]["pipeline"]["sampling_stride"] == 2
    assert payload["pipeline_mode"] == "perception_counting"
