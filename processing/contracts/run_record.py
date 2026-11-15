"""Hợp đồng phiên chạy và kết quả pipeline, độc lập với HTTP và cơ sở dữ liệu.

Một run khóa cấu hình và model đã dùng để có thể giải thích, chạy lại kết quả.
Các bản ghi theo frame mang FrameRecord thay vì tự tạo một đồng hồ thời gian mới.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from .detection_record import DetectionRecord
from .event_record import EventRecord
from .frame_record import FrameRecord
from .track_record import TrackRecord


class RunStatus(str, Enum):
    """Vòng đời tối thiểu của tác vụ; worker chịu trách nhiệm chuyển trạng thái."""

    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RunMetadata(BaseModel):
    """Thông tin tái lập được lưu cùng run, không phụ thuộc vào ORM hoặc API."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    run_id: str = Field(..., min_length=1, description="Mã phiên phân tích duy nhất")
    camera_id: str = Field(..., min_length=1, description="Mã camera hoặc nguồn video")
    stream_epoch: int = Field(default=1, ge=1, description="Đoạn nguồn liên tục")
    source_path: str = Field(..., min_length=1, description="Nguồn thực tế đã xử lý")
    source_type: Literal["file", "rtsp"] = "file"
    pipeline_mode: Literal["perception_counting"] = "perception_counting"
    source_sha256: Optional[str] = Field(
        default=None, pattern=r"^[a-fA-F0-9]{64}$", description="Hash video gốc nếu là file"
    )
    # Lưu bản chụp giá trị đã giải quyết ưu tiên cấu hình, không chỉ tên file YAML.
    config_snapshot: Dict[str, Any] = Field(default_factory=dict)
    camera_config_snapshot: Dict[str, Any] = Field(default_factory=dict)
    checkpoint_path: Optional[str] = None
    checkpoint_sha256: Optional[str] = Field(default=None, pattern=r"^[a-fA-F0-9]{64}$")
    code_version: Optional[str] = Field(
        default=None, description="Commit hoặc mã phiên bản; để trống nếu chưa xác định"
    )
    code_fingerprint: Optional[str] = Field(
        default=None,
        description="Hash mã nguồn cục bộ, dùng cả khi Git chưa có commit hoặc có thay đổi",
    )
    runtime_versions: Dict[str, str] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class FrameAnalysis(BaseModel):
    """Kết quả của một frame; worker có thể ghi từng bản ghi mà không giữ cả video."""

    model_config = ConfigDict(extra="forbid")

    frame: FrameRecord
    detections: List[DetectionRecord] = Field(default_factory=list)
    tracks: List[TrackRecord] = Field(default_factory=list)
    events: List[EventRecord] = Field(default_factory=list)


class PipelineResult(BaseModel):
    """Tổng kết gọn của run; các frame và sự kiện chi tiết đi qua callback riêng."""

    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    frames_processed: int = Field(..., ge=0)
    source_metadata: Dict[str, Any] = Field(default_factory=dict)
    counts: Dict[str, Any] = Field(default_factory=dict)
    events_generated: int = Field(default=0, ge=0)
