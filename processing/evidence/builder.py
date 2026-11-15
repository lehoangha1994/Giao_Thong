"""
Module Xây dựng Bằng chứng Độc lập (Evidence Builder - FR14)
Lưu trữ ảnh toàn cảnh chú thích (annotated), ảnh cắt phương tiện (crop) và video clip ngữ cảnh.
Đây là bản thử nghiệm chưa nối vào pipeline mặc định: FPS cố định, khoảng clip
có thể thiếu frame và kết quả ghi ảnh/video chưa được kiểm tra đầy đủ.
"""
import os
import cv2
import numpy as np
from typing import Tuple, Optional
from processing.contracts.event_record import EventRecord, EvidenceStatus
from processing.source.frame_buffer import RingFrameBuffer, FrameBufferExpiredError


class EvidenceBuilder:
    """Thử dựng media từ buffer; cần hoàn thiện I/O trước khi bật nghiệp vụ bằng chứng."""

    def __init__(self, storage_root: str = "./storage"):
        """Ghi nhớ thư mục gốc; dữ liệu media thuộc run, không lưu trong code."""
        self.storage_root = os.path.abspath(storage_root)

    def get_run_evidence_dir(self, run_id: str) -> str:
        """Tạo thư mục theo run; kiểm tra tiền tố hiện chưa thay thế commonpath an toàn."""
        evidence_dir = os.path.abspath(os.path.join(self.storage_root, "runs", run_id, "evidence"))
        if not evidence_dir.startswith(self.storage_root):
            raise PermissionError("Phát hiện nguy cơ tấn công Path Traversal ngoài storage_root.")
        os.makedirs(evidence_dir, exist_ok=True)
        return evidence_dir

    def build_evidence(
        self,
        event: EventRecord,
        frame_buffer: RingFrameBuffer,
        crossing_frame_seq: int,
        vehicle_bbox: Tuple[float, float, float, float]
    ) -> EventRecord:
        """
        Thử lưu ảnh/crop/clip, vehicle_bbox dùng pixel ảnh gốc.
        READY hiện chỉ là trạng thái thử nghiệm, chưa bảo đảm đủ clip hoặc ghi file thành công.
        """
        evidence_dir = self.get_run_evidence_dir(event.run_id)
        
        try:
            # 1. Trích xuất khung hình tại thời điểm vượt vạch
            frame_rec, raw_frame = frame_buffer.get(crossing_frame_seq)
            
            # 2. Tạo ảnh chú thích (Annotated Image)
            annotated_frame = raw_frame.copy()
            x1, y1, x2, y2 = map(int, vehicle_bbox)
            # Vẽ hộp bao đỏ quanh xe vi phạm
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
            label = f"{event.vehicle_class.upper()} - {event.event_type.value.upper()}"
            cv2.putText(annotated_frame, label, (x1, max(20, y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            annotated_filename = f"{event.event_id}_annotated.jpg"
            annotated_path = os.path.join(evidence_dir, annotated_filename)
            cv2.imwrite(annotated_path, annotated_frame)
            event.evidence_annotated_path = annotated_path

            # 3. Tạo ảnh cắt cận cảnh (Crop Image)
            h, w = raw_frame.shape[:2]
            crop_x1 = max(0, x1)
            crop_y1 = max(0, y1)
            crop_x2 = min(w, x2)
            crop_y2 = min(h, y2)
            crop_img = raw_frame[crop_y1:crop_y2, crop_x1:crop_x2]
            
            if crop_img.size > 0:
                crop_filename = f"{event.event_id}_crop.jpg"
                crop_path = os.path.join(evidence_dir, crop_filename)
                cv2.imwrite(crop_path, crop_img)
                event.evidence_crop_path = crop_path

            # 4. Bản thử nghiệm giả định 25 FPS, chưa đợi đủ 4 giây footage tương lai.
            fps = 25
            pre_frames = int(3.0 * fps)
            post_frames = int(4.0 * fps)
            start_seq = max(0, crossing_frame_seq - pre_frames)
            end_seq = crossing_frame_seq + post_frames

            clip_frames = frame_buffer.get_range(start_seq, end_seq)
            if clip_frames:
                clip_filename = f"{event.event_id}_clip.mp4"
                clip_path = os.path.join(evidence_dir, clip_filename)
                
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                h, w = clip_frames[0][1].shape[:2]
                writer = cv2.VideoWriter(clip_path, fourcc, fps, (w, h))
                for _, f in clip_frames:
                    writer.write(f)
                writer.release()
                event.evidence_clip_path = clip_path

            # Cần bổ sung kiểm tra imwrite/isOpened/độ phủ clip trước khi sử dụng thực tế.
            event.evidence_status = EvidenceStatus.READY

        except FrameBufferExpiredError as e:
            # T17: Khung hình hết hạn
            event.evidence_status = EvidenceStatus.FAILED
            event.rule_evidence["evidence_error"] = str(e)
        except Exception as e:
            # T22: Lỗi lưu trữ
            event.evidence_status = EvidenceStatus.FAILED
            event.rule_evidence["evidence_error"] = str(e)

        return event

