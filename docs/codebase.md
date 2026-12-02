# Codebase Guide — Phase 2 starter

## Layout

| Path | Purpose |
|---|---|
| `latarb/models.py` | `Quote` and `Signal` dataclasses; integer-nanosecond timestamps throughout |
| `latarb/config.py` | YAML config loading + typed defaults; secrets are environment-only (`get_secret`) |
| `latarb/feed/base.py` | `FeedClient` contract every data source must implement |
| `latarb/feed/replay.py` | Deterministic synthetic feed (seeded random walk, no network) |
| `latarb/latency/monitor.py` | Rolling latency series: quote gaps and execution times, ms percentiles |
| `latarb/detection/gap_detector.py` | Starter mid-price gap detector with staleness guard |
| `latarb/monitoring/metrics.py` | Counters, gauges, observations; snapshot + text rendering |
| `latarb/runtime.py` | Reference wiring + deterministic end-to-end demo |
| `tests/` | Component tests — each module tested in isolation |

## Design rules

1. **Timestamps are integer nanoseconds** (`time.time_ns()` convention); float epoch values are never used for latency math.
2. **No network in Phase 2.** Real transports implement `FeedClient` in Phase 3 and reuse the same test approach.
3. **Secrets are environment-only.** Config files carry structure, never credentials (see `docs/backup-policy.md`).
4. **Components stay independently testable**; `runtime.py` is the only place they are wired together.
5. **Determinism.** Tests use injected clocks and seeded feeds — no sleeps, no network, no third-party data.

## Run

```bash
pip install -r requirements-dev.txt
pytest -v
python -m latarb.runtime    # deterministic demo, prints telemetry
```

## What is intentionally not built yet

- Real feed transport (Phase 3) — `ReplayFeed` stands in until then.
- Depth/spread-aware detection, signal de-duplication (Phase 5) — `GapDetector` is the starter interface.
- FIX API execution (Phase 6) — `LatencyMonitor.record_execution` is ready for its telemetry.
- Dashboard (Phase 7) — `MetricsRegistry.snapshot()` is the data contract.
- Automated backup/DR (Phase 8) — currently manual per `docs/backup-policy.md`.
