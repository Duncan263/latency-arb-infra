from latarb.models import Quote


def test_mid_price():
    q = Quote(source="fast_feed", instrument="XAUUSD", bid=99.0, ask=101.0, timestamp_ns=1)
    assert q.mid == 100.0


def test_validity():
    good = Quote("fast_feed", "XAUUSD", 99.0, 101.0, 1)
    assert good.is_valid()
    crossed = Quote("fast_feed", "XAUUSD", 101.0, 99.0, 1)
    assert not crossed.is_valid()
    negative = Quote("fast_feed", "XAUUSD", -1.0, 101.0, 1)
    assert not negative.is_valid()
