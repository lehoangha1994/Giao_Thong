"""Giao diện detector chung để pipeline thay YOLO bằng adapter hoặc fixture khác."""

from abc import ABC, abstractmethod
from typing import List, Any
import numpy as np
from processing.contracts.detection_record import DetectionRecord


class BaseDetector(ABC):
    """Lớp trừu tượng cho các bộ phát hiện đối tượng (Object Detectors)"""
    
    @abstractmethod
    def load_model(self, model_path: str, device: str = "cpu") -> None:
        """Tải mô hình và nạp trọng số"""
        pass
        
    @abstractmethod
    def detect(self, image: np.ndarray, conf_threshold: float = 0.35) -> List[DetectionRecord]:
        """Thực hiện phát hiện đối tượng trên 1 khung hình"""
        pass

