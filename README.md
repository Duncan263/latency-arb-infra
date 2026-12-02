# LATENCY-ARB-INFRA

Independent latency-arbitrage trading infrastructure: design documents, configuration templates, and our own Python codebase — owned and maintained by us, instead of depending entirely on a third-party trading software provider.

This repository is the external, durable backup of the project. If a machine fails, a session is wiped, or access to a system is lost, the design and the operational baseline survive here and can be restored from a fresh clone. See `docs/backup-policy.md`.

## Goal

- Own the full infrastructure stack: server placement, data feed, broker connectivity, monitoring.
- Document every design decision so any component can be rebuilt from this repository alone.
- Keep an always-current external backup on GitHub.

## Repository map

| Path | Contents |
|------|----------|
| `docs/architecture.md` | Complete infrastructure design: how latency arbitrage works, the three core components, hub guide (LD4 / NY4 / TY3), latency math, deployment topology |
| `docs/roadmap.md` | Agreed 8-phase build order, priorities, working principles |
| `docs/codebase.md` | Guide to the Python codebase: layout, design rules, how to run |
| `docs/broker-detection.md` | Factual summary of the broker-detection and countermeasure claims made in the source video, with explicit risk and compliance warnings |
| `docs/backup-policy.md` | Rules for maintaining this repository as the durable backup (what to commit, cadence, restore procedure) |
| `docs/source/transcript.md` | Full timestamped transcript of the source video, archived as reference material |
| `templates/fix-api-config.template.yaml` | FIX API session configuration template with placeholders |
| `templates/vps-provisioning-checklist.md` | Colocated VPS provisioning and validation checklist |
| `templates/monitoring-spec.template.md` | Own-account telemetry: metrics, thresholds, review cadence |
| `latarb/` | Python starter package (Phase 2): models, config, feeds, latency, detection, monitoring |
| `tests/` | Component test suite — every module tested in isolation |

## Codebase (Phase 2)

Python starter package `latarb/`: configuration loading, market-data models, a feed abstraction with a deterministic replay feed, latency measurement, gap detection, and metrics telemetry. Every component is independently tested; nothing connects to a broker or a live feed yet.

```bash
pip install -r requirements-dev.txt
pytest -v
python -m latarb.runtime   # deterministic end-to-end demo
```

CI runs the test suite on every push (`.github/workflows/ci.yml`).

## Status

**Phase 1 (documentation) and Phase 2 (starter codebase) complete.** No live connections to brokers or feeds exist yet; see `docs/roadmap.md` for what comes next.

## Disclaimers

- This repository is for documentation, planning, and starter engineering. It is not financial advice.
- Latency arbitrage is prohibited by the terms of service of most retail forex brokers, and brokers may apply countermeasures including profit confiscation and account closure. Read `docs/broker-detection.md` before making any operational decision.
- Never commit credentials, API keys, or account numbers. Templates and code use explicit `<PLACEHOLDER>` values and environment-only secrets (`latarb.config.get_secret`); filled-in values stay in a local secret vault, never in git.
