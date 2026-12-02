"""Arbitrage gap detection (starter implementation; Phase 5 deepens it).

Starter logic — deliberately simple mid-price gap:

    gap = broker_quote.mid - feed_quote.mid

- gap > +threshold  -> broker is quoting ABOVE the fast feed: sell into the
  temporarily inflated broker quote  (Side.SELL)
- gap < -threshold  -> broker is quoting BELOW the fast feed: buy from the
  temporarily depressed broker quote (Side.BUY)

Safety guards baked in:

- staleness: if either quote is older than ``max_quote_age_ms``, no signal
- invalid (crossed or negative) quotes are ignored and never stored

Known Phase 5 work: signal de-duplication/debouncing (the current detector
re-evaluates on every quote arrival), spread-aware and depth-aware gap
math, position awareness. The interface stays; the logic gets replaced.
"""

from __future__ import annotations

import time
from typing import Callable, Dict, List, Optional

from ..models import Quote, Side, Signal

SignalHandler = Callable[[Signal], None]


class GapDetector:
    """Maintains the latest feed and broker quote per instrument and emits
    Signals when the gap crosses the threshold in either direction."""

    def __init__(
        self,
        threshold: float,
        max_quote_age_ms: float = 500.0,
        *,
        clock_ns: Optional[Callable[[], int]] = None,
    ) -> None:
        if threshold <= 0:
            raise ValueError("threshold must be > 0")
        if max_quote_age_ms <= 0:
            raise ValueError("max_quote_age_ms must be > 0")
        self.threshold = threshold
        self.max_quote_age_ns = int(max_quote_age_ms * 1e6)
        self._clock_ns = clock_ns or time.time_ns
        self._feed_quotes: Dict[str, Quote] = {}
        self._broker_quotes: Dict[str, Quote] = {}
        self._handlers: List[SignalHandler] = []

    def on_signal(self, handler: SignalHandler) -> None:
        """Register a handler called for every emitted Signal."""
        self._handlers.append(handler)

    def on_feed_quote(self, quote: Quote) -> None:
        if quote.is_valid():
            self._feed_quotes[quote.instrument] = quote
        self._evaluate(quote.instrument)

    def on_broker_quote(self, quote: Quote) -> None:
        if quote.is_valid():
            self._broker_quotes[quote.instrument] = quote
        self._evaluate(quote.instrument)

    def _evaluate(self, instrument: str) -> Optional[Signal]:
        feed = self._feed_quotes.get(instrument)
        broker = self._broker_quotes.get(instrument)
        if feed is None or broker is None:
            return None
        now_ns = self._clock_ns()
        if now_ns - feed.timestamp_ns > self.max_quote_age_ns:
            return None
        if now_ns - broker.timestamp_ns > self.max_quote_age_ns:
            return None
        gap = broker.mid - feed.mid
        signal: Optional[Signal] = None
        if gap > self.threshold:
            signal = Signal(
                instrument=instrument,
                side=Side.SELL,
                gap=gap,
                threshold=self.threshold,
                feed_quote=feed,
                broker_quote=broker,
                detected_at_ns=now_ns,
            )
        elif gap < -self.threshold:
            signal = Signal(
                instrument=instrument,
                side=Side.BUY,
                gap=gap,
                threshold=self.threshold,
                feed_quote=feed,
                broker_quote=broker,
                detected_at_ns=now_ns,
            )
        if signal is not None:
            for handler in self._handlers:
                handler(signal)
        return signal
