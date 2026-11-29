# T35-fix1: apply Saad's approvals #144–#147 and QA F1

- Assigned: tech-lead; then qa (Gate 1, quick); Gate 3. Base `task/T35` e441a68 → branch `task/T35-fix1`. Edit in place only (#143).
- Permitted write paths: `docs/final/TRACKER.md`, `docs/final/PROJECT_PLAN.md`, `docs/final/CONFIGURATION.md` (B2 line only), `docs/final/playtest/LOG.md` (only the #147 additions; Saad's observations and interpretation untouched), plus the report.
- Do: mark P1, P2, P3, P4, P6 approved citing #144–#146 with the exact definitions recorded there; P5 stays "Proposed"; CONFIGURATION.md B2: replace the stale sentence with a dated note "Decided 2026-11-27 (#121); see agent-team/coverage-map.md in the official repository"; LOG.md: the three #147 additions verbatim; QA F1 (`reports/T35-qa.md`@91aed76): dated note that dev run 46210678040 on 577a6bf failed on a timing-sensitive test (`test_expired_baseline_rooms_stop_their_worker_threads`) that passes locally, and cite the latest successful dev run you read with `gh`.
- Deadline: tonight. Push as soon as done.
