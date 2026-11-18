"""Kiểm tra nhanh môi trường trước khi chạy pipeline: Python, thư viện, cấu hình, thiết bị.

Lệnh chỉ đọc: không cài package, không tải model và không tạo dữ liệu. Mã thoát 0
khi mọi mục bắt buộc đạt; 1 khi có lỗi chặn. Cảnh báo (ví dụ thiếu checkpoint
hoặc không có GPU) không làm lệnh thất bại vì test và API vẫn chạy được.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
import json
import sys
from pathlib import Path

from scripts.console import configure_console

# (tên phân phối pip, tên module import, bắt buộc?)
PACKAGES: tuple[tuple[str, str, bool], ...] = (
    ("numpy", "numpy", True),
    ("opencv-python", "cv2", True),
    ("pydantic", "pydantic", True),
    ("PyYAML", "yaml", True),
    ("SQLAlchemy", "sqlalchemy", True),
    ("fastapi", "fastapi", True),
    ("uvicorn", "uvicorn", True),
    ("pytest", "pytest", True),
    ("torch", "torch", False),
    ("ultralytics", "ultralytics", False),
)
MIN_PYTHON = (3, 12)


@dataclass
class Check:
    """Kết quả một mục kiểm tra; level là ok, warn hoặc fail."""

    name: str
    level: str
    detail: str


def check_python() -> Check:
    """Phiên bản Python; 3.13 là bản đã chạy toàn bộ test."""
    current = sys.version_info[:3]
    text = ".".join(map(str, current))
    if current[:2] < MIN_PYTHON:
        return Check("python", "fail", f"{text} < {MIN_PYTHON[0]}.{MIN_PYTHON[1]}")
    return Check("python", "ok", text)


def check_packages() -> list[Check]:
    """Phiên bản thư viện đã cài; thiếu torch/ultralytics chỉ chặn bước inference."""
    results = []
    for dist, module, required in PACKAGES:
        try:
            installed = version(dist)
            __import__(module)
            results.append(Check(dist, "ok", installed))
        except PackageNotFoundError:
            level = "fail" if required else "warn"
            results.append(Check(dist, level, "chưa cài"))
        except Exception as error:  # Cài rồi nhưng import lỗi (DLL, ABI numpy...).
            results.append(Check(dist, "fail" if required else "warn", f"import lỗi: {error}"))
    return results


def check_device() -> Check:
    """CUDA chỉ là tùy chọn; CPU vẫn chạy được pipeline."""
    try:
        import torch
    except Exception:
        return Check("device", "warn", "không có torch, chưa chạy được inference")
    if torch.cuda.is_available():
        return Check("device", "ok", f"cuda: {torch.cuda.get_device_name(0)}")
    return Check("device", "warn", "chỉ CPU (không phát hiện CUDA)")


def check_config(camera_config: Path | None) -> list[Check]:
    """Nạp cấu hình như API/worker; kiểm tra checkpoint và thư mục storage."""
    from configs.loader import load_app_config, load_camera_config

    results = []
    try:
        settings = load_app_config()
        results.append(Check("app_config", "ok", f"env={settings.app.env}"))
    except Exception as error:
        return [Check("app_config", "fail", str(error))]

    checkpoint = Path(settings.pipeline.model_path)
    if checkpoint.is_file():
        results.append(Check("checkpoint", "ok", str(checkpoint)))
    else:
        results.append(Check("checkpoint", "warn", f"chưa có {checkpoint} (cần cho run_offline)"))

    root = Path(settings.storage.root_dir)
    parent = root if root.exists() else root.parent
    if parent.exists() and parent.is_dir():
        results.append(Check("storage", "ok", str(root)))
    else:
        results.append(Check("storage", "fail", f"không tìm thấy thư mục cha của {root}"))

    if camera_config is not None:
        try:
            camera = load_camera_config(camera_config)
            results.append(Check("camera_config", "ok", f"{camera.camera_id} v{camera.version}"))
        except Exception as error:
            results.append(Check("camera_config", "fail", str(error)))
    return results


def run_checks(camera_config: Path | None = None) -> list[Check]:
    """Chạy toàn bộ kiểm tra theo thứ tự; tách khỏi main() để test được."""
    return [check_python(), *check_packages(), check_device(), *check_config(camera_config)]


def main(argv: list[str] | None = None) -> int:
    """In bảng kết quả (hoặc JSON) và trả mã thoát theo mục fail."""
    configure_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--camera-config", type=Path,
        default=Path("configs/camera_templates/intersection_sample.yaml"),
        help="Tệp cấu hình camera cần kiểm tra hợp lệ.",
    )
    parser.add_argument("--json", action="store_true", help="In kết quả dạng JSON.")
    args = parser.parse_args(argv)

    checks = run_checks(args.camera_config)
    if args.json:
        print(json.dumps([check.__dict__ for check in checks], ensure_ascii=False, indent=2))
    else:
        marks = {"ok": "[OK]  ", "warn": "[WARN]", "fail": "[FAIL]"}
        for check in checks:
            print(f"{marks[check.level]} {check.name:<14} {check.detail}")
    failed = [check.name for check in checks if check.level == "fail"]
    if not args.json:
        print("\nKết quả:", "ĐẠT" if not failed else f"LỖI ở {', '.join(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
