# LATENCY-ARB-INFRA

Independent latency-arbitrage trading infrastructure: design documents and configuration templates that we own and maintain ourselves, instead of depending entirely on a third-party trading software provider.

This repository is the external, durable backup of the project. If a machine fails, a session is wiped, or access to a system is lost, the design and the operational baseline survive here and can be restored from a fresh clone. See `docs/backup-policy.md`.

## Goal

- Own the full infrastructure stack: server placement, data feed, broker connectivity, monitoring.
- Document every design decision so any component can be rebuilt from this repository alone.
- Keep an always-current external backup on GitHub.

## Repository map

| Path | Contents |
|------|----------|
| `docs/architecture.md` | Complete infrastructure design: how latency arbitrage works, the three core components, hub guide (LD4 / NY4 / TY3), latency math, deployment topology |
| `docs/broker-detection.md` | Factual summary of the broker-detection and countermeasure claims made in the source video, with explicit risk and compliance warnings |
| `docs/backup-policy.md` | Rules for maintaining this repository as the durable backup (what to commit, cadence, restore procedure) |
| `docs/source/transcript.md` | Full timestamped transcript of the source video, archived as reference material |
| `templates/fix-api-config.template.yaml` | FIX API session configuration template with placeholders |
| `templates/vps-provisioning-checklist.md` | Colocated VPS provisioning and validation checklist |
| `templates/monitoring-spec.template.md` | Own-account telemetry: metrics, thresholds, review cadence |

## Status

**Phase: design and documentation.** Nothing in this repository executes yet. The documents define the baseline that future configuration and code must conform to.

## Disclaimers

- This repository is for documentation and internal planning. It is not financial advice.
- Latency arbitrage is prohibited by the terms of service of most retail forex brokers, and brokers may apply countermeasures including profit confiscation and account closure. Read `docs/broker-detection.md` before making any operational decision.
- Never commit credentials, API keys, or account numbers. All templates use explicit `<PLACEHOLDER>` values that must be filled in locally, from a secret vault, never in git.
