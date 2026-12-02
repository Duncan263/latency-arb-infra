import pytest

from latarb.monitoring.metrics import MetricsRegistry


def test_counters():
    m = MetricsRegistry()
    assert m.inc("signals_total") == 1
    assert m.inc("signals_total", 2) == 3
    assert m.snapshot()["counters"] == {"signals_total": 3}
    with pytest.raises(ValueError):
        m.inc("signals_total", -1)


def test_gauges():
    m = MetricsRegistry()
    m.set_gauge("threshold", 0.5)
    m.set_gauge("threshold", 0.75)  # gauges overwrite, not accumulate
    assert m.snapshot()["gauges"] == {"threshold": 0.75}


def test_observations_percentiles():
    m = MetricsRegistry()
    for value in (1.0, 2.0, 3.0):
        m.observe("gap", value)
    stats = m.snapshot()["observations"]["gap"]
    assert stats["count"] == 3
    assert abs(stats["mean"] - 2.0) < 1e-9
    assert abs(stats["p95"] - 3.0) < 1e-9


def test_render_text():
    m = MetricsRegistry()
    m.inc("signals_total")
    m.set_gauge("threshold", 0.5)
    m.observe("gap", 1.5)
    text = m.render_text()
    assert "counter signals_total = 1" in text
    assert "gauge   threshold = 0.5000" in text
    assert "observe gap" in text


def test_empty_registry_renders_placeholder():
    assert MetricsRegistry().render_text() == "(no metrics)"
