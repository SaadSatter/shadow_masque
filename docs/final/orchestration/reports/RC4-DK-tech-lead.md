---
handoff_id: HO-RC4-DK-tech-lead
task_id: RC4-DK
date: 2026-12-08
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-DK.md@dde1810; reports/RC4-TRIAGE-tech-lead.md@e831ad4; DECISIONS-2026-11-28.md#288-#289@dde1810
source_branch: task/RC4-DK
source_commit: see the final message (the work commit precedes this report's commit)
reviewed_commit: n/a
verdict: n/a
---

# RC4-DK: tech-lead report

Status: done (engine and display built; the new art strip is the orchestrator's; the numbers below are proposals for Saad)

## Work completed
The dive kick now starts from the flip's current drawn position instead of the take-off cell, drops diagonally one cell forward, and is drawn on a straight diagonal from the last flip pose to the landing cell, with the flip's turn unwound over two ticks and one strip frame per tick. Failing tests were committed first (`5740b2c`, 13 of 21 failing), then the engine and render change. Gate 2 applies (rule change to a rival's attack; Evaluation Specialist re-check of the AI under revised rules before TR-3, per #289).

## The rule as built (PROPOSED numbers, Saad to confirm; nothing beyond #289 is final)
R-V10, `pop/versus.py` (`flip_progress`, `Rival._kick_path`, `_kick_start`, `_kick`; `Duel._advance` hands the cancelled flip to the kick):
1. Start cell S = the cell the flip's drawn body has reached when the kick starts: `round(flip_progress * cells_to_the_flip's_landing)`, where `flip_progress` is the same ease the picture uses (airborne 20% to 85% of the clip; running flips padded by a quarter). S is never a wall, a barred gate or a standing body (a flip over the target resumes behind it). Example (standing flip, take-off col 2, flip lands col 5): KICK on the first legal tick (flip move frame 7) starts at col 4; later presses start at col 5.
2. Landing L = S + 1 cell, **never past the flip's own planned landing** (a kick never lengthens a jump), and S itself if L is blocked, a body, or in another room (the old checks, from the new start). The kid is placed at S in the air (`_set_pos`, `_airborne` stays true, so spikes and loose floors under S do nothing), then lands at L through the normal `_enter` (gate cut, spikes, falls, as for any landing).
3. Hit cell = the cell beyond L (unchanged formula). Reach from take-off is now up to flip landing + 1 (standing 4, running 5; it was always 2). 4 frames, active on the last 2, knockdown 10, 1-in-4 disarm roll, high-stance block, `spent` on a knocked-down body: all unchanged. No dive kick from a vertical hop: unchanged (tested).
4. No schema change: observation, `motion` fields, legal actions and encoder are untouched. The kid's own `row/col` now changes at kick start (to S), which the display reads like any position. No hash or trace change except in games that kick.

Saad's decisions inside this (nothing in #289 fixes them): (a) reach up to flip landing + 1 instead of 2 (this is what makes the drawn kick and its hitbox agree; a stricter alternative caps the hit cell at the flip's landing, one cell shorter); (b) the kick never lands past the flip's landing; (c) the start cell is the nearest cell to the drawn body. Each is one line to change.

## Display (no snap, every frame)
- `render/versus_view.py`: `sprite(view, counts)` for a dive kick draws a straight line from the last drawn flip pose to the landing cell's feet, arriving on tick 4; the flip's turn is unwound by tick 2 (`Sprite.spin`, drawn by `draw_list.actor` and `play.py`). Before: 48.6 px snap back, 13.6 px drop, spin reset to 0. The flip pose is rebuilt, statelessly, from `motion["flip"]` (take-off cell, planned landing, move frame) that `pop/display_view.py` adds to the DISPLAY observation of a dive kick only (set by `Rival._kick` in `plan["flip"]`); `observe()` and the wire `seat_view` are byte-unchanged (tested). I first built this with a per-seat pose memory and dropped it: it broke the pinned contract that the draw list is a pure function of the display observation (`test_web_bridge.py::test_payload_is_derivable_from_the_human_seats_observation_only`).
- `kick_strip_index`: one strip frame per tick when the strip has 4 frames; with the placeholder 6-frame strip it shows frames 1, 2, 3, 4 in order (the old `(frame-1)*6//4` skipped index 2 and 5).
- Slot: `DIVE_KICK_STRIP = "dive_kick"` (`assets/generated/rival/dive_kick.png`, `sprites.json` `rival.dive_kick`). A 4-frame strip with the same anchor drops in with no code change.

## PixelLab art spec (the orchestrator generates this; also `docs/final/RC4_DK_ART_SPEC.md`)
- 4 frames, one per kick tick; frames 3 and 4 are the active (hit) frames. 48 x 48 px per frame, strip 192 x 48, facing right, RGBA.
- Anchor: `type: "feet"`, `x: 23`, `y: 37` (as `throw` and `sweep`). The engine moves this point along the diagonal; the strip holds no translation.
- Style: the existing 32 px rival (character `200624a1-3d6e-4098-b4a6-781eb38a7312`), same palette and outline, no sword in the strip.
- Frame 1: tuck out of the somersault, knees up, torso pitched forward about 45 degrees, kicking leg starting to extend down and forward, arms out (the engine draws it rotated by up to about 150 degrees while it unwinds, so keep it rotation-tolerant).
- Frame 2: torso pitched down about 30 degrees, front leg half extended down and forward along the dive line, trailing leg bent.
- Frame 3 (active): kicking leg fully extended down and forward at about 35 to 45 degrees below horizontal, trailing leg bent behind, torso leaning back over the leg, arms out; the foot is the lowest, rightmost point.
- Frame 4 (active, impact): foot at its lowest, knee slightly bent, near a low crouch so the next idle pose follows without a snap.
- Not wanted: a horizontal roundhouse leg, a ground-level kick, a leg only out to the side, a frame equal to the stand pose.
- Pipeline: `tools/build_generated_art.py` already maps `dive_kick` to the PixelLab animation folder `dive-kick`; replace that animation and rebuild. Update `docs/final/ART_PROVENANCE.md` when it lands.

## Paths
`pop/versus.py`, `pop/display_view.py`, `render/versus_view.py`, `render/draw_list.py`, `play.py`, `tests/test_rc4_dk.py` (new), `docs/RULE_SOURCE_MAP.md` (R-V10), `docs/final/VERSUS_SPEC.md` (R-V10 row), `docs/final/RC4_DK_ART_SPEC.md` (new), this report. No existing test edited; no `pyproject.toml` or lock change.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Starts from the flip position, no snap, diagonal, hitbox matches; numbers proposed first; no kick from a hop; rule row; failing tests first | Met (numbers proposed above, Saad to confirm) | `tests/test_rc4_dk.py`; failing commit `5740b2c`; `test_kick_starts_where_the_flip_has_got_to...`, `test_kick_reaches_a_rival_up_to_four_cells...`, `test_no_dive_kick_from_a_vertical_hop` |
| 2 | Smooth display, every intended frame | Met | `test_the_drawn_body_never_snaps_back...` (through `display_observation` and `me_anchor`, world pixels: forward only, at most 24 px a tick), `kick_strip_index` tests |
| 3 | Art spec and a slot until it lands | Met | section above; `DIVE_KICK_STRIP` |
| 4 | Tests: spikes, gates, walls, guards, downed, edges, cross-room; TR-2 weights and legacy bots untouched | Partly | spike (start safe, landing kills), gate cut, wall, downed opponent (`spent`), next-room start, determinism. Guards not separately tested (a guard in the hit cell takes the same `_body_at` and `knocked_down` branches as before; no new guard code). Edge of the world: only the next-room case. Weights and bots: no file touched |
| 5 | RULE_SOURCE_MAP and docs | Met | R-V10 rows, art spec |

## Tests run
```
SDL_VIDEODRIVER=dummy uv run --extra play --extra train --extra online --extra model pytest -q -p no:cacheprovider
7 failed, 4276 passed, 71 skipped, 49 xfailed, 10 warnings in 619.04s (0:10:19)
SDL_VIDEODRIVER=dummy uv run --extra play pytest -q tests/test_rc4_dk.py -p no:cacheprovider
26 passed in 0.13s
```

Scratch measurement (not committed; base `25f7f06` vs this branch, 60 seeds each, arena starts, 3,600-frame limit): `ai vs baseline`, `ai vs ai`, `baseline-weapon-spk4 vs ai`, `baseline-weapon vs baseline-disguise`. Outcomes and frame totals were identical in every pairing (for example `ai vs baseline` 28 / 27 / 5 draws, 68,427 frames on both) and no KICK was played by any of them, so no measured effect on those. Not measured: the TR-2 checkpoint under its own training sampler (the `ai` mode weights were what loaded); whether TR-2 ever kicks is for the Evaluation Specialist's re-check.

### The 7 failures in the full run, and who owns them
Four are caused by this change and sit in EXISTING tests that I may not edit without Saad's approval (AGENTS.md, CLAUDE.md). Each needs an owner-approved edit before the suite can be green:
1. `tests/test_t44_qa.py::test_frozen_files_equal_the_base_commit_byte_for_byte[pop/versus.py]` and `tests/test_t44c1_qa.py::test_untouched_files_equal_the_base_commit[pop/versus.py]`: the pinned `pop/versus.py` changed (expected; re-pin `VERSUS_REPIN` to the commit that holds the final file, as earlier tasks did).
2. `tests/test_pt6_spikes_qa.py::test_a_dive_kick_that_lands_on_spikes_kills`: it kicks from col 7 facing left and expects the old landing on the spikes at col 6. Under the new rule the kick starts at col 5 and lands at col 4 (the flip's landing), flying over the spikes, which is the intended behaviour. The rule it guards (a kick that lands on spikes dies) is kept and covered by `tests/test_rc4_dk.py::test_landing_on_spikes_kills`; the old test should move the spikes to the new landing cell.
3. `tests/test_t41_qa.py::test_encoder_depends_only_on_the_seats_own_observation_history_on_a_scrolling_game[0-B]`: its random-input driver (seed 0) now plays a different game (a KICK is among the random inputs) in which the window never scrolls, so the test's own vacuity guard fires. The property tested is untouched; it needs another seed or driver length.

Three are not caused by this change: `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` failed in my first run, started on the unmodified base (the full `-x` run: `1 failed, 791 passed, 11 skipped, 1 xfailed`), so it fails on the base; `tests/test_qa_T08_probes.py` (two ledger tests) pass when run alone with the other failing files (`115 passed` for that selection) and fail in the full run, which is consistent with a shared ledger file (other agents run suites in sibling worktrees at the same time); I did not investigate further.

## Findings
- [minor] The kick's first frame can differ from the last flip frame by about 10 px in y, because the path is a straight line from that pose; there is no horizontal snap.
- No other findings. Not checked: macOS cocoa rendering, a browser frame capture, a live two-browser session (the tests use the engine and draw-list functions, not a page), `play.py` run interactively.

## Known limitations
Placeholder strip until the new art lands (frames 1 to 4 of the old strip, so the leg-out look is still the old art). A kick first seen mid-air has no flip behind it and starts from the start cell a little above the floor.

## Unresolved findings
None.

## Requested next action
QA: review at the commit named in the final message; run `tests/test_rc4_dk.py`; look at a dive kick in local play and online; check the guard-in-reach case I did not separately test. Evaluation Specialist (Gate 2): re-run the AI and bot lines under the revised R-V10 before any TR-3 launch (#289). Orchestrator: generate the PixelLab strip from the spec above.

## Student decision required
Yes: confirm or change the three proposed numbers (reach = flip landing + 1; kick never lands past the flip's landing; start cell nearest the drawn body); look check of the final art and animation.
