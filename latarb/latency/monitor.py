"""Latency measurement (core math shipped in Phase 2, real sources in Phase 4).

Two metrics, both stored as integer nanoseconds and reported in ms:

- quote gap: how much later the broker's quote is than the fast feed's
- execution time: order send -> fill confirmation (the recorder is ready
  now; a real source of timestamps arrives with the Phase 6 module)
"""

from __future__ import annotations

from collections import deque
from statistics import fmean
from typing import Dict, Sequence


def percentile(sorted_values: Sequence[float], pct: float) -> float:
    """Nearest-rank percentile on a pre-sorted sequence (no numpy dependency)."""
    if not sorted_values:
        raise ValueError("empty sample")
    if not 0 < pct <= 100:
        raise ValueError("pct must be in (0, 100]")
    rank = max(1, round(pct / 100 * len(sorted_values)))
    return sorted_values[rank - 1]


class _RollingSeries:
    def __init__(self, window_size: int) -> None:
        if window_size <= 0:
            raise ValueError("window_size must be > 0")
        self._values: deque = deque(maxlen=window_size)

    def record(self, value_ns: int) -> None:
        self._values.append(value_ns)

    def stats_ms(self) -> Dict[str, float]:
        vals = sorted(self._values)
        if not vals:
            return {"count": 0}
        return {
            "count": len(vals),
            "mean_ms": fmean(vals) / 1e6,
            "p50_ms": percentile(vals, 50) / 1e6,
            "p95_ms": percentile(vals, 95) / 1e6,
            "p99_ms": percentile(vals, 99) / 1e6,
            "max_ms": vals[-1] / 1e6,
        }


class LatencyMonitor:
    """Rolling latency series for quote gaps and execution times."""

    def __init__(self, window_size: int = 5000) -> None:
        self._quote_gaps = _RollingSeries(window_size)
        self._exec_times = _RollingSeries(window_size)

    def record_quote_gap(self, feed_ts_ns: int, broker_ts_ns: int) -> int:
        """Broker timestamp minus feed timestamp.

        May be negative if the broker claims a newer timestamp (clock skew);
        it is still recorded, because systematic skew is itself a finding.
        """
        gap = broker_ts_ns - feed_ts_ns
        self._quote_gaps.record(gap)
        return gap

    def record_execution(self, send_ns: int, fill_ns: int) -> int:
        if fill_ns < send_ns:
            raise ValueError("fill before send is impossible; check timestamps")
        elapsed = fill_ns - send_ns
        self._exec_times.record(elapsed)
        return elapsed

    def quote_gap_stats(self) -> Dict[str, float]:
        return self._quote_gaps.stats_ms()

    def execution_stats(self) -> Dict[str, float]:
        return self._exec_times.stats_ms()
