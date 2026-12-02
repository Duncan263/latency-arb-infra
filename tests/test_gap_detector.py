import pytest

from latarb.detection.gap_detector import GapDetector
from latarb.models import Quote, Side

NOW = 1_700_000_000_000_000_000  # fixed clock value, ns


def quote(source, bid, ask, ts=NOW):
    return Quote(source=source, instrument="XAUUSD", bid=bid, ask=ask, timestamp_ns=ts)


def test_no_signal_until_both_sides_present():
    det = GapDetector(threshold=0.5, clock_ns=lambda: NOW)
    signals = []
    det.on_signal(signals.append)
    det.on_feed_quote(quote("fast_feed", 99.8, 100.2))
    assert signals == []
    det.on_broker_quote(quote("broker", 101.0, 101.4))
    assert len(signals) == 1


def test_broker_above_feed_emits_sell():
    det = GapDetector(threshold=0.5, clock_ns=lambda: NOW)
    signals = []
    det.on_signal(signals.append)
    det.on_feed_quote(quote("fast_feed", 99.8, 100.2))  # mid 100.0
    det.on_broker_quote(quote("broker", 101.0, 101.4))  # mid 101.2
    assert len(signals) == 1
    sig = signals[0]
    assert sig.side == Side.SELL
    assert abs(sig.gap - 1.2) < 1e-9
    assert sig.threshold == 0.5


def test_broker_below_feed_emits_buy():
    det = GapDetector(threshold=0.5, clock_ns=lambda: NOW)
    signals = []
    det.on_signal(signals.append)
    det.on_feed_quote(quote("fast_feed", 99.8, 100.2))
    det.on_broker_quote(quote("broker", 98.6, 99.0))  # mid 98.8
    assert signals[0].side == Side.BUY
    assert abs(signals[0].gap + 1.2) < 1e-9


def test_gap_within_threshold_is_silent():
    det = GapDetector(threshold=0.5, clock_ns=lambda: NOW)
    signals = []
    det.on_signal(signals.append)
    det.on_feed_quote(quote("fast_feed", 99.8, 100.2))
    det.on_broker_quote(quote("broker", 100.0, 100.4))  # mid 100.2, gap 0.2
    assert signals == []


def test_stale_quotes_are_suppressed():
    clock = {"now": NOW}
    det = GapDetector(
        threshold=0.5,
        max_quote_age_ms=500,
        clock_ns=lambda: clock["now"],
    )
    signals = []
    det.on_signal(signals.append)
    det.on_feed_quote(quote("fast_feed", 99.8, 100.2))
    det.on_broker_quote(quote("broker", 101.0, 101.4))
    assert len(signals) == 1
    clock["now"] += 600_000_000  # advance 600 ms
    det.on_feed_quote(quote("fast_feed", 99.8, 100.2))
    assert len(signals) == 1  # aged quotes must not re-fire


def test_invalid_quotes_are_ignored():
    det = GapDetector(threshold=0.5, clock_ns=lambda: NOW)
    signals = []
    det.on_signal(signals.append)
    det.on_feed_quote(quote("fast_feed", 101.0, 99.8))  # crossed
    det.on_broker_quote(quote("broker", 101.0, 101.4))
    assert signals == []


def test_invalid_construction_rejected():
    with pytest.raises(ValueError):
        GapDetector(threshold=0.0, clock_ns=lambda: NOW)
    with pytest.raises(ValueError):
        GapDetector(threshold=0.5, max_quote_age_ms=0, clock_ns=lambda: NOW)
