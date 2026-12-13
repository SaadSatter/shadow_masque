---
handoff_id: HO-T39-tech-lead
task_id: T39
date: 2026-11-30 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T39.md@ee3835a
source_branch: task/T39
source_commit: ea0886e
reviewed_commit: n/a
verdict: n/a
---

# T39: tech-lead report

Status: done

## Work completed
A display-only follow camera replaces the T28 stepped `Scroller` in all three front ends.
Each frame the picture is moved so the seat's own rival is drawn at the spot a resting
rival has in an unclamped window (4 columns from the left, middle row), at its in-cell
animation offset. The camera therefore moves by exactly the rival's own drawn move per
frame. It pins at the world's edges using only fields the observation already carries
(`edges`, `view.top`, `me.row`). The picture is then clipped to the room rectangle, so
the strip the move uncovers is black and nothing past the window or over the hearts or
the other panel is drawn. No engine, observation, server-message or JS change.

Online check (brief item "verify"): the online page does not lack a camera. `server/match.py`
runs `web.bridge.WebGame` and sends `seat_payload` draws, so it had the T28 Scroller
through the bridge; it now has the follow camera through the same bridge. `web/online.js`
only blits the list.

## Paths
- `render/draw_list.py`: `me_anchor`, `follow_shift`, `FollowCamera`, `fixed_draw`,
  `clip_draws`, `follow_draws`; `seat_payload` uses the camera when given a `FollowCamera`.
  `Scroller` and `shift_draws` stay (their existing tests still pass).
- `web/bridge.py`: `_scrollers` now hold `FollowCamera` (name kept so existing tests hold).
- `play.py`: versus panel uses `FollowCamera`.
- `tests/test_t39_camera.py`: 13 new tests (committed failing first at 4dcd715).
- No existing test edited (old to new: none).

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Follow camera, all three front ends, in-cell offset, edge clamp | yes | `follow_shift`; bridge (hosted + online) and play.py wiring tests; edge tests |
| 2 | Hidden info unchanged; uncovered strip dark; nothing beyond permitted set | yes | draws are the unchanged window draws, translated then clipped (`test_payload_is_the_observation_windows_own_draws_only_translated`, `test_nothing_is_drawn_outside_the_room_picture_except_the_hud`); shift reads only one seat's own observation (`test_camera_shift_is_a_pure_function_of_one_seats_observation`); no server message change |
| 3 | Tests: continuity, clamp, no draw outside, online uses same camera | yes | `tests/test_t39_camera.py` |
| 4 | Before/after per-frame camera deltas across a former room seam | yes | table below |

Per-frame camera movement in world pixels, seat A running right across the room 1 to 2
seam (arena seed 3, window left moves 0 to 3), from a scratch script (not committed):

```
frame left rival_dx old_cam_dx new_cam_dx
  12   0     8         0          8
  13   1     8        16          8      <- old: window jump of 16 on column change
  14   1     8         8          8
  15   1     8         4          8
  16   1     8         2          8
  17   2     8        18          8      <- old: jump again
  18   2     8         8          8
  19   2     8         4          8
  20   2     8         2          8
  21   3     0        18          0      <- old: moves 18, 8, 4, 2 while the rival stands still
```
New camera delta equals the rival's own delta on every frame, and is 0 when it stops.
(Old: the Scroller's offset was also still easing after the rival stopped.)

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs
1 failed, 2507 passed, 33 skipped, 6 xfailed, 2 warnings in 375.34s (0:06:15)
(clean committed tree at ea0886e; the one failure is tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing,
which fails identically on the base b9f96a0 in a separate checkout: tracked assets/generated files vs
its manifest. I did not touch assets. One skip is PIL missing: tests/test_web_build.py:122.)
```
New file alone: `13 passed`.

## Findings
No findings in my own work. Checked: continuity across all four window changes in a run;
clamp tests at left, right, top, bottom; payload equals `follow_draws(seat_draws, shift)`.

## Known limitations
- Not run in a real browser or pygame window. No headless-browser frame-by-frame check
  by me: that is QA's (brief). The page is unchanged JS; the draw list is what changed.
- Vertical follow uses the drawn feet point, so a jump's arc bobs the picture
  vertically by the arc height (about 20 px). Horizontal needs no such choice. If Saad
  dislikes the bob, a vertical deadzone is a small follow-up (a design choice, not made here).
- The bottom edge is inferred from `me.row == 2` (an unclamped window always puts the rival
  in row 1) because the observation has no bottom-edge flag and I may not add one.
- `clip_draws` crops an image's source rectangle in proportion; scaled images (pillars, door)
  may be off by a pixel at a clipped edge. Turning (rotated) figures are kept whole or culled.
- A resting rival at a clamped edge sits off-centre, as before: the window cannot scroll.
- Because a moving rival shifts the picture up to about 16 px at a window edge, that strip of
  the screen is black, not the dungeon's far wall pattern (the back-wall tiles scroll with the
  picture now; they used to stay fixed).

## Unresolved findings
none

## Requested next action
Commit to review: ea0886e on task/T39
What changed: the camera in `render/draw_list.py` follows the rival's drawn point each frame
instead of easing a whole-column jump; the bridge (hosted and online) and `play.py` use it;
draws are clipped to the room picture.
How to check it: `uv run --frozen --all-extras pytest -q tests/test_t39_camera.py`; run a
local web game (ports other than 8000/8765) and the online page, run right across the West
Cells to the Gatehouse and watch/record the camera origin frame by frame (it should equal the
rival's drawn world x minus 144, no steps at column changes); same for climbing and falling;
`play.py --versus` likewise; check local two-player has no draws spilling into the other panel.
What I am unsure about: the vertical bob on jumps; the inferred bottom clamp; one-pixel
rounding in clipped scaled images; visual look of the black strip at screen edges.
Touches the knowledge boundary or AI seat: no. Gate 2 note: it touches the display path of
the seat's own payload (`web/bridge.py` draw list), so the brief's Gate 2 (server sends nothing
beyond the seat's own observation) still applies. The server message shape is unchanged.

## Student decision required
none
