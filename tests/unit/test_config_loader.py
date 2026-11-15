"""Kiểm tra ưu tiên cấu hình, đường dẫn và lỗi camera trước khi chạy AI."""

from copy import deepcopy
from unittest.mock import patch

import pytest
from pydantic import ValidationError
import yaml

from configs.loader import PROJECT_ROOT, load_app_config, load_camera_config
from configs.schemas import CameraConfig


def camera_data():
    """Tạo camera tối thiểu hợp lệ để mỗi test chỉ thay một điều kiện."""
    return {
        "camera_id": "CAM_TEST",
        "resolution": {"width": 100, "height": 100},
        "fps": 25,
        "counting_lines": [{
            "id": "LINE_1", "line_segment": {"p1": [10, 50], "p2": [90, 50]},
            "direction_vector": [0, 1],
        }],
        "traffic_lights": [{
            "id": "LIGHT_1", "roi_bbox": [1, 1, 10, 10],
            "applied_counting_lines": ["LINE_1"],
        }],
    }


def test_default_and_sample_configs_are_valid(tmp_path):
    """Tệp mẫu phải nạp được mà không cần model hoặc cơ sở dữ liệu."""
    with patch.dict("os.environ", {}, clear=True):
        app = load_app_config(env_file=tmp_path / "absent.env")
    camera = load_camera_config("configs/camera_templates/intersection_sample.yaml")
    assert app.pipeline.tracker_type == "iou"
    assert app.storage.root_dir.is_absolute()
    assert app.pipeline.model_path.is_absolute()
    assert camera.coordinate_system == "pixel_xyxy"
    assert camera.wrong_way_zones[0].min_distance_pixels > 0


def test_precedence_and_nested_merge_without_process_mutation(tmp_path):
    """Ghi đè đúng trường, giữ giá trị anh em và không sửa môi trường."""
    app_file = tmp_path / "app.yaml"
    app_file.write_text(yaml.safe_dump({"pipeline": {
        "default_device": "cpu", "sampling_stride": 2, "frame_buffer_size": 77,
    }}), encoding="utf-8")
    env_file = tmp_path / ".env"
    env_file.write_text("SAMPLING_STRIDE=3\nDEFAULT_DEVICE=dotenv-device\n", encoding="utf-8")
    overrides = {"pipeline": {"sampling_stride": 5}}
    before = deepcopy(overrides)
    with patch.dict("os.environ", {"SAMPLING_STRIDE": "4"}, clear=True):
        import os
        app = load_app_config(app_file, env_file, overrides)
        assert "DEFAULT_DEVICE" not in os.environ
    assert app.pipeline.sampling_stride == 5
    assert app.pipeline.default_device == "dotenv-device"
    assert app.pipeline.frame_buffer_size == 77
    assert overrides == before


def test_process_environment_beats_dotenv(tmp_path):
    """Biến của tiến trình chạy worker phải ưu tiên hơn .env."""
    env_file = tmp_path / ".env"
    env_file.write_text("SAMPLING_STRIDE=3\n", encoding="utf-8")
    with patch.dict("os.environ", {"SAMPLING_STRIDE": "4"}, clear=True):
        assert load_app_config(env_file=env_file).pipeline.sampling_stride == 4


def test_relative_paths_do_not_depend_on_cwd(tmp_path, monkeypatch):
    """Chạy từ thư mục khác vẫn dùng đúng kho và SQLite của dự án."""
    monkeypatch.chdir(tmp_path)
    with patch.dict("os.environ", {}, clear=True):
        app = load_app_config(env_file=tmp_path / "absent.env", overrides={
            "storage": {"root_dir": "storage/test-relative"},
        })
    expected = PROJECT_ROOT / "storage" / "test-relative"
    assert app.storage.root_dir == expected
    assert app.storage.runs_dir == expected / "runs"
    assert app.database_url == "sqlite:///" + (expected / "traffic_ai.db").as_posix()


@pytest.mark.parametrize("change", [
    {"resolution": {"width": 0, "height": 100}},
    {"fps": float("nan")},
    {"coordinate_system": "meters"},
])
def test_camera_rejects_invalid_metadata(change):
    """Từ chối đơn vị chưa hỗ trợ và metadata không dùng được."""
    with pytest.raises(ValidationError):
        CameraConfig.model_validate({**camera_data(), **change})


def test_camera_rejects_unknown_line_reference():
    """Đèn không được âm thầm áp lên một vạch không tồn tại."""
    data = camera_data()
    data["traffic_lights"][0]["applied_counting_lines"] = ["MISSING"]
    with pytest.raises(ValidationError, match="tham chiếu"):
        CameraConfig.model_validate(data)


@pytest.mark.parametrize("p1,p2,direction", [
    ([10, 50], [101, 50], [0, 1]),
    ([10, 50], [10, 50], [0, 1]),
    ([10, 50], [90, 50], [0, 0]),
    ([10, 50], [float("inf"), 50], [0, 1]),
])
def test_camera_rejects_invalid_line_geometry(p1, p2, direction):
    """Từ chối vạch ngoài ảnh, suy biến, vô cực hoặc không có hướng."""
    data = camera_data()
    data["counting_lines"][0].update({"line_segment": {"p1": p1, "p2": p2}, "direction_vector": direction})
    with pytest.raises(ValidationError):
        CameraConfig.model_validate(data)


def test_unknown_settings_and_secrets(tmp_path):
    """Khóa gõ sai gây lỗi rõ ràng; bí mật không lọt vào snapshot."""
    with patch.dict("os.environ", {
        "API_SECRET_KEY": "test-private",
        "DATABASE_URL": "postgresql://user:private-password@localhost/test",
    }, clear=True):
        app = load_app_config(env_file=tmp_path / "absent.env")
        assert "secret_key" not in app.model_dump()["api"]
        assert "database_url" not in app.model_dump()
        assert "private-password" in app.database_url
        with pytest.raises(ValidationError):
            load_app_config(env_file=tmp_path / "absent.env", overrides={"pipeline": {"stride_typo": 2}})


def test_malformed_yaml_reports_file_path(tmp_path):
    """Lỗi cú pháp phải thành ValueError có tên tệp cho CLI/API thông báo."""
    broken_file = tmp_path / "broken.yaml"
    broken_file.write_text("pipeline: [unterminated\n", encoding="utf-8")
    with pytest.raises(ValueError, match="YAML không hợp lệ") as error:
        load_app_config(broken_file, env_file=tmp_path / "absent.env")
    assert str(broken_file) in str(error.value)
    assert "dòng" in str(error.value)
