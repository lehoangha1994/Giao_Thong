"""Thiết lập UTF-8 cho thông báo tiếng Việt trong terminal hoặc pipe Windows."""

import sys


def configure_console() -> None:
    """Chỉ cấu hình stream hỗ trợ reconfigure, giữ tương thích capture của pytest."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
