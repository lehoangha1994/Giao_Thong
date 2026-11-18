"""Bộ đếm lượt xe: mỗi passage chỉ được đếm một lần trên mỗi vạch."""

from processing.passage.counter import PassageCounter


def test_jitter_across_line_counts_once_in_first_direction():
    """Xe dừng trên vạch làm điểm đại diện cắt qua lại không sinh lượt chiều ngược."""
    counter = PassageCounter("run-1", "cam-1")
    assert counter.register_crossing("P1", "L1", "inbound", "car") is True
    assert counter.register_crossing("P1", "L1", "outbound", "car") is False
    assert counter.register_crossing("P1", "L1", "inbound", "car") is False
    assert counter.get_summary() == {"L1": {"inbound": {"car": 1, "total": 1}}}


def test_same_passage_counts_on_each_line_and_distinct_passages_count_separately():
    """Khóa theo passage + vạch: vạch khác và xe khác vẫn được đếm độc lập."""
    counter = PassageCounter("run-1", "cam-1")
    assert counter.register_crossing("P1", "L1", "inbound", "car")
    assert counter.register_crossing("P1", "L2", "outbound", "car")
    assert counter.register_crossing("P2", "L1", "outbound", "motorcycle")
    assert counter.get_summary() == {
        "L1": {
            "inbound": {"car": 1, "total": 1},
            "outbound": {"motorcycle": 1, "total": 1},
        },
        "L2": {"outbound": {"car": 1, "total": 1}},
    }
