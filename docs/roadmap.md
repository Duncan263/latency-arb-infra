# Development Roadmap

Agreed build order (owner decision, December 2026):

| Phase | Development | Priority | Status |
|---|---|---|---|
| 1 | Infrastructure documentation and runbooks | High | Done |
| 2 | Python starter codebase | High | Done (this baseline) |
| 3 | Real-time price-feed integration | High | Pending |
| 4 | Latency measurement engine | High | Core math shipped in Phase 2; real-source integration pending |
| 5 | Arbitrage signal detection | High | Starter detector shipped; depth/spread-aware logic pending |
| 6 | FIX API execution module | Medium | Pending |
| 7 | Monitoring dashboard | Medium | Telemetry registry shipped; dashboard pending |
| 8 | Automated backup and disaster recovery | High | Pending |

## Principles

1. **Own everything.** Avoid unnecessary dependencies on proprietary trading software.
2. **Back up everything.** Every meaningful milestone is committed to GitHub (see `docs/backup-policy.md`).
3. **Build incrementally.** Test every component independently before integrating it.

## Public-repository precaution

The repository is public: credentials, proprietary data, and third-party material
that we do not have permission to redistribute must never be committed.
Secrets are environment-only (`latarb.config.get_secret`); `.gitignore` blocks
common secret and log files. (The archived transcript in `docs/source/` was
added by explicit owner decision for internal reference; revisit that decision
if the distribution scope ever changes.)
