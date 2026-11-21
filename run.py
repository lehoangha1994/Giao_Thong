"""Điểm chạy chung của dự án Traffic AI (tác giả: LÊ HOÀNG HÀ).

Windows : nhấp đúp ``run.bat`` hoặc gõ ``run.bat <lệnh>``
Linux   : ``./run.sh <lệnh>``

Không truyền lệnh thì hiện menu. Các lệnh:
  check     Kiểm tra môi trường (Python, thư viện, CUDA, cấu hình)
  test      Chạy toàn bộ kiểm thử pytest
  api       Bật API + worker (Ctrl+C để dừng cả hai)
  video     Phân tích một video: video --video <file> [--checkpoint ...] [--camera-config ...]
  evaluate  Chạy thử bộ đánh giá sự kiện với dữ liệu mẫu synthetic
  ui        Mở giao diện mô phỏng frontend/index.html trong trình duyệt
  setup     Cài thư viện khi requirements.txt thay đổi (--force: cài lại)
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = sys.executable
REQUIREMENTS = ROOT / "requirements.txt"
# Dấu hash nằm trong chính .venv: đổi/xóa môi trường thì tự cài lại.
STAMP = Path(sys.prefix) / ".requirements.sha256"
DEFAULT_CAMERA = "configs/camera_templates/intersection_sample.yaml"


def _module(*args: str) -> int:
    """Chạy ``python -m ...`` bằng đúng Python của môi trường hiện tại."""
    try:
        return subprocess.call([PY, "-m", *args], cwd=ROOT)
    except KeyboardInterrupt:
        return 130


def _in_virtualenv() -> bool:
    """Chỉ cài thư viện vào .venv, không làm bẩn Python hệ thống/Anaconda."""
    return sys.prefix != sys.base_prefix


def ensure_env_file() -> None:
    """Tạo .env từ mẫu ở lần chạy đầu; không ghi đè .env đã có."""
    env, example = ROOT / ".env", ROOT / ".env.example"
    if not env.exists() and example.exists():
        shutil.copyfile(example, env)
        print("Đã tạo .env từ .env.example. Nhớ đổi API_SECRET_KEY trước khi dùng thật.")


def setup(force: bool = False) -> int:
    """Cài requirements.txt khi tệp đổi so với lần cài trước (hoặc khi force)."""
    digest = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()
    if not force and STAMP.exists() and STAMP.read_text(encoding="utf-8").strip() == digest:
        return 0
    if not _in_virtualenv():
        print("Bỏ qua cài thư viện: không chạy trong .venv. Hãy dùng run.bat / run.sh.")
        return 0
    print("Đang cài thư viện từ requirements.txt...")
    print("Lần đầu có thể mất 5-15 phút vì torch và ultralytics khá nặng.\n")
    subprocess.call([PY, "-m", "pip", "install", "--upgrade", "pip"], cwd=ROOT)
    code = subprocess.call([PY, "-m", "pip", "install", "-r", str(REQUIREMENTS)], cwd=ROOT)
    if code == 0:
        STAMP.write_text(digest, encoding="utf-8")
        print("\nĐã cài xong thư viện.")
    else:
        print("\n[LỖI] Cài thư viện thất bại. Xem thông báo pip ở trên, sửa rồi chạy: run.bat setup --force")
    return code


def check() -> int:
    """Kiểm tra môi trường chỉ đọc."""
    ensure_env_file()
    return _module("scripts.check_env")


def test() -> int:
    """Chạy toàn bộ kiểm thử; không cần model, video hay mạng."""
    return _module("pytest", "-q")


def api() -> int:
    """Bật worker ở tiến trình nền và API ở tiến trình chính; dừng cả hai khi thoát."""
    ensure_env_file()
    try:
        from configs.loader import load_app_config

        settings = load_app_config()
        print(f"\nAPI: http://{settings.api.host}:{settings.api.port}/docs")
    except Exception as error:  # Cấu hình lỗi: để serve_api báo chi tiết.
        print(f"[CẢNH BÁO] Không đọc được cấu hình API: {error}")
    print("Nhấn Ctrl+C để dừng cả API và worker.\n")
    worker = subprocess.Popen([PY, "-m", "backend.workers.run_worker"], cwd=ROOT)
    try:
        return _module("scripts.serve_api")
    finally:
        if worker.poll() is None:
            worker.terminate()
            try:
                worker.wait(timeout=10)
            except subprocess.TimeoutExpired:
                worker.kill()
        print("Đã dừng API và worker.")


def video(video_path: str | None, checkpoint: str | None, camera: str | None, stride: int | None) -> int:
    """Phân tích một video offline; hỏi đường dẫn nếu chưa truyền vào."""
    ensure_env_file()
    if not video_path:
        video_path = input("Đường dẫn video (vd: storage/uploads/clip.mp4): ").strip().strip('"')
        if not video_path:
            print("Chưa nhập video, hủy.")
            return 2
        checkpoint = input("Checkpoint YOLO [Enter = theo cấu hình, mặc định storage/models/yolov8n.pt]: ").strip().strip('"') or None
        camera = input(f"Cấu hình camera [Enter = {DEFAULT_CAMERA}]: ").strip().strip('"') or None
    args = ["scripts.run_offline", "--video", video_path, "--camera-config", camera or DEFAULT_CAMERA]
    if checkpoint:
        args += ["--checkpoint", checkpoint]
    if stride:
        args += ["--stride", str(stride)]
    print("\nLưu ý: độ phân giải video phải khớp 'resolution' trong cấu hình camera.\n")
    return _module(*args)


def evaluate() -> int:
    """Chạy bộ đánh giá với dữ liệu giả lập kèm sẵn (kiểm tra cách tính, không phải kết quả thật)."""
    return _module(
        "scripts.evaluate_events",
        "--ground-truth", "evaluation/examples/synthetic_truth.json",
        "--predictions", "evaluation/examples/synthetic_predictions.json",
        "--tolerance-seconds", "1",
        "--output", "storage/experiments/synthetic-event-metrics.json",
    )


def ui() -> int:
    """Mở bản mô phỏng giao diện (chưa nối API)."""
    page = ROOT / "frontend" / "index.html"
    webbrowser.open(page.as_uri())
    print(f"Đã mở {page}. Đây là bản mô phỏng bố cục, chưa gọi API.")
    return 0


MENU = [
    ("1", "Kiểm tra môi trường", check),
    ("2", "Chạy kiểm thử (pytest)", test),
    ("3", "Bật API + worker", api),
    ("4", "Phân tích một video", lambda: video(None, None, None, None)),
    ("5", "Chạy thử bộ đánh giá (dữ liệu mẫu)", evaluate),
    ("6", "Mở giao diện mô phỏng", ui),
    ("7", "Cài lại thư viện", lambda: setup(force=True)),
]


def menu() -> int:
    """Menu tương tác; mỗi lựa chọn chạy xong quay lại menu."""
    actions = {key: action for key, _, action in MENU}
    while True:
        print("\n" + "=" * 52)
        print("  TRAFFIC AI · Giám sát giao thông · LÊ HOÀNG HÀ")
        print("=" * 52)
        for key, label, _ in MENU:
            print(f"  {key}. {label}")
        print("  0. Thoát")
        try:
            choice = input("\nChọn: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if choice == "0":
            return 0
        action = actions.get(choice)
        if action is None:
            print("Lựa chọn không hợp lệ.")
            continue
        try:
            code = action()
        except KeyboardInterrupt:
            code = 130
        print(f"\n--> Kết thúc với mã {code} ({'thành công' if code == 0 else 'có lỗi'}).")


def build_parser() -> argparse.ArgumentParser:
    """Tham số dòng lệnh; không có lệnh thì vào menu."""
    parser = argparse.ArgumentParser(
        prog="run", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command")
    for name in ("check", "test", "api", "evaluate", "ui"):
        sub.add_parser(name)
    p_setup = sub.add_parser("setup")
    p_setup.add_argument("--force", action="store_true", help="Cài lại dù requirements.txt không đổi.")
    p_video = sub.add_parser("video")
    p_video.add_argument("--video", help="Đường dẫn video cần phân tích.")
    p_video.add_argument("--checkpoint", help="Checkpoint YOLO cục bộ.")
    p_video.add_argument("--camera-config", help="Tệp cấu hình camera YAML.")
    p_video.add_argument("--stride", type=int, help="Xử lý mỗi N frame.")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Phân phối lệnh; mã thoát khác 0 khi lệnh con lỗi."""
    sys.path.insert(0, str(ROOT))
    from scripts.console import configure_console

    configure_console()
    args = build_parser().parse_args(argv)
    if args.command is None:
        return menu()
    if args.command == "setup":
        return setup(force=args.force)
    if args.command == "video":
        return video(args.video, args.checkpoint, args.camera_config, args.stride)
    return {"check": check, "test": test, "api": api, "evaluate": evaluate, "ui": ui}[args.command]()


if __name__ == "__main__":
    raise SystemExit(main())
