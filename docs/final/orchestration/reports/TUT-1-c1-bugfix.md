---
handoff_id: HO-TUT-1-c1-bugfix
task_id: TUT-1-c1 (Part A)
date: 2026-12-15 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/TUT-1-c1.md@bc8a736; docs/final/orchestration/reports/TUT-1-eval.md@ad6f628 (finding 1); docs/final/orchestration/reports/TUT-1-qa.md@c735322 (minor 1)
source_branch: task/TUT-1
fix_commit: 6d6c426
status: done
---

# TUT-1-c1 Part A: tutorial seat_view wording

Defect: in a tutorial room `seat_view.task` was the duel sentence and `minutes_left` was present.

Regression test first: `tests/test_tut1_tutorial.py::test_seat_view_has_practice_wording_and_no_duel_clock`. It failed before the fix (AssertionError) and passes after.

Fix: `server/tutorial.py`, `TutorialGame._seat_payload` sets `seat_view.task` to a new constant `PRACTICE_TASK` ("Practice: learn the controls, one lesson at a time. There is no rival and no clock.") and drops `minutes_left`. The engine, `pop/` and the page are untouched; no existing test edited.

## Results
- `tests/test_tut1_tutorial.py`: 38 passed.
- Full suite on the clean, committed tree (`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider`): **4784 passed, 72 skipped, 49 xfailed, 13 warnings in 510.85s (0:08:30)**.
- Note: a first full run with the fix still uncommitted gave 3 failures (held-out tests require a clean tree, decision #64; e.g. `test_a_real_heldout_run_is_claimed_once_per_frozen_policy` errors "needs a clean tree"). They pass on the committed tree. 4784 = 4783 before + 1 new test.

Part B (Skip/Back) not done, left to the Tech Lead.
