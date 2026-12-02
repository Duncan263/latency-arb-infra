"""Reference wiring: replay feed -> detector -> latency monitor -> metrics.

This is the Phase 2 end-to-end demo. It uses only deterministic local
components — no network, no broker, no credentials — and exists to show
how the pieces connect before real transports arrive in Phase 3+.

The simulated broker echoes each feed quote with a fixed price offset and
a fixed timestamp delay, so the demo exercises the full path including
latency recording and (when the offset exceeds the threshold) signal
emission.

Run:  python -m latarb.runtime
"""

from __future__ import annotations

from typing import Dict

from .config import AppConfig
from .detection.gap_detector import GapDetector
from .feed.replay import ReplayFeed
from .latency.monitor import LatencyMonitor
from .models import Quote, Signal
from .monitoring.metrics import MetricsRegistry


class Runtime:
    """Wires the starter components together. Deterministic by default."""

    def __init__(
        self,
        config: AppConfig,
        *,
        broker_price_offset: float = 0.0,
        broker_delay_ms: float = 120.0,
        mid: float = 4800.0,
        volatility: float = 0.2,
    ) -> None:
        if broker_delay_ms < 0:
            raise ValueError("broker_delay_ms must be >= 0")
        self.config = config
        self.metrics = MetricsRegistry()
        self.latency = LatencyMonitor(window_size=config.latency.window_size)
        self.feed = ReplayFeed("XAUUSD", mid=mid, seed=11, volatility=volatility)
        self.feed.start()
        self.detector = GapDetector(
            threshold=config.detector.threshold,
            max_quote_age_ms=config.detector.max_quote_age_ms,
        )
        self.signals: list = []
        self.detector.on_signal(self._handle_signal)
        self.feed.subscribe(self.feed.instrument, self._on_feed_quote)
        self._broker_offset = broker_price_offset
        self._broker_delay_ns = int(broker_delay_ms * 1e6)
        self.metrics.set_gauge("config.threshold", config.detector.threshold)
        self.metrics.set_gauge("config.broker_delay_ms", broker_delay_ms)

    def _handle_signal(self, signal: Signal) -> None:
        self.signals.append(signal)
        self.metrics.inc("signals_total")
        self.metrics.observe("signal_gap", signal.gap)

    def _on_feed_quote(self, quote: Quote) -> None:
        self.detector.on_feed_quote(quote)
        # Simulated broker: echoes the feed with a fixed price offset and a
        # fixed timestamp delay. A real broker connection (Phase 3+) replaces
        # this echo with actual broker quotes.
        broker_quote = Quote(
            source="broker_sim",
            instrument=quote.instrument,
            bid=quote.bid + self._broker_offset,
            ask=quote.ask + self._broker_offset,
            timestamp_ns=quote.timestamp_ns + self._broker_delay_ns,
        )
        self.latency.record_quote_gap(quote.timestamp_ns, broker_quote.timestamp_ns)
        self.detector.on_broker_quote(broker_quote)

    def step(self, n: int = 1) -> Dict[str, dict]:
        """Advance n feed ticks; returns the metrics snapshot."""
        for _ in range(n):
            self.feed.tick()
        return self.metrics.snapshot()


def main() -> None:
    """Deterministic demo: 10 ticks, 0.75 price offset, 120 ms broker delay."""
    config = AppConfig()
    runtime = Runtime(config, broker_price_offset=0.75, broker_delay_ms=120.0, volatility=0.0)
    runtime.step(10)
    stats = runtime.latency.quote_gap_stats()
    print(f"signals emitted : {len(runtime.signals)}")
    print(
        f"quote gap mean  : {stats.get('mean_ms', 0.0):.1f} ms "
        f"over {stats.get('count', 0)} samples"
    )
    print(runtime.metrics.render_text())


if __name__ == "__main__":
    main()
