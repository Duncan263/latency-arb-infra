# Infrastructure Architecture

Source basis: the archived transcript in `docs/source/transcript.md` (video by Boris Vasenko, founder of BJF Trading Group, published 2026). All factual claims below are traceable to that transcript unless marked otherwise.

## 1. Design principles

1. **Independence.** We own every layer — server placement, data feed, broker connection, monitoring — rather than depending entirely on one vendor's bundled stack.
2. **Rebuildability.** Any component must be reproducible from this repository: documents, templates, and checklists.
3. **Redundancy.** At least two broker accounts at different brokers; every infrastructure decision assumes one account or connection can disappear at any time.
4. **Latency first.** Every placement decision is justified by measured latency, not by price or convenience.

## 2. What latency arbitrage is

Latency arbitrage exploits the speed difference in price delivery between two data sources. A fast feed receives a price update first; a slower broker shows the old price for a while longer (50–200 ms in the typical window described in the source). The software detects the discrepancy, places an order at the broker at the old price, and closes the position when the broker's quote catches up. There is no prediction and no technical analysis in the core mechanism — the edge is purely the delivery-speed difference.

Manual execution is impossible: human reaction time is roughly 250–300 ms, which is already after the window closes. Software execution is therefore a hard requirement, not an optimization.

## 3. Why the gaps exist (and why they persist)

The source video gives four structural reasons; all are properties of a decentralized market, not temporary conditions:

1. **Different liquidity providers.** Each broker aggregates quotes from its own suppliers; a price passes through several processing layers before it reaches a retail trader, and each layer adds delay.
2. **Broker infrastructure.** After receiving an update, a broker still has to process it, apply its spread markup, and distribute it to all connected clients.
3. **Deliberate slowdowns.** Market-maker brokers intentionally slow quote updates during high volatility as risk management — which widens exactly the window this strategy uses.
4. **Physical distance.** The speed of light is a hard limit; a broker serves a trader near its server faster than a distant one. This can only be fixed with physical proximity (colocation), not with software.

Consequence: gaps have shrunk since 2010 but still occur every trading session.

## 4. The three core components

All three are mandatory; the approach fails if any one of them is missing.

### 4.1 Colocated VPS

A server physically located in the same data center as the broker's server — not just "a VPS in London".

| Placement | Typical latency |
|---|---|
| Colocated (same data center as broker) | 1–3 ms |
| Regular VPS (same city, wrong data center) | 80–150 ms |

The arbitrage window is 50–200 ms. At 80–150 ms round-trip latency an order is consistently too late: the failure mode is infrastructure, not strategy. Provisioning and validation steps are in `templates/vps-provisioning-checklist.md`.

### 4.2 Fast feed

A data source that receives prices faster than the broker. Candidate sources:

1. A prime broker feed,
2. A specialist data vendor,
3. A vendor-provided feed (the source video's own feed is hosted at all three hubs).

Anti-pattern: using a second retail broker as the fast feed. It has the same delivery latency as the main broker, so there is no edge.

### 4.3 Direct broker connection

- **FIX API** — optimal: removes trading-terminal latency and connects directly to the broker server. See `templates/fix-api-config.template.yaml`.
- **cTrader / DXtrade** — acceptable alternatives when FIX API is unavailable.
- **Standard retail platforms (terminal-based)** — add 10–80 ms of unpredictable latency; unacceptable for this strategy.

## 5. Hub guide

The three main colocation hubs named in the source:

| Hub | Location | Who is there | Session coverage |
|---|---|---|---|
| Equinix LD4 | London | Most European brokers | London session |
| Equinix NY4 | New York | US-facing brokers | New York session |
| Equinix TY3 | Tokyo | Asian brokers | Asian session |

Placement rule: the VPS must sit in the same hub as the specific broker's server, confirmed per broker before ordering hardware. Broker-to-hub assignment is a verification step, never an assumption.

The source video's example session (London–New York overlap) produced 20–80 arbitrage signals on XAUUSD in a single session, which motivates covering LD4 and NY4 first, TY3 later.

## 6. Deployment topology

```
                    +--------------------------+
                    |  Equinix LD4 (London)    |
   fast feed ----->|  VPS: feed consumer +    |-----> Broker A (LD4)
                    |  decision engine         |-----> Broker B (LD4)
                    +--------------------------+
                    +--------------------------+
                    |  Equinix NY4 (New York)  |
   fast feed ----->|  VPS: mirror of LD4      |-----> Broker C (NY4)
                    +--------------------------+
```

- One VPS per hub; each VPS runs the same software stack configured for that hub's brokers.
- The fast feed is consumed locally at each hub; cross-hub feed relay is a fallback, not the default.
- Monitoring telemetry (execution time, slippage, disconnects — see `templates/monitoring-spec.template.md`) is collected locally and mirrored off the trading VPS, so measurements survive even if a VPS is lost.

## 7. Go-live gating

Adopted from the source video as hard gates:

1. Start at minimum lot size. The first 3–4 weeks validate infrastructure (execution time, slippage, connection stability), not profit.
2. Scale capital only after the validation period confirms correct behavior.
3. Never keep all capital at one broker: minimum two accounts at different brokers. If one account gets restricted, the other keeps running.

## 8. Traceability note

Every quantitative figure in this document (latency ranges, window size, reaction time, hub names, signal counts) comes from the source transcript and has not yet been independently verified. Measuring these values is part of `templates/vps-provisioning-checklist.md` and `templates/monitoring-spec.template.md`.
