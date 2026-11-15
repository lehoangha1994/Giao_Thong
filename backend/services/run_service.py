"""Tạo run và khóa đầu vào để worker không đọc nhầm cấu hình đã thay đổi."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import platform
from uuid import uuid4

from sqlalchemy.orm import Session

from backend.db.models import ProcessingRun, RunManifest
from configs.loader import PROJECT_ROOT
from configs.schemas import AppConfig, CameraConfig
from processing.artifacts import code_fingerprint, git_revision, sha256_file
from processing.contracts.run_record import RunMetadata


def runtime_versions() -> dict[str, str]:
    """Ghi phiên bản cài thực tế thay vì suy đoán từ requirements.txt."""
    result = {"python": platform.python_version()}
    for package in ("numpy", "opencv-python", "pydantic", "torch", "ultralytics", "SQLAlchemy"):
        try:
            result[package] = version(package)
        except PackageNotFoundError:
            result[package] = "not-installed"
    return result


def enqueue_run(
    db: Session,
    *,
    source_path: str | Path,
    app_config: AppConfig,
    camera_config: CameraConfig,
    config_id: str | None = None,
) -> ProcessingRun:
    """Kiểm tra tệp offline, lưu snapshot và đưa một phiên mới vào hàng đợi DB.

    Chỉ dựng luồng perception/counting. Các rule vi phạm và evidence được nối
    trong giai đoạn sau, khi đã bổ sung kiểm thử nghiệp vụ tương ứng.
    """
    source = Path(source_path).expanduser()
    if not source.is_absolute():
        source = PROJECT_ROOT / source
    source = source.resolve()
    checkpoint = Path(app_config.pipeline.model_path).resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Không tìm thấy video: {source}")
    if not checkpoint.is_file():
        raise FileNotFoundError(f"Không tìm thấy checkpoint: {checkpoint}")

    run_id = f"RUN_{uuid4().hex}"
    # Snapshot không chứa URL DB hay bí mật; đây là thông tin cần cho phân tích.
    snapshot = app_config.model_dump(mode="json", exclude={"database_url"})
    metadata = RunMetadata(
        run_id=run_id,
        camera_id=camera_config.camera_id,
        source_path=str(source),
        config_snapshot=snapshot,
        camera_config_snapshot=camera_config.model_dump(mode="json"),
        checkpoint_path=str(checkpoint),
        checkpoint_sha256=sha256_file(checkpoint),
        source_sha256=sha256_file(source),
        code_version=git_revision(PROJECT_ROOT),
        code_fingerprint=code_fingerprint(PROJECT_ROOT),
        runtime_versions=runtime_versions(),
    )
    run = ProcessingRun(
        processing_run_id=run_id,
        camera_id=camera_config.camera_id,
        source_type="file",
        source_path=str(source),
        status="queued",
        progress_percent=0.0,
        config_id=config_id,
        config_version=camera_config.version,
    )
    try:
        db.add(run)
        db.flush()
        db.add(RunManifest(
            processing_run_id=run_id,
            metadata_snapshot=metadata.model_dump(mode="json"),
        ))
        db.commit()
        db.refresh(run)
    except Exception:
        db.rollback()
        raise
    return run
