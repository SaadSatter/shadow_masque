# FB-COUNT-c1 — Gate 1 QA brief

- Under review: `fix/FB-COUNT-c1` @ `740d365` (from 0de32d6). Read first: `docs/final/orchestration/reports/FB-COUNT-c1-bug-fix.md` at that commit; defect brief `tasks/FB-COUNT-c1.md` (#317).
## Verify
1. Count = unique failed decisions in `play.py` exit message, `server/__main__.py` per-duel line, `Match.trace()` (`failed_decisions` added; `fallbacks` keeps both reasons). Key `(match, seat, call|frame)` never merges across seats or matches.
2. Regression tests: Bug Fix did not see its tests fail first. Show the defect is caught against pre-fix behaviour (e.g. run the counting assertions against 0de32d6's logic, or reason from code), and run QA's own F1 tests from `gate/TR3-DEFAULT-qa` fe6d197 on top of 740d365 with the strict-xfail markers removed (#318): they must pass.
3. Out of scope untouched: gameplay/engine, fallback execution (`agents/modes.py` byte-identical to 0de32d6; TR-3 manifest test passes), weights, TR-2/TR-3 policies, evaluation code/results; no existing test edited. Note the helper's location (`web/fallback_count.py` imported by `server/` and `play.py`) and whether it creates any import-boundary problem (engine must not import pygame; server/web layering).
4. Consumers that were already correct (`web/bridge.py:202`, versus runner, `evaluation/*`) still report 1 per failure, so all interfaces agree.
5. Full suite in a fresh clean worktree with `--extra online --extra train --extra play`; real line.
Tests and report only, on `gate/FB-COUNT-c1-qa` from 740d365: `docs/final/orchestration/reports/FB-COUNT-c1-qa.md`. Verdict ACCEPT / ACCEPT-with-notes / REJECT. No merge, no deploy.
