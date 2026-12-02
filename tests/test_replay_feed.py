import pytest

from latarb.feed.replay import ReplayFeed


def test_tick_requires_start():
    feed = ReplayFeed("XAUUSD", mid=100.0)
    with pytest.raises(RuntimeError):
        feed.tick()


def test_subscriber_receives_quotes():
    feed = ReplayFeed("EURUSD", mid=1.1000, seed=3)
    feed.start()
    got = []
    feed.subscribe("EURUSD", got.append)
    q = feed.tick(timestamp_ns=1_000)
    assert got == [q]
    assert q.instrument == "EURUSD"
    assert q.timestamp_ns == 1_000
    assert feed.ticks_emitted == 1


def test_same_seed_same_walk():
    f1 = ReplayFeed("XAUUSD", mid=100.0, seed=7)
    f2 = ReplayFeed("XAUUSD", mid=100.0, seed=7)
    f1.start()
    f2.start()
    mids1 = [f1.tick(timestamp_ns=i).mid for i in range(5)]
    mids2 = [f2.tick(timestamp_ns=i).mid for i in range(5)]
    assert mids1 == mids2


def test_invalid_construction():
    with pytest.raises(ValueError):
        ReplayFeed("XAUUSD", mid=0)
    with pytest.raises(ValueError):
        ReplayFeed("XAUUSD", mid=100.0, spread=-1)
