---
handoff_id: HO-PT-1R-A-tech-lead
task_id: PT-1R-A
date: 2026-12-06
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-1R-A.md@25c8f6e; docs/final/orchestration/PLAYTEST-FINDINGS-2026-12-05.md@25c8f6e; docs/final/orchestration/reports/RC2-SMOKE-tech-lead.md@238f891
source_branch: task/PT-1R-A
source_commit: b3f84ac140ae0e316367a2cdec561deb09fb823e
reviewed_commit: n/a
verdict: n/a
scope: proposal only (#240): full-viewport human visibility and its information boundary; no production code, no new tests
next_action: Saad approves, amends or rejects the proposal (section 8 and "Student decision required"); QA and ML read it for the boundary and AI-invariance claims
student_decision_required: yes
---

# PT-1R-A: tech-lead proposal

Status: done (proposal). Nothing in `pop/`, `render/`, `web/`, `server/`, `play.py` or `tests/` changed. Base b3f84ac (branch `task/PT-1R-A`).

## 1. What the human "viewport" is today (verified, not assumed)

* The seat's observation window is 10 x 3 cells centred on its own rival: `pop/window.py view_around` (4 columns left, 5 right, clamped at world edges), from `kid.cell` only.
* The drawn picture is that window's tiles moved by `FollowCamera` (`render/draw_list.py follow_shift`): the own rival's drawn point is held at the rest spot (column 4, middle row), then clipped to the room picture by `follow_draws`/`clip_draws`. It is pinned at world edges from `obs["edges"]` and `obs["view"]["top"]`.
* The engine moves `kid.cell` only when a move ends (`Duel.motion` returns `r.plan`; `to` is the end cell). So during a flip the window does not move but the camera anchor does. Probe (seed 3, seat A, RUN_JUMP_RIGHT; throwaway script in the scratchpad, not in git): over the 8 flight ticks `follow_shift` reaches dx = -96 px (3 columns) while `view.left` is unchanged; at landing the window jumps 3 cells and the shift returns to 0. So the real camera viewport is a pixel rectangle that, during a flight, extends up to about 3 columns past the window on the leading side. That strip is black today (the observation carries no tiles there). The viewport is wider than the window only while a move is in flight.
* The PT-1 shaded band (`unseen_columns`, 0.45 alpha over the 5th column right of the rival) and the exit extrapolation (`versus_view._exit_target`, `sight_edges`, the `sight` argument of `pose`) are render-only and sit entirely on top of `observe()`.
* Constraint found while reading: figure sight (`Duel.sees_figure`, R-V43) is applied inside `observe()`, and `pop/versus.py` is byte-pinned by `tests/test_t44_qa.py` and `tests/test_t44c1_qa.py` (`VERSUS_REPIN`). Editing `observe`, `sees_figure` or `_motion_view` would also change the AI's input path, so it is the wrong place. The human view must be built beside `observe()`, never inside it.

## 2. Proposal (the human-only view)

A new pure, headless module `pop/display_view.py` (added to the `tools/web/build.py` pack list and to the names list in `tests/test_web_build.py`, an additive edit). It imports `pop.versus` and `pop.window` and edits neither. This is the PT-3 pattern (a display payload built after `observe()`), not an extended observation.

`display_observation(duel, seat) -> dict`: an observation-shaped dict for drawing only. It is `observe(duel, seat)` with `figures`, `swords`, `suspicion` (and, for variant A, `tiles` and `state`) rebuilt for the camera rectangle instead of the 4-column rule.

Steps, all derived from the seat's own state:
1. Camera rectangle in world pixels: `x0 = view.left*COL_W - shift_x`, `y0 = view.top*ROW_H - shift_y`, size ROOM_W x ROOM_H, with `shift` the existing `follow_shift` (unchanged, so the camera feels the same and depends only on this seat's own rival). The viewport cell set is the world cells that touch this rectangle (window plus up to about 3 columns during a flight, plus 1 row).
2. Figures (other rival, guards): included when the figure's current cell or its planned end cell is in the viewport cell set, so a flight entering or leaving the screen is drawn along its whole arc, clipped by the screen edge, never "hopping in place". Fields, sort key, the guard-shaped rendering of a disguised rival (`kind: "guard"`, stance None, armed False), the `GUARD_MOTIONS` mask and `suspicious_rise` use the same code path as `observe` (the module calls the same helpers with the viewport predicate in place of `sees_figure`). Local positions may fall outside 0..9; the pose maths in `versus_view` is linear in col, so it needs no change.
3. Swords (loose and flying), own traps (`my_traps`, own only) and own guard meters follow the same viewport rule. The other seat's traps and disguise flag are never read.
4. Variant A only: tiles and gate, exit, spike, loose and plate state for cells outside the window but inside the viewport (the flight strip). `room_draws` and `render/dungeon.py` are hard-coded to 10 columns (`range(10)`, `min(max(c,0),9)`), and `observation.build` produces `state` for the window only, so this needs both renderers generalised and a wider tile and state builder.

Which payload: the web bridge (`WebGame._seat_payload`) and the online server (it uses the same `WebGame`) call `draw_list.seat_payload` with `display_observation` instead of `observe`; `play.py` does the same before `renderer.draw_room`. The AI seat, `SeatControllerRival`, the runner, `agents/rl` and the encoder keep calling `episode.observe()`: unchanged.

New fields on the wire: none. `STATE_FIELDS` (`server/match.py:49`) and `ALLOWED_STATE` (`tests/test_online_boundary.py:19`) stay as they are. `draw` is already the display product and carries only primitives that are on screen after `clip_draws`. `seat_view` stays `observe(seat)` (the 4-column, AI-shaped observation). `web/main.js` reads only `seat_view.room`, `me.row`, `me.col` (a test hook). No page or server change is needed beyond what `draw` already carries.

Variant B (cheaper, for decision): keep the tile source as the window only and show every figure whose cell is in the window and whose pixel is on screen. The black flight strip stays black and a figure standing in it is not drawn. This resolves the rejected shaded region (the 5th column, and the extra row of a clamped window) with no tile or renderer work, but a rival in the strip during the viewer's own flight stays invisible. Variant A fixes that too. I recommend A, landed in two steps with B first, because B carries all the stealth-sensitive logic and A only adds tile width.

## 3. AI seats and TR-2 stay unchanged
* `observe()`, `sees_figure`, `_motion_view`, the `agents/rl` encoder, actions and weights: no edit. `pop/versus.py` stays byte-identical, so the T44 pins keep passing.
* New deterministic test: over seeds and scripted schedules, `episode.observe(seat)` is byte-identical with and without the display path called each tick, and a trace hash with the display path equals one without it (it reads only; it must not mutate the duel).
* New test: every figure in `observe()["figures"]` appears, field for field, in `display_observation(...)["figures"]` (a superset), so the display rule cannot drift into the AI view or drop a figure that is visible now.
* Asymmetry, stated plainly: a human will see the rival at 5 columns to the right (the shaded column today) and, in variant A, beyond that while flying. The AI still sees the human only within 4 columns and 1 row. So a human can see a rival that the rival cannot see. That is the information-for-the-human change #240 asks for and it favours the human. The ML Agent should judge the effect on the H7 framing; I did not evaluate it.

## 4. Information boundary (no entity outside the viewport, no ownership)
* The display dict is built server-side (online) or in-process (static page, desktop). Only `draw` (clipped to the viewport by `clip_draws`) and the unchanged `seat_view` and `hud` leave it. An end cell outside the viewport lives only in that in-process dict and is never serialised. Test: no draw primitive lies wholly outside `[0, ROOM_W) x [0, ROOM_H)` (hud excepted), and a figure wholly outside produces no primitive.
* Disguise: a disguised rival is `kind: "guard"` with the same keys and the same masked motions as a guard, sorted without identity (`(row, col, kind, json)`); R-V25 and `suspicious_rise` are reused, not copied. Test: for the other seat, swap the disguised rival for a guard-shaped figure and show the draw lists are equal at 1 to 9 columns and while flying.
* New risk, needs its own test and the Evaluation Specialist's eyes: guards become visible at distances where they never were, so a standing disguised rival can be compared with patrolling guards at 5 to 9 columns. The mask makes its motions look like a paused guard and scripted guards pause too. I believe this is the same tell class as R-V46 (accepted by Saad, #171), but I have not tested it.
* Trap ownership: only `duel.rigs` entries for the viewing seat feed `my_traps`. Test with the other seat rigging inside the viewport.
* The other seat's observation, the seed, the `Duel` and the wider arena never enter a payload; the existing `test_online_boundary` and `test_web_bridge` checks are extended to the viewport figures. The static page cannot defend against devtools (documented in `docs/final/WEB_BUILD.md`); only the online server is authoritative.
* Vertical: viewport rows are what the camera shows: the 3-row window plus the camera's vertical shift (about 22 px during a flip). A window clamped at the world top now shows a figure two rows away that the old rule hid.

## 5. Both seats and every front end equivalent
* One function of one seat's own state: `display_observation(duel, seat)` is symmetric in `seat`, with no seat-A branch. Human vs human online: the server calls it once per seat through `WebGame._seat_payload`. Local two-player page and desktop split-screen: once per shown seat. Test: mirrored seeds (A and B starting cells swapped) give mirrored figure lists.
* One inherent asymmetry, flagged for Saad: the window is 10 wide centred 4/5, so the left-hand rival sees one more column to the right than the right-hand rival sees to the left. The old 4-column rule hid this on purpose (mutual sight, #155). With the full viewport it is real: at a distance of exactly 5 columns the left player sees the right player and not conversely. Options: (a) accept it (the camera is the one approved in #110) and say so in the GDD; (b) change the camera to an odd or symmetric width (a camera and art change, needs Saad); (c) hide the 5th column from figures, which is the PT-1 shading he rejected. I propose (a).
* `web/online.js` reads only `draw`, so it needs no change.

## 6. What is reverted or changed (every existing-test edit, for Saad)
Revert:
* `render/draw_list.py`: delete `UNSEEN_ALPHA`, `unseen_columns`, `unseen_draws` and the call in `seat_draws`; drop the `sight` argument path in `rival_draws`/`guard_draws`.
* `render/versus_view.py`: delete `SIGHT_COLS`, `FLIP_SPAN`, `sight_edges`, `_exit_target`, the `sight` parameter of `pose` and its cut-off block.
* `play.py`: remove the `unseen_columns` import, the band blit loop and the `sight=` arguments (4 sites).
* `web/draw.js` and `web/main.js` `#rrggbbaa` parsing: harmless and tested; keep (removing it forces two more test edits for no gain).
Kept untouched: PT-2 (R-V22a), PT-3 opponent hearts (`opponent_heart_draws`, `episode_hearts`), `FollowCamera`, R-V43 in `pop/`.
Docs: a sibling `docs/RULE_SOURCE_MAP.md` row (`design`): "display visibility is the camera viewport; the AI keeps R-V43", with its failing test first (AGENTS.md); one `docs/final/GDD.md` sentence (PT-1-fix edited one line there; it reverts).

Existing tests that must change:
| File | Tests | Why | Edit |
| --- | --- | --- | --- |
| `tests/test_pt1_fix_render.py` | `test_exit_flight_travels_right_and_never_backwards`, `test_exit_flight_travels_left_and_never_forwards`, `test_exit_flight_is_cut_at_the_sight_edge_and_then_not_drawn`, `test_exit_flight_does_not_overshoot_its_span`, `test_pose_without_sight_is_unchanged`, `test_unseen_column_is_the_fifth_to_the_right_and_reveals_nothing` | pin the band, `sight_edges`, `_exit_target` | remove; replace with viewport tests |
| same | `test_disguised_rival_is_drawn_like_the_undisguised_one_and_masked_moves_stay_put`, `test_observation_trace_is_identical_and_not_mutated_by_drawing`, `test_pin_stealth_rule_unchanged_for_idle_rival` | call `pose(..., sight_edges)` | drop the `sight` argument, keep the assertions |
| `tests/test_qa_pt1_fix.py` | `test_exit_right_both_seats_monotone_and_clipped`, `test_exit_left_both_seats_monotone_and_clipped`, `test_exit_at_clamped_window_left_edge_draws_nothing_not_in_place`, `test_old_call_without_sight_still_draws_the_old_picture`, `test_exit_drawing_is_a_pure_function_of_observed_fields_and_sight`, `test_unseen_band_is_pure_function_of_own_column`, `test_unseen_band_never_covers_a_column_where_a_figure_may_be_seen`, `test_band_draws_keep_the_rect_key_set_and_use_rrggbbaa` | band and extrapolation | remove or re-express as viewport tests |
| same | `test_disguised_exit_identical_and_only_guard_keys`, `test_trace_byte_identical_and_draw_does_not_mutate` | use `sight_edges` / `unseen_draws` | repoint to `display_observation` |
| same | `test_draw_js_parses_rrggbbaa_opacity` | none | keep |
| `tests/test_pt1_int_qa.py` | `test_play_py_keeps_both_features_and_the_import_union`, `test_web_payload_has_bands_and_hearts_together` | assert the source strings `unseen_columns`, `sight_edges(obs)` and the 8-digit band | edit: hearts stay, band assertions go |
| same | `test_out_of_sight_rival_position_and_disguise_change_nothing_on_the_wire`, `test_wire_does_not_carry_seed_identity_or_owner`, `test_server_wire_both_seats_same_features_no_hidden_keys` | wire boundary | rewrite for the viewport: a rival beyond it changes nothing on the wire, within it is drawn |
| `tests/test_pt1_scroll_visibility.py` | `test_rival_jumping_out_of_sight_is_drawn_travelling` | uses `sight_edges` | edit (drawn along the arc, clipped at the screen edge); the into-sight test and the two `test_pin_*` stay |
| `tests/test_qa_pt1_visibility.py` | `test_exit_flight_travels_leftward_with_sight_pt1_fix` | uses `sight_edges` | edit; the other tests pin `observe()` and stay |
| `tests/test_web_build.py` | the pack-list assertion | new module | additive: `pop/display_view.py` |
| `test_t28_window.py`, `test_t28_fix1_sight.py`, `test_t28_fix2_sight.py`, `test_t44*`, `test_online_boundary.py`, `test_web_bridge.py` | observation and wire pins | `observe()` and the payload key set do not change | no edit |

## 7. Validation plan (Saad's list)
Deterministic (CPython, no network), a new `tests/test_pt1r_viewport.py`, failing first:
1. Stationary observer, a rival 5 to 9 columns away on screen: drawn with no shading; one beyond the viewport: absent from `draw`.
2. Both world boundaries (left and right clamped windows, top and bottom rows): figures drawn in every viewport cell, including the ones the old rule hid.
3. Run, jump and run-jump entering and leaving, both directions, both seats, from every column: the figure is drawn along its whole visible arc, never in place, and its last drawn frame is at the screen edge.
4. Vertical: climbs and drops into and out of the top and bottom row, and flips with the camera's vertical shift.
5. Former room boundaries: a flip across a room link (the RC2 seed 3 region) and the stair region.
6. Disguise parity, trap ownership, the other seat's observation absent from the wire, `observe()` and trace bytes identical (sections 3 and 4).
7. Wire agreement: the web bridge, the `server/match.py` message and the `play.py` panel input give the same draw for the same state.
8. PT-2 (`test_pt2_*`) and PT-3 (hearts) suites run unchanged.
Real browser (a follow-up task after approval; Playwright 1.49.1 and headless Chromium as in RC2-SMOKE): re-record the RC2 `visibility` scenario with the sensor in the first and last visible columns; screenshots at both world edges; the local two-player page; the online page with two browser contexts (needs `websockets` installed); one `play.py --screenshot` panel. The RC2 tick-exact input driver is reusable.

## 8. Cost and risk
* Variant B: `pop/display_view.py` (about 120 lines), call-site changes in `draw_list.seat_payload` and `play.py`, removal of the PT-1-fix code, about 25 test edits as listed. Gate 2 applies to the implementation (knowledge boundary and hidden information). No change to `observe`, the encoder or the weights.
* Variant A adds the off-window tile and `state` builder, width-generic `room_draws` and `render/dungeon.py` (two renderers; the largest risk is regressions in wall shadows and gate drawing at edges) and a pixel-level visibility test for fast flips. The black strip is a camera property that predates PT-1 (T39). If Saad would rather not widen tiles, B answers his stated complaint.
* Residual risks: the distant-guard patrol tell (section 4); the 5-column asymmetry (section 5); the static page leaks everything to devtools by design.

## Acceptance criteria to evidence
| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Where the human view is built; new fields and clients | proposed | sections 2 and 4 |
| 2 | AI keeps 4-column sight via unchanged `observe()` and encoder | proposed | section 3 |
| 3 | Both human seats equivalent (online, split-screen) | proposed | section 5 |
| 4 | Disguise, no entity outside the viewport, no trap ownership | proposed | section 4 |
| 5 | Removal of the PT-1 band and extrapolation, tests listed | proposed | section 6 |
| 6 | Validation plan | proposed | section 7 |

## Tests run
```
uv run pytest -q -p no:cacheprovider tests/test_pt1_fix_render.py tests/test_qa_pt1_fix.py tests/test_pt1_int_qa.py tests/test_pt1_scroll_visibility.py tests/test_qa_pt1_visibility.py tests/test_t28_window.py tests/test_online_boundary.py
1 failed, 80 passed, 2 xfailed in 0.75s
```
The one failure, `tests/test_online_boundary.py::test_hello_goes_to_its_own_client_and_error_messages_are_fixed_text`, is `ModuleNotFoundError: No module named 'websockets'` (environment, not code). The full suite was not run (targeted only, as instructed; no code changed). I also ran a throwaway probe of `FollowCamera.shift` on seed 3 (scratchpad, outside git).

## Findings
1. [observation, reproduced once] A flight moves the camera up to about 3 columns beyond the window while the window does not move, leaving a black strip: the real viewport is wider than the observation window (section 1).
2. [observation, from the code] The window is 4 columns left and 5 right of the rival, so full-viewport visibility breaks mutual sight at exactly 5 columns (section 5).
3. [environment] `websockets` is not installed here; tests that import `server.app` cannot run in this worktree.

## Known limitations
Proposal only: sizes and test counts are estimates; the black-strip measurement is one seed and one move; no browser was driven; AI and H7 impact was not evaluated (ML Agent and Evaluation Specialist).

## Unresolved findings
Findings 1 and 2 await Saad's decision.

## Requested next action
Commit to review: this report on `task/PT-1R-A` (base b3f84ac)
What changed: nothing in the product; this is a proposal.
How to check it: read `pop/versus.py` `observe`, `_motion_view`, `sees_figure`; `render/draw_list.py` `follow_shift`, `unseen_columns`; `pop/window.py` `view_around`; run the targeted tests above.
What I am unsure about: whether the distant-guard tell is acceptable (R-V46 class); whether variant A's tile generalisation is wanted; whether `display_view` belongs in `pop/` (it reads the `Duel`) or `render/` (where `episode_hearts` went because of the T44 pins).
Touches the knowledge boundary or AI seat: yes (Gate 2 would apply to the implementation; this proposal changes neither)

## Student decision required
Approve, amend or reject: (1) variant A (full tiles) or B (window tiles first); (2) accept the 5-column asymmetry (a), or change the camera width (b); (3) the list of existing-test edits in section 6; (4) the display-only module with no change to `pop/versus.py`.
