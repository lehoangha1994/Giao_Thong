"""
Kiểm thử Đơn vị: Thuật toán Giao cắt Đoạn Vạch Hữu hạn (Line Crossing Tests)
"""
import pytest
from processing.passage.line_crossing import LineCrossingDetector, segments_intersect


def test_finite_segment_intersection():
    """Phân biệt cắt trong đoạn vạch, cắt ngoài đầu mút và đi song song."""
    # Vạch dừng nằm ngang từ x=100 đến x=500 tại y=400
    line_p1 = (100.0, 400.0)
    line_p2 = (500.0, 400.0)

    # Trường hợp 1: Cắt xuyên qua giữa đoạn vạch (từ y=350 xuống y=450 tại x=300)
    assert segments_intersect(line_p1, line_p2, (300.0, 350.0), (300.0, 450.0)) is True

    # Trường hợp 2: Cắt ngoài đoạn mút vạch (tại x=600 > 500)
    assert segments_intersect(line_p1, line_p2, (600.0, 350.0), (600.0, 450.0)) is False

    # Trường hợp 3: Di chuyển song song trước vạch
    assert segments_intersect(line_p1, line_p2, (200.0, 350.0), (400.0, 350.0)) is False


def test_line_crossing_direction():
    """Dấu tích vô hướng xác định inbound/outbound khi cắt cùng một vạch."""
    # Vạch dừng ngang, hướng di chuyển quy định là từ trên xuống dưới (0, 1)
    detector = LineCrossingDetector(
        line_id="STOP_LINE_1",
        p1=(100.0, 500.0),
        p2=(800.0, 500.0),
        direction_vector=(0.0, 1.0)
    )

    # Di chuyển đúng chiều inbound (từ y=480 xuống y=520)
    is_crossed, direction = detector.check_crossing((400.0, 480.0), (400.0, 520.0))
    assert is_crossed is True
    assert direction == "inbound"

    # Di chuyển ngược chiều outbound (từ y=520 lên y=480)
    is_crossed_rev, dir_rev = detector.check_crossing((400.0, 520.0), (400.0, 480.0))
    assert is_crossed_rev is True
    assert dir_rev == "outbound"

