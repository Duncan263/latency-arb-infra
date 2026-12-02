# Colocated VPS Provisioning Checklist

One copy of this checklist per hub/broker pairing. Do not tick a box based on assumption; record measured values.

## 0. Broker and hub confirmation

- [ ] Broker FIX API / cTrader / DXtrade availability confirmed in writing
- [ ] Broker's server hub confirmed (LD4 / NY4 / TY3) — ask the broker directly, do not assume
- [ ] Broker policy on arbitrage checked and documented (see `docs/broker-detection.md` warnings)

## 1. Ordering

- [ ] VPS ordered **in the same data center** as the broker server (colocation, not just "same city")
- [ ] Spec recorded: CPU / RAM / disk / uplink

## 2. Baseline network validation

- [ ] Ping to broker's trading server measured: target 1–3 ms colocated; above ~50 ms means wrong placement — do not proceed
- [ ] Ping to fast feed endpoint measured and recorded
- [ ] Route stability observed for 24 h (no latency spikes)

## 3. System baseline

- [ ] Clock sync configured (NTP); drift below 1 ms
- [ ] Firewall: only required outbound ports open; SSH key-only authentication
- [ ] Automatic security updates enabled

## 4. Connectivity

- [ ] Fast feed connected; quote timestamps compared against broker quotes (record the observed gap distribution)
- [ ] FIX session logon test passed on **demo** credentials (see `templates/fix-api-config.template.yaml`)
- [ ] Heartbeat/reconnect behavior verified (kill the connection, confirm automatic recovery)

## 5. Sign-off

- [ ] All measured values recorded in the table below
- [ ] Two-broker diversification rule respected before any live capital (`docs/architecture.md`, section 7)

| Measurement | Value | Date |
|---|---|---|
| Ping to broker server (ms) | | |
| Ping to fast feed (ms) | | |
| Clock drift (ms) | | |
| Observed feed-vs-broker gap (ms) | | |
