"""Tạo và xử lý một run offline từ CLI, dùng cùng service/worker với API."""

import argparse
import json
import time

from backend.db.models import ProcessingRun
from backend.services.run_service import enqueue_run
from backend.workers.run_worker import RunWorker
from configs.loader import load_app_config, load_camera_config
from scripts.console import configure_console


def main() -> None:
    """Kiểm tra cấu hình, enqueue và chạy tuần tự; lỗi trả exit code khác 0."""
    configure_console()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", required=True, help="Video có quyền sử dụng, không tự tải dữ liệu.")
    parser.add_argument("--camera-config", default="configs/camera_templates/intersection_sample.yaml")
    parser.add_argument("--checkpoint", help="Checkpoint YOLO cục bộ.")
    parser.add_argument("--stride", type=int, default=None, help="Lấy mỗi N frame, giữ timestamp nguồn.")
    parser.add_argument("--enqueue-only", action="store_true", help="Để worker riêng nhận tác vụ.")
    args = parser.parse_args()
    pipeline_overrides = {}
    if args.checkpoint is not None:
        pipeline_overrides["model_path"] = args.checkpoint
    if args.stride is not None:
        pipeline_overrides["sampling_stride"] = args.stride
    try:
        settings = load_app_config(overrides={"pipeline": pipeline_overrides})
        camera = load_camera_config(args.camera_config)
        # Session dùng cùng cấu hình .env/YAML với API và worker.
        from backend.db.session import SessionLocal, init_db
        init_db()
        with SessionLocal() as db:
            run = enqueue_run(db, source_path=args.video, app_config=settings, camera_config=camera)
            run_id = run.processing_run_id
        if not args.enqueue_only:
            # Chỉ claim đúng run vừa tạo; các run khác thuộc worker độc lập.
            worker = RunWorker(SessionLocal)
            if not worker.run_by_id(run_id):
                # Worker độc lập có thể nhận run trước CLI; đợi trạng thái cuối.
                while True:
                    with SessionLocal() as db:
                        state = db.get(ProcessingRun, run_id).status
                    if state in {"completed", "failed"}:
                        break
                    time.sleep(0.5)
        with SessionLocal() as db:
            run = db.get(ProcessingRun, run_id)
            print(json.dumps({"run_id": run_id, "status": run.status, "error": run.error_message}, ensure_ascii=False))
            if run.status == "failed":
                raise SystemExit(1)
    except (ValueError, FileNotFoundError) as error:
        parser.exit(2, f"Lỗi đầu vào: {error}\n")


if __name__ == "__main__":
    main()
