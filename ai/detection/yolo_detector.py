"""Adapter YOLO; ánh xạ theo tên lớp của checkpoint thay vì mã COCO cố định."""

import os
from typing import List, Optional
import numpy as np
from ai.detection.base import BaseDetector
from processing.contracts.detection_record import DetectionRecord


# Mã lớp nội bộ ổn định; thứ tự lớp trong checkpoint có thể khác hoàn toàn.
TRAFFIC_CLASS_IDS = {
    "motorcycle": 0,
    "car": 1,
    "bus": 2,
    "truck": 3,
    "person": 4,
}


class YOLODetector(BaseDetector):
    """
    Bộ điều hợp phát hiện đối tượng sử dụng Ultralytics YOLOv8/v11
    """
    def __init__(self, model_version: str = "yolov8s_v1.0"):
        """Khởi tạo adapter; chưa tải thư viện nặng hay checkpoint ở bước import."""
        self.model_version = model_version
        self.model = None
        self.device = "cpu"
        self.is_loaded = False

    def load_model(self, model_path: str, device: str = "cpu") -> None:
        """Nạp checkpoint cục bộ và giữ nguyên hệ tên lớp do model cung cấp."""
        self.device = device
        if not os.path.exists(model_path):
            raise FileNotFoundError(
                f"Model checkpoint không tồn tại tại '{model_path}'. "
                f"Vui lòng tải trọng số hoặc cấu hình đúng MODELS_CHECKPOINT_DIR."
            )
        try:
            from ultralytics import YOLO
            self.model = YOLO(model_path)
            self.model.to(self.device)
            self.is_loaded = True
        except ImportError:
            raise ImportError("Thư viện 'ultralytics' chưa được cài đặt trong môi trường Python.")
        except Exception as e:
            raise RuntimeError(f"Lỗi khi nạp mô hình YOLO từ '{model_path}': {str(e)}")

    def detect(self, image: np.ndarray, conf_threshold: float = 0.35) -> List[DetectionRecord]:
        """Đổi đầu ra YOLO thành hợp đồng chung, giữ cả tọa độ pixel và chuẩn hóa."""
        if not self.is_loaded or self.model is None:
            raise RuntimeError("Mô hình chưa được nạp (Model unavailable). Hãy gọi load_model trước khi detect.")

        h, w = image.shape[:2]
        results = self.model(image, conf=conf_threshold, device=self.device, verbose=False)
        
        detections: List[DetectionRecord] = []
        if len(results) == 0:
            return detections

        boxes = results[0].boxes
        if boxes is None:
            return detections

        for box in boxes:
            cls_id_raw = int(box.cls[0].item())
            conf = float(box.conf[0].item())

            # COCO và checkpoint fine-tune có thể dùng thứ tự class_id khác nhau.
            # Tên lớp quyết định ánh xạ; xe đạp không bị biến thành người.
            names = self.model.names
            target_class = str(names[cls_id_raw]).strip().lower()
            if target_class in TRAFFIC_CLASS_IDS:
                
                target_cls_id = TRAFFIC_CLASS_IDS.get(target_class, 4)
                
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                bbox_norm = (x1 / w, y1 / h, x2 / w, y2 / h)
                
                detections.append(
                    DetectionRecord(
                        class_id=target_cls_id,
                        class_name=target_class,
                        confidence=conf,
                        bbox_xyxy=(x1, y1, x2, y2),
                        bbox_norm=bbox_norm,
                        model_version=self.model_version
                    )
                )

        return detections

