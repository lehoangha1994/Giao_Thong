"""
Đặc tả Hợp đồng Dữ liệu Phát hiện Đối tượng (DetectionRecord Contract)
"""
from typing import List, Tuple
from pydantic import BaseModel, Field


class DetectionRecord(BaseModel):
    """Một đối tượng trong ảnh gốc, chứa cả bbox pixel và bbox chuẩn hóa tương ứng."""

    class_id: int = Field(..., ge=0, description="Mã danh mục lớp đối tượng")
    class_name: str = Field(..., description="Tên lớp đối tượng (motorcycle, car, bus, truck, person)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Điểm tin cậy phát hiện")
    bbox_xyxy: Tuple[float, float, float, float] = Field(
        ..., description="Tọa độ hộp bao [x_min, y_min, x_max, y_max] theo pixel ảnh gốc"
    )
    bbox_norm: Tuple[float, float, float, float] = Field(
        ..., description="Tọa độ chuẩn hóa [x_min, y_min, x_max, y_max] trong khoảng [0.0, 1.0]"
    )
    model_version: str = Field(default="yolov8s_v1.0", description="Phiên bản mô hình phát hiện")


class DetectionBatch(BaseModel):
    """Nhóm detections gắn frame; pipeline dùng FrameAnalysis để giữ thêm epoch đầy đủ."""

    run_id: str
    camera_id: str
    frame_sequence: int
    source_timestamp: float
    detections: List[DetectionRecord] = Field(default_factory=list)

