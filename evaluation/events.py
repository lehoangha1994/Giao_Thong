"""Ghép sự kiện dự đoán với nhãn chuẩn và tính chỉ số ở cấp sự kiện.

Mỗi nhóm gồm cùng nguồn, camera, loại sự kiện và đối tượng đã đối chiếu.
Ghép một-một tối đa số cặp hợp lệ, sau đó tối thiểu tổng sai lệch thời gian.
Không dùng run_id để ghép vì nhãn và các lần chạy có thể có run khác nhau.
"""

from dataclasses import dataclass
from math import isfinite
from typing import Any, Iterable, Mapping


@dataclass(frozen=True)
class EventSample:
    """Bản ghi đánh giá; passage_id là ID đối tượng chuẩn đã được đối chiếu."""

    event_id: str
    event_type: str
    camera_id: str
    source_id: str
    passage_id: str
    crossing_timestamp: float

    def __post_init__(self) -> None:
        """Từ chối định danh trống và thời gian âm, NaN hoặc vô cực."""
        for field_name in ("event_id", "event_type", "camera_id", "source_id", "passage_id"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} phải là chuỗi không rỗng.")
        if isinstance(self.crossing_timestamp, bool) or not isinstance(
            self.crossing_timestamp, (int, float)
        ):
            raise ValueError("crossing_timestamp phải là số giây từ nguồn.")
        if not isfinite(self.crossing_timestamp) or self.crossing_timestamp < 0:
            raise ValueError("crossing_timestamp phải hữu hạn và không âm.")

    @classmethod
    def from_mapping(cls, record: Mapping[str, Any]) -> "EventSample":
        """Đọc các trường cần thiết; metadata như run_id được giữ ngoài phép ghép."""
        required = (
            "event_id", "event_type", "camera_id", "source_id", "passage_id",
            "crossing_timestamp",
        )
        missing = [name for name in required if name not in record]
        if missing:
            raise ValueError(f"Bản ghi đánh giá thiếu trường: {', '.join(missing)}.")
        return cls(**{name: record[name] for name in required})

    @property
    def matching_key(self) -> tuple[str, str, str, str]:
        """Giới hạn phép ghép trong đúng video, camera, loại và đối tượng."""
        return self.source_id, self.camera_id, self.event_type, self.passage_id


def _read_samples(
    records: Iterable[EventSample | Mapping[str, Any]], label: str
) -> list[EventSample]:
    """Chuẩn hóa đầu vào và kiểm tra event_id duy nhất trong từng tập."""
    samples = []
    seen = set()
    for record in records:
        if isinstance(record, EventSample):
            sample = record
        elif isinstance(record, Mapping):
            sample = EventSample.from_mapping(record)
        else:
            raise ValueError(f"Mỗi phần tử {label} phải là một object JSON.")
        if sample.event_id in seen:
            raise ValueError(f"event_id bị lặp trong {label}: {sample.event_id}.")
        seen.add(sample.event_id)
        samples.append(sample)
    return samples


def _is_better(candidate: tuple[int, float], current: tuple[int, float]) -> bool:
    """Ưu tiên số cặp, rồi mới so tổng sai lệch thời gian."""
    return candidate[0] > current[0] or (
        candidate[0] == current[0] and candidate[1] < current[1]
    )


def _match_group(
    truths: list[EventSample], predictions: list[EventSample], tolerance: float
) -> list[tuple[EventSample, EventSample]]:
    """Quy hoạch động trên chuỗi thời gian đã sắp; chi phí O(n*m) mỗi nhóm.

Với khoảng cách tuyệt đối trên trục thời gian, tồn tại nghiệm tối ưu không
chéo thứ tự. Do đó ba lựa chọn bỏ nhãn, bỏ dự đoán hoặc ghép đủ để tìm số
cặp lớn nhất và tổng sai lệch nhỏ nhất. Sắp theo timestamp rồi event_id
giúp kết quả ổn định khi thứ tự đầu vào thay đổi.
"""
    truths = sorted(truths, key=lambda item: (item.crossing_timestamp, item.event_id))
    predictions = sorted(
        predictions, key=lambda item: (item.crossing_timestamp, item.event_id)
    )
    rows, columns = len(truths), len(predictions)
    scores = [[(0, 0.0) for _ in range(columns + 1)] for _ in range(rows + 1)]
    decisions = [["" for _ in range(columns + 1)] for _ in range(rows + 1)]

    for i in range(1, rows + 1):
        for j in range(1, columns + 1):
            best = scores[i - 1][j]
            decision = "skip_truth"
            if _is_better(scores[i][j - 1], best):
                best, decision = scores[i][j - 1], "skip_prediction"
            difference = abs(
                truths[i - 1].crossing_timestamp - predictions[j - 1].crossing_timestamp
            )
            if difference <= tolerance:
                previous = scores[i - 1][j - 1]
                paired = (previous[0] + 1, previous[1] + difference)
                if _is_better(paired, best) or paired == best:
                    best, decision = paired, "match"
            scores[i][j], decisions[i][j] = best, decision

    matches = []
    i, j = rows, columns
    while i > 0 and j > 0:
        decision = decisions[i][j]
        if decision == "match":
            matches.append((truths[i - 1], predictions[j - 1]))
            i, j = i - 1, j - 1
        elif decision == "skip_prediction":
            j -= 1
        else:
            i -= 1
    return list(reversed(matches))


def evaluate_events(
    ground_truth: Iterable[EventSample | Mapping[str, Any]],
    predictions: Iterable[EventSample | Mapping[str, Any]],
    *,
    tolerance_seconds: float = 1.0,
    observation_hours: float | None = None,
) -> dict[str, Any]:
    """Tính TP/FP/FN, Precision/Recall/F1 và trả danh sách ghép để kiểm toán.

Mọi hồ sơ dự đoán không ghép được, kể cả hồ sơ dư của cùng một xe, là FP.
Mẫu số bằng 0 cho kết quả chỉ số bằng 0.0; số lượng luôn được trả kèm.
Chỉ tính FP/giờ khi người dùng cung cấp tổng giờ quan sát hợp lệ.
"""
    if isinstance(tolerance_seconds, bool) or not isinstance(tolerance_seconds, (int, float)):
        raise ValueError("tolerance_seconds phải là số hữu hạn không âm.")
    if not isfinite(tolerance_seconds) or tolerance_seconds < 0:
        raise ValueError("tolerance_seconds phải là số hữu hạn không âm.")
    if observation_hours is not None and (
        isinstance(observation_hours, bool)
        or not isinstance(observation_hours, (int, float))
        or not isfinite(observation_hours)
        or observation_hours <= 0
    ):
        raise ValueError("observation_hours phải hữu hạn và lớn hơn 0.")

    truths = _read_samples(ground_truth, "ground_truth")
    predicted = _read_samples(predictions, "predictions")
    truth_groups: dict[tuple[str, str, str, str], list[EventSample]] = {}
    prediction_groups: dict[tuple[str, str, str, str], list[EventSample]] = {}
    for item in truths:
        truth_groups.setdefault(item.matching_key, []).append(item)
    for item in predicted:
        prediction_groups.setdefault(item.matching_key, []).append(item)

    matches = []
    for key in sorted(truth_groups.keys() & prediction_groups.keys()):
        matches.extend(_match_group(truth_groups[key], prediction_groups[key], tolerance_seconds))
    matched_truth = {truth.event_id for truth, _ in matches}
    matched_predictions = {prediction.event_id for _, prediction in matches}
    tp = len(matches)
    fp, fn = len(predicted) - tp, len(truths) - tp
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0

    # Không coi tỷ lệ hồ sơ dư là tỷ lệ trùng: FP còn gồm sai loại/sai xe.
    metrics = {"precision": precision, "recall": recall, "f1": f1}
    if observation_hours is not None:
        metrics["false_positives_per_hour"] = fp / observation_hours
    return {
        "schema_version": "1.0",
        "matching": {
            "fields": ["source_id", "camera_id", "event_type", "passage_id"],
            "tolerance_seconds": tolerance_seconds,
            "objective": "maximum_pairs_then_minimum_absolute_time_error",
            "zero_denominator_value": 0.0,
        },
        "observation_hours": observation_hours,
        "counts": {"ground_truth": len(truths), "predictions": len(predicted), "tp": tp, "fp": fp, "fn": fn},
        "metrics": metrics,
        "matches": [
            {
                "ground_truth_event_id": truth.event_id,
                "prediction_event_id": prediction.event_id,
                "absolute_time_error_seconds": abs(truth.crossing_timestamp - prediction.crossing_timestamp),
            }
            for truth, prediction in matches
        ],
        "unmatched_ground_truth_ids": sorted(item.event_id for item in truths if item.event_id not in matched_truth),
        "unmatched_prediction_ids": sorted(item.event_id for item in predicted if item.event_id not in matched_predictions),
    }
