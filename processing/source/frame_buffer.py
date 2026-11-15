"""
Bộ đệm FIFO giữ các khung hình gần nhất trong RAM để thử nghiệm dựng bằng chứng.
Giới hạn hiện tính theo số frame, chưa có TTL thời gian hoặc lưu video nén.
"""
from collections import OrderedDict
from typing import Optional, Tuple
import numpy as np
from processing.contracts.frame_record import FrameRecord


class FrameBufferExpiredError(Exception):
    """Ném ra khi yêu cầu truy cập khung hình đã bị xoay vòng xóa khỏi bộ đệm (T17)"""
    pass


class RingFrameBuffer:
    """Lưu bản sao ảnh theo sequence trong một run/epoch, không lưu bền trên đĩa."""

    def __init__(self, max_frames: int = 150):
        """Đặt dung lượng frame; caller chịu trách nhiệm chọn theo FPS và RAM."""
        self.max_frames = max_frames
        self.buffer: OrderedDict[int, Tuple[FrameRecord, np.ndarray]] = OrderedDict()

    def put(self, record: FrameRecord, frame: np.ndarray) -> None:
        """Đưa một khung hình mới vào bộ đệm vòng"""
        if len(self.buffer) >= self.max_frames:
            # Xóa khung hình cũ nhất (FIFO)
            self.buffer.popitem(last=False)
        self.buffer[record.frame_sequence] = (record, frame.copy())

    def get(self, frame_sequence: int) -> Tuple[FrameRecord, np.ndarray]:
        """Truy xuất khung hình theo số thứ tự frame_sequence"""
        if frame_sequence not in self.buffer:
            raise FrameBufferExpiredError(
                f"Khung hình sequence {frame_sequence} đã bị hết hạn khỏi bộ đệm vòng (max_frames={self.max_frames})."
            )
        return self.buffer[frame_sequence]

    def get_range(self, start_seq: int, end_seq: int) -> list[Tuple[FrameRecord, np.ndarray]]:
        """Lấy các frame còn tồn tại trong khoảng; frame thiếu hiện bị bỏ qua."""
        result = []
        for seq in range(start_seq, end_seq + 1):
            if seq in self.buffer:
                result.append(self.buffer[seq])
        return result

    def clear(self) -> None:
        """Xóa ảnh và tham chiếu khi kết thúc run hoặc chuyển epoch."""
        self.buffer.clear()

