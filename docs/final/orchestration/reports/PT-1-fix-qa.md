---
handoff_id: HO-PT-1-fix-qa
task_id: PT-1-fix
date: 2026-12-05 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-1-fix-tech-lead.md@794939d
source_branch: gate/PT-1-fix-qa
source_commit: see "Commit to review"
reviewed_commit: 794939d13f2bf4e206b72c4c3371997951d971be
verdict: ACCEPT WITH NOTES
scope: Gate 1 for PT-1-fix (render-only exit-flight extrapolation O1, unseen-column dim O4, #228)
next_action: orchestrator Gate 3; Gate 2 optional (colour-form change only); Saad rules on the three open choices below
student_decision_required: no
---

# PT-1-fix: QA report

Verdict: ACCEPT WITH NOTES. No blocker or major finding reproduced.

## Acceptance criteria -> evidence
| Criterion | Met? | Evidence |
| --- | --- | --- |
| Render-only scope (no `pop/`, `agents/`, `server/` diff) | yes | `git diff --name-only 5e7be78 794939d` is `GDD.md`, `play.py`, `render/draw_list.py`, `render/versus_view.py`, `web/draw.js`, tests, TL report. Nothing in `pop/ agents/ server/ evaluation/ tools/`. (Diffing against `main` is noisy because the branch forks from an older tree; the TL parent `5e7be78` is the right base.) |
| Exit extrapolation direction, no overshoot | yes | `tests/test_qa_pt1_fix.py::test_exit_right_*`, `test_exit_left_*`: seeds 5, 17, 41, observer seat A and B, x monotone in the facing direction, none past the sight edge. TL tests also pass. |
| Clip at sight edge, stays cut | yes | Same tests: drawn x below `(c+5)*COL_W` right / at or above `(c-4)*COL_W` left; once `None`, always `None`. |
| Disguised masked motion (R-V25) leaks nothing | yes | `test_disguised_exit_identical_and_only_guard_keys` (both seats): disguised draw x list equals the plain rival's; no `owner/seed/identity/disguised_as/disguised` key on figures. `test_exit_drawing_is_a_pure_function_of_observed_fields_and_sight`: pose is identical for a different room name and cache key. |
| Unseen-column band reveals nothing | yes | `test_unseen_band_is_pure_function_of_own_column` (own col 0,1,4,5,8,9; rival at 3 different cells gives identical draws); `test_unseen_band_never_covers_a_column_where_a_figure_may_be_seen`. |
| Observation traces byte-identical, not mutated | yes | `test_trace_byte_identical_and_draw_does_not_mutate` (JSON dump equal across two runs and before/after drawing). No diff in `pop/`, so observation code is untouched. |
| `web/draw.js` opacity parsing | yes | `test_draw_js_parses_rrggbbaa_opacity` (node, mocked Phaser): `#000000` gives (0, 1), `#00000073` gives (0, 115/255), `#ff8040ff` gives (0xff8040, 1), a 7-char line colour is unchanged. `test_band_draws_keep_the_rect_key_set_and_use_rrggbbaa`: no new draw key. |
| pygame desktop path with `--extra play`; websockets with `--extra online` | yes | See Tests run. `play.py ARENA --versus --placeholder --seed 3 --keys ... --screenshot` ran under the dummy driver on both trees and saved PNGs. |
| Before/after screenshots outside git | yes | `before.png` from `git archive 5e7be78`, `after.png` from 794939d, both `play.py ARENA --versus --placeholder --seed 3 --keys "A:RIGHT,A:RIGHT"`, in `/private/tmp/claude-501/s/244113509349/scratchpad/ptfixqa/`. After: translucent dark band over the two columns beyond sight in seat A's panel and the four left columns in seat B's panel; tiles stay readable; figures unchanged. These show the band only, not a flip (a flip cannot be scripted through `--keys` from the start position; the flip is covered by the pose-level tests). |
| QA's `test_exit_flight_travels_leftward_seed_41` repointed or retired | yes | Repointed in `tests/test_qa_pt1_visibility.py` as `test_exit_flight_travels_leftward_with_sight_pt1_fix` (observer col 8, flipper col 7, `pose` with sight edges), now a passing test. The original cells (observer col 7, flipper col 4, clamped window) now draw nothing, pinned in `test_exit_at_clamped_window_left_edge_draws_nothing_not_in_place`. The old no-sight call still draws in place (`test_old_call_without_sight_still_draws_the_old_picture`). Entry xfails remain by #228. |

## Tests run (load average 4.4 to 5.2; targeted only)
```
PYTHONPATH=. uv run --extra play --extra online pytest -q tests/test_qa_pt1_fix.py tests/test_qa_pt1_visibility.py tests/test_pt1_fix_render.py tests/test_pt1_scroll_visibility.py tests/test_web_js.py tests/test_online_boundary.py tests/test_t22fix2_overlap.py tests/test_t38_rig_key.py tests/test_t22_pygame.py tests/test_web_bridge.py tests/test_web_build.py
157 passed, 1 skipped, 2 xfailed in 14.58s
```
The 5 environment failures the TL saw (websockets, pygame) pass with the extras. The skip is one test in the selection that skips on its own condition (I did not isolate which). The 2 xfails are the entry-flight ones (TL seat A, QA seat B), accepted by #228. The full suite was not run (targeted only, as instructed).

## Findings (no blocker or major)
Reproduced:
- N1 (minor, design): `render/versus_view.py` pose clip. When the flipper starts at the observer's window edge (clamped window, seed 41, observer col 7 / flipper col 4, `RUN_JUMP_LEFT`) the flight starts one cell past it, so the flip is never drawn: the figure is visible running to col 0, then is gone from the first flip frame. That is consistent with "leaves at the sight edge" but looks like a vanish rather than a fly-out. Repro: `/private/tmp/claude-501/s/244113509349/scratchpad/p.py` style loop over `versus_view.pose(..., sight_edges(o))`; every flip frame returns `None`. Not a leak.
- N2 (minor): at a clamped window edge, `sight_edges` returns a negative left edge, so the left cut never fires for a flip drawn at the window's left; a flight there is drawn off-picture rather than cut. Harmless.

Unverified concerns:
- A flip shortened by a wall, gate or R-V23 is drawn at the nominal span until cut off. No leak (draw reads only observed fields), but the picture can overshoot a wall by up to the cut-off. Not exercised on the desktop path with a real flip screenshot.
- Desktop `draw_guard/draw_actor` `None` handling was exercised only by reading and the headless `--versus` run without a flip; the pose-level contract is tested.

## TL's open choices, for Saad
1. Cut-off versus hold: a flip leaving sight is cut at the far side of the last sight column (disappears) rather than held at the edge. Effect: N1 above.
2. Band opacity 0.45 (`UNSEEN_ALPHA`): readable in the screenshots; Saad to judge from `after.png`.
3. Left-side dimming on clamped windows (the TL's generalisation of "the fifth right-hand column"): in seat B's panel four left columns are dimmed, which is more than the stated "fifth column".

## Not checked
Full suite; a screenshot of an actual exit flip on the desktop path; the hosted browser (Playwright) page; Gate 2-style evaluation (the TL says optional).

## Commit to review
Commit to review: the head of `gate/PT-1-fix-qa` (tests `tests/test_qa_pt1_fix.py`, edited `tests/test_qa_pt1_visibility.py`, this report).
What changed: independent render-only tests and the repointed QA exit test.
How to check it: the pytest command above.
Touches the knowledge boundary or AI seat: no.

## Student decision required
None.
