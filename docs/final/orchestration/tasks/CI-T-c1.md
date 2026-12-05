# CI-T-c1: portable M3 golden tests (bug-fix → qa → Gate 3; #215, #217)

handoff_id: HO-CI-T-c1 · Agent `bug-fix` · Branch `fix/CI-T-c1` from `task/CI-T` 25fdf51.
Consume first: `reports/CI-T-qa-defects.md` and `reports/CI-T-qa.md` @ 658699f (gate/CI-T-qa).
Approved by Saad (#217): edit exactly the 6 failing tests named in CI-T-qa.md F1 so discrete fields (features, actions, rewards, outcome, frames, RNG stream) stay bit-exact and float fields (values, logps, params/optimiser floats) are compared with a stated tolerance. No other existing test, no production code, no skip/xfail.
Permitted: `tests/test_M3_diagnostics.py`, `tests/test_M3_qa_equivalence.py`, `tests/test_M3F_followups.py`, a new helper under `tests/` if needed, `docs/final/orchestration/reports/CI-T-c1-bug-fix.md`.
Acceptance: the 3 files pass on macOS and in the Docker linux/amd64 reproduction from CI-T-qa.md; a negative check shows a changed discrete field still fails; report states the tolerance and why. Targeted tests only (another worker runs the full suite).
