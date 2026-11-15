"""Kiểm tra timestamp nguồn bằng video CFR thật, không dùng model hay dữ liệu ngoài.

Khác với test công thức lịch sử, test này thực sự encode, decode và sampling qua
VideoFileSource để kiểm chứng phần đọc nguồn của T12 trong môi trường hiện tại.
"""

import numpy as np
import pytest

cv2 = pytest.importorskip("cv2", reason="Kiểm thử đọc video thật cần OpenCV.")

from processing.source.video_file import VideoFileSource


def test_video_source_cfr_metadata_sampling_timestamps_and_release(tmp_path):
    """Video 25 FPS giữ timestamp tại sequence chung khi đổi stride và đóng decoder."""
    video_path = tmp_path / "cfr_source.avi"
    width, height, fps, frame_count = 32, 24, 25.0, 12
    writer = cv2.VideoWriter(
        str(video_path), cv2.VideoWriter_fourcc(*"MJPG"), fps, (width, height)
    )
    if not writer.isOpened():
        writer.release()
        pytest.skip("Môi trường không có encoder MJPG cho video AVI kiểm thử.")
    try:
        # Nội dung thay đổi theo frame để tạo video hợp lệ; không so pixel sau nén.
        for sequence in range(frame_count):
            image = np.full((height, width, 3), sequence * 15, dtype=np.uint8)
            cv2.rectangle(image, (2, 2), (10 + sequence, 12), (0, 180, 255), 1)
            writer.write(image)
    finally:
        writer.release()

    full_source = VideoFileSource(str(video_path), "run-cfr-full", "camera-test")
    full_capture = None
    try:
        metadata = full_source.open()
        full_capture = full_source.cap
        assert metadata["width"] == width and metadata["height"] == height
        assert metadata["fps"] == pytest.approx(fps)
        assert metadata["total_frames"] == frame_count
        assert metadata["duration_sec"] == pytest.approx(frame_count / fps)
        full_frames = list(full_source.read_frames(stride=1))
        assert len(full_frames) == frame_count
        assert all(image.shape[:2] == (height, width) for _, image in full_frames)
    finally:
        full_source.close()

    assert full_source.cap is None
    assert full_capture is not None and not full_capture.isOpened()

    sampled_source = VideoFileSource(str(video_path), "run-cfr-sampled", "camera-test")
    sampled_capture = None
    try:
        sampled_source.open()
        sampled_capture = sampled_source.cap
        sampled_frames = list(sampled_source.read_frames(stride=2))
    finally:
        sampled_source.close()

    assert sampled_source.cap is None
    assert sampled_capture is not None and not sampled_capture.isOpened()
    full_timestamps = {record.frame_sequence: record.source_timestamp for record, _ in full_frames}
    sampled_records = [record for record, _ in sampled_frames]
    assert [record.frame_sequence for record in sampled_records] == list(range(0, frame_count, 2))
    for record in sampled_records:
        assert record.source_timestamp == pytest.approx(full_timestamps[record.frame_sequence], abs=1e-4)
        assert record.source_timestamp == pytest.approx(record.frame_sequence / fps, abs=1e-4)
        assert (record.width, record.height) == (width, height)
