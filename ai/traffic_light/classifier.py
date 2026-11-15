"""
Module Nhận diện Trạng thái Đèn Giao thông (Traffic Light Classifier)
Phân tích ảnh vùng ROI đèn và xác định 4 trạng thái: red, yellow, green, unknown.
Baseline HSV từng frame, chưa có làm mịn theo thời gian; caller phải chọn ROI đúng luồng.
"""
from typing import Tuple, Optional
import numpy as np
import cv2


class TrafficLightClassifier:
    """
    Phân loại trạng thái màu đèn giao thông dựa trên phân tích không gian màu HSV
    """
    def __init__(self, min_saturation: int = 70, min_value: int = 100):
        """Đặt ngưỡng bão hòa/độ sáng theo thang HSV OpenCV từ 0 đến 255."""
        self.min_saturation = min_saturation
        self.min_value = min_value

    def classify_crop(self, light_crop: np.ndarray) -> str:
        """
        Nhận vào ảnh cắt vùng cụm đèn giao thông (BGR) và trả về 'red', 'yellow', 'green' hoặc 'unknown'
        """
        if light_crop is None or light_crop.size == 0:
            return "unknown"

        hsv = cv2.cvtColor(light_crop, cv2.COLOR_BGR2HSV)
        
        # Mặt nạ dải màu Đỏ (Red trong HSV có 2 dải: 0-10 và 160-180)
        mask_red1 = cv2.inRange(hsv, np.array([0, self.min_saturation, self.min_value]), np.array([10, 255, 255]))
        mask_red2 = cv2.inRange(hsv, np.array([160, self.min_saturation, self.min_value]), np.array([180, 255, 255]))
        mask_red = cv2.bitwise_or(mask_red1, mask_red2)

        # Mặt nạ dải màu Vàng (Yellow: 15-35)
        mask_yellow = cv2.inRange(hsv, np.array([15, self.min_saturation, self.min_value]), np.array([35, 255, 255]))

        # Mặt nạ dải màu Xanh lá (Green: 40-90)
        mask_green = cv2.inRange(hsv, np.array([40, self.min_saturation, self.min_value]), np.array([90, 255, 255]))

        red_pixels = cv2.countNonZero(mask_red)
        yellow_pixels = cv2.countNonZero(mask_yellow)
        green_pixels = cv2.countNonZero(mask_green)

        total_pixels = light_crop.shape[0] * light_crop.shape[1]
        threshold = max(10, int(total_pixels * 0.05))

        counts = {"red": red_pixels, "yellow": yellow_pixels, "green": green_pixels}
        max_color = max(counts, key=counts.get)
        max_count = counts[max_color]

        if max_count < threshold:
            return "unknown"

        return max_color

