---
handoff_id: HO-RC4-THROW-r1-tech-lead
task_id: RC4-THROW-r1
date: 2026-12-09
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-THROW-r1.md@09f102a, docs/final/orchestration/tasks/RC4-THROW.md@09f102a, docs/final/orchestration/PLAYTEST-RC4-2026-12-08.md (#289, #290), reports/RC4-THROW-tech-lead.md@8c0d253
source_branch: task/RC4-THROW-r1
source_commit: a323cbd
reviewed_commit: n/a
verdict: n/a
---

# RC4-THROW-r1: tech-lead report

Status: done

## Work completed
Resumed from 876d9a1 (failing tests) and 139fe5a (unreviewed WIP of the interrupted run). I reviewed
the WIP against #289/#290 and kept all of it. I then re-pinned the existing tests the new release
frame contradicts, added throw interaction tests (wall, gate, guard, downed body, spikes, double
death, determinism), the rule-map row and the spec text, and ran the full suite.

Reviewed WIP (kept):
- `THROW_RELEASE` 3 -> 4 (recovery 4): the one rule change (R-V08 amended).
- `render/versus_view.py` draws the throw strip at index = engine frame (frame 8 holds index 7),
  so the blade leaves on index 4, the forward swing.
- Epilogue, display only: `Duel.epilogue_tick()` after `terminal`, `EPILOGUE_TICKS = 10` (throw
  recovery 4, death strip 7 frames, one hold; longer than the brief's starting 8). It only
  increments a counter. `frames`, hearts, `terminal`, snapshot, `observe()`, `legal_actions()`, log,
  inputs and the `step` refusal are identical (pinned by
  `test_epilogue_changes_nothing_a_seat_or_the_trace_can_see`). `epilogue`, `impacts`, `died_at` are
  not in `snapshot()` and are read only by `pop/display_view.py` (human display), never `observe()`.
- Display: a sword that met a body is drawn there for 2 ticks, the loser's death strip starts the
  tick the blow lands, the thrower plays the throw to frame 8.
- Front ends: `play.py` (epilogue ticks; overlay only when `epilogue_done`), `web/bridge.py`
  (post-terminal ticks keep drawing; outcome reported "ongoing" until `epilogue_done`),
  `server/match.py` (state messages keep flowing; `_finish` only after the epilogue). `web/main.js`
  calls `tick_json` every frame and shows the end text from `outcome.status`; `web/online.js` does
  the same from state messages. No JS change needed.

## Evidence: drawn sequence per tick (scratch script; same checks are in the tests)
Short throw (A col 1, B col 3, B on last heart):
```
tick 1 frame 1 idx 1 swords []
tick 2 frame 2 idx 2 swords []
tick 3 frame 3 idx 3 swords []
tick 4 frame 4 idx 4 swords at B (rest + flying)  hpB 0  won:A   <- blade leaves on index 4, hits that tick
epilogue 0..6: B death idx 0..6, A throw frame 4,5,6,7,8,8,8; flying sword drawn at B for epilogue 0,1
epilogue 7..10: B death idx 6 (held); overlay allowed after epilogue tick 10
```
Cross-room (A col 9 room 2, B col 3 room 3): tick 4 frame 4 idx 4 with the sword drawn flying one cell
out; tick 5 impact, hearts 0; death idx 0..6 over epilogue 0..6.

## Paths
From WIP: `pop/versus.py`, `pop/display_view.py`, `render/versus_view.py`, `play.py`, `web/bridge.py`,
`server/match.py`, `tests/test_rc4_throw_r1.py`. This run: `docs/RULE_SOURCE_MAP.md` (row
R-V-RC4-THROW / R-V-RC4-EP), `docs/final/VERSUS_SPEC.md` (line 241), the re-pinned tests below,
more tests in `tests/test_rc4_throw_r1.py`, this report. No `agents/**` change (TR-2 weights and
legacy bots untouched).

## Existing tests changed (each contradicts #289: blade now leaves on tick 4; the end shows after the epilogue)
- `tests/test_pt4_throw_qa.py`: 13 tests shifted one tick later; third-tick test renamed fourth-tick.
- `tests/test_pt4_impl_qa.py`: 2 tests, `t[2]` -> `t[3]`.
- `tests/test_qa_T25_probes.py::test_rematch_in_a_private_room_is_one_press`: waits 3+10 ticks.
- End-of-match tests now wait for the epilogue (11 to 13 ticks instead of 1 to 3): `tests/test_t22_server.py`,
  `tests/test_server_match.py` (3), `tests/test_server_ws.py`, `tests/test_qa_T22_probes.py` (3),
  `tests/test_web_bridge.py::test_outcome_and_rematch` (a time-up draw also gets the epilogue),
  `tests/test_gate_t14_eval_boundary.py`, `tests/test_gate_t14_qa_bridge.py`,
  `tests/test_gate_t14_qa_main_contract.py` (read the outcome after the epilogue).
- `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py`: `VERSUS_REPIN` 5b7b54b -> ddcbd86 (`pop/versus.py`
  is byte-pinned; ddcbd86 holds this branch's final versus.py).
Nothing weakened or deleted. No digest or trace-hash test needed a change (the epilogue is outside the trace).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Release 4, drawn at index 4, per-tick evidence | Yes | `test_the_blade_leaves_on_the_forward_swing_index_4`, table above |
| 2 | Post-terminal frames; no change to outcome, hearts, hashes, observations | Yes | `test_epilogue_changes_nothing...`, `test_epilogue_is_not_part_of_the_snapshot`, determinism test |
| 3 | Sync of swing, release, impact, heart loss, death pose; overlay after death animation; online and local | Yes at engine, bridge and match level | `test_the_drawn_sword_is_at_the_rival...`, `test_the_loser_dies_through_the_strip...`, `test_payload_outcome_is_ongoing...`, `test_match_finishes_only_after_the_epilogue`; `play.py` edit not unit-tested |
| 4 | Short and cross-room, fatal and non-fatal; spikes, gates, walls, guards, downed | Yes | `tests/test_rc4_throw_r1.py` (33 tests) |
| 5 | Rule row, docs, clean suite | Yes | rule map, VERSUS_SPEC, suite line below |

## Tests run
```
uv run --all-extras pytest -q -p no:cacheprovider
6 shards run in parallel (tests/test_*.py split by index mod 6; a single serial run took over 2 hours on this loaded machine):
shard0 751 passed, 10 skipped, 4 xfailed
shard1 651 passed, 2 skipped, 10 xfailed
shard2 570 passed, 10 skipped, 2 xfailed
shard3 817 passed, 11 skipped, 4 xfailed
shard4 749 passed, 18 skipped, 29 xfailed
shard5 752 passed, 20 skipped
sum: 4290 passed, 71 skipped, 49 xfailed, 0 failed (= 4410 collected)
```
(`uv run pytest -q` without extras fails at collection: numpy, websockets, pygame are needed.)

## Findings
Review fix to the WIP: it added a `death_age` key to display figures during play, which broke the
PT-1R gate (`test_eval_pt1r_gate`: display records equal AI records). `death_age` is now emitted only
once the epilogue runs (after the end); `render/versus_view.sprite` treats a dead figure without it as
frame 0. No other WIP change was needed. No new defects. Unverified concerns:
- No browser or pygame frame inspected; sync shown at engine and payload level only.
- `Duel.impacts` grows by one entry per hit per duel (small, display only).
- A hit on a downed body also draws the sword on the body for 2 ticks (no heart loss), by design.

## Known limitations
- `VERSUS_REPIN` points at ddcbd86; parallel RC4-DK-r1 also edits `pop/versus.py`, so the merge needs a combined re-pin.
- Scratch measurement of legacy bots (spk1 to spk4) under release 4 was not done; they and TR-2 weights are byte-unchanged.

## Unresolved findings
None from this run.

## Requested next action
Commit to review: a323cbd on task/RC4-THROW-r1
What changed: a thrown sword leaves on frame 4 (forward swing, strip index 4); after the end, 10
display-only ticks let the throw, impact, heart loss and full death animation play, and the victory
text and match end wait for them. Rules, trace and seat observations are untouched.
How to check it: `uv run --all-extras pytest -q tests/test_rc4_throw_r1.py`; in `play.py` versus, throw
at a 1-heart rival at distance 2 and 6; online two-seat match, same.
What I am unsure about: browser rendering; legacy-bot behaviour change not measured.
Touches the knowledge boundary or AI seat: yes (Gate 2 applies: display_observation gains display-only
fields; `observe()` is unchanged; evaluation should confirm no new field reaches an AI observation).

## Student decision required
None.
