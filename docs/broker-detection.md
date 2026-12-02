# Broker Detection and Countermeasures — Summary and Warnings

This document records, factually, what the source video (`docs/source/transcript.md`) claims about how retail brokers detect arbitrage accounts. It exists so the project has a shared, written understanding of the counterparty risk. **It is a summary of third-party claims, not an instruction set, and nothing in this project should be used to deceive a broker's risk systems.**

## 1. What the video claims about detection

According to the video, most retail forex brokers run machine-learning systems to detect arbitrage accounts, well beyond the simple "check the hold time" heuristics of around 2015:

- The broker timestamps every quote update and every incoming order.
- For an arbitrage account there is a statistically significant correlation: orders arrive exactly when the broker's price is stale. A normal retail trader's orders are random relative to the broker's internal updates. The video claims this difference is mathematically measurable.
- Additional features claimed: position hold-time distribution, win rate on short trades, and P&L correlation between related accounts — all combined into a multi-dimensional vector and compared against patterns from other accounts.

## 2. The four-phase progression the video describes

| Phase | Claimed behavior | What the account holder reportedly sees |
|---|---|---|
| 1. Monitoring | Account is flagged; data accumulates | Nothing |
| 2. Soft countermeasures | Artificial execution delays added specifically for the account; execution time grows from ~8 ms to 40 ms, then 80 ms; slippage becomes systematically negative | Profitability drops for no visible reason |
| 3. Spread widening | Server-level markup on the instruments used for arbitrage; the terminal shows a normal spread while the effective one is wider | Quiet degradation of fills |
| 4. Active measures | Profit confiscation or account closure | Loss of funds and access |

The video's own conclusion: monitoring one's own analytics is a requirement, not an option — for example, if average execution time grows week over week, the account is claimed to already be in phase 2. Our own-account telemetry is specified in `templates/monitoring-spec.template.md`.

## 3. Masking strategies named in the video (claims only)

The video markets three vendor techniques. They are recorded here for completeness of the risk picture only:

- **"Phantom drift"** — claimed to use technical entries (RSI, candlestick patterns) and limited averaging so the account resembles a technical retail trader, while an internal mechanism handles the profitable exits.
- **"Bright duo"** — claimed to hold re-entry orders in software memory so the broker sees them only later, breaking the timing correlation.
- **"Bright trio plus"** — claimed to spread activity across three accounts with independent behavioral patterns instead of two easily-correlated accounts.

The video also advises enabling masking from day one (proactive rather than reactive).

## 4. Warnings — read before acting

1. **Terms of service.** Latency arbitrage is prohibited by the terms of service of most retail brokers. Brokers reserve contractual rights to void profits and close accounts; the video itself claims confiscation is standard practice.
2. **Masking does not change the contract.** Techniques that make an account look "normal" to a broker's risk system do not make the activity permitted. They add complexity, increase the surface for mistakes, and can be treated as deliberate deception — with worse consequences when detected.
3. **Counterparty risk is structural.** Even a well-run setup can lose the profits held at that broker at any time. This is why the architecture mandates diversification across brokers (`docs/architecture.md`, section 7).
4. **Prefer permitted venues.** Before any live deployment: verify the broker's policy on arbitrage in writing, prefer brokers that explicitly allow it, and get professional legal/compliance advice for the relevant jurisdiction. Whether the strategy is lawful in a jurisdiction is a separate question from the broker contract and must be checked independently.
5. **Vendor claims are unverified.** The detection phases, timelines, and masking claims above come from a vendor marketing video and have not been independently verified.
