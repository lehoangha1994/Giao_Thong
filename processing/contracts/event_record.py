"""
Đặc tả Hợp đồng Sự kiện Vi phạm Nghi vấn (EventRecord Contract)
Bao gồm quy tắc deduplication key bền vững và phân tách trạng thái kiểm duyệt độc lập.
"""
from typing import Optional, Dict, Any, List
from enum import Enum
from pydantic import BaseModel, Field


class EventType(str, Enum):
    """Các loại sự kiện dự kiến; có tên trong enum chưa có nghĩa đã triển khai."""

    RED_LIGHT_VIOLATION = "red_light_violation"
    WRONG_WAY = "wrong_way"
    LANE_VIOLATION = "lane_violation"
    NO_HELMET = "no_helmet"


class ReviewStatus(str, Enum):
    """Quyết định duyệt của con người, độc lập với quá trình tạo bằng chứng."""

    PENDING = "pending"
    APPROVED = "approved"
    DISMISSED = "dismissed"


class EvidenceStatus(str, Enum):
    """Trạng thái tác vụ tạo media; READY cần đi kèm kiểm tra file ở implementation."""

    PENDING = "pending"
    GENERATING = "generating"
    READY = "ready"
    FAILED = "failed"


class EventRecord(BaseModel):
    """Hồ sơ nghi vấn theo thời gian nguồn, chưa phải quyết định xử phạt."""

    event_id: str = Field(..., description="Định danh duy nhất của sự kiện")
    run_id: str = Field(..., description="Định danh phiên phân tích")
    camera_id: str = Field(..., description="Mã camera")
    stream_epoch: int = Field(default=1, description="Kỳ kết nối stream")
    event_type: EventType = Field(..., description="Loại sự kiện vi phạm nghi vấn")
    passage_id: str = Field(..., description="Mã lượt xe liên kết (Passage ID)")
    track_id: int = Field(..., description="Track ID tại thời điểm phát hiện")
    vehicle_class: str = Field(..., description="Loại phương tiện vi phạm")
    
    # Mốc thời gian nguồn (PTS)
    start_timestamp: float = Field(..., ge=0.0, description="Thời điểm bắt đầu quan sát hành vi")
    crossing_timestamp: float = Field(..., ge=0.0, description="Thời điểm cắt qua vạch hoặc kích hoạt điều kiện")
    confirmed_timestamp: float = Field(..., ge=0.0, description="Thời điểm xác nhận chắc chắn vi phạm sau thời gian chờ")
    end_timestamp: Optional[float] = Field(None, ge=0.0)
    
    # Bằng chứng ngữ cảnh
    light_state_at_crossing: Optional[str] = Field(None, description="Trạng thái đèn tín hiệu tại đúng mốc crossing_timestamp")
    rule_evidence: Dict[str, Any] = Field(default_factory=dict, description="Chi tiết số đo quy tắc: góc lệch, vận tốc, khoảng cách")
    
    # Chống trùng lặp bền vững (Idempotency / Dedup)
    dedup_key: str = Field(..., description="Khóa chống trùng: run_id:camera_id:epoch:passage_id:event_type:occurrence")
    
    # Trạng thái độc lập
    review_status: ReviewStatus = Field(default=ReviewStatus.PENDING)
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[str] = None
    rejection_reason: Optional[str] = None
    
    evidence_status: EvidenceStatus = Field(default=EvidenceStatus.PENDING)
    evidence_annotated_path: Optional[str] = None
    evidence_crop_path: Optional[str] = None
    evidence_clip_path: Optional[str] = None

