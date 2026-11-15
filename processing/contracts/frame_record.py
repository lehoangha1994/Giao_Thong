"""
Đặc tả Hợp đồng Dữ liệu Khung hình (FrameRecord Contract)
Tuân thủ chặt chẽ schema_version, run_id, camera_id, stream_epoch, frame_sequence, source_timestamp.
"""
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field


class FrameRecord(BaseModel):
    """Định danh frame và đồng hồ nguồn; metadata xử lý phụ không thay timestamp này."""

    schema_version: str = Field(default="1.0", description="Phiên bản schema của hợp đồng")
    run_id: str = Field(..., description="Định danh phiên phân tích (khớp với processing_run_id trong DB)")
    camera_id: str = Field(..., description="Mã định danh camera")
    stream_epoch: int = Field(default=1, description="Kỳ kết nối stream, tăng lên khi reconnect RTSP")
    frame_sequence: int = Field(..., ge=0, description="Số thứ tự khung hình tăng dần từ nguồn")
    source_timestamp: float = Field(..., ge=0.0, description="Mốc thời gian nguồn (PTS tính bằng giây)")
    time_base: str = Field(default="1/25", description="Phân số time_base của video nguồn")
    width: int = Field(..., gt=0, description="Chiều rộng khung hình (pixels)")
    height: int = Field(..., gt=0, description="Chiều cao khung hình (pixels)")
    frame_ref: Optional[str] = Field(None, description="Khóa tham chiếu khung hình trong bộ đệm hoặc lưu trữ tạm")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Siêu dữ liệu bổ trợ nếu có")

