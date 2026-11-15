"""
Đặc tả Hợp đồng Dữ liệu Theo dõi Đa Đối tượng (TrackRecord Contract)
"""
from typing import List, Tuple, Optional
from pydantic import BaseModel, Field


class TrajectoryPoint(BaseModel):
    """Quan sát theo thời gian nguồn; point/bbox dùng pixel, tốc độ nếu có dùng km/h."""

    frame_sequence: int
    source_timestamp: float
    point: Tuple[float, float] = Field(..., description="Tọa độ điểm đáy mặt đường (x_bottom, y_bottom)")
    bbox_xyxy: Tuple[float, float, float, float]
    speed_estimated_kmh: Optional[float] = None


class TrackRecord(BaseModel):
    """Trạng thái theo dõi trong một phiên; ID chỉ duy nhất trong phạm vi run/epoch."""

    track_id: int = Field(..., description="Định danh theo dõi trong phiên")
    class_id: int
    class_name: str
    current_bbox: Tuple[float, float, float, float]
    representative_point: Tuple[float, float] = Field(
        ..., description="Điểm đại diện mặt đường: chính giữa đáy hộp bao (cx, y_max)"
    )
    confidence: float
    state: str = Field(default="active", description="Trạng thái track: active, lost, finished")
    frames_lost: int = Field(default=0, ge=0)
    trajectory: List[TrajectoryPoint] = Field(default_factory=list, description="Lịch sử các điểm quỹ đạo")
    passage_id: Optional[str] = Field(None, description="Mã liên kết lượt xe qua giao lộ")

