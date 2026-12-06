---
handoff_id: HO-PT-1-fix-tech-lead
task_id: PT-1-fix
date: 2026-12-05 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-1-fix.md@6268e6a, reports/PT-1-qa.md@5e7be78
source_branch: task/PT-1-fix
source_commit: see "Commit to review"
reviewed_commit: n/a
verdict: n/a
scope: render-only exit-flight extrapolation (O1) and unseen-column dim (O4), decision #228
next_action: QA reviews; Gate 2 evaluation (new draw-list colour form, no observation change)
student_decision_required: no
---

# PT-1-fix: tech-lead report

Status: done (targeted tests only; the full suite is run by another worker).

## Work completed
- O1: `render/versus_view.py` `pose(..., sight=None)`. A figure whose motion is a flip with
  `motion.to` None is extrapolated along its own `facing` for the cells that flip crosses
  (5 for a running flip, 3 for a standing one; the span is looked up from `motion.frames`, both
  already in the observation). It is cut off (pose returns None, nothing drawn) once it passes
  the far side of the last figure-sight column (own column +/- 4, from `obs["me"]["col"]`).
  Without `sight` the old picture is drawn.
- O4: `render/draw_list.py` `unseen_columns/unseen_draws`: a translucent black band over each
  window column more than 4 from the seat's own column (normally the fifth on the right; on a
  clamped window also any left column beyond 4). Desktop `play.py` draws the same bands.
- Web: the band uses the existing rect draw with colour `#000000` + opacity byte
  (`#rrggbbaa`), so no draw key is added (existing key-set tests unchanged);
  `web/draw.js` reads the opacity. Desktop, browser and online share `seat_draws`.
- Jump-into-sight unchanged (entry xfail stays, accepted by #228). No change to `pop/`,
  `agents/`, `server/`, observation, encoder or macros.

## Paths
`render/versus_view.py`, `render/draw_list.py`, `play.py`, `web/draw.js`,
`docs/final/GDD.md` (visibility note), `tests/test_pt1_scroll_visibility.py` (exit xfail
removed; entry xfail kept), new `tests/test_pt1_fix_render.py`, this report.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Exit flight drawn continuing, clipped at the sight edge, observed fields only | yes | `test_exit_flight_*` in `tests/test_pt1_fix_render.py` |
| 2 | Direction, no overshoot, clipping | yes | right/left tests, span test, cut-off test (once cut off stays cut off) |
| 3 | R-V25 disguised | yes | `test_disguised_rival_is_drawn_like_the_undisguised_one...`: disguised draws are x-identical to the plain rival; masked (motion None) pose is unchanged with sight edges |
| 4 | Stealth pins pass; observation traces byte-identical | yes | pins in both files; `test_observation_trace_is_identical_and_not_mutated_by_drawing` |
| 5 | Unseen column dimmed, reveals nothing | yes | `test_unseen_column_is_the_fifth...` (draw is a function of the seat's own column only) |
| 6 | Exit xfail now passes; entry xfail stays | yes | 3 xfailed remain: 1 TL entry, 2 QA entry/exit-repro (see below) |

## Tests run
```
PYTHONPATH=. uv run pytest -q tests/test_pt1_fix_render.py tests/test_pt1_scroll_visibility.py tests/test_qa_pt1_visibility.py tests/test_web_js.py
34 passed, 3 xfailed
PYTHONPATH=. uv run pytest -q <the 49 test files that import draw_list, versus_view, web.bridge or play, minus those needing numpy>
5 failed, 631 passed, 43 skipped, 3 xfailed in 76.89s
```
The 5 failures are environment: `ModuleNotFoundError` for `websockets` (test_online_boundary,
test_t22fix2_overlap) and `pygame` (test_t38_rig_key x3); this worktree's venv has neither
extra. They are not run against the base here. The pygame desktop path (`play.py`) was
therefore not executed by me; it was changed by reading and is the unverified part.

## Findings
- QA's `test_exit_flight_travels_leftward_seed_41` (PT-1-QA-2, `tests/test_qa_pt1_visibility.py`)
  still xfails: it calls `pose` without the new `sight` argument, which by design draws the old
  picture. The 3 xfails are therefore: TL entry, QA entry, QA exit (old call). QA should
  repoint or retire the QA exit test; I did not edit QA's file.
- Observed fact: a running flip is first observed at its flight start, already 1 cell past
  its run-up cell, so with the observer 3 cells away it is drawn for about 3 of 8 frames
  (about 2 cells) before it crosses the sight edge. That is the true travel inside the
  sight; nothing is drawn beyond it.

## Known limitations
- A flip the engine shortens (wall, gate, R-V23) is drawn at the nominal span until cut off.
- Dim band opacity (0.45) is a tuning choice for Saad/QA to look at; no screenshots were
  taken (no pygame here).
- Vertical flips (row change) are not extrapolated.

## Unresolved findings
Entry (jump into sight) stays invisible in flight: accepted by #228.

## Requested next action
Commit to review: the commit holding this report on task/PT-1-fix
What changed: the picture only; a flip that leaves sight now travels on and leaves at the sight edge, and the unseen column is dimmed. Observations, rules and AI inputs are unchanged.
How to check it: `PYTHONPATH=. uv run pytest -q tests/test_pt1_fix_render.py tests/test_pt1_scroll_visibility.py`; then play.py local versus (needs pygame) with A idle and B doing a running flip away; and the hosted page for the `#rrggbbaa` band.
What I am unsure about: the clip rule (cut at the far side of the last sight column, not held), the 0.45 opacity, the left-side dim on clamped windows (my generalisation of "fifth right-hand column"), desktop pygame untested here.
Touches the knowledge boundary or AI seat: no (render only; reads only the seat's own observation; no observation, encoder or action change). Gate 2 optional for the colour-form change.

## Student decision required
None.
