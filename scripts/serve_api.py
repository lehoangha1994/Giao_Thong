"""Khởi động API bằng host/port trong cấu hình chung của dự án."""

import argparse

from configs.loader import load_app_config
from scripts.console import configure_console


def main() -> None:
    """Đọc settings trước khi Uvicorn tạo ứng dụng và các kết nối DB."""
    configure_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reload", action="store_true", help="Tự nạp lại mã trong lúc phát triển.")
    args = parser.parse_args()
    import uvicorn

    settings = load_app_config()
    uvicorn.run(
        "backend.api.main:app", host=settings.api.host, port=settings.api.port,
        reload=args.reload, log_level=settings.app.log_level.lower(),
    )


if __name__ == "__main__":
    main()
