"""Core market-data models.

Timestamps are integer nanoseconds (time.time_ns() convention) so latency
math never loses precision to float rounding.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Side(str, Enum):
    """Order side on the broker."""

    BUY = "BUY"
    SELL = "SELL"


@dataclass(frozen=True)
class Quote:
    """A two-sided quote from one data source (fast feed or broker)."""

    source: str        # e.g. "fast_feed", "broker_a"
    instrument: str    # e.g. "XAUUSD"
    bid: float
    ask: float
    timestamp_ns: int  # when the quote was produced by the source

    @property
    def mid(self) -> float:
        return (self.bid + self.ask) / 2.0

    def is_valid(self) -> bool:
        """A quote is usable only if positive and not crossed."""
        return self.bid > 0 and self.ask > 0 and self.ask >= self.bid


@dataclass(frozen=True)
class Signal:
    """A detected arbitrage opportunity (starter: mid-price gap).

    ``side`` is the order side to execute on the broker: sell into a
    temporarily inflated broker quote, buy from a temporarily depressed one.
    """

    instrument: str
    side: Side
    gap: float            # broker_mid - feed_mid at detection time
    threshold: float      # detector threshold that fired
    feed_quote: Quote
    broker_quote: Quote
    detected_at_ns: int
