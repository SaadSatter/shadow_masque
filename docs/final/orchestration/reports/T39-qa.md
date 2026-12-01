---
handoff_id: HO-T39-qa
task_id: T39
date: 2026-11-30 ET
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T39-tech-lead.md@e887c3d (brief docs/final/orchestration/tasks/T39.md@a86cca6)
source_branch: gate/T39-qa
source_commit: see "Requested next action" (the commit that holds this report's tests; the report commit is returned in the final message)
reviewed_commit: e887c3d (code at ea0886e)
verdict: ACCEPT WITH NOTES
---

# T39: QA report

Status: done

## Work completed
Checked the follow camera end to end from what each front end actually receives, not from the
camera's own functions. Added payload-level pytest tests (`WebGame`, both seats), a headless
Chromium frame-by-frame run of the local page (two-player and one-player panels) and of the
online page (two browsers, one server), and pygame dummy-driver screenshots with pixel checks.
Mutation check: with `follow_shift` forced to `(0, 0)` three of my tests fail, so the tests are
not vacuous. No production code or existing test touched. No image committed; screenshots are
in a scratch dir and their numbers are below.

## Paths
- `tests/test_t39_qa_camera.py` (11 tests).
- `tests/browser_t39/{common,analyse,local,online}.cjs` (Node + playwright-core, not collected by pytest).
- `docs/final/orchestration/reports/T39-qa-evidence/{local,online}-results.json` (text results).
- Scope: `git diff --name-only b9f96a0..ea0886e` = `play.py`, `render/draw_list.py`, `tests/test_t39_camera.py`, `web/bridge.py`. All inside the brief's permitted writes. No `pop/`, `server/`, `web/*.js`, `.github/`, `ci/` change; no existing test edited.

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Display-only follow camera in all three front ends, centred on own rival's drawn position incl. in-cell offset, clamped at the world edges | yes | Local page (2p and 1p) and online (two seats): the own rival is drawn at a constant screen x (spread 0 px over 66 to 81 unclamped frames) and the camera origin moves exactly as the rival does (below). pygame: `play.py` uses `FollowCamera` (code read; screenshots show the rival at the resting x, about 143 of 320). Edge clamps: left at A's start (shift 0), right at B's start (shift >= 0), `test_left_edge_and_right_edge_clamps_through_the_payload` |
| 2 | Hidden info unchanged; uncovered strip dark; nothing beyond permitted set; server sends nothing new | yes (note N1) | Online message keys identical for both seats: `draw,hud,outcome,seat,seat_view,type`; no `camera/world/origin/seed` text in any message. `test_no_figure_sword_or_trap_beyond_the_observation`, `test_uncovered_strip_holds_no_draw_at_all` (both strips exercised), `test_payload_keys_and_draw_fields_unchanged_by_the_camera`. No `pop/`, `server/` or JS change. Zero draws outside 320x192 in every received frame (local 2p, 1p, online A and B) |
| 3 | Failing tests first: continuity, clamp, nothing outside, online uses same camera | yes | TL: `tests/test_t39_camera.py` (13). Mine are independent of the camera functions (read back from tile and figure draws) and fail when the camera is zeroed |
| 4 | Before/after per-frame deltas across a former room seam | yes | TL's table; reproduced below from the payload |

### Per-frame camera delta (px), read from the payload, across the window changes
Exact equality with the rival's own drawn move on every unclamped frame, both seats, over 140 ticks
(`test_camera_delta_equals_rivals_own_move_every_frame_both_seats`; the run crosses 4+ window columns and includes falls).

Headless Chromium, local two-player page, seat A holds D (frames are about 12/s):
- window `left` went 0..12 during the run; deltas are 0 or 8 only; maximum |delta| 8; 0 for every frame after release; seat B (standing) 0 on every frame (maximum 0); 81 frames, 0 draws outside the room.
- running on to `left` 19: still maximum 8.
- one-player page: `left` 0..8, maximum 8.
Online, two Chromium pages, one server: seat A running right `left` 0..10, 78 frames, maximum 8, 0 after release, 66 unclamped frames with the rival at constant screen x (spread 0); seat B standing: 0 on every frame; then seat B running left `left` 20..12, maximum 8, seat A (stopped) 0.
Run past a fall (one-player page): camera dx while falling 12 to 13 per frame (the rival's own move in the fall, matched exactly in the pytest run).

### Jump arc and bob (measured, `test_jump_and_fall_report_vertical_bob` prints it)
Camera dy per frame during a jump: `-5 -8 -6 -3 +1 +4 +7 +8 +2`. Net peak about 22 px up and back, about 9 frames. At the bottom row the vertical camera is pinned (dy 0 in the browser fall, rival bottom edge 187 to 193). The bob is real and about the size the TL said (20 px). A design call, not a defect.

### Panels and hearts
Pygame dummy-driver two-panel screenshots at 0, 40 and 70 scripted frames: the 12 px gap between the panels (x 960..971) is fully black in all three; the hearts strip below the room is pixel-identical in all three (729 red pixels in panel A's hearts); no fully black edge column was present in these three moments (shift near 0). In every browser frame no non-fixed draw lies outside the room rectangle, so nothing spills onto the hearts or the other panel.

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs      (clean committed tree, branch gate/T39-qa at 5b27084)
1 failed, 2517 passed, 33 skipped, 6 xfailed, 2 warnings in 353.76s (0:05:53)
FAILED tests/test_frontend.py::test_tracked_images_are_the_bundle_or_nothing   (known, pre-existing, not touched)
```
First run on e887c3d alone (before my tests): `1 failed, 2507 passed, 33 skipped, 6 xfailed, 2 warnings in 372.50s (0:06:12)`, same single failure. Skips are the same as in the TL's run (one is PIL missing at `tests/test_web_build.py:122`).
After the final edits to my test file (one extra test, the strip test, added after the full run): `uv run --frozen pytest -q tests/test_t39_qa_camera.py` gives `11 passed in 2.00s`. I did not rerun the whole suite after that single added test.
Browser: `node tests/browser_t39/local.cjs` 13 of 13 PASS, `node tests/browser_t39/online.cjs` 12 of 12 PASS (headless Chromium 1243 via playwright-core; page built with `tools/web/build.py --out <scratch>` served by `http.server` on 8811; online server on 8812; both stopped). No 8000/8765, no play-scroll worktree.

## Findings
No blocker, major or reproduced-failure findings.

Notes (all minor or cosmetic, reproduced unless stated):
- N1 [cosmetic] `render/draw_list.py` `follow_draws`: a permitted figure whose sprite is wider than its cell can now show up to about 16 px of sprite in the uncovered strip (it used to be cut off at the window edge). Reproduction: `test_uncovered_strip_holds_no_draw_at_all` (guard walking at the window's left column, shift +16, sprite x 8 where the strip is 0..16). Only a figure the observation already lists; no tile, sword or trap appears. Not a boundary breach. Floor art is drawn half a column off its cell, as before T39, so a half-cell of the window's last floor tile also shows at an edge.
- N2 [minor, design] The vertical bob on jumps (about 22 px). A vertical dead zone would remove it. TL flagged the same; not decided here.
- N3 [observation] The bottom-edge clamp is inferred from `me.row == 2` (TL's known limit). In the run the camera stayed pinned vertically at row 2, as intended.
- N4 [observation] Display cadence is about 12 payloads a second on both the local page and online, so each step of the camera is 8 px per frame. That is the engine's run speed, not the camera. The picture moves per frame by the rival's step, with no easing tail.
- N5 [observation] Seat A started in the arena at the left edge and B at the right edge; the right edge was not reached by running from A (the rival fell and died near window 19 on seed 3 in my run, `outcome` still ongoing), so right-edge clamping was checked from seat B's start and by the TL's unit tests, not by running A all the way.

## Known limitations
- Tile landmark gives the camera shift only modulo 32 in the browser scripts (not unambiguous for shifts of 16 or more), so the browser delta check is "camera step is the rival's step, mod 32, max 8" plus the constant-screen-x check; the exact comparison is the pytest one (exact shift read from the figure draw, cross-checked mod 32 against the tiles).
- Pygame was checked by dummy-driver screenshots and pixel counts, not per frame (the script saves one frame at the end).
- No vertical frame-by-frame browser check across a room seam beyond one jump and one fall; the vertical bob is measured in pytest.

## Unresolved findings
none (notes only)

## Not checked
- Real macOS cocoa window (dummy driver and headless Chromium only), per the memory note that dummy-driver tests can hide cocoa alpha bugs; this change draws no new alpha surfaces.
- Gate 2 scope (server boundary beyond the payload keys above) is for the Evaluation Specialist. I read the message keys and found nothing new.
- `play.py --versus` interactive timing; paid or live paths; training.

## Requested next action
Evaluation Specialist (Gate 2): server sends only the seat's own observation and its draw list; no new field. Then orchestrator Gate 3. Read `docs/final/orchestration/reports/T39-qa.md` on `gate/T39-qa`; reviewed code is `task/T39` at ea0886e.

## Student decision required
none
