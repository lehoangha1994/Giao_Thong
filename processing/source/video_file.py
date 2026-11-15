"""
Module Đọc Video Tệp Offline (VideoFileSource - FR01)
Đọc metadata và timestamp do OpenCV cung cấp, dùng frame/FPS khi timestamp thiếu.
Đây là nguồn file offline; kết nối RTSP và phục hồi epoch là phần triển khai riêng.
"""
import os
from typing import Generator, Tuple, Optional, Dict, Any
import cv2
import numpy as np
from processing.contracts.frame_record import FrameRecord


class VideoFileSource:
    """Nguồn video cục bộ, sinh từng ảnh BGR kèm FrameRecord theo thời gian nguồn."""

    def __init__(self, file_path: str, run_id: str, camera_id: str, stream_epoch: int = 1):
        """Gắn nguồn với phạm vi run/camera/epoch trước khi mở decoder."""
        self.file_path = file_path
        self.run_id = run_id
        self.camera_id = camera_id
        self.stream_epoch = stream_epoch
        self.cap: Optional[cv2.VideoCapture] = None
        self.fps: float = 25.0
        self.width: int = 0
        self.height: int = 0
        self.total_frames: int = 0

    def open(self) -> Dict[str, Any]:
        """Mở video và trả FPS, độ phân giải, số frame cùng thời lượng ước tính."""
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"Tệp video không tồn tại: {self.file_path}")

        self.cap = cv2.VideoCapture(self.file_path)
        if not self.cap.isOpened():
            raise ValueError(f"Không thể mở tệp video hoặc codec không được hỗ trợ: {self.file_path}")

        self.fps = float(self.cap.get(cv2.CAP_PROP_FPS))
        if self.fps <= 0.0 or np.isnan(self.fps):
            self.fps = 25.0

        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))

        return {
            "file_path": self.file_path,
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "total_frames": self.total_frames,
            "duration_sec": self.total_frames / self.fps if self.fps > 0 else 0.0
        }

    def read_frames(self, stride: int = 1) -> Generator[Tuple[FrameRecord, np.ndarray], None, None]:
        """
        Duyệt qua các khung hình của video.
        stride=1: duyệt toàn bộ khung hình; stride>1: lấy mẫu cách khung hình (sampling).
        """
        if self.cap is None or not self.cap.isOpened():
            self.open()

        frame_seq = 0
        time_base = f"1/{int(round(self.fps))}"

        while True:
            ret, frame = self.cap.read()
            if not ret or frame is None:
                break

            if frame_seq % stride == 0:
                # Tính toán source_timestamp dựa trên PTS hoặc frame_seq / fps
                source_ts = float(self.cap.get(cv2.CAP_PROP_POS_MSEC)) / 1000.0
                if source_ts <= 0.0 and frame_seq > 0:
                    source_ts = frame_seq / self.fps

                frame_record = FrameRecord(
                    schema_version="1.0",
                    run_id=self.run_id,
                    camera_id=self.camera_id,
                    stream_epoch=self.stream_epoch,
                    frame_sequence=frame_seq,
                    source_timestamp=round(source_ts, 4),
                    time_base=time_base,
                    width=self.width,
                    height=self.height
                )
                yield frame_record, frame

            frame_seq += 1

    def close(self):
        """Giải phóng decoder; pipeline gọi cả khi xử lý thành công hoặc thất bại."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None

