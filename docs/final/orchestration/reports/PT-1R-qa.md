---
handoff_id: HO-PT-1R-qa
task_id: PT-1R
date: 2026-12-06
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/PT-1R-tech-lead.md@f97ef3b (task/PT-1R; work 2fe19fb)
reviewed_commit: f97ef3b2d703e531f5cc918ab0b9749bacab89e2
source_commit: gate/PT-1R-qa head (tests + this report)
verdict: ACCEPT WITH NOTES
---

# PT-1R: QA report (Gate 1)

Verdict: ACCEPT WITH NOTES. No blocker or major reproduced. Targeted tests only (as instructed), load average 2.5 at start.

## Results
```
uv run --extra play --extra online --extra train pytest -q -p no:cacheprovider  (11 files: test_pt1r_viewport, test_web_bridge, test_t39_camera, test_t39_qa_camera, test_eval_t39_boundary, test_pt1_fix_render, test_qa_pt1_fix, test_pt1_int_qa, test_pt1_scroll_visibility, test_qa_pt1_visibility, test_t28_window)
153 passed, 2 xfailed in 10.43s
tests/test_qa_pt1r_gate.py (mine, new)
19 passed in 0.30s
```
Full suite not run (targeted only); the Tech Lead's full-suite line (3758 passed, 35 skipped, 11 xfailed) is theirs, not reproduced here.

## Acceptance criteria to evidence
| Check | Met | Evidence |
| --- | --- | --- |
| AI path byte-identical | yes | `git diff --name-only b3f84ac..f97ef3b`: no `pop/versus.py`, `pop/window.py`, `pop/observation.py`, `agents/**`, encoder; only `pop/display_view.py` new in `pop/`. STATE_FIELDS lives in unchanged files. |
| AI observation identical with/without human view | yes | my `test_building_the_human_view_never_changes_the_ai_observation_or_the_duel` (seeds 1,2,5, both seats, 80 frames, sha of `observe()` and legal actions, frames equal) |
| Human screen 11x3 clamped | yes | `display_view_around`; a rival at 5 columns drawn, at 6 not (`test_a_rival_at_five_columns...`) |
| Nothing outside the viewport on the wire | yes | WebGame payload for both seats identical for the other rival at 6 vs 9 columns (draw and seat_view); no draw outside 352x192 at gx 0/1/5/14/W-2/W-1, rows 0/5; online server (127.0.0.1, free port, two Chromium contexts): key set equal for both seats, no camera/world/origin/seed field, oob 0 both seats; desktop `--screenshot` per TL; bridge tests |
| Disguise masking | yes | disguised rival is `kind: guard`, same key set as guards, no `disguised`/`rival` text at distances 1..5; other seat's rigs never in `my_traps` |
| PT-1 band and extrapolation removed | yes | none of `unseen_columns, unseen_draws, UNSEEN_ALPHA, SIGHT_COLS, sight_edges, _exit_target` in play.py or render |
| PT-2/PT-3 preserved | yes | HUD layer present for both seats; existing PT-2/PT-3 tests in the 153 pass |
| Auto-fit scale | yes | `fit_scale(2,w)`: 1366->1, 1920->2, 2560->3, 3840->3, 700->1 |
| Existing-test edits on lists, nothing weakened | yes, one extra | Reviewed the diffs of test_web_bridge, test_t28_window, test_t39_camera: the changes are added `display=` argument / 320->352 / stand_point col 4->5, assertions intact. Removed tests are only those for the removed band/extrapolation/sight. **The one extra, for Saad:** `tests/test_web_bridge.py::test_payload_is_derivable_from_the_human_seats_observation_only` (one added argument `display=display_observation(...)` plus an import). Nothing weakened: it still asserts `seat_view == observe()` and `draw == rebuilt draw`. |
| Variant A | not built | recorded: only variant B (leading strip stays black during a flight) ships. |

## Browser runs (Chromium headless shell 1255, Playwright-core from the Codex runtime; repo `tests/browser_t39/*.cjs`)
* Online (`python -m server --port 0` -> 57884; two contexts): all PASS: A runs, lefts 0..10, max camera step 8 px, rest-x spread 0, delta 0 after stop; B standing never moves; B runs 20..12; oob 0; same state key set both seats; no console/page errors.
* Local two-player and single-player (built `tools.web.build` to scratch, served on 58123; Pyodide fetched from its CDN): all PASS, lefts 0..12, spread 0, oob 0, jump recorded, no page errors. "Right edge not reached" (script note).
* Not covered in the real browser: right world edge, entry/exit flights, vertical movement and former room boundaries beyond the run range (the scripts do not drive them); covered by Python wire tests only.
* Screenshots outside git: `/private/tmp/claude-501/s/244113509349/scratchpad/shots/` (online-A.png viewed; 11 columns, hearts, rival 5 columns right), built from f97ef3b. No GIF made.
* The `/private/tmp/claude-501/qa/pw` playwright-core stub is empty (no package.json); I used another install.

## Indirect disguise tells (#244 (1))
Probe: seeds 1..3, guards barracks and pit_hall, A beside a guard, B disguised and standing 5 columns off, 1800 frames; every display figure compared by (kind, posture, stance, armed, motion effect/frames).

| # | Tell | Classification |
| --- | --- | --- |
| 1 | A standing, motionless, unarmed disguised rival has the identical figure record to an idle guard (key set, values) | no leak: parity holds |
| 2 | Guards patrol (`moved`/8 seen 48 times in 1800 frames) and engage (lunge); a standing disguised rival never does, and over a long watch can be told apart; the human now reads this to 5 columns, one more than before (4) | legitimate gameplay clue: visible behaviour any player could read in the original design; the rules do not hide it |
| 3 | A disguised rival's moves outside the guard repertoire are masked (`motion` None, R-V18/R-V25), so a disguised jump shows as a position change without a pose | legitimate clue (what the screen would show); reuses `GUARD_MOTIONS` and `suspicious_rise`; not exercised by me beyond reading `display_view.py` (unverified) |
| 4 | A figure whose move ends on screen is drawn along its arc from an off-screen start | legitimate: what a physical screen shows; reveals nothing the next frames would not |
| 5 | Wire/draw list carries no `disguised`, identity, other seat's traps | no unintended leakage found |

Unintended information leakage: none reproduced.

## Human-vs-human visibility asymmetry from clamping (#244 (2))
Reported, not a required fix. The viewport depends on the own cell only, clamped at the world edges, so near an edge the two viewports differ in offset. World is 30 x 6 columns/rows.
* Same row (row 2): 270 ordered pairs seen mutually, 60 ordered pairs one-way (30 unordered pairs). Example: A at gx 0, B at gx 6..10: A (view 0..10) sees B; B (view 1..11 once at 6) does not see A. Same mirrored at the right edge. Away from the clamp (both gx 5..24) there is no asymmetry (asserted, `test_clamping_asymmetry_is_bounded_and_counted`).
* All row combinations over all grid cells (before filtering walls): 6900 ordered pairs where either sees, 1140 one-way. Of those, 744 involve A within 6 columns of an edge; 336 have both rivals in the interior (these are the cross-row cases, where the vertical clamp of 3 rows differs). The Tech Lead's wall-filtered count (5,196 / 916) is a different population and I did not recompute it.
* Never reciprocal beyond 5 columns: no case of either seeing the other past 5 columns.

## Findings
1. [minor, observation] Single-player `Renderer.draw_room` now 352 px wide (shared `ROOM_W`); the 1p browser run showed no oob but I did not inspect the right 32 px by eye.
2. [minor, reported] One-way visibility at world edges and rows (above); documented as R-V48 O1.
3. [note] `tests/test_web_bridge.py` extra edit (above), for Saad.
4. [note] Human-vs-AI asymmetry (5 vs 4 columns) as disclosed in RL_POLICY.
5. [note] Browser coverage gaps listed above.

## Not checked
Full suite; right edge / entry / exit / vertical in a real browser; `play.py` split screen on a 1,920 px display (only `fit_scale` arithmetic); telemetry/replay; GIF.
