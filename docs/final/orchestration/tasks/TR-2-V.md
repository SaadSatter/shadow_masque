# TR-2-V: consolidated TR-2 validation, H7 freeze plan, evidence preservation (ml-agent → qa → evaluation-specialist → Gate 3; #212–#216)

handoff_id: HO-TR-2-V · Agent `ml-agent` · Branch `ml/TR-2-V` from `ml/TR-2-R` ad47780. Read-only on code and evidence; no training, no held-out data, no new games beyond replay verification capped at 5 minutes wall time.

Consume first: `reports/TR-2-consolidated.md` and `reports/TR-2-R-ml-agent.md` @ ad47780; `reports/TR-2-R-qa.md` @ e2019b7; `reports/TR-2-R-evaluation-specialist.md` @ 1bb3089; `RUN-scroll-run-3-record.md`, `RUN-TR-XF-record.md`, `RUN-TR-XP-record.md`, `INCIDENT-H7-2026-12-03.md` (main); INT-P Gate 2 report @ f1826a7 (E1, E2, E8); decisions #206–#216.

Write `docs/final/orchestration/reports/TR-2-V-ml-agent.md` (the handoff) containing:
1. Final consolidated TR-2 report section: what was trained, the six #212 acceptance criteria one row each (threshold, measured value, verdict, evidence file @ sha), and the approved claim wording only (#213; no stronger claim).
2. Self-play, stalemate and regression analysis from existing logs: draws/WAIT locks vs TR-1 and baseline-4, per start and seat; regressions vs TR-1 on any opponent or start; each finding with counts and file@line. State plainly whether any finding is a "significant weakness" by the proposed INT-P 6.3 thresholds (those thresholds are still proposals; say so).
3. H7 freeze plan: exact candidate commit, files to hash (run_h7.py, h7_decision.py, stats.py — E2), the E1 test amendment needed (changes H7.frozen_commit only), clean-worktree procedure, single claim, greedy only, incident constraints, expected runtime. Plus the list of authorisation elements Saad must state; do not write his words.
4. Evidence preservation inventory: every TR-2/TR-1/TR-X* run folder, log, snapshot (original and compressed SHA-256), report and branch, with location and whether it is on a pushed branch. Flag anything existing only on local disk.

Optional: a small analysis script under `tools/rl/analysis/` with its own test `tests/test_tr2v_*.py` if needed to compute figures reproducibly. Permitted write paths: those, plus `docs/final/orchestration/proposals/H7-freeze-TR-2.md`. Targeted tests only (another worker runs the full suite).
Gates: 1 (qa), 2 (evaluation-specialist), 3. Not approved: training, H7 execution, re-freeze commits, any merge.
