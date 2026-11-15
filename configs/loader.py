"""Đọc cấu hình với thứ tự: mặc định < YAML < .env < môi trường < overrides.

Không sửa os.environ khi đọc .env. Đường dẫn tương đối luôn tính từ gốc
repository để CLI và API không thay đổi hành vi theo thư mục đang đứng.
"""

from copy import deepcopy
import os
from pathlib import Path
import re
from typing import Any, Mapping

from dotenv import dotenv_values
import yaml

from configs.schemas import AppConfig, CameraConfig

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Chỉ đọc biến được ứng dụng hỗ trợ; không đưa môi trường hệ điều hành vào run.
ENV_PATHS = {
    "APP_ENV": ("app", "env"),
    "LOG_LEVEL": ("app", "log_level"),
    "DATABASE_URL": ("database_url",),
    "STORAGE_ROOT": ("storage", "root_dir"),
    "RUNS_STORAGE_DIR": ("storage", "runs_dir"),
    "MODELS_CHECKPOINT_DIR": ("storage", "models_dir"),
    "API_HOST": ("api", "host"),
    "API_PORT": ("api", "port"),
    "API_SECRET_KEY": ("api", "secret_key"),
    "DEFAULT_DEVICE": ("pipeline", "default_device"),
    "MODEL_PATH": ("pipeline", "model_path"),
    "TRACKER_TYPE": ("pipeline", "tracker_type"),
    "SAMPLING_STRIDE": ("pipeline", "sampling_stride"),
    "MAX_CONCURRENT_RUNS": ("pipeline", "max_concurrent_runs"),
    "FRAME_BUFFER_SIZE": ("pipeline", "frame_buffer_size"),
    "DETECTION_CONF_THRESHOLD": ("pipeline", "detection_conf_threshold"),
    "TRACKING_LOST_BUFFER": ("pipeline", "tracking_lost_buffer"),
    "EVIDENCE_CLIP_PRE_SECONDS": ("pipeline", "evidence", "clip_pre_seconds"),
    "EVIDENCE_CLIP_POST_SECONDS": ("pipeline", "evidence", "clip_post_seconds"),
}


def _absolute_path(path: str | Path) -> Path:
    """Giải quyết đường dẫn theo gốc dự án, không theo cwd."""
    candidate = Path(path).expanduser()
    return (candidate if candidate.is_absolute() else PROJECT_ROOT / candidate).resolve()


def _read_yaml(path: Path) -> dict[str, Any]:
    """Đọc YAML an toàn và chỉ nhận tài liệu có gốc là mapping."""
    with path.open(encoding="utf-8-sig") as handle:
        try:
            data = yaml.safe_load(handle)
        except yaml.YAMLError as exc:
            # CLI/API xử lý ValueError thống nhất với lỗi schema, tránh trả 500
            # cho cấu hình người dùng gõ sai. Chỉ nêu vị trí, không in dữ liệu.
            mark = getattr(exc, "problem_mark", None)
            location = f" (dòng {mark.line + 1}, cột {mark.column + 1})" if mark else ""
            raise ValueError(f"YAML không hợp lệ: {path}{location}") from exc
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ValueError(f"Tệp cấu hình phải là YAML mapping: {path}")
    return data


def _deep_merge(base: dict[str, Any], incoming: Mapping[str, Any]) -> dict[str, Any]:
    """Hợp nhất từng nhánh mà không sửa đối tượng cấu hình của caller."""
    result = deepcopy(base)
    for key, value in incoming.items():
        if isinstance(value, Mapping) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = deepcopy(value)
    return result


def _environment_config(values: Mapping[str, Any]) -> dict[str, Any]:
    """Chuyển tên biến phẳng thành cây cấu hình để Pydantic kiểm tra."""
    result: dict[str, Any] = {}
    for variable, path in ENV_PATHS.items():
        value = values.get(variable)
        if value is None:
            continue
        branch = result
        for key in path[:-1]:
            branch = branch.setdefault(key, {})
        branch[path[-1]] = value
    return result


def _normalize_sqlite_url(database_url: str) -> str:
    """Giữ DB mạng; cố định vị trí file SQLite theo gốc dự án."""
    match = re.match(r"^(sqlite(?:\+\w+)?:///)(.*)$", database_url)
    if match and match[2] != ":memory:":
        return match[1] + _absolute_path(match[2]).as_posix()
    return database_url


def load_app_config(
    config_path: str | Path | None = None,
    env_file: str | Path | None = None,
    overrides: Mapping[str, Any] | None = None,
) -> AppConfig:
    """Nạp cấu hình đã kiểm tra, trả các đường dẫn tuyệt đối.

    None chọn configs/app_config.yaml và .env ở gốc dự án. .env có thể chưa
    tồn tại; YAML được chọn phải tồn tại. overrides có cùng cấu trúc lồng
    nhau như YAML và được ưu tiên cao nhất.
    """
    yaml_path = _absolute_path(config_path or "configs/app_config.yaml")
    dotenv_path = _absolute_path(env_file or ".env")
    data = _read_yaml(yaml_path)
    if dotenv_path.is_file():
        # Không nội suy để từng lớp ưu tiên có nguồn gốc rõ ràng.
        data = _deep_merge(data, _environment_config(dotenv_values(dotenv_path, interpolate=False)))
    data = _deep_merge(data, _environment_config(os.environ))
    if overrides is not None:
        data = _deep_merge(data, overrides)

    config = AppConfig.model_validate(data)
    root_dir = _absolute_path(config.storage.root_dir)
    storage = {
        "root_dir": root_dir,
        "runs_dir": _absolute_path(config.storage.runs_dir) if config.storage.runs_dir is not None else root_dir / "runs",
        "models_dir": _absolute_path(config.storage.models_dir) if config.storage.models_dir is not None else root_dir / "models",
    }
    if "database_url" in data:
        database_url = _normalize_sqlite_url(config.database_url)
    else:
        database_url = "sqlite:///" + (root_dir / "traffic_ai.db").as_posix()
    return config.model_copy(update={
        "storage": config.storage.model_copy(update=storage),
        "pipeline": config.pipeline.model_copy(update={"model_path": _absolute_path(config.pipeline.model_path)}),
        "database_url": database_url,
    })


def load_camera_config(path: str | Path) -> CameraConfig:
    """Đọc phiên bản cấu hình camera và kiểm tra tọa độ/liên kết."""
    return CameraConfig.model_validate(_read_yaml(_absolute_path(path)))
