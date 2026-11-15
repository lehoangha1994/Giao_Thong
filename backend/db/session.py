"""Kết nối DB từ cấu hình chung; SQLite mặc định phục vụ phát triển cục bộ."""

from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker

from backend.db.models import Base
from configs.loader import load_app_config

# Mọi điểm vào dùng cùng loader và thứ tự ưu tiên cấu hình.
settings = load_app_config()
DATABASE_URL = settings.database_url
engine = create_engine(
    DATABASE_URL,
    **({"connect_args": {"check_same_thread": False}} if DATABASE_URL.startswith("sqlite")
       else {"pool_pre_ping": True}),
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Tạo các bảng còn thiếu; không xóa dữ liệu hay tự đổi cột bảng hiện có."""
    url = make_url(DATABASE_URL)
    if url.drivername.startswith("sqlite") and url.database not in (None, "", ":memory:"):
        from pathlib import Path
        Path(url.database).parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)


def get_db():
    """Cấp session theo request; lỗi nghiệp vụ được rollback tại service."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

