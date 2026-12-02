# Own-Account Monitoring Specification

Per `docs/broker-detection.md`, the source video claims that rising execution time is the first observable sign of broker countermeasures. This spec defines the telemetry we keep regardless of whether those claims hold — it is basic operational health data, required anyway by the go-live gates in `docs/architecture.md`.

## Metrics

| Metric | Definition | Cadence |
|---|---|---|
| Execution time | Order send to fill confirmation, per order; weekly average and trend | Weekly |
| Slippage | Fill price vs quote at order time; weekly average and worst case | Weekly |
| Quote gap | Fast-feed price vs broker quote at signal time | Continuous |
| Disconnects | Count and total downtime per week | Weekly |
| Rejections / requotes | Count per week | Weekly |

## Thresholds and actions (fill in per account)

| Trigger | Threshold | Action |
|---|---|---|
| Execution time rising week-over-week | `<THRESHOLD>` | Investigate before any scaling; treat as degraded |
| Slippage systematically negative | `<THRESHOLD>` | Pause scaling |
| Disconnects during active session | `<THRESHOLD>` | Infrastructure review |

## Review loop

- [ ] Weekly review logged (values + decision) locally or here **without account identifiers**
- [ ] Validation period (first 3–4 weeks at minimum lot) completed before any capital scaling
