"""Theo dõi baseline bằng IoU hai giai đoạn; chưa phải thuật toán ByteTrack tham chiếu.

Detector thường đổi nhãn qua lại giữa các lớp xe gần nhau (car/truck/bus) trên
cùng một xe. Nếu bắt buộc trùng lớp khi ghép, mỗi lần đổi nhãn sinh track ID mới,
passage mới và có thể đếm trùng. Vì vậy các lớp xe được ghép chung một nhóm và
nhãn của track lấy theo bỏ phiếu đa số; người đi bộ vẫn tách riêng khỏi xe.
"""
from collections import Counter
from typing import List, Dict, Tuple
from ai.tracking.base import BaseTracker
from processing.contracts.detection_record import DetectionRecord
from processing.contracts.track_record import TrackRecord, TrajectoryPoint


def calculate_iou(box1: Tuple[float, float, float, float], box2: Tuple[float, float, float, float]) -> float:
    """Tính Intersection over Union giữa hai hộp bao [x1, y1, x2, y2]"""
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])

    inter_area = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    if inter_area <= 0.0:
        return 0.0

    box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
    box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union_area = box1_area + box2_area - inter_area
    if union_area <= 0.0:
        return 0.0

    return inter_area / union_area


# Các lớp được phép ghép lẫn nhau; lớp ngoài nhóm chỉ ghép với chính nó.
VEHICLE_CLASS_NAMES = frozenset({"motorcycle", "car", "bus", "truck"})


def classes_compatible(track_class: str, det_class: str) -> bool:
    """Cùng lớp, hoặc cùng thuộc nhóm phương tiện có thể bị detector nhầm nhãn."""
    if track_class == det_class:
        return True
    return track_class in VEHICLE_CLASS_NAMES and det_class in VEHICLE_CLASS_NAMES


class InternalTrack:
    """Trạng thái một xe, giữ lịch sử hữu hạn để giới hạn RAM."""

    def __init__(self, track_id: int, det: DetectionRecord, frame_seq: int, source_ts: float, history_size: int):
        """Khởi tạo một track mới từ detection có độ tin cậy cao."""
        self.history_size = history_size
        self.track_id = track_id
        self.class_id = det.class_id
        self.class_name = det.class_name
        # Phiếu theo (class_name, class_id); dùng độ tin cậy làm trọng số.
        self.class_votes: Counter = Counter({(det.class_name, det.class_id): det.confidence})
        self.current_bbox = det.bbox_xyxy
        self.confidence = det.confidence
        self.frames_lost = 0
        self.state = "active"
        
        # Điểm đại diện: chính giữa đáy hộp bao
        x1, y1, x2, y2 = det.bbox_xyxy
        rep_pt = ((x1 + x2) / 2.0, y2)
        self.representative_point = rep_pt
        
        self.trajectory: List[TrajectoryPoint] = [
            TrajectoryPoint(
                frame_sequence=frame_seq,
                source_timestamp=source_ts,
                point=rep_pt,
                bbox_xyxy=det.bbox_xyxy
            )
        ]

    def update(self, det: DetectionRecord, frame_seq: int, source_ts: float):
        """Cập nhật quan sát và bỏ các điểm cũ ngoài cửa sổ lịch sử."""
        self._vote_class(det)
        self.current_bbox = det.bbox_xyxy
        self.confidence = det.confidence
        self.frames_lost = 0
        self.state = "active"
        
        x1, y1, x2, y2 = det.bbox_xyxy
        rep_pt = ((x1 + x2) / 2.0, y2)
        self.representative_point = rep_pt
        
        self.trajectory.append(
            TrajectoryPoint(
                frame_sequence=frame_seq,
                source_timestamp=source_ts,
                point=rep_pt,
                bbox_xyxy=det.bbox_xyxy
            )
        )

        self.trajectory = self.trajectory[-self.history_size:]

    def _vote_class(self, det: DetectionRecord) -> None:
        """Cộng phiếu và chỉ đổi nhãn khi lớp khác vượt hẳn lớp hiện tại."""
        self.class_votes[(det.class_name, det.class_id)] += det.confidence
        current_key = (self.class_name, self.class_id)
        best_key, best_score = self.class_votes.most_common(1)[0]
        # Hòa phiếu giữ nhãn cũ để class_name của track không nhấp nháy.
        if best_key != current_key and best_score > self.class_votes[current_key]:
            self.class_name, self.class_id = best_key

    def mark_missed(self, max_lost_frames: int):
        """Đánh dấu mất quan sát theo ngưỡng được cấu hình cho tracker."""
        self.frames_lost += 1
        if self.frames_lost > max_lost_frames:
            self.state = "finished"
        else:
            self.state = "lost"


class IoUTracker(BaseTracker):
    """
    Baseline ghép tham lam theo IoU, có hai ngưỡng độ tin cậy.
    Không có Kalman/linear assignment; dùng tên IoU để đối chứng trung thực.
    """
    def __init__(
        self,
        iou_threshold: float = 0.45,
        max_lost_frames: int = 30,
        history_size: int = 250,
        *,
        high_conf_threshold: float = 0.5,
        low_conf_threshold: float = 0.2,
        low_iou_threshold: float = 0.3,
    ):
        """Cấu hình độ chồng lấn, tuổi mất dấu, lịch sử và hai ngưỡng độ tin cậy.

        Detection >= high_conf_threshold được ghép trước và được tạo track mới;
        detection trong [low_conf_threshold, high_conf_threshold) chỉ dùng để nối
        track đang có với ngưỡng IoU low_iou_threshold.
        """
        if not 0.0 < iou_threshold <= 1.0 or not 0.0 < low_iou_threshold <= 1.0:
            raise ValueError("iou_threshold và low_iou_threshold phải trong khoảng (0, 1].")
        if not 0.0 <= low_conf_threshold <= high_conf_threshold <= 1.0:
            raise ValueError("Cần 0 <= low_conf_threshold <= high_conf_threshold <= 1.")
        if max_lost_frames < 0 or history_size < 2:
            raise ValueError("max_lost_frames >= 0 và history_size >= 2.")
        self.history_size = history_size
        self.iou_threshold = iou_threshold
        self.high_conf_threshold = high_conf_threshold
        self.low_conf_threshold = low_conf_threshold
        self.low_iou_threshold = low_iou_threshold
        self.max_lost_frames = max_lost_frames
        self.next_track_id = 1
        self.tracks: Dict[int, InternalTrack] = {}

    def reset(self) -> None:
        """Xóa toàn bộ state khi bắt đầu run/epoch mới."""
        self.next_track_id = 1
        self.tracks.clear()

    def update(
        self,
        detections: List[DetectionRecord],
        frame_sequence: int,
        source_timestamp: float
    ) -> List[TrackRecord]:
        """Ghép detections hiện tại và trả trạng thái active/lost của mỗi track."""
        # Hai nhóm độ tin cậy phục vụ baseline, không thay thế ByteTrack chuẩn.
        high_dets = [d for d in detections if d.confidence >= self.high_conf_threshold]
        low_dets = [
            d for d in detections
            if self.low_conf_threshold <= d.confidence < self.high_conf_threshold
        ]

        unmatched_tracks = list(self.tracks.keys())
        unmatched_high_dets = list(range(len(high_dets)))

        # Giai đoạn 1: Ghép cặp tracks hiện tại với high-confidence detections
        matched_pairs: List[Tuple[int, int]] = []
        for t_id in list(unmatched_tracks):
            t = self.tracks[t_id]
            best_iou = 0.0
            best_det_idx = -1
            for d_idx in unmatched_high_dets:
                d = high_dets[d_idx]
                if not classes_compatible(t.class_name, d.class_name):
                    continue
                iou = calculate_iou(t.current_bbox, d.bbox_xyxy)
                if iou > best_iou:
                    best_iou = iou
                    best_det_idx = d_idx

            if best_iou >= self.iou_threshold and best_det_idx != -1:
                matched_pairs.append((t_id, best_det_idx))
                unmatched_tracks.remove(t_id)
                unmatched_high_dets.remove(best_det_idx)

        # Cập nhật các tracks đã ghép thành công ở vòng 1
        for t_id, d_idx in matched_pairs:
            self.tracks[t_id].update(high_dets[d_idx], frame_sequence, source_timestamp)

        # Giai đoạn 2: Ghép cặp các tracks chưa tìm thấy với low-confidence detections
        unmatched_low_dets = list(range(len(low_dets)))
        matched_low_pairs: List[Tuple[int, int]] = []
        for t_id in list(unmatched_tracks):
            t = self.tracks[t_id]
            best_iou = 0.0
            best_det_idx = -1
            for d_idx in unmatched_low_dets:
                d = low_dets[d_idx]
                if not classes_compatible(t.class_name, d.class_name):
                    continue
                iou = calculate_iou(t.current_bbox, d.bbox_xyxy)
                if iou > best_iou:
                    best_iou = iou
                    best_det_idx = d_idx

            if best_iou >= self.low_iou_threshold and best_det_idx != -1:
                matched_low_pairs.append((t_id, best_det_idx))
                unmatched_tracks.remove(t_id)
                unmatched_low_dets.remove(best_det_idx)

        for t_id, d_idx in matched_low_pairs:
            self.tracks[t_id].update(low_dets[d_idx], frame_sequence, source_timestamp)

        # Đánh dấu tracks bị mất dấu trong khung hình này
        for t_id in unmatched_tracks:
            self.tracks[t_id].mark_missed(self.max_lost_frames)

        # Khởi tạo tracks mới từ các high detections còn sót lại
        for d_idx in unmatched_high_dets:
            new_track = InternalTrack(self.next_track_id, high_dets[d_idx], frame_sequence, source_timestamp, self.history_size)
            self.tracks[self.next_track_id] = new_track
            self.next_track_id += 1

        # Xóa các tracks đã hết thời gian chờ (finished)
        self.tracks = {t_id: t for t_id, t in self.tracks.items() if t.state != "finished"}

        # Chuyển đổi sang danh sách TrackRecord trả về
        result: List[TrackRecord] = []
        for t in self.tracks.values():
            result.append(
                TrackRecord(
                    track_id=t.track_id,
                    class_id=t.class_id,
                    class_name=t.class_name,
                    current_bbox=t.current_bbox,
                    representative_point=t.representative_point,
                    confidence=t.confidence,
                    state=t.state,
                    frames_lost=t.frames_lost,
                    trajectory=list(t.trajectory)
                )
            )

        return result
