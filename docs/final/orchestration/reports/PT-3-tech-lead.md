---
handoff_id: HO-PT-3-tech-lead-r2
task_id: PT-3
date: 2026-12-05
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-3.md@62006d2 (section "Resumed (#227)"); step 1 report at 72da85b
source_branch: task/PT-3
source_commit: 2f0ff7c (the work; this report is committed after it)
reviewed_commit: n/a
verdict: n/a
scope: Opponent health HUD (display-only hud.opponent_hp, hud.opponent_max_hp), desktop, web, online
next_action: QA, then Evaluation Specialist (knowledge boundary), then Gate 3
student_decision_required: no
---

# PT-3: tech-lead report (step 2, after #227)

Status: done

## Work completed
Step 1 (72da85b) found the opponent's hearts were not in any client message; Saad approved the display-only proposal (#227). Step 2: each seat's payload now carries `hud.opponent_hp` and `hud.opponent_max_hp`, and three blue-grey hearts are drawn bottom right on the fixed `hud` layer (the player's red hearts stay bottom left). Nothing else about the other rival is sent. `seat_view`, the AI observation, the encoder, TR-2 weights, action space and combat are untouched.

## Deviation from the brief (named)
#227 permitted a read-only hp accessor in `pop/versus.py`. I wrote it, then reverted it: `tests/test_t44_qa.py` and `tests/test_t44c1_qa.py` pin `pop/versus.py` byte for byte to the base, and editing those frozen-file tests was not permitted. Instead `render/draw_list.py:episode_hearts(episode, seat)` reads the episode's own duel read-only (the server and tests already read `episode._duel`). `pop/` is unchanged on this branch (`git diff 0c705c0..HEAD -- pop` is empty). If the orchestrator would rather have the `pop/` accessor, the two T44 tests must be amended with approval.

## Paths (git diff --name-only 0c705c0..HEAD, all permitted)
`render/draw_list.py` (`OPP_HEART*`, `opponent_heart_draws`, `episode_hearts`, `with_opponent_hearts`), `render/draw.py` (`Renderer.draw_opponent_hearts`), `web/bridge.py` (`_seat_payload` attaches it; serves hosted and, through `WebGame`, the online server, so `server/match.py` needed no change: `STATE_FIELDS` already forwards `hud` and `draw`), `play.py` (versus panel), `tests/test_pt3_opponent_hud.py` (new, 11 tests, committed failing first in 060feb0), `docs/RULE_SOURCE_MAP.md` (R-V47, `design`, #227), `docs/final/GDD.md` (Section 6 HUD bullet), `docs/final/TRACKER.md` (PT-3 row), this report. `web/*.js` unchanged: the page draws the `draw` list and shows `hud.text`, which now ends with "rival hearts n/m".

Boundary-test edits (commit b030b8a, one labelled commit), each only to allow exactly the two keys or the draw they add:
- `tests/test_eval_t39_boundary.py`, `tests/test_t39_camera.py`, `tests/test_web_bridge.py`: the expected draw list is built with `with_opponent_hearts` (these compare the page's draw list to a rebuilt one).
- `tests/test_gate_w3_eval_T14fix1_probes.py`, `tests/test_qa_T22_probes.py`, `tests/test_qa_T25_probes.py`: they search the wire for the substring "ppo", which the approved key names `opponent_hp` and `opponent_max_hp` contain ("o-ppo-nent"). Only those two key names are blanked before the search; every other word check stands.
- The six tests named in the #227 text that pin top-level key sets (`test_online_boundary`, `test_t22_server`, `test_eval_t18_rooms`, `test_gate_t14_eval_boundary`) needed no change because the new keys are inside `hud`. QA should confirm the key-set tests still bind `hud` sub-keys where they matter.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Three hearts, consistent with the player's, clearly distinct | Yes | same 7x6 shape, blue-grey vs red, right vs left; `test_hearts_are_fixed_at_the_bottom_and_distinct_from_the_players`; screenshot below |
| 2 | Updates immediately on damage | Yes | `test_hud_carries_the_other_seats_hearts_and_updates_at_once` (next tick payload) |
| 3 | Visible regardless of location, disguise, visibility | Yes | `test_value_depends_on_hearts_only_not_on_place_disguise_or_sight` |
| 4 | Reveals no location, disguise or other hidden info | Yes | only two ints added; `seat_view` has no "opponent"; boundary tests green |
| 5 | Fixed at the bottom | Yes | `hud` layer is in `FIXED_LAYERS`; y in the HUD strip; the follow camera does not move it |
| 6 | Desktop, browser, online | Yes | `play.py` versus panel (`test_desktop_renderer_draws_the_opponent_hearts`, `test_play_py_versus_panel_draws_them`), bridge payload (hosted), server message (`test_server_message_gives_each_seat_only_the_other_seats_hearts`). Browser pixels and a live pygame session were not run by me |
| 7 | Both seats; AI, baseline, human-vs-human | Yes | local two-player test, `human_vs_ai` and baseline tests, server test (seat A sees B's hearts and B sees A's) |
| 8 | Reset on restart/rematch | Yes | `test_rematch_restores_full_hearts` |
| 9 | TR-2 observation/encoder unchanged | Yes | `test_never_in_seat_view_and_ai_observation_is_unchanged`: the AI seat's observation is identical to a run with no HUD, the encoder output is identical, and `pop/` is untouched |
| 10 | GDD and tracker, student-requested | Yes | GDD Section 6, TRACKER PT-3 row, R-V47 |

## Tests run
```
uv run --extra play --extra train --extra online pytest -q
3487 passed, 34 skipped, 7 xfailed, 10 warnings in 861.08s (0:14:21)
```
`uv run pytest -q` with no extras cannot collect `test_M2_opponent_sampling.py` (numpy missing), so the extras were added. An earlier full run, before I reverted the `pop/versus.py` accessor and fixed the boundary tests, had 11 failures; two were T44 frozen-file tests (fixed by the revert), the rest were the tests listed above, and two held-out ledger tests that fail only on a dirty tree (they passed once committed).

## Screenshot (outside git)
`/private/tmp/claude-501/s/244113509349/scratchpad/pt3/desktop_hud.png`, SHA-256 `9b10256f0c0b7c517612dd58411df8a4a493fe269e1ed8fefeeb771552c47a1d`. Description: desktop placeholder renderer at 3x, bottom HUD strip on a dark panel; the opponent's hearts at the bottom right are two blue-grey full hearts and one dark empty heart (hp 2 of 3); the player's hearts bottom left are the placeholder renderer's red triangles (the generated-art and web builds draw the same red 7x6 heart as `heart_draws`). It shows the desktop renderer only; no browser or live-play screenshot was taken, and no server was started.

## Findings
No defects found. Leaks I looked for: the opponent's value is read live from the authoritative duel, depends only on hearts, and is added after `observe()` returns.

## Known limitations
- Residual hidden-information exposure, as approved: a seat learns of damage it did not see (R-V47). It does not learn where or who.
- When the opponent is dead or the duel is over, the hearts show 0 of 3 (empty); I did not specify anything else.
- The desktop placeholder art differs in style from the red hearts (triangles), so "consistent" is exact only for the web and generated-art draws.
- The web `.js` files were not run (no browser); the Python payload and draw list are tested.

## Unresolved findings
None.

## Requested next action
QA: review `task/PT-3` at 2f0ff7c (this report is committed after it). Evaluation Specialist next for the knowledge boundary: check that no seat's observation, the encoder or `legal_actions` changed and that the added `hud` keys carry only hearts. Then Gate 3.

Commit to review: 2f0ff7c on task/PT-3
What changed: each page now shows the other rival's hearts (bottom right, blue-grey) from two new display-only `hud` keys; the AI and seat observations are unchanged
How to check it: `uv run --extra play --extra train --extra online pytest -q tests/test_pt3_opponent_hud.py`; then the full suite; `git diff 0c705c0..HEAD -- pop agents` is empty
What I am unsure about: the `pop/` accessor deviation above; whether hearts should show differently when the opponent is dead; whether the six pinned tests Saad named were meant to include the three "ppo" substring tests I amended
Touches the knowledge boundary or AI seat: yes (Gate 2 applies)

## Student decision required
None.
