"""Monitoring telemetry (minimal starter; dashboard is Phase 7).

In-memory registry with counters, gauges and observations (values whose
mean/p95 matter). ``snapshot()`` is the data contract a future dashboard
will read; nothing here sends data anywhere.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from ..latency.monitor import percentile


class MetricsRegistry:
    def __init__(self) -> None:
        self._counters: Dict[str, int] = defaultdict(int)
        self._gauges: Dict[str, float] = {}
        self._observations: Dict[str, List[float]] = defaultdict(list)

    def inc(self, name: str, amount: int = 1) -> int:
        if amount < 0:
            raise ValueError("counter amount must be >= 0")
        self._counters[name] += amount
        return self._counters[name]

    def set_gauge(self, name: str, value: float) -> None:
        self._gauges[name] = float(value)

    def observe(self, name: str, value: float) -> None:
        self._observations[name].append(value)

    def snapshot(self) -> Dict[str, dict]:
        """Point-in-time view of all metrics."""
        out: Dict[str, dict] = {
            "counters": dict(self._counters),
            "gauges": dict(self._gauges),
            "observations": {},
        }
        for name, values in self._observations.items():
            if values:
                ordered = sorted(values)
                out["observations"][name] = {
                    "count": len(ordered),
                    "mean": sum(ordered) / len(ordered),
                    "p95": percentile(ordered, 95),
                }
        return out

    def render_text(self) -> str:
        """Compact one-line-per-metric view for logs."""
        lines: List[str] = []
        snap = self.snapshot()
        for name, value in sorted(snap["counters"].items()):
            lines.append(f"counter {name} = {value}")
        for name, value in sorted(snap["gauges"].items()):
            lines.append(f"gauge   {name} = {value:.4f}")
        for name, stats in sorted(snap["observations"].items()):
            lines.append(
                f"observe {name}: n={stats['count']} "
                f"mean={stats['mean']:.4f} p95={stats['p95']:.4f}"
            )
        return "\n".join(lines) if lines else "(no metrics)"
