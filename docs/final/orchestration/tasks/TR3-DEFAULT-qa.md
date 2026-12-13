# TR3-DEFAULT — Gate 1 QA brief

- Branch / commit under review: `task/TR3-DEFAULT` @ `0de32d6` (suite ran at `b2df93f`; 0de32d6 is report-only).
- Handoff to read first, at that commit: `docs/final/orchestration/reports/TR3-DEFAULT-tech-lead.md` (incl. "Update after #316").
- Original brief: `docs/final/orchestration/tasks/TR3-DEFAULT.md`. Decisions in force: #306, #314, #315, #316.

## Verify independently
1. TR-3 is the default (`sm_playtest.install()`, `tools/web/build.py`); TR-2 selectable via `SM_RIVAL=tr2` and `--rival tr2`; a TR-3 hash mismatch raises `WeightsError`. Hashes: TR-3 `7723bcee…`, TR-2 `254690a8…`.
2. Test edits match #314 exactly (class a: TR-2 identity/parity assertions unchanged, only fixture/pytestmark added; class b: runtime default → TR-3) plus the single #316 assertion. Diff every edited existing test against base f3fe8e1 and flag anything beyond that.
3. Fallback path (#315): one injected TR-3 inference error yields exactly one fallback execution, labelled `"source": "fallback"` in the versus runner, and play recovers on the next decision (pygame, server, runner).
4. Double counting (#316 condition): reproduce the Tech Lead's 2(b) finding — `play.py:413-414`, `server/__main__.py:67-68`, `server/match.py:442` report 2 per failure; `web/bridge.py:202`, `pop/versus_runner.py`, `evaluation/*` report 1. Report as a finding; do not fix.
5. Full suite in a fresh clean worktree with `--extra online --extra train --extra play`; report the real line.
6. No network in tests; no `agents/rl/tr3.py` or weights change.

Write tests and your report only (`docs/final/orchestration/reports/TR3-DEFAULT-qa.md`) on branch `gate/TR3-DEFAULT-qa` from 0de32d6. Verdict ACCEPT / ACCEPT-with-notes / REJECT. No merge, no deploy.
