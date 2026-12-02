import pytest

from latarb.latency.monitor import LatencyMonitor, percentile

MS = 1_000_000  # ns per ms


def test_percentile_nearest_rank():
    values = list(range(1, 101))
    assert percentile(values, 50) == 50
    assert percentile(values, 95) == 95
    assert percentile(values, 100) == 100
    with pytest.raises(ValueError):
        percentile([], 50)
    with pytest.raises(ValueError):
        percentile([1], 0)


def test_quote_gap_recording():
    mon = LatencyMonitor(window_size=10)
    assert mon.record_quote_gap(1_000 * MS, 1_100 * MS) == 100 * MS
    assert mon.record_quote_gap(0, 200 * MS) == 200 * MS
    stats = mon.quote_gap_stats()
    assert stats["count"] == 2
    assert abs(stats["mean_ms"] - 150.0) < 1e-9
    assert abs(stats["p50_ms"] - 100.0) < 1e-9  # nearest rank of [100, 200]
    assert abs(stats["p95_ms"] - 200.0) < 1e-9
    assert abs(stats["max_ms"] - 200.0) < 1e-9


def test_execution_recording():
    mon = LatencyMonitor()
    assert mon.record_execution(1_000 * MS, 1_045 * MS) == 45 * MS
    stats = mon.execution_stats()
    assert stats["count"] == 1
    assert abs(stats["mean_ms"] - 45.0) < 1e-9


def test_fill_before_send_rejected():
    mon = LatencyMonitor()
    with pytest.raises(ValueError):
        mon.record_execution(2_000 * MS, 1_999 * MS)


def test_empty_stats():
    mon = LatencyMonitor()
    assert mon.quote_gap_stats() == {"count": 0}
    assert mon.execution_stats() == {"count": 0}


def test_window_eviction():
    mon = LatencyMonitor(window_size=2)
    mon.record_quote_gap(0, 1 * MS)
    mon.record_quote_gap(0, 2 * MS)
    mon.record_quote_gap(0, 3 * MS)
    stats = mon.quote_gap_stats()
    assert stats["count"] == 2
    assert abs(stats["mean_ms"] - 2.5) < 1e-9
