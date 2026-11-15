"""Kiểm thử API với SQLite tạm; không chạy inference hay phụ thuộc DB ngoài."""

import pytest
import yaml
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

import backend.api.main as api
from backend.db.models import Base, ProcessingRun
from configs.loader import load_app_config


@pytest.fixture
def api_setup(tmp_path, monkeypatch):
    """Thay dependency DB/settings để các request không chạm dữ liệu dự án."""
    engine = create_engine(f"sqlite:///{(tmp_path / 'api.db').as_posix()}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    source = tmp_path / "video.mp4"
    source.write_bytes(b"synthetic video input")
    checkpoint = tmp_path / "model.pt"
    checkpoint.write_bytes(b"synthetic checkpoint input")
    camera_path = tmp_path / "camera.yaml"
    camera_path.write_text(yaml.safe_dump({
        "camera_id": "API_CAMERA", "version": 2,
        "resolution": {"width": 100, "height": 100}, "fps": 25,
    }), encoding="utf-8")

    def settings_loader(**kwargs):
        """Giữ overrides request nhưng cố định đường dẫn đầu ra trong tmp_path."""
        overrides = kwargs.get("overrides", {})
        return load_app_config(env_file=tmp_path / "absent.env", overrides={
            **overrides,
            "storage": {"root_dir": str(tmp_path / "storage")},
        })

    def database():
        """Cấp một session riêng cho từng request test."""
        with sessions() as db:
            yield db

    monkeypatch.setattr(api, "init_db", lambda: None)
    monkeypatch.setattr(api, "load_app_config", settings_loader)
    api.app.dependency_overrides[api.get_db] = database
    request = {"camera_id": "API_CAMERA", "source_path": str(source),
               "camera_config_path": str(camera_path), "model_path": str(checkpoint)}
    with TestClient(api.app) as client:
        yield client, request, sessions
    api.app.dependency_overrides.clear()
    engine.dispose()


def test_api_enqueue_locks_inputs_and_exposes_manifest(api_setup):
    """POST tạo queued có snapshot và không giả vờ rằng inference đã xong."""
    client, request, sessions = api_setup
    response = client.post("/api/v1/runs", json=request)
    assert response.status_code == 202, response.text
    run_id = response.json()["run_id"]
    assert response.json()["status"] == "queued"
    snapshot = client.get(f"/api/v1/runs/{run_id}/manifest").json()
    assert snapshot["camera_config_snapshot"]["version"] == 2
    assert snapshot["checkpoint_sha256"]
    assert "database_url" not in snapshot["config_snapshot"]
    assert client.get(f"/api/v1/runs/{run_id}").json()["error_message"] is None
    with sessions() as db:
        assert db.query(ProcessingRun).count() == 1


@pytest.mark.parametrize("changes", [{"enable_evidence": True}, {"source_type": "rtsp"}])
def test_api_rejects_unconnected_capabilities(api_setup, changes):
    """Tính năng chưa nối phải được từ chối rõ thay vì silently ignore."""
    client, request, _ = api_setup
    assert client.post("/api/v1/runs", json={**request, **changes}).status_code == 501


def test_api_rejects_mismatched_camera(api_setup):
    """Camera request khác snapshot không được tạo run sai phạm vi."""
    client, request, _ = api_setup
    response = client.post("/api/v1/runs", json={**request, "camera_id": "WRONG"})
    assert response.status_code == 422


def test_health_reports_database_failure(api_setup):
    """DB lỗi phải trả 503, không báo healthy hoặc tự nhận SQLite đang hoạt động."""
    client, _, _ = api_setup
    assert client.get("/health").status_code == 200

    class BrokenDatabase:
        """Giả lập driver DB không truy vấn được."""

        def execute(self, statement):
            """Mọi truy vấn đều thất bại như khi DB mất kết nối."""
            raise RuntimeError("database down")

    api.app.dependency_overrides[api.get_db] = lambda: BrokenDatabase()
    assert client.get("/health").status_code == 503


def test_unknown_run_returns_404(api_setup):
    """Phân biệt run không tồn tại với run có kết quả rỗng."""
    client, _, _ = api_setup
    assert client.get("/api/v1/runs/missing").status_code == 404
    assert client.get("/api/v1/runs/missing/manifest").status_code == 404
