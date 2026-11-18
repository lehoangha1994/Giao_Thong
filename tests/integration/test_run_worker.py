"""Kiểm thử service/worker bằng DB tạm và pipeline giả lập, không cần model AI."""

import json

import numpy as np
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from ai.tracking.iou_tracker import IoUTracker
from backend.db.models import Base, PassageCountRecord, ProcessingRun, RunManifest
from backend.services.run_service import enqueue_run
from backend.workers.run_worker import RunWorker
from configs.loader import load_app_config
from configs.schemas import CameraConfig
from processing.contracts import DetectionRecord, FrameRecord
from processing.passage.line_crossing import LineCrossingDetector
from processing.pipeline import ProcessingPipeline


@pytest.fixture
def run_setup(tmp_path):
    """Tạo DB và tệp đầu vào tạm; nội dung giả chỉ dùng kiểm tra hash/lifecycle."""
    engine = create_engine(f"sqlite:///{(tmp_path / 'test.db').as_posix()}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    source = tmp_path / "sample.mp4"
    source.write_bytes(b"synthetic source, not a real video")
    checkpoint = tmp_path / "model.pt"
    checkpoint.write_bytes(b"synthetic checkpoint")
    settings = load_app_config(env_file=tmp_path / "absent.env", overrides={
        "storage": {"root_dir": str(tmp_path / "storage"), "runs_dir": str(tmp_path / "runs")},
        "pipeline": {"model_path": str(checkpoint)},
    })
    camera = CameraConfig.model_validate({
        "camera_id": "TEST_CAMERA", "resolution": {"width": 100, "height": 100}, "fps": 25,
        "counting_lines": [{"id": "L1", "line_segment": {"p1": [0, 50], "p2": [100, 50]},
                            "direction_vector": [0, 1]}],
    })
    with sessions() as db:
        run_id = enqueue_run(db, source_path=source, app_config=settings, camera_config=camera).processing_run_id
    yield sessions, run_id, settings, source, camera
    engine.dispose()


def synthetic_pipeline(metadata):
    """Ba ảnh có xe đi qua vạch; thay detection thật để kiểm tra đường nối."""
    class Source:
        """Nguồn giả giữ đúng định danh và thời gian như video reader."""

        def open(self):
            """Công bố metadata phù hợp với cấu hình camera test."""
            return {"total_frames": 3, "fps": 25, "width": 100, "height": 100}

        def read_frames(self, stride=1):
            """Sinh ảnh đánh dấu index, mỗi ảnh ứng với một thời điểm nguồn."""
            for index in range(0, 3, stride):
                yield FrameRecord(run_id=metadata.run_id, camera_id=metadata.camera_id,
                                  frame_sequence=index, source_timestamp=index / 25,
                                  width=100, height=100), np.full((100, 100, 3), index, dtype=np.uint8)

        def close(self):
            """Nguồn giả không có tài nguyên native cần giải phóng."""

    class Detector:
        """Detection có IoU liên tục để giữ ID khi cắt vạch."""

        def detect(self, image):
            """Trả một ô tô, đáy bbox lần lượt ở y=45,55,65."""
            y = 45 + int(image[0, 0, 0]) * 10
            box = (30, y - 40, 60, y)
            return [DetectionRecord(class_id=1, class_name="car", confidence=0.9,
                                    bbox_xyxy=box, bbox_norm=tuple(value / 100 for value in box))]

    return ProcessingPipeline(Source(), Detector(), IoUTracker(), counting_lines=[
        LineCrossingDetector("L1", (0, 50), (100, 50)),
    ])


def test_worker_completes_and_persists_count_and_artifacts(run_setup):
    """Run đi hết vòng đời, chỉ đếm một lượt và lưu manifest/JSONL/tổng kết."""
    sessions, run_id, settings, _, _ = run_setup
    worker = RunWorker(sessions, synthetic_pipeline)
    assert worker.run_next() == run_id
    assert worker.run_next() is None
    assert worker.run_by_id(run_id) is False
    with sessions() as db:
        run = db.get(ProcessingRun, run_id)
        assert run.status == "completed"
        assert run.progress_percent == 100
        assert db.query(PassageCountRecord).one().total_count == 1
        snapshot = db.get(RunManifest, run_id).metadata_snapshot
        assert "database_url" not in snapshot["config_snapshot"]
        assert snapshot["checkpoint_sha256"]
    output = settings.storage.runs_dir / run_id
    lines = (output / "observations.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    # Quỹ đạo không được ghi lặp ở mỗi frame, chỉ giữ điểm hiện tại của track.
    last = json.loads(lines[-1])
    assert last["tracks"], "fixture phải có track để kiểm tra"
    assert all("trajectory" not in track for track in last["tracks"])
    assert all("representative_point" in track for track in last["tracks"])
    assert json.loads((output / "summary.json").read_text(encoding="utf-8"))["frames_processed"] == 3


def test_worker_marks_failure_without_persisting_partial_counts(run_setup):
    """Lỗi sau một frame phải thành failed, không để số đếm dở trong DB."""
    sessions, run_id, _, _, _ = run_setup

    def failing_factory(metadata):
        """Làm lỗi inference để kiểm tra transaction và cập nhật trạng thái."""
        pipeline = synthetic_pipeline(metadata)

        def fail(image):
            """Giả lập exception từ model inference."""
            raise RuntimeError("inference failed")

        pipeline.detector.detect = fail
        return pipeline

    RunWorker(sessions, failing_factory).run_next()
    with sessions() as db:
        run = db.get(ProcessingRun, run_id)
        assert run.status == "failed"
        assert "inference failed" in run.error_message
        assert db.query(PassageCountRecord).count() == 0


def test_worker_rejects_source_changed_after_enqueue(run_setup):
    """Hash ngăn việc chạy nhầm video khác với snapshot đã ghi."""
    sessions, run_id, _, source, _ = run_setup
    source.write_bytes(b"changed")
    RunWorker(sessions, synthetic_pipeline).run_next()
    with sessions() as db:
        run = db.get(ProcessingRun, run_id)
        assert run.status == "failed"
        assert "Video đã thay đổi" in run.error_message


def test_worker_fails_legacy_run_without_manifest(run_setup):
    """Run từ bộ khung cũ không được chạy bằng cấu hình hiện tại một cách ngầm định."""
    sessions, run_id, _, _, _ = run_setup
    with sessions() as db:
        db.delete(db.get(RunManifest, run_id))
        db.commit()
    RunWorker(sessions, synthetic_pipeline).run_next()
    with sessions() as db:
        assert db.get(ProcessingRun, run_id).status == "failed"


def test_worker_marks_failure_if_artifact_failure_also_occurs(run_setup, monkeypatch):
    """Ổ đĩa lỗi vẫn phải cho phép lưu trạng thái failed vào DB."""
    sessions, run_id, _, _, _ = run_setup

    def fail_write(*args, **kwargs):
        """Giả lập ổ đĩa từ chối ghi mọi artifact JSON."""
        raise OSError("disk unavailable")

    monkeypatch.setattr("backend.workers.run_worker.write_json_atomic", fail_write)
    RunWorker(sessions, synthetic_pipeline).run_next()
    with sessions() as db:
        assert db.get(ProcessingRun, run_id).status == "failed"


def test_interrupted_run_is_marked_failed_before_interrupt_propagates(run_setup):
    """Ctrl+C không được để run mắc ở processing khi dừng worker bình thường."""
    sessions, run_id, _, _, _ = run_setup

    def interrupted_factory(metadata):
        """Giả lập người dùng ngắt khi đang chuẩn bị model."""
        raise KeyboardInterrupt()

    with pytest.raises(KeyboardInterrupt):
        RunWorker(sessions, interrupted_factory).run_next()
    with sessions() as db:
        run = db.get(ProcessingRun, run_id)
        assert run.status == "failed"
        assert "Ctrl+C" in run.error_message
