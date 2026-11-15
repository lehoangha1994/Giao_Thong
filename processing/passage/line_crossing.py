"""
Thuật toán Giao cắt Đoạn Vạch Hữu hạn (Finite Line Segment Crossing)
Kiểm tra bước chuyển động cắt đoạn vạch hữu hạn và phân loại hướng bằng tích vô hướng.
Các điểm dùng cùng hệ tọa độ pixel; trường hợp đồng tuyến/tiếp xúc cần test riêng.
"""
from typing import Tuple, Optional


def ccw(A: Tuple[float, float], B: Tuple[float, float], C: Tuple[float, float]) -> bool:
    """Kiểm tra 3 điểm có xếp theo thứ tự ngược chiều kim đồng hồ không"""
    return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])


def segments_intersect(
    A: Tuple[float, float],
    B: Tuple[float, float],
    C: Tuple[float, float],
    D: Tuple[float, float]
) -> bool:
    """
    Kiểm tra hai đoạn thẳng hữu hạn AB và CD có giao cắt nhau không.
    AB: đoạn vạch dừng trên đường
    CD: đoạn chuyển động của phương tiện giữa 2 khung hình liên tiếp
    """
    return (ccw(A, C, D) != ccw(B, C, D)) and (ccw(A, B, C) != ccw(A, B, D))


class LineCrossingDetector:
    """Giữ hình học của một vạch; không quản lý ID, lịch sử hoặc chống đếm trùng."""

    def __init__(
        self,
        line_id: str,
        p1: Tuple[float, float],
        p2: Tuple[float, float],
        direction_vector: Tuple[float, float] = (0.0, 1.0)
    ):
        """
        line_id: Mã định danh vạch dừng
        p1, p2: Tọa độ hai đầu mút của đoạn vạch hữu hạn [(x1, y1), (x2, y2)]
        direction_vector: Véc-tơ hướng di chuyển hợp lệ (vx, vy)
        """
        self.line_id = line_id
        self.p1 = p1
        self.p2 = p2
        self.direction_vector = direction_vector

    def check_crossing(
        self,
        prev_point: Tuple[float, float],
        curr_point: Tuple[float, float]
    ) -> Tuple[bool, Optional[str]]:
        """
        Kiểm tra xem bước di chuyển từ prev_point sang curr_point có cắt qua đoạn vạch không.
        Trả về: (is_crossed, direction_detected)
        """
        # 1. Kiểm tra hai đoạn thẳng hữu hạn có giao nhau không
        if not segments_intersect(self.p1, self.p2, prev_point, curr_point):
            return False, None

        # 2. Xác định hướng di chuyển thông qua tích vô hướng với direction_vector
        move_vec = (curr_point[0] - prev_point[0], curr_point[1] - prev_point[1])
        dot_product = move_vec[0] * self.direction_vector[0] + move_vec[1] * self.direction_vector[1]

        if dot_product > 0:
            return True, "inbound"
        elif dot_product < 0:
            return True, "outbound"
        else:
            return True, "unknown"

