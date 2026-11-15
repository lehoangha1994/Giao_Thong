"""Kiểm tra phép ghép một-một và cách tính chỉ số, không đánh giá model AI."""

import json

import pytest

from evaluation import evaluate_events
from scripts.evaluate_events import main


def _event(event_id, timestamp, **overrides):
    """Tạo bản ghi giả lập với đối tượng đã đối chiếu; không thay nhãn thật."""
    result = {
        "event_id": event_id, "source_id": "clip-1", "camera_id": "camera-1",
        "event_type": "red_light_violation", "passage_id": "annotated-1",
        "crossing_timestamp": timestamp,
    }
    result.update(overrides)
    return result


def test_empty_inputs_report_zero_counts_and_defined_metrics():
    """Tập trống trả số lượng 0, không công bố F1 hoàn hảo."""
    result = evaluate_events([], [])
    assert result["counts"] == {"ground_truth": 0, "predictions": 0, "tp": 0, "fp": 0, "fn": 0}
    assert result["metrics"] == {"precision": 0.0, "recall": 0.0, "f1": 0.0}


def test_perfect_match_ignores_run_id_and_includes_tolerance_boundary():
    """Nhãn và dự đoán khác run vẫn ghép tại đúng ngưỡng cho phép."""
    result = evaluate_events([_event("truth", 10, run_id="labels")], [_event("pred", 11, run_id="run-2")])
    assert result["counts"]["tp"] == 1
    assert result["metrics"]["f1"] == 1.0


def test_duplicate_prediction_is_false_positive_and_hours_are_explicit():
    """Một nhãn chỉ ghép một hồ sơ; hồ sơ dư phải làm giảm precision."""
    result = evaluate_events([_event("truth", 10)], [_event("pred", 10), _event("duplicate", 10.2)], observation_hours=0.5)
    assert result["counts"]["tp"] == 1
    assert result["counts"]["fp"] == 1
    assert result["metrics"]["precision"] == 0.5
    assert result["metrics"]["false_positives_per_hour"] == 2.0


@pytest.mark.parametrize("field,value", [("camera_id", "other-camera"), ("source_id", "other-clip"), ("event_type", "wrong_way"), ("passage_id", "other-vehicle")])
def test_incompatible_identity_or_type_cannot_match(field, value):
    """Cùng timestamp không đủ để ghép sai camera, video, loại hay xe."""
    result = evaluate_events([_event("truth", 10)], [_event("pred", 10, **{field: value})])
    assert (result["counts"]["tp"], result["counts"]["fp"], result["counts"]["fn"]) == (0, 1, 1)


def test_matching_maximizes_cardinality_before_time_error():
    """Tránh chọn cặp gần nhất trước rồi làm mất một cặp hợp lệ khác."""
    truths = [_event("truth-early", 0.0), _event("truth-late", 0.9)]
    predictions = [_event("pred-middle", 0.8), _event("pred-late", 1.8)]
    result = evaluate_events(truths, predictions, tolerance_seconds=1)
    assert result["counts"]["tp"] == 2
    assert result["counts"]["fp"] == result["counts"]["fn"] == 0
    assert evaluate_events(reversed(truths), reversed(predictions)) == result


def test_matching_minimizes_time_error_after_cardinality():
    """Khi chỉ có một nhãn, chọn dự đoán gần nhất để đối chiếu."""
    result = evaluate_events([_event("truth", 10)], [_event("far", 10.8), _event("close", 10.1)])
    assert result["matches"][0]["prediction_event_id"] == "close"


@pytest.mark.parametrize("timestamp", [-1, float("nan"), float("inf"), True, "10"])
def test_invalid_source_time_is_rejected(timestamp):
    """Thời gian sai kiểu hoặc không hữu hạn phải báo lỗi đầu vào."""
    with pytest.raises(ValueError):
        evaluate_events([_event("truth", timestamp)], [])


@pytest.mark.parametrize("tolerance", [-1, float("nan"), float("inf"), True])
def test_invalid_tolerance_is_rejected(tolerance):
    """Không chạy đánh giá với cửa sổ ghép không hợp lệ."""
    with pytest.raises(ValueError):
        evaluate_events([], [], tolerance_seconds=tolerance)


@pytest.mark.parametrize("hours", [0, -1, float("nan"), float("inf"), True])
def test_invalid_observation_hours_is_rejected(hours):
    """Mẫu số giờ quan sát cần có ý nghĩa trước khi tính FP/giờ."""
    with pytest.raises(ValueError):
        evaluate_events([], [], observation_hours=hours)


def test_duplicate_ids_or_blank_identity_are_rejected():
    """Từ chối đầu vào mơ hồ thay vì âm thầm gộp bản ghi."""
    with pytest.raises(ValueError, match="event_id"):
        evaluate_events([_event("same", 1), _event("same", 2)], [])
    with pytest.raises(ValueError, match="passage_id"):
        evaluate_events([], [_event("pred", 1, passage_id=" ")])


def test_cli_writes_inspectable_report(tmp_path):
    """Lệnh đánh giá xuất JSON với nguồn đầu vào và các cặp ghép."""
    truth_path, prediction_path = tmp_path / "truth.json", tmp_path / "predictions.json"
    truth_path.write_text(json.dumps([_event("truth", 10)]), encoding="utf-8")
    prediction_path.write_text(json.dumps([_event("pred", 10.2)]), encoding="utf-8")
    output = tmp_path / "reports" / "metrics.json"
    assert main(["--ground-truth", str(truth_path), "--predictions", str(prediction_path), "--output", str(output)]) == 0
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["counts"]["tp"] == 1
    assert report["inputs"]["ground_truth_path"] == str(truth_path.resolve())


def test_cli_rejects_overwriting_input(tmp_path):
    """Nhập nhầm output không được làm thay đổi tệp nhãn gốc."""
    path = tmp_path / "truth.json"
    original = json.dumps([_event("truth", 10)])
    path.write_text(original, encoding="utf-8")
    with pytest.raises(SystemExit) as error:
        main(["--ground-truth", str(path), "--predictions", str(path), "--output", str(path)])
    assert error.value.code == 2
    assert path.read_text(encoding="utf-8") == original
