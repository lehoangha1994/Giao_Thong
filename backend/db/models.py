"""
Mô hình Cơ sở dữ liệu SQLAlchemy (Database ORM Models)
Ánh xạ processing_run_id thống nhất với run_id trong API và Hợp đồng.
"""
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


def utc_now() -> datetime:
    """Lưu UTC không timezone theo schema DB hiện có; timestamp nguồn là trường riêng."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class ProcessingRun(Base):
    """Bảng ghi nhận các phiên phân tích video (FR18)"""
    __tablename__ = "processing_runs"

    processing_run_id = Column(String(64), primary_key=True, index=True) # run_id
    camera_id = Column(String(64), nullable=False, index=True)
    source_type = Column(String(16), nullable=False) # file hoặc rtsp
    source_path = Column(String(512), nullable=False)
    status = Column(String(32), default="queued", index=True) # queued, processing, completed, failed
    progress_percent = Column(Float, default=0.0)
    config_id = Column(String(64), nullable=True)
    config_version = Column(Integer, default=1)
    created_at = Column(DateTime, default=utc_now)
    completed_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)

    events = relationship("TrafficEvent", back_populates="run", cascade="all, delete-orphan")


class TrafficEvent(Base):
    """Bảng ghi nhận các hồ sơ sự kiện nghi vấn vi phạm (FR08, FR09, FR13, FR15)"""
    __tablename__ = "traffic_events"

    event_id = Column(String(64), primary_key=True, index=True)
    processing_run_id = Column(String(64), ForeignKey("processing_runs.processing_run_id"), nullable=False, index=True)
    camera_id = Column(String(64), nullable=False, index=True)
    stream_epoch = Column(Integer, default=1)
    event_type = Column(String(32), nullable=False, index=True)
    passage_id = Column(String(64), nullable=False, index=True)
    vehicle_class = Column(String(32), nullable=False)
    
    start_timestamp = Column(Float, nullable=False)
    crossing_timestamp = Column(Float, nullable=False)
    confirmed_timestamp = Column(Float, nullable=False)
    light_state_at_crossing = Column(String(16), nullable=True)
    rule_evidence = Column(JSON, default=dict)
    
    # Khóa chống trùng lặp duy nhất
    dedup_key = Column(String(128), unique=True, nullable=False, index=True)
    
    # Trạng thái duyệt của con người (FR15)
    review_status = Column(String(32), default="pending", index=True) # pending, approved, dismissed
    reviewed_by = Column(String(64), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    rejection_reason = Column(Text, nullable=True)
    
    # Trạng thái bằng chứng (FR14)
    evidence_status = Column(String(32), default="pending") # pending, ready, failed
    evidence_annotated_path = Column(String(512), nullable=True)
    evidence_crop_path = Column(String(512), nullable=True)
    evidence_clip_path = Column(String(512), nullable=True)

    run = relationship("ProcessingRun", back_populates="events")


class PassageCountRecord(Base):
    """Bảng lưu trữ số đếm lưu lượng phương tiện bền vững (FR06)"""
    __tablename__ = "passage_counts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    processing_run_id = Column(String(64), ForeignKey("processing_runs.processing_run_id"), nullable=False, index=True)
    camera_id = Column(String(64), nullable=False)
    counting_line_id = Column(String(64), nullable=False)
    direction = Column(String(16), nullable=False)
    vehicle_class = Column(String(32), nullable=False)
    total_count = Column(Integer, default=0)


class RunManifest(Base):
    """Snapshot bất biến của đầu vào, cấu hình và mã cho một phiên xử lý.

    Dùng bảng riêng để bổ sung khả năng tái lập mà không đổi cột của bảng run
    đang có. Khi đổi schema về sau, phải dùng migration có phiên bản.
    """

    __tablename__ = "run_manifests"

    processing_run_id = Column(
        String(64), ForeignKey("processing_runs.processing_run_id"), primary_key=True
    )
    metadata_snapshot = Column(JSON, nullable=False)

