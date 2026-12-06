---
handoff_id: HO-PT-1-qa
task_id: PT-1
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-1-tech-lead.md@815e6bf
source_branch: gate/PT-1-qa
source_commit: see the commit that holds tests/test_qa_pt1_visibility.py (this report's own sha is recorded by the receiver)
reviewed_commit: 815e6bfd49408943ee209e092a9ed072e616b873
verdict: ACCEPT WITH NOTES
scope: independent reproduction and verdict on the Tech Lead's PT-1 root cause and options
next_action: orchestrator presents O1-O4 to Saad; no defect handoff (the TL change is tests and report only)
student_decision_required: yes
---

# PT-1: QA report

Status: done. Targeted tests only (per the prompt); the full suite was not run. Load average 5.29 4.05 3.40.

## Verdict on the Tech Lead's analysis
Confirmed on every point I could test. The change is two files (`tests/test_pt1_scroll_visibility.py` and the report), so there is nothing to reject; the two reproduced defects are existing design behaviour awaiting Saad's choice, not defects in the TL's work. `ACCEPT WITH NOTES`.

## Work completed
Checked out 815e6bf on `gate/PT-1-qa`. Re-ran the TL tests (2 passed, 2 xfailed). Reproduced both symptoms with different seeds, cells, directions and the other observer seat, and added `tests/test_qa_pt1_visibility.py`.

## Reproduction (my seeds and starts, not the TL's)
| Claim | My check | Result |
| --- | --- | --- |
| Origin cell stays fixed for the whole flip (root cause 3) | seeds 11, 29; B (2,0,8) RUN_JUMP_LEFT | confirmed, `kid.cell` constant for all flip frames |
| Exit: `motion.to` is None while landing is out of sight (5) | seeds 11, 29; B (2,0,4) RUN_JUMP_RIGHT, A (2,0,1) | confirmed, every observed flip frame has `to: None` |
| Exit drawn in place | seed 41, leftward, A (2,0,7), B (2,0,4) | confirmed: drawn x 16.0..16.0 across the flight (need >= 32) |
| Entry invisible during flight | seed 41, observer is seat B, A at (2,0,9) flipping to column 5 | confirmed: no `figures` entry with `flipped` during the flight (seat swap does not change it) |
| 5-vs-4 right band (6) | seed 5; rival idle at distance 5 vs 4 | distance 5 unobserved, distance 4 observed; window shows 5 on the right |
| Stealth: idle rival beyond 4 columns never observed | seeds 11, 29, 41, columns 7-9 | holds |
| Determinism | seeds 11, 41, same trace twice | identical |
| No engine fields in figures | owner, seed, identity | none present |

`pytest -q tests/test_qa_pt1_visibility.py`: 11 passed, 2 xfailed. With `--runxfail`: 2 failed, 11 passed (the two failures are the entry and exit reproductions above).

## No front end filters differently
`rg figures` over `play.py`, `web/bridge.py`, `render/`: the only consumers are `play.py:347` and `render/draw_list.py:583-587`, both iterating `obs["figures"]` unchanged. Agree with the TL: desktop, browser and online share the observation, so the symptom is identical everywhere and is not a render or client filtering bug. (I did not run the browser or server; this is a code read.)

## Review of the TL's pins and xfails
- The two strict xfails fail for the stated reasons under `--runxfail`, and strict mode will force removal of the marker when a fix lands. They would not pass with the feature absent, so they are meaningful.
- Pins (idle rival at distance 7 unobserved; window constant under a rival's flight) are valid, but the window pin only covers one seed and one direction. Mine add seeds, columns 7-9, determinism and a leak check.
- Weakness: `test_rival_jumping_out_of_sight_is_drawn_travelling` asserts only a drawn x span of one column. It would not catch a fix that travels the wrong way or overshoots, and it uses `render.versus_view.pose` directly rather than the draw list. Any O1 fix needs a test of direction and of clipping at the sight edge.

## Options O1-O4 against Saad's constraints
Constraints: no hidden-position exposure, no extra AI information (#226), R-V43 (#155/#157), R-V25 masking.
- **O1 (render-only exit extrapolation).** Safe for the AI and for TR-2 (observations unchanged). Notes: (1) `to is None` already tells a seat that the landing is out of sight, so travel direction (from `facing`) adds nothing it cannot already see, but the extrapolated length must come from `effect`/`frames` and must be clipped at the figure-sight edge, never drawn past 4 columns, or the picture would show cells the rule hides. (2) A flip that the engine shortens (wall, gate, R-V23 settle) would be drawn travelling farther than it went; the figure then vanishes at the sight edge anyway, so acceptable, but test it. (3) A disguised rival's masked motion (R-V25) must be extrapolated from the masked effect so it is indistinguishable from a guard's. Meets Saad's "visibly jumping out"; does nothing for entry.
- **O2 (per-frame in-flight sight).** The faithful fix for entry. Information granted is real: a rival is observed a few frames before its landing and from an origin that is now outside sight. The figure only appears once its drawn position is within 4 columns, so a hidden position is not exposed, but the observation timing changes for AI seats and baselines. Needs CQ-1 approval, Gate 2 and re-evaluation. A disguised rival's flip is masked; a guard cannot flip, so the masking must be rechecked so entry timing does not distinguish them (R-V25).
- **O3 (widen figure sight to 5).** Changes R-V43 numbers and the #157 decision; grants the AI one more column. Not recommended without Saad.
- **O4 (visual cue only).** Safe. Does not address jump-in/out; only the 5-vs-4 band.
I agree with the TL's recommendation (O1 for exit, ask Saad on entry). I would add that O2 can be limited to a render-side effect only if the observation already carries what is needed; it does not (no figure is observed before landing), so O2 is necessarily an observation change.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Independent reproduction of jump-in and jump-out, different seeds/starts | yes | table above; seeds 11, 29, 41; observer seat B |
| 2 | Root cause confirmed (origin-cell sight, `_motion_view` to=None, 5-vs-4 band) | yes | tests `test_origin_cell_is_constant_during_a_flip`, `test_exit_motion_to_is_none_...`, `test_window_is_wider_...` |
| 3 | No front end filters differently | yes (code read) | `play.py:347`, `render/draw_list.py:583-587` use `obs["figures"]` as is; browser/server not run |
| 4 | Review strict-xfail tests and pins | yes | section above, one weakness noted |
| 5 | Evaluate O1-O4 vs constraints, R-V43, #155/#157 | yes | section above |
| 6 | Regression tests `tests/test_qa_pt1_*.py` | yes | `tests/test_qa_pt1_visibility.py`, 11 pass, 2 strict xfail |
| 7 | Verdict on the TL's analysis | yes | ACCEPT WITH NOTES |

## Scope check
`git diff --name-only c604be6..815e6bf`: only `tests/test_pt1_scroll_visibility.py` and the TL report. No production code, CI or other paths.

## Findings (reproduced)
- [major, design, existing behaviour] `pop/versus.py:1226` — a flight starting outside figure sight is unobserved until landing; rival pops in. Repro: `pytest --runxfail tests/test_qa_pt1_visibility.py::test_entry_flight_seen_for_observer_seat_b` (strict xfail id PT-1-QA-1). Expected a visible flight; actual none.
- [minor, existing behaviour] `render/versus_view.py:132` — a flight that leaves sight is drawn in place. Repro: `...::test_exit_flight_travels_leftward_seed_41` (PT-1-QA-2). Expected x moving across at least one cell; actual constant 16.0.
- [note] The TL's base choice (c604be6 rather than 0c705c0) is sensible; 0c705c0 is an ancestor.

## Not checked
Full suite, browser/Playwright, online server, walking or standing entry (only flips traced), guards, and screenshots (none exist). Nothing run against TR-2.

## Requested next action
Orchestrator: present O1-O4 to Saad. If he picks O1, give the Tech Lead the clipping, masking and direction test requirements above.

## Student decision required
Yes: the option for exit (O1 vs O4) and whether entry (O2/O3, an AI-observation change needing Gate 2) is wanted.
