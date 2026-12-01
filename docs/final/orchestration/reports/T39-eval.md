---
handoff_id: HO-T39-evaluation-specialist
task_id: T39
date: 2026-11-30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T39.md@a2f7a6c; docs/final/orchestration/reports/T39-tech-lead.md@e887c3d; docs/final/orchestration/reports/T39-qa.md@9f1c88a
source_branch: gate/T39-eval
source_commit: 9f1c88a (code ea0886e); my test file is in the report commit
reviewed_commit: 9f1c88a (code ea0886e)
verdict: ACCEPT WITH NOTES
---

# T39: evaluation-specialist report (Gate 2)

Status: done

## Work completed
Read the TL and QA reports, the diff `b9f96a0..ea0886e` (`render/draw_list.py`, `web/bridge.py`, `play.py`) and
the payload path (`WebGame._seat_payload`, `server/match.py` `STATE_FIELDS`). Added
`tests/test_eval_t39_boundary.py` (7 tests) that read back the payload a client receives and check the
boundary directly. No production code, training, H6, paid call, tracked image or server was touched or started.

## Paths
- `tests/test_eval_t39_boundary.py` (new, 7 tests).
- `docs/final/orchestration/reports/T39-eval.md` (this file).

## Acceptance criteria → evidence
| # | Criterion (Gate 2 note) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Nothing beyond the seat's permitted set is drawn or sent | yes | Message keys per seat are exactly `seat_view, draw, hud, outcome` (`STATE_FIELDS` in `server/match.py` unchanged; diff touches no `server/` or JS). No `seed/camera/origin/world/owner` key in draw or hud over 80 ticks, both seats. Every image in the payload, un-shifted by the camera, lies inside a draw the unshifted observation-only window draws already had (same layer and sheet), 200 ticks x 2 seats (`test_every_drawn_image_is_a_translated_window_draw`) |
| 2 | QA N1: sprite overhang into the dark strip reveals nothing beyond the observation, incl. disguise identity | yes | An overhanging figure is drawn by `seat_draws` from `obs["figures"]` and `obs["me"]` only. The branch is `fig["kind"] == "rival"` vs guard (observation's own kind, where a disguised rival already reads as a guard); the loop does not mention disguise (`test_figure_draw_branches_on_observed_kind_only`). The camera moves and clips already-chosen draws; it never chooses draws. Overhang is therefore the same sprite, same facing, same frame the in-window draw has |
| 3 | Camera state derivable only from the seat's own observation | yes | `FollowCamera` holds no state (`reset` is a no-op). `follow_shift` reads only `edges`, `view`, `me` (spy test). `me_anchor` reads `me` and `room`, plus the static sprite-strip metadata. The camera block imports nothing and names no engine, seed, random or episode. Rebuilding each seat's payload from its own observation with a fresh `FollowCamera` reproduces the sent draw list exactly, 90 ticks x 2 seats |
| 4 | Determinism | yes | Same seed, same inputs: 100 ticks of full payload JSON identical across two runs (`test_deterministic_same_seed_same_json`); no `time` or `random` in the camera block |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_eval_t39_boundary.py tests/test_t39_camera.py tests/test_t39_qa_camera.py tests/test_server_match.py
79 passed in 4.28s
uv run --frozen --all-extras pytest -q tests/test_eval_t39_boundary.py
7 passed in 0.97s   (after removing two dead lines)
```
I did not run the full suite. The TL and QA reported `1 failed, 2517 passed` (known, pre-existing
`test_frontend::test_tracked_images_are_the_bundle_or_nothing`); I have not reproduced that number.

## Findings
No blocker, major or reproduced-failure findings.

- E1 [cosmetic, extends QA N1, reproduced] The only thing that overhangs the window in my 200-tick
  two-seat run is floor art (layer `floor`, 392 draws): the floor sheet is drawn half a column
  off its cell (x = -16 and 304 in the unshifted list), so up to 16 px of an observed edge tile's
  own art shows in the strip when the camera moves. It is the art of a tile the observation lists
  (`tiles`), not a tile outside it. Same behaviour as before T39 for the art itself; only the clip
  that used to hide it has moved.
- E2 [note, not exercised by me] In my scripted run no figure overhung into the strip, so figure
  overhang rests on QA's `test_uncovered_strip_holds_no_draw_at_all` (guard in the window's left
  column) plus my code-path argument above. Figure overhang is not covered by an automated
  full-run test that I wrote.
- E3 [observation, pre-existing, not T39] The HUD text carries `minutes_left` ("4 min left").
  That is the seat's own visible clock, in `hud`, unchanged by T39. The PPO encoder rule (never read
  `minutes_left`) concerns the encoder, not the page.
- E4 [note] The picture offset is recoverable by the client from the draw positions. That is
  derivable from the seat's own observation (`me` position and `edges`), so it tells the client
  nothing it did not already hold. I treat it as a non-leak.

## Leak findings
none found. Probed: new payload fields, message keys, hidden-name strings in draw/hud, draws outside the
translated window set, figure kind branching (disguise), camera input fields, engine/seed/random in the
camera block, other seat's observation, cross-panel spill (QA covered pixels), determinism.

## Baseline fairness
Not in scope for T39 (display path; no AI, baseline or macro change). Not checked.

## Reward and training method
Not in scope. Not checked; no training run started.

## Checkpoint reproducibility
Not in scope. Not checked.

## Train / held-out separation
Not in scope. The diff touches `render/`, `web/bridge.py` and `play.py` only; none reads `evaluation/heldout/`
(grep of `render web server` for held-out names returned nothing). H6 not run.

## Evaluation validity and confounds
Not in scope; no comparative run. The rival's observation and actions are unchanged: the follow camera is
display-only and the AI seat reads `observe(seat)`, not the draw list. I did not run an AI-vs-baseline
trial to confirm this empirically.

## Local inference performance
Not measured. Not in scope.

## Replay and fallback
Not in scope; the camera has no effect on engine traces (determinism test above covers payloads, not
engine replay). Fallback path untouched.

## Training-run readiness
Not applicable to T39.

## Known limitations
- Reviewed from the payload and code, not in a real browser; QA's Chromium runs (13/13, 12/12) are consumed, not rerun.
- No live online server was started by me; the online path is read through `Match` and `STATE_FIELDS`.
- Full suite not rerun.

## Unresolved findings
none (notes E1 to E4 only)

## Requested next action
Orchestrator Gate 3: read this report on `gate/T39-eval`. Design calls still open for Saad, as the TL and QA
flagged: the vertical jump bob (about 22 px) and the black edge strip with overhang.

## Student decision required
none
