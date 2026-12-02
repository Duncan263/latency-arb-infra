"""Deterministic synthetic feed for development and testing.

No network, no third-party data: mid prices follow a seeded random walk.
Used to exercise the full pipeline end-to-end before real feeds exist.
"""

from __future__ import annotations

import random
import time
from typing import Optional

from ..models import Quote
from .base import FeedClient


class ReplayFeed(FeedClient):
    """Emits synthetic quotes only when tick() is called.

    No background threads in Phase 2 — ticks are explicit, which keeps the
    feed deterministic and trivially testable.
    """

    def __init__(
        self,
        instrument: str,
        mid: float,
        spread: float = 0.3,
        *,
        seed: int = 7,
        volatility: float = 0.2,
    ) -> None:
        super().__init__(name=f"replay:{instrument}")
        if mid <= 0:
            raise ValueError("mid must be > 0")
        if spread < 0 or volatility < 0:
            raise ValueError("spread and volatility must be >= 0")
        self.instrument = instrument
        self._mid = mid
        self._spread = spread
        self._volatility = volatility
        self._rng = random.Random(seed)
        self._running = False
        self.ticks_emitted = 0

    def start(self) -> None:
        self._running = True

    def stop(self) -> None:
        self._running = False

    def current_quote(self, *, timestamp_ns: Optional[int] = None) -> Quote:
        """Build a quote from the current mid without advancing the walk."""
        ts = timestamp_ns if timestamp_ns is not None else time.time_ns()
        return Quote(
            source=self.name,
            instrument=self.instrument,
            bid=self._mid - self._spread / 2,
            ask=self._mid + self._spread / 2,
            timestamp_ns=ts,
        )

    def tick(self, *, timestamp_ns: Optional[int] = None) -> Quote:
        """Advance the random walk one step and dispatch the new quote."""
        if not self._running:
            raise RuntimeError("feed not started; call start() first")
        self._mid += self._rng.gauss(0.0, self._volatility)
        quote = self.current_quote(timestamp_ns=timestamp_ns)
        self.dispatch(quote)
        self.ticks_emitted += 1
        return quote
