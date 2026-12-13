---
handoff_id: HO-PT-1R-tech-lead
task_id: PT-1R
date: 2026-12-06
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-1R.md@882395c; docs/final/orchestration/reports/PT-1R-A-tech-lead.md@5639e65; docs/final/orchestration/reports/PT-1R-W-tech-lead.md@db4f878
source_branch: task/PT-1R
source_commit: 2fe19fb (work); the report is committed on top of it
reviewed_commit: n/a
verdict: n/a
---

# PT-1R: tech-lead report

Status: partial. Everything in the brief is built and the full suite is green, except edge-strip variant A (see "Known limitations": variant B is what ships).

## Work completed
* Base: `b3f84ac` (the brief's base). The local `experiment/scroll` ref was stale (`c604be6`); I used the remote tip `b3f84ac` and verified it with `git rev-parse HEAD`.
* Human seats now draw the **whole camera viewport: 11 x 3 cells, 5 columns either side** of their own rival, clamped at the world. New pure module `pop/display_view.py` (`display_observation(duel, seat)`, `display_view_around`, `DisplayView`), built after and beside `observe()`.
* `pop/versus.py`, `pop/window.py`, `pop/observation.py`, `agents/**`, `agents/rl/encoder.py` and `STATE_FIELDS` are byte-identical to the base (not in the diff). `seat_view`, `hud` and `legal_actions` still come from `observe()` (10 x 3, R-V43).
* A figure is drawn when its cell or its move's end cell is on screen, so flights are drawn along their whole arc and clipped by the screen edge. Disguise reuses `GUARD_MOTIONS` and `suspicious_rise` (R-V18, R-V25). Swords, own rigs and own guard meters use the same viewport. The other seat's rigs and disguise flag are never read.
* Removed the PT-1 shaded band and the exit extrapolation/sight cut-off (`unseen_columns`, `unseen_draws`, `UNSEEN_ALPHA`, `SIGHT_COLS`, `FLIP_SPAN`, `sight_edges`, `_exit_target`, the `sight` parameter of `pose`, and the four `sight=` sites in `play.py`). PT-2 and PT-3 untouched; `web/draw.js`/`main.js` `#rrggbbaa` parsing kept.
* Renderers are width generic (`render/draw_list.py`, `render/dungeon.py` use `len(rows[0])`); `ROOM_W = DISPLAY_COLS * COL_W = 352`; the camera rest column is 5, so `REST_X = 176 = ROOM_W / 2`. `web/bridge.py`, `play.py`, `web/main.js`, `web/online.js` (`PANEL_W = 352`) updated. The online server needs no edit (it runs `WebGame`).
* Desktop split screen: `--scale` now defaults to None; `play.py` auto-fits with `render.layout.fit_scale(panels, desktop_w)` (1,920 px gives scale 2, 2,560 gives 3); `--scale N` overrides. Other modes keep 3.
* Docs: `docs/RULE_SOURCE_MAP.md` row R-V48 (`design`, #240 to #242, wall asymmetry O1 stated), GDD (human-screen paragraph replaces the PT-1-fix cue), VERSUS_SPEC (branch note), RL_POLICY (disclosure paragraph: human-versus-TR-2 is asymmetric and not pooled).

## Paths
New: `pop/display_view.py`, `tests/test_pt1r_viewport.py` (committed first, `c462e24`, failing on import). Changed: `play.py`, `render/{anim,draw,draw_list,dungeon,layout,versus_view}.py`, `web/{bridge.py,main.js,online.js}`, the four docs above, and the existing tests below. Scope check `git diff --name-only b3f84ac..HEAD`: every path is in the brief's write set.

## Existing-test edits (each listed)
From the two reports' tables:
* `tests/test_t39_camera.py`: `trace` helper reads the display observation; `stand_point(1, 4)` becomes `(1, 5)` (two tests); the bridge-equivalence test passes `display=`.
* `tests/test_t39_qa_camera.py`: `run` helper and `test_no_figure_sword_or_trap_beyond_the_observation` read the display observation (this also fixes `test_uncovered_strip_holds_no_draw_at_all`).
* `tests/test_eval_t39_boundary.py`: payload rebuild and the translated-draw test use the display observation.
* `tests/test_pt1_fix_render.py`: removed `test_exit_flight_travels_right_and_never_backwards`, `..._left_and_never_forwards`, `..._is_cut_at_the_sight_edge_and_then_not_drawn`, `..._does_not_overshoot_its_span`, `test_pose_without_sight_is_unchanged`, `test_unseen_column_is_the_fifth_to_the_right_and_reveals_nothing`; dropped the `sight` argument in `_xs` and in the disguise, trace and mask tests.
* `tests/test_qa_pt1_fix.py`: removed the two exit-monotone tests, `..._clamped_window_left_edge_draws_nothing...`, `test_old_call_without_sight...`, `..._pure_function_of_observed_fields_and_sight`, both `unseen_band` tests and `test_band_draws_keep_the_rect_key_set...`; `_run` returns display observations; `_flip_poses`, the disguised-exit and trace tests repointed. `test_draw_js_parses_rrggbbaa_opacity` kept.
* `tests/test_pt1_int_qa.py`: play.py source needles (no band, no `sight_edges`; adds `display_observation(`), `test_web_payload_has_bands_and_hearts_together` renamed `..._has_hearts_and_no_unseen_band`, server-wire band assertion now `== 0`.
* `tests/test_pt1_scroll_visibility.py`: `test_rival_jumping_out_of_sight_is_drawn_travelling` re-expressed on the display observation. The strict xfail for an entry flight stays an xfail (it tests `observe()`, unchanged).
* `tests/test_qa_pt1_visibility.py`: `test_exit_flight_travels_leftward_with_sight_pt1_fix` re-expressed as `..._in_the_human_view_pt1r`.
* `tests/test_t28_window.py` line 259: `[0, 0, 320, 200]` becomes `352`. `tests/test_gate_t14_qa_main_contract.py` (browser, skipped here): canvas 320 to 352 and the local width 644 to 708. `tests/browser_t39/{analyse,local,online}.cjs`: `ROOM_W` 352 and the messages (Playwright, not run).
* `tests/test_web_bridge.py::test_payload_is_derivable_from_the_human_seats_observation_only`: **NOT in either report's table** (PT-1R-W section 8 classed it [none]; that was wrong). It rebuilds the draw list from `observe()`, and the draws now come from the display observation, so it needed `display=display_observation(...)` (one added argument plus one import). Flagging this deviation from "only those listed" plainly; the alternative was a red suite.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Human seats see the full 11 x 3 viewport; AI keeps R-V43; frozen files byte-identical | yes | `tests/test_pt1r_viewport.py`; `git diff --name-only` excludes `pop/versus.py`, `pop/window.py`, `pop/observation.py`, `agents/**`; T44 byte pins pass in the full run |
| 2 | Stationary, both world boundaries, in and out, vertical, former room boundaries | yes | the parametrised tests in that file (distances -7..7, gx 0 and 29, rows 0 and 5, flips in and out, 130-frame run across seams) |
| 3 | Desktop, browser, online | desktop + bridge + online wire tested; browser not run | `play.py ARENA --versus --screenshot` rendered 708 x ~200 (viewed); `WebGame` and `Match` tests green; Playwright `.cjs` runs not executed |
| 4 | No off-screen information | yes | beyond-viewport rival changes nothing on the wire; no draw outside 352 x 192; other seat's traps absent; disguise has a guard's key set |
| 5 | AI observation identical with and without the human view | yes | `observe()` bytes and trace equal over 3 seeds and schedules; display view does not mutate the duel; AI-view figures are a subset of the human view |
| 6 | Wall asymmetry O1 documented | yes | R-V48, GDD; regression test pins 5,196 on-screen and 916 one-way ordered pairs |
| 7 | Docs | yes | rows above |

## Tests run
```
uv run pytest -q -p no:cacheprovider        (clean committed tree at 2fe19fb; extras installed: uv sync --extra play --extra train --extra online)
3758 passed, 35 skipped, 11 xfailed, 10 warnings in 996.62s (0:16:36)
```
Without those extras 45 test files fail to collect (`numpy`, `websockets` missing); that is the environment, not the change. I ran the suite once on the clean tree as the brief says. Earlier targeted runs and one aborted full run on an uncommitted tree were used only to find the test edits above.

## Findings
1. [observation, measured] The 916 of 5,196 one-way pairs hold exactly as PT-1R-W reported (the regression test recomputes them).
2. [observation] Single-player `Renderer.draw_room` is now 352 px wide too (shared `ROOM_W`); a 10-column room draws in the left 320 px with the rest background-filled. Not checked by eye in single-player mode.
3. [observation] The scripted AI seat and `SeatControllerRival` still read `observe()`, so human-versus-AI is asymmetric (5 columns for the human, 4 for the AI), as disclosed in RL_POLICY and R-V48.

## Known limitations
* **Edge-strip variant A (filled flight strip) is not implemented.** Variant B is delivered: during a flight the strip the camera uncovers on the leading side stays black, and a figure standing in it is not drawn, as before PT-1. A needs a padded tile and state builder and both renderers (web draw list and pygame `dungeon.py`, with the actors' coordinates offset) kept in step; I judged that too large to land safely with the suite, and left it for an explicit go-ahead. `display_view.py` and `room_draws` are already width generic, which is the groundwork.
* Real browser runs (local two-player, online with two contexts, RC2 `visibility` scenario) were not done; the Playwright scripts only have their constants updated.
* The distant-guard patrol tell (PT-1R-A section 4: guards now visible up to 5 columns, so a disguised rival can be compared with a guard at longer range) is untested beyond key-set parity; the Evaluation Specialist should look at it.
* Telemetry/replay: not touched; `play.py --replay` and single-player were not exercised beyond the suite.

## Unresolved findings
Variant A (above).

## Requested next action
Commit to review: `2fe19fb` on `task/PT-1R` (this report is the next commit on the branch)
What changed: the human screen is the whole 11 x 3 viewport, built display-only beside `observe()`; PT-1 band and extrapolation removed; panels 352 px; auto-fit desktop scale; docs and tests updated as listed.
How to check it: `uv run pytest -q -p no:cacheprovider tests/test_pt1r_viewport.py`; `SDL_VIDEODRIVER=dummy uv run python play.py ARENA --versus --seed 3 --keys "A:RIGHT,A:RIGHT,B:LEFT" --screenshot out.png`; `git diff b3f84ac..2fe19fb --stat -- pop agents server` (only `pop/display_view.py`); read `pop/display_view.py`, `web/bridge.py:_seat_payload`.
What I am unsure about: whether to ship without variant A; whether to carry the unlisted `test_web_bridge.py` edit; the guard-tell at 5 columns; the single-player 352 px width.
Touches the knowledge boundary or AI seat: yes (hidden-information display path; the AI seat is unchanged by construction and by test), so Gate 2 applies.
QA: also check Saad's list in a real browser and `play.py` split screen on a 1,920 px display.

## Student decision required
Whether variant A (filled flight strip) should now be built, and whether the unlisted one-argument edit to `tests/test_web_bridge.py` is accepted. Not answered here.
