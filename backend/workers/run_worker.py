"""Worker offline: nhận run từ DB, gọi pipeline và lưu artifact theo từng run.

Chạy một lượt bằng ``python -m backend.workers.run_worker --once``. Worker
hiện hỗ trợ perception/counting; chưa tự bật rule vi phạm hoặc evidence.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import logging
from pathlib import Path
import time
from typing import Callable

from sqlalchemy.orm import Session

from backend.db.models import PassageCountRecord, ProcessingRun, RunManifest, TrafficEvent, utc_now
from backend.services.run_service import runtime_versions
from configs.loader import PROJECT_ROOT
from configs.schemas import AppConfig, CameraConfig
from processing.artifacts import code_fingerprint, sha256_file, write_json_atomic
from processing.contracts.run_record import FrameAnalysis, RunMetadata

logger = logging.getLogger(__name__)

# Trường bị loại khi ghi observations.jsonl để kích thước tăng tuyến tính theo frame.
OBSERVATION_EXCLUDE = {"tracks": {"__all__": {"trajectory"}}}


def build_pipeline(metadata: RunMetadata):
    """Dựng pipeline từ snapshot đã khóa; thư viện AI nặng chỉ nạp tại đây."""
    from ai.detection.yolo_detector import YOLODetector
    from ai.tracking.iou_tracker import IoUTracker
    from processing.passage.line_crossing import LineCrossingDetector
    from processing.pipeline import ProcessingPipeline
    from processing.source.video_file import VideoFileSource

    app = AppConfig.model_validate(metadata.config_snapshot)
    camera = CameraConfig.model_validate(metadata.camera_config_snapshot)

    class ConfiguredDetector(YOLODetector):
        """Áp dụng ngưỡng detection đã khóa trong snapshot của phiên chạy."""

        def detect(self, image, conf_threshold=None):
            """Dùng ngưỡng snapshot khi caller không chỉ định giá trị riêng."""
            threshold = app.pipeline.detection_conf_threshold if conf_threshold is None else conf_threshold
            return super().detect(image, conf_threshold=threshold)

    detector = ConfiguredDetector(model_version=f"sha256:{metadata.checkpoint_sha256}")
    detector.load_model(metadata.checkpoint_path, device=app.pipeline.default_device)
    tracker = IoUTracker(max_lost_frames=app.pipeline.tracking_lost_buffer)
    source = VideoFileSource(
        metadata.source_path, metadata.run_id, metadata.camera_id, metadata.stream_epoch
    )
    lines = []
    for item in camera.counting_lines:
        line = LineCrossingDetector(
            item.id, item.line_segment.p1, item.line_segment.p2, item.direction_vector
        )
        line.applied_classes = tuple(item.applied_classes)
        lines.append(line)
    return ProcessingPipeline(
        source, detector, tracker, counting_lines=lines, stride=app.pipeline.sampling_stride
    )


class RunWorker:
    """Một worker nhận từng run bằng cập nhật trạng thái có điều kiện trong DB."""

    def __init__(self, session_factory: Callable[[], Session], pipeline_factory=build_pipeline):
        """Cho phép inject pipeline giả để kiểm thử vòng đời mà không cần GPU."""
        self.session_factory = session_factory
        self.pipeline_factory = pipeline_factory

    def run_next(self) -> str | None:
        """Nhận tối đa một run queued; trả run_id hoặc None nếu hàng đợi trống."""
        with self.session_factory() as db:
            candidate = db.query(ProcessingRun).filter_by(status="queued").order_by(
                ProcessingRun.created_at, ProcessingRun.processing_run_id
            ).first()
            if candidate is None:
                return None
            run_id = candidate.processing_run_id
            # Hai worker có thể cùng nhìn thấy một ID, nhưng chỉ một worker claim được.
            claimed = db.query(ProcessingRun).filter_by(
                processing_run_id=run_id, status="queued"
            ).update({"status": "processing", "error_message": None}, synchronize_session=False)
            db.commit()
            if not claimed:
                return None
        self._execute(run_id)
        return run_id

    def _execute(self, run_id: str) -> None:
        """Ghi kết quả hoàn chỉnh trong transaction; lỗi chuyển run sang failed."""
        output_dir: Path | None = None
        try:
            with self.session_factory() as db:
                manifest = db.get(RunManifest, run_id)
                if manifest is None:
                    raise ValueError("Run thiếu manifest; hãy tạo run mới qua service hiện tại.")
                metadata = RunMetadata.model_validate(manifest.metadata_snapshot)
            self._verify_inputs(metadata)
            settings = AppConfig.model_validate(metadata.config_snapshot)
            camera = CameraConfig.model_validate(metadata.camera_config_snapshot)
            output_dir = settings.storage.runs_dir / run_id
            output_dir.mkdir(parents=True, exist_ok=True)
            write_json_atomic(output_dir / "manifest.json", metadata.model_dump(mode="json"))
            # Worker có thể dùng môi trường khác API: lưu phiên bản thực thi riêng.
            write_json_atomic(output_dir / "execution.json", {
                "runtime_versions": runtime_versions(),
                "code_fingerprint": code_fingerprint(PROJECT_ROOT),
                "started_at": datetime.now(timezone.utc).isoformat(),
            })
            pipeline = self.pipeline_factory(metadata)
            last_progress = -1
            pending_events = []

            def update_progress(percent: float) -> None:
                """Giới hạn ghi DB theo phần trăm; 100 chỉ dành cho transaction cuối."""
                nonlocal last_progress
                integer = min(99, max(0, int(percent)))
                if integer == last_progress:
                    return
                with self.session_factory() as db:
                    db.query(ProcessingRun).filter_by(processing_run_id=run_id).update(
                        {"progress_percent": float(integer)}
                    )
                    db.commit()
                last_progress = integer

            # File .partial giúp phân biệt phiên bị lỗi với artifact đã hoàn tất.
            partial_path = output_dir / "observations.jsonl.partial"
            with partial_path.open("w", encoding="utf-8") as observations:
                def save_frame(analysis: FrameAnalysis, image) -> None:
                    """Ghi từng frame để không gom toàn bộ video vào bộ nhớ."""
                    record = analysis.frame
                    if (record.width, record.height) != (camera.resolution.width, camera.resolution.height):
                        raise ValueError("Độ phân giải video khác cấu hình camera; cần hiệu chỉnh lại tọa độ.")
                    # Bỏ trajectory: mỗi track mang tới history_size điểm, ghi lặp
                    # ở mọi frame làm file tăng theo frames x tracks x history.
                    # Quỹ đạo vẫn dựng lại được từ representative_point theo frame.
                    observations.write(analysis.model_dump_json(exclude=OBSERVATION_EXCLUDE) + "\n")
                    pending_events.extend(analysis.events)

                result = pipeline.run(on_frame=save_frame, on_progress=update_progress)
            write_json_atomic(output_dir / "summary.json", result.model_dump(mode="json"))
            partial_path.replace(output_dir / "observations.jsonl")
            with self.session_factory() as db:
                # Lưu tổng đếm theo từng nhóm, bỏ trường total vì đã là số suy ra.
                for line_id, directions in result.counts.items():
                    for direction, classes in directions.items():
                        for vehicle_class, total in classes.items():
                            if vehicle_class != "total":
                                db.add(PassageCountRecord(
                                    processing_run_id=run_id, camera_id=metadata.camera_id,
                                    counting_line_id=line_id, direction=direction,
                                    vehicle_class=vehicle_class, total_count=total,
                                ))
                for event in pending_events:
                    data = event.model_dump(mode="json", exclude={"run_id", "track_id", "end_timestamp", "reviewed_at"})
                    db.add(TrafficEvent(processing_run_id=run_id, **data))
                run = db.get(ProcessingRun, run_id)
                run.status = "completed"
                run.progress_percent = 100.0
                run.completed_at = utc_now()
                db.commit()
        except (Exception, KeyboardInterrupt) as error:
            logger.exception("Phiên %s thất bại", run_id)
            error_message = str(error) or "Phiên xử lý bị ngắt bằng Ctrl+C."
            if output_dir is not None:
                try:
                    write_json_atomic(output_dir / "failure.json", {"error": error_message})
                except OSError:
                    # Ổ đĩa lỗi không được ngăn worker cập nhật trạng thái DB.
                    logger.exception("Không ghi được failure.json của %s", run_id)
            with self.session_factory() as db:
                run = db.get(ProcessingRun, run_id)
                run.status = "failed"
                run.error_message = error_message
                run.completed_at = utc_now()
                db.commit()
            if isinstance(error, KeyboardInterrupt):
                raise

    def run_by_id(self, run_id: str) -> bool:
        """Claim đúng một run queued cho CLI; không chạy lại run đã được nhận."""
        with self.session_factory() as db:
            claimed = db.query(ProcessingRun).filter_by(
                processing_run_id=run_id, status="queued"
            ).update({"status": "processing", "error_message": None}, synchronize_session=False)
            db.commit()
        if claimed:
            self._execute(run_id)
        return bool(claimed)

    @staticmethod
    def _verify_inputs(metadata: RunMetadata) -> None:
        """Từ chối đầu vào/mã đã đổi sau enqueue thay vì chạy sai snapshot."""
        if metadata.source_sha256 and sha256_file(metadata.source_path) != metadata.source_sha256:
            raise ValueError("Video đã thay đổi sau khi tạo run.")
        if metadata.checkpoint_sha256 and sha256_file(metadata.checkpoint_path) != metadata.checkpoint_sha256:
            raise ValueError("Checkpoint đã thay đổi sau khi tạo run.")
        if metadata.code_fingerprint and code_fingerprint(PROJECT_ROOT) != metadata.code_fingerprint:
            raise ValueError("Mã nguồn đã thay đổi sau khi tạo run; hãy tạo run mới.")


def main() -> None:
    """Điểm vào worker tuần tự; Ctrl+C kết thúc vòng chờ ở chế độ phát triển."""
    from backend.db.session import SessionLocal, init_db
    from scripts.console import configure_console

    configure_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Nhận tối đa một run rồi thoát.")
    parser.add_argument("--poll-seconds", type=float, default=1.0, help="Thời gian chờ giữa hai lần kiểm tra DB.")
    args = parser.parse_args()
    if args.poll_seconds <= 0:
        parser.error("--poll-seconds phải lớn hơn 0.")
    logging.basicConfig(level=logging.INFO)
    init_db()
    worker = RunWorker(SessionLocal)
    try:
        while True:
            run_id = worker.run_next()
            if args.once:
                break
            if run_id is None:
                time.sleep(args.poll_seconds)
    except KeyboardInterrupt:
        logger.info("Đã dừng worker.")


if __name__ == "__main__":
    main()
