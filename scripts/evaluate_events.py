"""Lệnh đánh giá sự kiện từ hai tệp JSON; không chạy model hoặc tải dữ liệu."""

import argparse
import json
from pathlib import Path

from evaluation import evaluate_events
from scripts.console import configure_console


def _read_json_array(path: Path) -> list:
    """Đọc UTF-8/BOM và yêu cầu đầu vào là danh sách bản ghi."""
    with path.open(encoding="utf-8-sig") as stream:
        records = json.load(stream)
    if not isinstance(records, list):
        raise ValueError(f"{path}: đầu vào phải là mảng JSON.")
    return records


def main(argv: list[str] | None = None) -> int:
    """Phân tích tham số, đánh giá và lưu báo cáo có thể đối chiếu từng cặp."""
    configure_console()
    parser = argparse.ArgumentParser(description="Đánh giá sự kiện trên nhãn chuẩn độc lập.")
    parser.add_argument("--ground-truth", required=True, type=Path, help="Mảng JSON các sự kiện chuẩn.")
    parser.add_argument("--predictions", required=True, type=Path, help="Mảng JSON dự đoán đã đối chiếu passage_id.")
    parser.add_argument("--tolerance-seconds", type=float, default=1.0, help="Sai lệch thời gian tối đa khi ghép.")
    parser.add_argument("--observation-hours", type=float, help="Tổng giờ quan sát để tính báo nhầm/giờ.")
    parser.add_argument("--output", required=True, type=Path, help="Báo cáo JSON; nên đặt trong storage/experiments/.")
    args = parser.parse_args(argv)
    try:
        # Bảo vệ nhãn và dự đoán khỏi bị ghi đè khi nhập nhầm đường dẫn output.
        if args.output.resolve() in {args.ground_truth.resolve(), args.predictions.resolve()}:
            raise ValueError("Đường dẫn output phải khác hai tệp đầu vào.")
        report = evaluate_events(
            _read_json_array(args.ground_truth),
            _read_json_array(args.predictions),
            tolerance_seconds=args.tolerance_seconds,
            observation_hours=args.observation_hours,
        )
        # Lưu nguồn đầu vào để lần sau biết báo cáo được tính từ tệp nào.
        report["inputs"] = {
            "ground_truth_path": str(args.ground_truth.resolve()),
            "predictions_path": str(args.predictions.resolve()),
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps({"output": str(args.output), "counts": report["counts"], "metrics": report["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
