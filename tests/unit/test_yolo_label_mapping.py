"""Kiểm tra hợp đồng nhãn detector bằng đầu ra mô phỏng, không tải YOLO."""

from types import SimpleNamespace

import numpy as np

from ai.detection.yolo_detector import YOLODetector


class ModelFixture:
    """Model giả cho phép thay thứ tự tên lớp như checkpoint fine-tune."""

    def __init__(self, names):
        """Ghi schema nhãn theo đúng thứ tự checkpoint cung cấp."""
        self.names = names

    def __call__(self, image, **kwargs):
        """Sinh một bbox cho mỗi lớp, tương thích adapter mà không cần Torch."""
        boxes = [SimpleNamespace(cls=np.array([index]), conf=np.array([0.9]),
                                 xyxy=np.array([[10, 10, 30, 30]]))
                 for index in range(len(self.names))]
        return [SimpleNamespace(boxes=boxes)]


def test_custom_class_order_uses_names_instead_of_coco_ids():
    """Checkpoint năm lớp không bị hiểu theo mã lớp COCO."""
    detector = YOLODetector()
    detector.model = ModelFixture({0: "motorcycle", 1: "car", 2: "bus", 3: "truck", 4: "person"})
    detector.is_loaded = True
    result = detector.detect(np.zeros((100, 100, 3), dtype=np.uint8))
    assert [item.class_name for item in result] == ["motorcycle", "car", "bus", "truck", "person"]
    assert [item.class_id for item in result] == [0, 1, 2, 3, 4]


def test_bicycle_is_not_reclassified_as_person():
    """Lớp ngoài phạm vi bị bỏ qua, không tạo người giả trong downstream."""
    detector = YOLODetector()
    detector.model = ModelFixture({0: "bicycle", 1: "person"})
    detector.is_loaded = True
    assert [item.class_name for item in detector.detect(np.zeros((100, 100, 3), dtype=np.uint8))] == ["person"]
