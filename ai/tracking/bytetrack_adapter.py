"""Tên import tương thích cho bộ khung cũ; thuật toán thực tế là IoUTracker.

Dùng ai.tracking.iou_tracker.IoUTracker trong mã mới. ByteTrack tham chiếu sẽ
được tích hợp bằng adapter riêng khi thực hiện thí nghiệm so sánh tracker.
"""

import warnings

from ai.tracking.iou_tracker import IoUTracker, calculate_iou


class ByteTrackAdapter(IoUTracker):
    """Giữ tương thích mã cũ và cảnh báo rõ tên thuật toán chưa chính xác."""

    def __init__(self, *args, **kwargs):
        """Chuyển toàn bộ tham số sang IoUTracker, không đổi hành vi ghép."""
        warnings.warn(
            "ByteTrackAdapter hiện là IoU baseline; hãy dùng IoUTracker.",
            DeprecationWarning,
            stacklevel=2,
        )
        super().__init__(*args, **kwargs)


__all__ = ["ByteTrackAdapter", "calculate_iou"]

