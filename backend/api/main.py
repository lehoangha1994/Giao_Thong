"""
FastAPI Server Entrypoint (Backend Service)
Triển khai các điểm cuối REST API phục vụ quản lý phiên phân tích, tra cứu vi phạm và phê duyệt bằng chứng.
"""
from contextlib import asynccontextmanager
from typing import List, Optional
from datetime import datetime, timezone
from fastapi import FastAPI, Depends, HTTPException, Header, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.db.session import init_db, get_db
from backend.db.models import ProcessingRun, TrafficEvent, PassageCountRecord, RunManifest, utc_now
from backend.services.run_service import enqueue_run
from configs.loader import load_app_config, load_camera_config
from backend.api.schemas import (
    CreateRunRequest,
    RunResponse,
    EventResponse,
    EventReviewRequest,
    CountsResponse
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Khởi tạo các bảng còn thiếu khi bật API; worker chạy ở tiến trình riêng."""
    init_db()
    yield


app = FastAPI(
    title="AI Based Intelligent Traffic Monitoring and Analysis System API",
    description="RESTful API cung cấp dịch vụ phân tích video giao thông và quản lý hồ sơ vi phạm.",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["System"])
def health_check(db: Session = Depends(get_db)):
    """Kiểm tra tình trạng hoạt động của máy chủ và cơ sở dữ liệu"""
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as error:
        raise HTTPException(status_code=503, detail="Không kết nối được cơ sở dữ liệu.") from error
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "database": db_status
    }


# ==========================================
# 1. RUNS ENDPOINTS
# ==========================================

@app.post("/api/v1/runs", response_model=RunResponse, status_code=status.HTTP_202_ACCEPTED, tags=["Runs"])
def create_run(req: CreateRunRequest, db: Session = Depends(get_db)):
    """Khóa cấu hình và enqueue; worker CLI nhận việc, API không chạy inference."""
    if req.source_type != "file" or req.enable_evidence:
        raise HTTPException(status_code=501, detail="Worker hiện chỉ hỗ trợ video offline và perception/counting.")
    if req.model_path is not None and req.model_name is not None:
        raise HTTPException(status_code=422, detail="Chỉ chọn model_path hoặc model_name.")
    try:
        camera = load_camera_config(req.camera_config_path)
        if camera.camera_id != req.camera_id:
            raise ValueError("camera_id phải khớp cấu hình camera.")
        overrides = {"pipeline": {"tracker_type": req.tracker_type}}
        if req.model_path is not None:
            overrides["pipeline"]["model_path"] = req.model_path
        elif req.model_name is not None:
            settings = load_app_config()
            overrides["pipeline"]["model_path"] = str(settings.storage.models_dir / f"{req.model_name}.pt")
        if req.sampling_stride is not None:
            overrides["pipeline"]["sampling_stride"] = req.sampling_stride
        settings = load_app_config(overrides=overrides)
        new_run = enqueue_run(
            db, source_path=req.source_path, app_config=settings,
            camera_config=camera, config_id=req.config_id,
        )
    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return RunResponse(
        run_id=new_run.processing_run_id,
        camera_id=new_run.camera_id,
        status=new_run.status,
        progress_percent=new_run.progress_percent,
        source_type=new_run.source_type,
        created_at=new_run.created_at,
        completed_at=new_run.completed_at
    )


@app.get("/api/v1/runs/{run_id}", response_model=RunResponse, tags=["Runs"])
def get_run(run_id: str, db: Session = Depends(get_db)):
    """Tra cứu trạng thái và tiến độ xử lý của phiên phân tích"""
    run = db.query(ProcessingRun).filter(ProcessingRun.processing_run_id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy phiên phân tích với run_id '{run_id}'.")

    return RunResponse(
        run_id=run.processing_run_id,
        camera_id=run.camera_id,
        status=run.status,
        progress_percent=run.progress_percent,
        source_type=run.source_type,
        created_at=run.created_at,
        completed_at=run.completed_at,
        error_message=run.error_message,
    )


@app.get("/api/v1/runs/{run_id}/manifest", tags=["Runs"])
def get_run_manifest(run_id: str, db: Session = Depends(get_db)):
    """Đọc snapshot phục vụ tái lập; service đã loại bí mật khỏi nội dung này."""
    manifest = db.get(RunManifest, run_id)
    if manifest is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy manifest của run.")
    return manifest.metadata_snapshot


# ==========================================
# 2. COUNTS & EVENTS ENDPOINTS
# ==========================================

@app.get("/api/v1/runs/{run_id}/counts", response_model=CountsResponse, tags=["Analytics"])
def get_run_counts(run_id: str, db: Session = Depends(get_db)):
    """Truy vấn kết quả đếm lưu lượng phương tiện của phiên chạy (FR06)"""
    records = db.query(PassageCountRecord).filter(PassageCountRecord.processing_run_id == run_id).all()
    
    result = {}
    for r in records:
        if r.counting_line_id not in result:
            result[r.counting_line_id] = {}
        if r.direction not in result[r.counting_line_id]:
            result[r.counting_line_id][r.direction] = {}
        result[r.counting_line_id][r.direction][r.vehicle_class] = r.total_count

    return CountsResponse(run_id=run_id, counts=result)


@app.get("/api/v1/runs/{run_id}/events", response_model=List[EventResponse], tags=["Events"])
def list_run_events(
    run_id: str,
    event_type: Optional[str] = None,
    review_status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Truy vấn danh sách các sự kiện nghi vấn vi phạm của phiên chạy"""
    query = db.query(TrafficEvent).filter(TrafficEvent.processing_run_id == run_id)
    if event_type:
        query = query.filter(TrafficEvent.event_type == event_type)
    if review_status:
        query = query.filter(TrafficEvent.review_status == review_status)

    events = query.all()
    response = []
    for e in events:
        response.append(
            EventResponse(
                event_id=e.event_id,
                run_id=e.processing_run_id,
                camera_id=e.camera_id,
                event_type=e.event_type,
                passage_id=e.passage_id,
                vehicle_class=e.vehicle_class,
                start_timestamp=e.start_timestamp,
                crossing_timestamp=e.crossing_timestamp,
                confirmed_timestamp=e.confirmed_timestamp,
                light_state_at_crossing=e.light_state_at_crossing,
                rule_evidence=e.rule_evidence or {},
                review_status=e.review_status,
                reviewed_by=e.reviewed_by,
                evidence_status=e.evidence_status,
                evidence_annotated_path=e.evidence_annotated_path,
                evidence_crop_path=e.evidence_crop_path,
                evidence_clip_path=e.evidence_clip_path
            )
        )
    return response


# ==========================================
# 3. HUMAN REVIEW ENDPOINT (FR15)
# ==========================================

@app.post("/api/v1/events/{event_id}/review", response_model=EventResponse, tags=["Review"])
def review_event(
    event_id: str,
    req: EventReviewRequest,
    idempotency_key: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """Phê duyệt hoặc bác bỏ một hồ sơ sự kiện nghi vấn vi phạm (FR15)"""
    event = db.query(TrafficEvent).filter(TrafficEvent.event_id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy sự kiện với event_id '{event_id}'.")

    if req.decision not in ["approved", "dismissed"]:
        raise HTTPException(status_code=400, detail="Quyết định kiểm duyệt phải là 'approved' hoặc 'dismissed'.")

    event.review_status = req.decision
    event.reviewed_by = req.reviewed_by
    event.reviewed_at = utc_now()
    event.rejection_reason = req.rejection_reason

    db.commit()
    db.refresh(event)

    return EventResponse(
        event_id=event.event_id,
        run_id=event.processing_run_id,
        camera_id=event.camera_id,
        event_type=event.event_type,
        passage_id=event.passage_id,
        vehicle_class=event.vehicle_class,
        start_timestamp=event.start_timestamp,
        crossing_timestamp=event.crossing_timestamp,
        confirmed_timestamp=event.confirmed_timestamp,
        light_state_at_crossing=event.light_state_at_crossing,
        rule_evidence=event.rule_evidence or {},
        review_status=event.review_status,
        reviewed_by=event.reviewed_by,
        evidence_status=event.evidence_status,
        evidence_annotated_path=event.evidence_annotated_path,
        evidence_crop_path=event.evidence_crop_path,
        evidence_clip_path=event.evidence_clip_path
    )

