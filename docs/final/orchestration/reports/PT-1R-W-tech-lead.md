---
handoff_id: HO-PT-1R-W-tech-lead
task_id: PT-1R-W
date: 2026-12-06
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-1R-W.md@0680754; docs/final/orchestration/reports/PT-1R-A-tech-lead.md@5639e65; docs/final/orchestration/reports/PT-1R-ML.md@33ee183
source_branch: task/PT-1R-W
source_commit: 5639e65fc4df44ed14e3c8196733db4ad3448901
reviewed_commit: n/a
verdict: n/a
scope: proposal only (#241): symmetric 11-column viewport, scope and regression impact; no production code, no new tests
---

# PT-1R-W: tech-lead proposal (symmetric 11-column viewport)

Status: done (proposal). Nothing in `pop/`, `render/`, `web/`, `server/`, `play.py` or `tests/` changed. Branch `task/PT-1R-W`, base 5639e65 (verified with `git rev-parse HEAD`).

## 0. Answer in five lines
1. The 11-column viewport must be **display only**. `pop/window.py` feeds `observe()`, so widening it would change the AI's input and break TR-2 (section 2).
2. With 5 | me | 5 and a clamped camera, two humans are **still not mutual** near the palace walls: 916 of 5,196 on-screen ordered pairs on the arena (17.6%) are one-way. Today's 10-wide window has 1,038 of 4,710 (22.0%) (section 5).
3. Those 916 pairs are exactly the pairs outside the plain distance rule (|dx| <= 5 and |dy| <= 1). Making sight mutual means hiding figures that are on screen for the clamped viewer. That is the PT-1 complaint again, so it is Saad's choice (section 6).
4. Panels grow from 320 x 200 to 352 x 200. Hosted 2-panel canvas goes 644 to 708 (x3 zoom: 1,932 to 2,124 px); online 320 to 352 (960 to 1,056 px) (section 4).
5. Rows, camera smoothness and world clamping are unchanged by construction. The resting spot becomes the exact panel centre (x = 176 = 352 / 2); today it is 144 on a 320 panel (16 px left of centre).

## 1. What I read (code, at 5639e65)
`pop/window.py` (`VIEW_COLS = 10`, `view_around`: `left = clamp(gx - 4, 0, W - 10)`, 4 left, 5 right); `pop/versus.py:481` (`Duel.view` calls `view_around`), `:488 sees_figure` (distance rule, `RIVAL_SIGHT_COLS, ROWS = 4, 1`), `:1226 observe`; `pop/observation.py:40-75` (`view.tiles`, `view.edges`, `view.contains` fill `tiles`, `state`, `edges`); `render/anim.py:26` (`ROOM_W = 10 * COL_W`); `render/draw_list.py` (`REST_X, REST_Y`, `follow_shift`, `FollowCamera`, `clip_draws`, `room_draws`, `seat_draws`, `seat_payload`, PT-1 band code); `render/dungeon.py`; `render/draw.py`; `play.py`; `web/bridge.py`; `web/main.js`; `web/online.js`; `server/match.py`; `agents/rl/encoder.py`; `agents/macros.py`; the existing tests named below.

## 2. Does `pop/window.py` feed `observe()`? Yes. So: display-only camera width
`Duel.view(seat)` returns `view_around(...)`. `observe()` uses it for `tiles`, `state`, `edges`, `obs["view"]`, tile and trap visibility (`sees()`), and the loose-sword rule. Consumers that hard-code the 10-column window:
* `agents/rl/encoder.py:28` `COLS = 10`: the 3 x 10 tile block and `me_col / (COLS - 1)` are in the TR-2 feature vector (251 features). An 11-column window changes the input, so TR-2's weights are unusable.
* `agents/macros.py:30,87,169,235,375-432` and `agents/baseline.py:32` (`COLS = 10`), `agents/weapon_baseline.py:39,109`.
* Frozen by byte pins: `pop/versus.py`, `pop/observation.py`, `agents/macros.py`, `agents/baseline.py` (`tests/test_t44_qa.py::test_frozen_files_equal_the_base_commit_byte_for_byte[*]`, `tests/test_t44c1_qa.py::test_untouched_files_equal_the_base_commit[*]`). `pop/window.py` is not pinned, but changing `VIEW_COLS` would still change every one of the above through `observe()`.
* PT-1R-ML confirms the AI path reads only `observe(seat)`.

So: **leave `pop/window.py`, `pop/versus.py` and `pop/observation.py` byte-identical**, and add the display view beside `observe()`, as PT-1R-A proposed (`pop/display_view.py`, added to the web pack list in `tools/web/build.py` and `tests/test_web_build.py`, additive). `seat_view` stays `observe(seat)` (10 wide, AI-shaped), `hud` stays as is. The AI seat, `SeatControllerRival`, runner, encoder, weights and H7 are unaffected (PT-1R-A section 3, PT-1R-ML section 4). The test that proves it: `observe()` bytes equal with and without the display path called every tick, plus a trace hash.

Required wording for Saad (PT-1R-ML section 5): a human then sees 5 columns each side while the AI still sees figures only to 4 (R-V43). Human-versus-AI results must not be pooled with H7 or mutual-sight results. This proposal does not change that; it makes the human-versus-human case symmetric.

## 3. Exact code changes for 5 | me | 5 (all display side)
| # | Path | Change |
| --- | --- | --- |
| 1 | `pop/display_view.py` (new, pure, headless) | `DISPLAY_COLS = 11`, `DISPLAY_LEFT = 5`. `DisplayView` (same methods as `window.View`: `contains`, `local`, `tiles`, `edges`, `origin`) with `left = clamp(gx - 5, 0, world.width - 11)` and `top` exactly as `view_around` (rows unchanged). `display_observation(duel, seat)` = `observation.build(...)` called on a `DisplayView` (so `tiles` are 11 wide, `state`, `edges`, `view` follow it), then `figures`, `swords`, `my_traps`, `suspicion` filled by the visibility rule of section 6, using the same helpers as `observe()` (disguise mask `GUARD_MOTIONS`, `suspicious_rise`). It reads only the viewing seat's `kid.cell` for the viewport, never the other seat's. `observe()` is never edited. |
| 2 | `render/anim.py:26` | `DISPLAY_COLS = 11`; `ROOM_W = DISPLAY_COLS * COL_W` = 352 (so `ROOM_W`, `SCREEN_W`, `clip_draws`'s default, `fixed_draw`'s background rect and the panel clip all follow). `ROOM_H`, `COL_W` unchanged. |
| 3 | `render/draw_list.py:429-430` | `VIEW_CENTRE_COL = 5`; `REST_X = stand_point(1, 5)[0] = 176 = ROOM_W / 2`. `REST_Y`, `follow_shift`, `_follow_axis`, `FollowCamera.shift` unchanged: the edge pinning (`not edges["left"]`, `not edges["right"]`, `view.top == 0`, `me.row == 2`) is the world-boundary clamp and reads the display view's `edges` and `view`. |
| 4 | `render/draw_list.py:88-190` `room_draws` | Width-generic: `cols = len(rows[0])`; replace `min(max(c,0),9)`, `range(-1, 10)`, seven `range(10)` loops and `c < 9` with `cols`. The back-wall loop already uses `ROOM_W`. |
| 5 | `render/draw_list.py:583-596` | If PT-1R-A's revert is approved, `unseen_columns` and `unseen_draws` are already gone. If not, they would need a five-column rule; I propose they go. |
| 6 | `render/draw_list.py` `seat_payload`, `seat_draws` | accept the display observation (same keys); `seat_view` stays the AI-shaped `observe()` (pass both, e.g. `seat_payload(obs, ..., display=...)`). |
| 7 | `render/dungeon.py:233-306` | same width generalisation (`ROOM_W` surfaces, `min(max(c,0),9)`, `range(-1,10)`, four `range(10)` loops, `c < 9`). |
| 8 | `render/draw.py:24,92,315` | picture size follows `ROOM_W` (only the comment `# 320 x 200` is literal). |
| 9 | `web/bridge.py` `_seat_payload` | call `display_observation(self.episode._duel, seat)` (the same duel read `episode_hearts` already does) and pass it to `seat_payload`. The server needs no change (it runs `WebGame`). |
| 10 | `play.py:350-380` | same: `display_observation` for drawing; `observe()` still for input, legal actions, telemetry. `panel_w` follows `draw.SCREEN_W`. |
| 11 | `web/main.js:10`, `web/online.js:10` | `PANEL_W = 352`. `PANEL_H`, `GAP`, `ZOOM` unchanged. |
| 12 | `tools/web/build.py`, `tests/test_web_build.py` | add `pop/display_view.py` to the pack list (additive). |

What the viewport shows: columns gx-5 .. gx+5 when unclamped; clamped to 0..10 or 19..29 at the world's ends. Rows are the unchanged 3-row window (`top = clamp(gy - 1, 0, 3)`).

### Smooth camera, edge strip, vertical
* Smoothness: the shift is still `rest - anchor`, a pure function of the own rival's drawn point (the T39 property). The display `left` moves by whole cells exactly when the rival's view-relative point jumps back by the same cell, as today, so the camera stays continuous across seams. The only change is the rest column, 4 to 5.
* Edge strip during a flight (PT-1R-A section 1: the picture moves up to about 3 columns past the window while `kid.cell` is unchanged; today that strip is black). With 11 columns the same happens on the leading side. Variant B keeps the strip black. Variant A fills it: the display builder returns `DISPLAY_COLS + 2 * PAD` tile columns with `PAD = 3` (17 wide), the renderer draws them and `clip_draws` cuts to 352. `room_draws` is already width-generic after change 4, so A costs only the builder width and a bounds test; the wider `tiles` list is display-only and never in `observe()`. I agree with PT-1R-A: B first.
* Vertical: `VIEW_ROWS = 3`, `REST_Y`, the `top` clamp and the vertical shift are untouched; 192 px picture height unchanged.
* Clamping at palace walls: `edges` from the display view drive `_follow_axis`, so the picture never reveals before column 0 or after column 29 (the existing `test_edge_clamp_*` behaviour).

## 4. Canvas and pixel sizes (before and after)
| Surface | Now | After |
| --- | --- | --- |
| Panel (`draw.SCREEN_W x SCREEN_H`) | 320 x 200 (room 320 x 192, hearts strip 8) | 352 x 200 (room 352 x 192) |
| `play.py` vs AI, scale 3 (default) | one panel 960 x 600 | 1,056 x 600 |
| `play.py` split screen, scale 3 | 2 x 960 + gap 12 = 1,932 wide | 2 x 1,056 + 12 = 2,124 wide (`--scale 2`: 1,420) |
| Hosted page (`web/main.js`) | `panels * 320 + (panels - 1) * 4`: 2 panels 644 (1,932 at zoom 3) | 708 (2,124 at zoom 3); 1 panel 352 (1,056) |
| Online page (`web/online.js`) | 320 (960 at zoom 3) | 352 (1,056); `makeDrawer(this, PANEL_W, 0)` follows |
| Server | no size anywhere; sends `draw` primitives | no change; `draw` is clipped to 352 x 192 by `clip_draws` |
| Art scale | tile 32, COL_W 32, ROW_H 63 | unchanged (more columns, not a larger scale) |

Risk: a 2,124 px split screen exceeds typical 1,920 px monitors at scale 3. The hosted page is CSS-scaled, `play.py` is not, so the desktop default may need `--scale 2` or a clamp to the display size. That is a product decision, not a test failure.

## 5. Clamping and human-versus-human visibility (measured)
Method (throwaway script in the scratchpad, not in git): the arena world (30 x 6, six rooms), all 168 non-wall cells, every ordered pair (A, B), A != B: does A's viewport contain B, and does B's contain A. Viewport = columns `clamp(gx - 5, 0, 19) .. +10`, rows `clamp(gy - 1, 0, 3) .. +2`. This counts every non-`#` tile (ML counted 150 "floor-addressable" cells; proportions are what matter).

| Viewport | Ordered pairs where A sees B | One-way (A sees B, B does not see A) | Share |
| --- | --- | --- | --- |
| today, 10 wide (4 left, 5 right) | 4,710 | 1,038 | 22.0% |
| proposed, 11 wide (5 each side) | 5,196 | **916** | **17.6%** |

So yes: **clamping still introduces a human-versus-human asymmetry**, smaller than today's. Which positions (proposed viewport):
* Vertical: 556 pairs with both columns within 5, plus 40 that also have a horizontal gap. World rows (0, 2) and (5, 3) only. A rival on world row 0 sees a rival on row 2; row 2 sees rows 1 to 3 and does not see row 0. Same at the bottom: row 5 sees row 3, not conversely. (Rows 0 and 1 both clamp to top 0; rows 4 and 5 to top 3.) Counts: 278 + 278 vertical-only, 20 + 20 vertical and horizontal.
* Horizontal: 320 horizontal-only pairs (360 with the 40 above): 180 at the left end, 180 at the right. An observer in world columns 0 to 5 (viewport pinned to 0..10) sees a rival up to 10 columns away; a rival at x 6 to 10 has viewport (x-5)..(x+5) and does not see him. Mirror at the right end (observer x 24 to 29 sees 19..29; targets x 19 to 23). Clamped columns are 6 of 30 at each end (24 non-wall cells each side).
* 88 of 168 cells have at least one one-way sight line.
* Not affected: the two round starts (A at world x 2, B at x 27, 25 columns apart) and the middle columns x 6 to 23 on rows 1 to 4 (viewports unclamped; both see exactly |dx| <= 5, |dy| <= 1).
* A second source, only if the flight strip is filled (variant A) and used for figures: a flying viewer sees up to 3 more columns for about the length of the flight. It depends on own motion and is not mutual, so I recommend the strip is tile-only and figures use the static viewport (section 6).

Identity found: the ordered pairs contained in both viewports (4,280) equal the pairs satisfying the plain distance rule |dx| <= 5 and |dy| <= 1 (4,280); the 916 one-way pairs are exactly the on-screen pairs that fail it. Every pair inside the distance rule is on both screens (no counterexample).

## 6. Options to remove the asymmetry
| Option | Rule | Removes | Cost |
| --- | --- | --- | --- |
| O1 Accept and document | figure drawn iff in the viewer's own viewport | none | A human next to a wall can see a rival who cannot see him (916 of 5,196 pairs, 17.6%). Simple, honest only if said in the GDD; stealth and trap placement favour the clamped viewer. |
| O2 Mutual intersection (= distance rule, 5 columns, 1 row) | draw a figure iff it is in both viewports, equivalently |dx| <= 5 and |dy| <= 1 (the `sees_figure` shape with 5 instead of 4) | all 916 pairs | A figure that is on a clamped viewer's screen but beyond the distance is not drawn: the PT-1 "invisible on lit floor" complaint returns in the clamped zones and the row 0/2, 5/3 pairs (no shading added, but a rival can vanish while on screen). One display predicate and one unit test of the identity. |
| O3 Unclamped camera | viewport always 5 each side | horizontal 360 pairs | vertical 556 stay; contradicts "preserve world-boundary clamping" in #241; shows blank beyond the world. |
| O4 Clamp-aware symmetric camera | picture clamped, figures by distance box | none beyond O2 | camera and design changes; not simpler than O2. |
| O5 Pad the world with wall columns and rows | layout data | all | changes our arena layouts (Saad, OQ-4); out of scope without him. |

My lean: O1 for the tile view; O2 for figures only if Saad wants strict fairness in human-versus-human. O2 is the minimal exact fix and the report states its cost. I do not choose: it is a rule decision (R-V43 family, `design` label) for Saad.

## 7. AI observation and TR-2 inputs
Unchanged by construction (section 2): `pop/window.py`, `pop/versus.py`, `pop/observation.py`, `agents/**`, `legal_actions`, the encoder and weights keep their bytes. Tests that would prove it: `observe()` byte-identical with and without `display_observation` called each tick over several seeds and schedules; a trace-hash equality; `display_view` does not mutate the duel; `test_rl_encoder.py` and `test_t41_*` pass unmodified. PT-1R-ML's asymmetry numbers (human sees more than the AI) still apply to human-versus-AI; with 11 columns the human sees 5 each side while the AI sees 4.

## 8. Existing tests that would change
Labels: [def] = hard-coded value or API that changes; [prob] = depends on the width-generic choice; [none] = expected unchanged. Not run against a prototype (no code changed); derived from grep and reading.

[def]
* `tests/test_t39_camera.py::test_rival_stays_where_a_resting_rival_is_drawn_while_the_window_follows`, `::test_no_shift_for_a_resting_rival_in_an_unclamped_window` (if the `trace` helper switches to display obs), `::test_edge_clamp_right_edge_and_top_edge` (`stand_point(1, 4)` becomes `(1, 5)`), `::test_payload_is_the_observation_windows_own_draws_only_translated` and `::test_hosted_and_online_path_use_the_same_camera_as_the_bridge` (draw from the display obs).
* `tests/test_t39_qa_camera.py::test_left_edge_and_right_edge_clamps_through_the_payload`, `::test_no_draw_outside_the_room_picture_and_nothing_over_the_hearts`, `::test_no_figure_sword_or_trap_beyond_the_observation`, `::test_uncovered_strip_holds_no_draw_at_all` (ROOM_W 352; the strip test changes with variant A).
* `tests/test_eval_t39_boundary.py::test_payload_is_a_function_of_the_seats_own_observation_and_art_only`, `::test_follow_shift_reads_only_documented_observation_fields`, `::test_every_drawn_image_is_a_translated_window_draw`, `::test_deterministic_same_seed_same_json` (a second input to the payload).
* `tests/test_t28_window.py::test_the_seat_payload_carries_only_the_window`, `::test_the_server_message_is_one_seats_window_only` (the payload now carries an 11-column window), `::test_shifted_draws_never_move_the_background_or_hud_and_stay_one_cell_wide` (hard-coded `[0, 0, 320, 200]`, line 259).
* `tests/test_gate_t14_qa_main_contract.py` (canvas 320 x 200, line 119; browser run, skipped here).
* `tests/browser_t39/analyse.cjs:3` (`ROOM_W = 320`), `local.cjs:61`, `online.cjs:59` (the "320x192" messages; Playwright runs, not in the pytest suite).
[prob]
* `tests/test_generated_art.py:83-86` (320 x 192 room with 10-column tiles: passes if `draw_room` is width-generic), `tests/test_t22_pygame.py` and `tests/test_pt3_opponent_hud.py` (relative to `SCREEN_W`), `tests/test_frontend.py` (`stand_point` is column-independent), `tests/test_pt1_*` and `tests/test_qa_pt1_*` (change anyway under the PT-1R-A revert).
[none]
* `tests/test_t28_fix1_sight.py`, `test_t28_fix2_sight.py`, `test_t28_fix4_*`, `test_t28prep_d1_sight.py`, `test_t28_qa_probes.py`, `test_t44*`, `test_rl_encoder.py`, `test_t41_*`, `test_online_boundary.py`, `test_web_bridge.py`: they pin `observe()`, the encoder or the wire key set, none of which change. `test_t28_window.py`'s observation-window tests (10 x 3, `view_around`) stay because `pop/window.py` is untouched.

Golden images and hashes: I found none for the draw list or screenshots (`tests/data/` holds `t20_telemetry` and `trace_states.json`, which are engine traces). The only pixel-bearing checks are the Playwright analysers above. New golden tests would be added, not changed.

New tests (written first, as AGENTS.md asks): viewport symmetry and clamping (the section 5 pair table as a regression), `display_observation` is a superset of `observe()["figures"]`, AI invariance, no draw outside 352 x 192, no figure outside the viewport on the wire, disguise parity at 1 to 10 columns, trap ownership, mirrored seats.

## 9. Docs
* `docs/RULE_SOURCE_MAP.md`: a new `design` row after R-V47 (PT-1R-A proposes the same area; this is a sibling or the same row): "display viewport is 11 x 3, 5 columns each side, clamped at the world; the AI keeps R-V43 and the 10 x 3 observation window", with the O1/O2 decision recorded. R-V40/R-V41/R-V43 text about the 10 x 3 window stays true for the observation.
* `docs/final/GDD.md` lines 199 and 210 (`10 x 3` window, 4 columns) and `docs/final/VERSUS_SPEC.md` lines 12-18 and 162-174 describe `observe()`; add one sentence each: the human screen differs from what the AI observes.
* `docs/final/RL_POLICY.md`: one sentence: TR-2's evidence holds for the AI's observation, not the human's wider view (PT-1R-ML section 5).
* `docs/final/WEB_BUILD.md`, `docs/final/ONLINE_PLAY.md`: none state 320 today; no edit expected.

## Acceptance criteria to evidence
| # | Brief item | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Exact code changes for 11 columns | proposed | section 3 |
| 2 | Pixel/canvas size changes (desktop, hosted, online) | proposed | section 4 |
| 3 | Interaction with variant A strip and smooth camera; vertical unchanged | proposed | section 3 |
| 4 | Non-mutual positions enumerated with counts, options and trade-offs | yes, measured | sections 5, 6 |
| 5 | AI observation and TR-2 unaffected; does the window module feed `observe()`? | it does; display-only camera proposed | sections 2, 7 |
| 6 | Existing tests, goldens, docs | proposed | sections 8, 9 |

## Tests run
```
uv run pytest -q -p no:cacheprovider tests/test_t28_window.py tests/test_t39_camera.py tests/test_t39_qa_camera.py tests/test_eval_t39_boundary.py tests/test_pt3_opponent_hud.py tests/test_rl_encoder.py tests/test_t22_pygame.py tests/test_generated_art.py tests/test_t28_fix1_sight.py
84 passed, 3 skipped in 6.55s
```
Baseline only (no code changed). The full suite was not run (proposal, targeted tests only as instructed).

## Findings
1. [observation, measured] An 11-column clamped viewport leaves 916 of 5,196 on-screen ordered pairs one-way (section 5).
2. [observation, from the code] `pop/window.py` feeds the AI observation and encoder (`agents/rl/encoder.py:28`), so the viewport must be display only.
3. [observation] Today the rest spot is drawn 16 px left of the panel centre (144 of 320); 5 | me | 5 centres it.

## Known limitations
Counts use my own definition (non-`#` cells, ordered pairs) in a throwaway script (scratchpad, not committed); no browser or pygame frame was rendered; the test classification is by reading, not by running a prototype; I did not evaluate any gameplay or H7 effect (ML Agent and Evaluation Specialist).

## Unresolved findings
Finding 1 awaits Saad's choice among O1 to O5.

## Requested next action
Saad approves, amends or rejects: (1) the display-only 11-column viewport (sections 2, 3); (2) clamping option O1, O2 or other (section 6); (3) strip variant A or B (PT-1R-A); (4) the desktop split-screen width (section 4). QA and ML read sections 2, 5 and 7 for the boundary and AI-invariance claims.
Commit to review: this report on `task/PT-1R-W` (base 5639e65)
What changed: nothing in the product; this is a proposal.
How to check it: read `pop/window.py`, `pop/versus.py:481`, `render/draw_list.py:429-470`, `agents/rl/encoder.py:28`; the section 5 numbers can be recomputed with a 30-line script over `pop.arena` (`build_world(arena.LINKS)`, cells not `#`).
What I am unsure about: whether `display_view` belongs in `pop/` or `render/` (PT-1R-A raised it); the exact edited-test list (section 8, by reading); whether a 2,124 px split screen is acceptable.
Touches the knowledge boundary or AI seat: yes (the implementation would; Gate 2 applies then). This proposal changes neither.

## Student decision required
Approve, amend or reject the scope in section 3 and choose among O1 to O5 for the asymmetry in section 6. Not answered here.
