---
handoff_id: HO-PT-1-tech-lead
task_id: PT-1
date: 2026-12-05 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-1.md@c053b39; docs/final/orchestration/PLAYTEST-FINDINGS-2026-12-05.md@c053b39
source_branch: task/PT-1
source_commit: see "Commit to review" below
reviewed_commit: n/a
verdict: n/a
---

# PT-1: tech-lead report (investigation + failing tests)

Status: done (investigation; no fix, by brief). Classification: **(b) design question**, with one (a)-style render option.

Base note: the brief names base `experiment/scroll` 0c705c0. The branch tip is c604be6 (the sha in the findings file), and 0c705c0 is an ancestor of it. I based `task/PT-1` on c604be6 (the tip Saad played). Say so if 0c705c0 was meant.

## Work completed
Read the window, sight, observation and draw code, built seeded reproductions, and wrote tests that capture the two sudden appear/disappear defects. Nothing outside `tests/test_pt1_*.py` and this report changed. No fix, no server run, no TR-2/H7 files touched.

## Root cause (file:line)
The picture is already continuous for the observer's own movement (T39 follow camera). What Saad sees while stationary is the other rival's **visibility**, which is cut off by the figure-sight rule, not the camera.

1. Window: `pop/window.py:117-131` `view_around` centres a 10x3 window on the seat's own cell only. Stationary observer means a fixed window, so the screen is a room-sized map (`render/draw_list.py:497` `follow_shift` is 0 when the rival is at rest).
2. Figure sight: `pop/versus.py:488-503` `Duel.sees_figure` allows a figure only within 4 columns and 1 row of the seat's own rival (R-V43, Saad #155/#157). The window shows 5 columns to the right, so a rival at distance 5 stands on drawn, lit floor and is invisible.
3. The test uses the figure's **origin cell**. `pop/versus.py:1226-1228` (`observe`: `at is None or not duel.sees_figure(seat, r.kid.cell)`) drops the figure if that cell is out of sight. The engine's `kid.cell` changes only when a move ends (observed: a 4-cell flip keeps the origin cell for all 8 flight frames, then the cell jumps).
4. Jump into sight: the whole flight is unobserved (origin out of sight), then the rival is observed at the landing cell, mid-way into its next move. Trace (A fixed at (2,0,1), B at (2,0,8) holding RUN_JUMP_LEFT, seed 3): frames 4-11 flip from col 7 to col 3, `figures == []`; frame 12 figure appears at distance 2.
5. Jump out of sight: `pop/versus.py:1195-1199` `_motion_view` sets `motion.to = None` when the end is out of sight. `render/versus_view.py:132-143` `pose` then builds the clip with `after == before`, so the figure hops **in place** for 8 frames (drawn x constant 240.0 in the trace) and vanishes at landing. This is the only part a render-only change could address.
6. Screen edge: the 4-column sight at the left equals the window edge, but the right side has a 1-column band where a rival stands unseen on screen (R-V43 says this is deliberate so a disguised rival and a guard look alike).

## Desktop, browser, online consistency
All three use the same inputs: `play.py:343-362` (own draw calls, same `obs`, `FollowCamera`), `web/bridge.py:322-327` and the server through the bridge (`server/match.py:11`). None filters entities of its own; every figure drawn comes from `obs["figures"]`. So there is no render/client filtering divergence: **not (a)** in the brief's sense. The defect is identical on all three because it is in the observation.

## Classification
- **(b)** Both defects come from the observation rule (R-V43, #155/#157, plus `_motion_view`). Any fix that shows a rival in flight from outside sight changes `observe` / sight rules and therefore what a seat (and TR-2) sees. Per the brief I stopped here and did not implement.
- **(a)-style, render-only, entry excluded:** drawing a jump that leaves sight as travelling out (extrapolate along `facing`, run-jump length from `effect`/`frames`, clipped at the sight edge). It uses only fields already observed (`facing`, `effect`, `frames`), since `to == None` already tells the seat the landing is out of sight. No new information. Needs Saad's OK because it touches R-V25-style masking arguments, but it does not change `pop/` or any observation.

## Options for Saad (none implemented)
| Option | What changes | Information granted | TR-2 / eval impact |
| --- | --- | --- | --- |
| O1. Render-only exit extrapolation | `render/versus_view.py` `pose` for `to is None` jumps; web/desktop/server follow via shared code | none | none; observations identical, evaluation valid |
| O2. Track a flight from its first frame: sight tests the figure's drawn position per frame (in-flight cells), not the origin | `pop/versus.py` `observe`/`_motion_view`/`sees_figure` | a rival is seen a few frames sooner, and a flight that begins out of sight is seen entering | changes the seat observation and legal-action timing for AI and baselines; TR-2 weights were trained on origin-cell sight, H7 scenarios and sealed evidence assume R-V43. Needs CQ-1 approval, re-evaluation, probably retraining |
| O3. Widen the window-visible band to equal figure sight (sight 5 right, or draw the window 4+4 plus a fade) | R-V43 numbers | a rival at distance 5 becomes visible | same as O2, plus changes R-V25 masking analysis |
| O4. Keep as designed; add a visual cue only (for example a dim fade of the right column) so unseen floor does not read as watched) | render | none | none |

Recommendation: O1 for exit, then ask Saad whether entry needs O2. Trade-off: O2 is the faithful fix for "visibly jumping into view" but is a design and AI-observation change.

## Impact on TR-2 / evaluation assumptions
O1 and O4: none. O2/O3: the observation distribution changes (figures appear earlier, flight motion newly present with out-of-origin cells); TR-2 and baseline observation encoders, H7 scoring assumptions about sight, and the T28/T39 leak tests (`tests/test_t28_*`, `test_eval_t39_boundary.py`) would all need re-review, and Gate 2 applies. Nothing here has been run against TR-2.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Root cause with file:line | yes | above |
| 2 | Reproduction steps | yes | tests, and "How to check" |
| 3 | Before evidence, screenshots outside git | partial | No screenshots: play.py cannot place rivals to reproduce the scenario, and a rasteriser for the draw list does not exist. Substituted deterministic frame traces (above, and from the xfail tests). No images, so no SHA-256 to record |
| 4 | Failing tests, new `tests/test_pt1_*.py` only | yes | `tests/test_pt1_scroll_visibility.py`, two strict xfails that fail under `--runxfail` |
| 5 | (a)/(b) classification, stop if (b) | yes | (b); not implemented |
| 6 | Impact on TR-2/evaluation, fix outline | yes | above |

## Tests run
```
uv run pytest -q tests/test_pt1_scroll_visibility.py
2 passed, 2 xfailed in 0.07s
uv run pytest -q --runxfail tests/test_pt1_scroll_visibility.py
2 failed, 2 passed in 0.07s   (the two real failures)
```
Real failures under `--runxfail`: `assert seen_in_flight` is False (jump in), and `drawn x stays in one cell: 240.0..240.0` (jump out). The full suite was not run (the orchestrator said another worker does that).

## Findings
- [major] design, `pop/versus.py:1226` (+ `:488`): a flight starting outside figure sight is invisible; rival pops in at landing. Reproduced (frames 4-11 empty, 12 present).
- [minor] render, `render/versus_view.py:132`: a flight leaving sight is drawn in place. Reproduced (constant x).
- Not found: render or client filtering that differs from the observation, in desktop, web or online.

## Known limitations
No screenshots; only the flip (running jump) was traced for entry and exit, plus the standing and single-step walk into sight (a walk appears at distance 4 with its 4-frame step already in progress, the same cause); guards share the rule and were not traced separately; tests use the engine directly, not the browser or server.

## Unresolved findings
The two above, until Saad chooses an option.

## Requested next action
Commit to review: the commit on `task/PT-1` that holds this report (its sha is in the orchestrator's merge record; the work is the one test file plus this report).
What changed: tests and report only; no behaviour change.
How to check it: `uv run pytest -q tests/test_pt1_scroll_visibility.py`, then with `--runxfail` to see the real failures.
What I am unsure about: whether 0c705c0 or c604be6 was the intended base; whether the exit hop is classed (a) or (b) (it follows from `to=None`, which is observation); strict xfail instead of plain failing tests, chosen so the suite stays green.
Touches the knowledge boundary or AI seat: no for this commit (tests and docs only), yes for options O2 and O3 (Gate 2 would apply then).

Orchestrator: present O1-O4 to Saad.

## Student decision required
Which option (O1-O4), and whether a rival entering sight in flight (O2/O3) is wanted given it changes what the AI sees. Not answered here.
