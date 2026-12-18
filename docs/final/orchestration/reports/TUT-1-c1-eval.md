---
handoff_id: HO-TUT-1-c1-eval
task_id: TUT-1-c1
date: 2026-12-15 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/TUT-1-c1.md@bc8a736; reports/TUT-1-c1-bugfix.md@1ab30d7; reports/TUT-1-c1-tech-lead.md@010aaa3; reports/TUT-1-c1-qa.md@0d59365 (ACCEPT)
reviewed_commit: 010aaa3 (origin/task/TUT-1)
verdict: ACCEPT
---

# TUT-1-c1 Evaluation Gate 2

Verdict: **ACCEPT**. No findings. Finding 1 of reports/TUT-1-eval.md@ad6f628 is resolved.

## Checks
| Check | Result | Evidence |
| --- | --- | --- |
| Tutorial `seat_view` change touches only tutorial rooms | met | `git diff ad6f628 010aaa3 --stat -- pop agents tools evaluation` is empty. The only server change is `server/tutorial.py`: `TutorialGame._seat_payload` copies `seat_view`, sets a fixed `PRACTICE_TASK` and pops `minutes_left`. `TutorialGame` is a subclass, so duel `WebGame` payloads are untouched. |
| Duel seat_view, AI seats, encoder, evaluation data unchanged | met | No change under `pop/`, `agents/`, `tools/`, `evaluation/`. Encoder and leak tests pass (below). No held-out data was read or run. |
| Skip/Back leak nothing | met | The page sends only `{type:"tutorial", op}`. `receive` accepts only ops in `("skip","back")` for the sender's own seat, moves one step (clamped in `_go`), and replies with the fixed `lesson_view`. No client-chosen step, seat or completion. `PRACTICE_TASK` is a constant. |
| Determinism kept | met | `_go` rebuilds the stage from a fixed builder each time (`_stage_now`), no wall clock or global RNG added; `now` is passed in by the caller as before. The tutorial has no AI seat and no rival. |
| Finding 1 resolved | met | Regression test `test_seat_view_has_practice_wording_and_no_duel_clock` passes; QA also confirmed practice wording and no `minutes_left` on a real websocket. |

## Tests run (targeted only)
`uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_tut1_tutorial.py tests/test_tut1c1_buttons.py tests/test_leakage.py tests/test_t28_leaks.py tests/test_rl_encoder.py tests/test_t41_encoder.py tests/test_t28prep_encoder_view.py`: **92 passed**. I relied on QA's clean-tree full-suite run (4790 passed) and did not repeat it. No training, held-out or paid calls.

## Not verified
No browser click-through of the buttons (QA and the Tech Lead say the same). I did not run QA's `test_tut1c1_qa.py` (on its gate branch, not on task/TUT-1).

## Student decision required
none
