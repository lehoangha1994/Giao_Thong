"""Tiện ích ghi artifact và dấu vết tái lập, độc lập với HTTP và cơ sở dữ liệu."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from typing import Any


def sha256_file(path: str | Path) -> str:
    """Tính hash theo từng khối để không nạp cả video/checkpoint vào RAM."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def code_fingerprint(project_root: str | Path) -> str:
    """Hash mã thực thi, kể cả thay đổi chưa commit, theo thứ tự đường dẫn ổn định."""
    root = Path(project_root)
    digest = hashlib.sha256()
    # Chỉ xét mã ứng dụng; loại media, cache và môi trường cài đặt khỏi dấu vết mã.
    for directory in ("ai", "processing", "backend", "configs", "evaluation", "scripts"):
        for path in sorted((root / directory).rglob("*.py")):
            digest.update(path.relative_to(root).as_posix().encode("utf-8"))
            digest.update(b"\0")
            digest.update(path.read_bytes())
            digest.update(b"\0")
    return digest.hexdigest()


def git_revision(project_root: str | Path) -> str | None:
    """Lấy commit nếu có; bản sao chưa có Git vẫn dùng được code_fingerprint."""
    try:
        result = subprocess.run(
            ["git", "-C", str(project_root), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True, timeout=5,
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def write_json_atomic(path: str | Path, data: Any) -> None:
    """Ghi file tạm cùng thư mục rồi thay thế, tránh để lại JSON bị ghi dở."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent,
            prefix=f".{destination.name}.", suffix=".tmp", delete=False,
        ) as handle:
            temporary_path = Path(handle.name)
            json.dump(data, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
        os.replace(temporary_path, destination)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
