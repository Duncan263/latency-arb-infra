import pytest

from latarb.config import AppConfig
from latarb.models import Side
from latarb.runtime import Runtime


def test_runtime_no_signals_when_offset_zero():
    rt = Runtime(AppConfig(), broker_price_offset=0.0, volatility=0.0)
    snap = rt.step(5)
    assert rt.feed.ticks_emitted == 5
    assert snap["counters"].get("signals_total", 0) == 0
    assert rt.signals == []


def test_runtime_end_to_end_signal_path():
    rt = Runtime(
        AppConfig(),
        broker_price_offset=0.75,
        broker_delay_ms=120.0,
        volatility=0.0,
    )
    rt.step(5)
    # Deterministic walk (volatility 0): tick 1 emits on broker arrival only,
    # every later tick emits on feed arrival and on broker arrival.
    assert len(rt.signals) == 2 * 5 - 1
    assert all(s.side == Side.SELL for s in rt.signals)
    gap_stats = rt.latency.quote_gap_stats()
    assert gap_stats["count"] == 5
    assert abs(gap_stats["mean_ms"] - 120.0) < 1e-6
    snap = rt.metrics.snapshot()
    assert snap["counters"]["signals_total"] == 9
    assert snap["gauges"]["config.broker_delay_ms"] == 120.0
    obs = snap["observations"]["signal_gap"]
    assert obs["count"] == 9


def test_runtime_rejects_negative_delay():
    with pytest.raises(ValueError):
        Runtime(AppConfig(), broker_delay_ms=-1)
