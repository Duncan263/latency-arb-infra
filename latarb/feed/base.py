"""Feed abstraction.

A FeedClient delivers Quote objects to subscribed handlers. Phase 2 ships
only the interface and a deterministic replay feed; real transports
(Phase 3) implement the same contract so they can be tested identically.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Callable, Dict, List

from ..models import Quote

QuoteHandler = Callable[[Quote], None]


class FeedClient(ABC):
    """Common contract for every data source (fast feed, broker quotes)."""

    def __init__(self, name: str) -> None:
        self.name = name
        self._handlers: Dict[str, List[QuoteHandler]] = {}

    def subscribe(self, instrument: str, handler: QuoteHandler) -> None:
        self._handlers.setdefault(instrument, []).append(handler)

    @abstractmethod
    def start(self) -> None:
        ...

    @abstractmethod
    def stop(self) -> None:
        ...

    def dispatch(self, quote: Quote) -> int:
        """Deliver a quote to handlers subscribed to its instrument.

        Returns the number of handlers called.
        """
        handlers = self._handlers.get(quote.instrument, [])
        for handler in handlers:
            handler(quote)
        return len(handlers)
