"""
Quản lý Vòng đời Lượt xe (Passage Manager - FR13)
Hiện ánh xạ track ID sang passage ID trong RAM. Liên kết sau mất dấu chỉ xảy ra
khi caller đã xác định cặp ID cũ/mới và gọi associate_lost_track; chưa tự ghép
bằng không gian, thời gian hoặc lớp xe.
"""
from typing import Dict, Optional, Tuple


class PassageManager:
    """Quản lý bảng ánh xạ ID cho một run; tạo mới instance khi đổi nguồn/epoch."""

    def __init__(self, run_id: str):
        """Khởi tạo bộ sinh passage và bảng ánh xạ chưa có dữ liệu."""
        self.run_id = run_id
        self.track_to_passage: Dict[int, str] = {}
        self.passage_counter = 1

    def get_or_create_passage(
        self,
        track_id: int,
        vehicle_class: str,
        current_point: Tuple[float, float],
        source_timestamp: float
    ) -> str:
        """
        Lấy passage_id hiện tại của track_id hoặc tạo mới nếu phương tiện mới xuất hiện
        Các tham số vị trí/thời gian/lớp giữ chỗ cho bước liên kết tự động về sau.
        """
        if track_id in self.track_to_passage:
            return self.track_to_passage[track_id]

        new_passage_id = f"PSG_{self.run_id}_{self.passage_counter:04d}"
        self.passage_counter += 1
        self.track_to_passage[track_id] = new_passage_id
        return new_passage_id

    def associate_lost_track(self, old_track_id: int, new_track_id: int) -> None:
        """
        Gán lại passage khi caller đã xác định hai track thuộc cùng một lượt xe.
        Hàm không tự suy ra old_track_id/new_track_id và chưa được gọi bởi baseline.
        """
        if old_track_id in self.track_to_passage:
            existing_passage_id = self.track_to_passage[old_track_id]
            self.track_to_passage[new_track_id] = existing_passage_id

