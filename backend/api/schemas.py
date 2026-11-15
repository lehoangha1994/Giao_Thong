"""Hợp đồng API hiện có; tính năng dự kiến được ghi riêng trong tài liệu thiết kế."""
from typing import Optional, Dict, Any, Literal
from datetime import datetime
from pydantic import BaseModel, Field


class CreateRunRequest(BaseModel):
    """Yêu cầu chạy baseline offline; không mặc định bật tính năng chưa nối."""

    camera_id: str = Field(..., examples=["CAM_INTERSECTION_01"])
    source_type: str = Field(default="file", examples=["file"]) # file hoặc rtsp
    source_path: str = Field(..., examples=["storage/uploads/video_sample.mp4"])
    config_id: Optional[str] = Field(default="CFG_DEFAULT")
    camera_config_path: str = "configs/camera_templates/intersection_sample.yaml"
    model_path: Optional[str] = None
    model_name: Optional[str] = Field(default=None, pattern=r"^[A-Za-z0-9_-]+$")
    tracker_type: Literal["iou"] = "iou"
    sampling_stride: Optional[int] = Field(default=None, ge=1)
    enable_evidence: bool = Field(default=False, description="Chưa nối evidence vào worker mặc định")


class RunResponse(BaseModel):
    """Trạng thái tác vụ, đọc cùng một nguồn DB với worker."""
    run_id: str
    camera_id: str
    status: str
    progress_percent: float
    source_type: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class EventReviewRequest(BaseModel):
    """Quyết định duyệt thử nghiệm; xác thực người dùng nằm trong lộ trình sau."""
    decision: str = Field(..., examples=["approved"]) # approved hoặc dismissed
    reviewed_by: str = Field(..., examples=["officer_nguyen_van_a"])
    rejection_reason: Optional[str] = None
    notes: Optional[str] = None


class EventResponse(BaseModel):
    """Hồ sơ nghi vi phạm; trạng thái bằng chứng tách khỏi trạng thái duyệt."""
    event_id: str
    run_id: str
    camera_id: str
    event_type: str
    passage_id: str
    vehicle_class: str
    start_timestamp: float
    crossing_timestamp: float
    confirmed_timestamp: float
    light_state_at_crossing: Optional[str] = None
    rule_evidence: Dict[str, Any]
    review_status: str
    reviewed_by: Optional[str] = None
    evidence_status: str
    evidence_annotated_path: Optional[str] = None
    evidence_crop_path: Optional[str] = None
    evidence_clip_path: Optional[str] = None


class CountsResponse(BaseModel):
    """Số đếm của đúng một run, phân theo vạch, hướng và lớp xe."""
    run_id: str
    counts: Dict[str, Any]

