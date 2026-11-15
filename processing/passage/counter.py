"""
Bộ đếm lưu lượng trong RAM theo lượt xe, vạch và hướng (FR06, FR13).
Khóa tổng hợp chống đếm lại khi cùng passage đã được gán đúng; caller phải xử lý
đổi track ID. Khôi phục trạng thái sau restart cần tầng lưu trữ riêng.
"""
from typing import Dict, Set, Tuple, Any
from collections import defaultdict


class PassageCounter:
    """Tổng hợp lượt cắt vạch trong một run/camera/epoch độc lập."""

    def __init__(self, run_id: str, camera_id: str, stream_epoch: int = 1):
        """Tạo bộ đếm và tập khóa chống trùng riêng cho phạm vi nguồn hiện tại."""
        self.run_id = run_id
        self.camera_id = camera_id
        self.stream_epoch = stream_epoch
        
        # Khóa trong RAM: cùng passage/vạch/hướng/occurrence chỉ được cộng một lần.
        self._recorded_keys: Set[Tuple[str, str, int, str, str, str, int]] = set()
        
        # Thống kê phân loại theo vạch và nhóm phương tiện: Dict[line_id, Dict[direction, Dict[class_name, int]]]
        self.counts: Dict[str, Dict[str, Dict[str, int]]] = defaultdict(
            lambda: defaultdict(lambda: defaultdict(int))
        )

    def register_crossing(
        self,
        passage_id: str,
        line_id: str,
        direction: str,
        vehicle_class: str,
        occurrence: int = 1
    ) -> bool:
        """
        Ghi nhận một lượt cắt vạch. Trả về True nếu là lượt cắt mới hợp lệ, False nếu đã tồn tại (trùng lặp/retry).
        """
        dedup_key = (
            self.run_id,
            self.camera_id,
            self.stream_epoch,
            passage_id,
            line_id,
            direction,
            occurrence
        )

        if dedup_key in self._recorded_keys:
            # Đã được ghi nhận trước đó (Idempotent ignore)
            return False

        self._recorded_keys.add(dedup_key)
        self.counts[line_id][direction][vehicle_class] += 1
        return True

    def get_summary(self) -> Dict[str, Any]:
        """Xuất tổng kết số liệu đếm phương tiện"""
        summary = {}
        for line_id, dir_dict in self.counts.items():
            summary[line_id] = {}
            for direction, class_dict in dir_dict.items():
                summary[line_id][direction] = dict(class_dict)
                summary[line_id][direction]["total"] = sum(class_dict.values())
        return summary

