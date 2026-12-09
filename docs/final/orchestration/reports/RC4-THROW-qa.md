---
handoff_id: HO-RC4-THROW-qa
task_id: RC4-THROW-qa
date: 2026-12-09
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/RC4-THROW-qa.md@3c3a9f5, reports/RC4-THROW-tech-lead.md@8c0d253, reports/RC4-THROW-r1-tech-lead.md@bde708a
source_branch: gate/RC4-THROW-qa
source_commit: see the commit that adds this file (the receiver records it)
reviewed_commit: bde708ae4d72872bcd041555284714a1157ce0f3
verdict: ACCEPT WITH NOTES
scope: Gate 1 on throw release 4, strip index = frame, display-only epilogue (#289, #290.4)
next_action: Gate 2 (knowledge boundary: display_observation gains display-only keys); orchestrator decides on QA-THROW-1
student_decision_required: no
---

# RC4-THROW-qa: qa report

Status: done

## Work completed
Read both implementer reports at their commits, the full code diff 25f7f06..bde708a (including WIP 139fe5a, reviewed as
part of the final diff and by running its behaviour), and every changed existing test. Ran the whole suite sharded,
added probes (`tests/test_rc4_throw_qa.py`), and measured legacy bots and TR-2 under release 3 and 4 with a scratch script.
Load average was 7 to 15 during the runs (RC4-DK-qa ran concurrently).

Note on numbering: the brief says "#290" for the throw; in `PLAYTEST-RC4-2026-12-08.md` the throw is #290 section 4 (the
implementer's "#290.4"), and #290 sections 1 to 3 are dive kick. Consistent.

## Paths
`tests/test_rc4_throw_qa.py` (10 tests, 1 strict xfail), this report. Scratch (not committed): `/tmp/qathrow/measure.py`.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | THROW_RELEASE 4, strip index = engine frame, blade leaves on index 4 | Met | `pop/versus.py` `THROW_FRAMES, THROW_RELEASE = 8, 4`; `render/versus_view.py` throw index = `m["frame"]` clamped to n-1; `test_the_blade_leaves_on_the_forward_swing_index_4` and the frame/index table pass (shown 1,2,3,4,5,6,7,7). Art not re-viewed by me; the implementer's first report (8c0d253) judged index 4 the forward swing and Saad's #290.4 keeps release 4 with the drawing fix. |
| 2a | Epilogue changes no outcome, hearts, hashes, observe(), legal actions | Met | `Duel.epilogue_tick` only increments a counter; `test_epilogue_changes_nothing...` (r1); my `test_same_inputs_same_trace_with_and_without_epilogue_ticks`, `test_bridge_epilogue_ignores_held_keys_and_never_advances_the_engine` pass |
| 2b | No new key reaches an AI observation or wire seat_view during play (death_age, epilogue, impacts, died_at) | Met | `death_age` emitted only when `duel.epilogue > 0`; `impacts`/`died_at`/`epilogue` read only in `pop/display_view.py`. My tests: `test_no_display_only_key_in_any_ai_observation_or_legal_list...` (both seats, hp 1 and 3, through the end and epilogue), `test_observe_does_not_read_display_state` (twin run with the fields blanked gives identical observe and legal lists every tick), `test_no_display_only_key_on_the_display_record_during_play...`, `test_online_wire_has_no_display_only_key_while_the_duel_is_live` (Match, 12 ticks, JSON of every state message) all pass |
| 2c | Online server sends nothing beyond the seat's own view | Met (for what was probed) | `Match._state_message` still copies only `STATE_FIELDS` from the seat's payload; post-terminal messages are the same fields. After the end the other seat's `death_age` can appear on its figure: the game is over, same figure rule |
| 3a | Impact, heart loss, death pose in sync | Met | r1 tests (short, mid, cross-room, hp 1 and 3: drawn sword at the rival on the heart-loss tick; death strip index 0..6 from the impact tick; thrower reaches frame 8) pass; I re-ran them |
| 3b | Victory overlay only after the death animation (play.py, web, server) | Met at bridge and server level; play.py not run | `web/bridge.py` reports "ongoing" until `epilogue_done` (r1 test plus my time-up test); `server/match.py` finishes after the epilogue (r1 test). `play.py` edit (`ep.epilogue_tick()` when terminal, overlay only if `ep.epilogue_done`) read, not executed (no display here) |
| 3c | Spikes, gates, walls, guards, downed, simultaneous deaths, time-up draw | Met | r1 tests cover wall, gate, downed, guard, spikes, double death; my time-up draw test passes (10 quiet ticks, status "ongoing" then "terminal", no death keys). Seat swap (B throws at A) passes |
| 3d | Online disconnect during the epilogue | Not met (minor) | QA-THROW-1 below |
| 4 | Changed existing tests directly contradict #289/#290; nothing weakened | Met | Diff read line by line. pt4 throw tests: every index moved exactly one tick later, wind-up assertions gain one more empty tick; the "third tick" test renamed. End-of-match waits: only the number of ticks to wait rose (1-3 to 11-13); every original assertion is kept. `VERSUS_REPIN` 5b7b54b to ddcbd86 in `test_t44_qa.py` and `test_t44c1_qa.py`; `git diff ddcbd86 bde708a -- pop/versus.py` is empty, so the pin is exact. No test deleted or loosened |
| 4b | Flag: RC4-DK-r1 also edits pop/versus.py | Flagged | Both branches move `VERSUS_REPIN`; integration needs one combined re-pin to the merged versus.py. Not resolved here |
| 5a | TR-2 weights hash and legacy bots unchanged in code | Met | `git diff 25f7f06..bde708a --name-only` has nothing under `agents/`, `tools/`, `.github/`, `ci/`; no weights file touched. I did not recompute the hash (no `agents/` change) |
| 5b | Measured effect of release 4 on spk1 to spk4 and TR-2 | Measured | Below |
| 6 | Full suite, clean tree, real lines | Met | Below |

## Tests run
Clean tree (`git status` clean at bde708a), sharded by file index mod 4 over the 304 `tests/test_*.py` files at that commit
(`ls tests/test_*.py`, `awk NR%4==i`), four shards in parallel, `uv run --all-extras pytest -q -p no:cacheprovider <files>`:
```
shard0 1159 passed, 13 skipped, 29 xfailed, 1 warning in 199.87s (0:03:19)
shard1  976 passed, 18 skipped, 11 xfailed, 2 warnings in 146.95s (0:02:26)
shard2  911 passed, 25 skipped,  6 xfailed, 3 warnings in 168.23s (0:02:48)
shard3 1244 passed, 15 skipped,  3 xfailed, 4 warnings in 164.44s (0:02:44)
sum: 4290 passed, 71 skipped, 49 xfailed, 0 failed
```
This equals the implementer's sum (4290 / 71 / 49). Skips are the existing ones (not examined individually). 

New and r1 tests, run separately (my file was not part of the shards):
```
uv run --all-extras pytest -q -p no:cacheprovider tests/test_rc4_throw_qa.py tests/test_rc4_throw_r1.py
42 passed, 1 xfailed in 0.31s
uv run --all-extras pytest -q -p no:cacheprovider tests/test_rc4_throw_qa.py --runxfail
1 failed, 9 passed in 0.23s     (the failure is QA-THROW-1, for the stated reason)
```

## Scratch measurement: release 3 vs 4 (item 5)
Script `/tmp/qathrow/measure.py` (patches `V.THROW_RELEASE` and `THROW_RECOVERY`; every dev start of tuning,
tuning_ledge and validation_b, both seats, opponents stand-in and Baseline-4, seed 0; 156 runs per bot):
```
bot      throws(3/4)  won(3->4)  lost(3->4)  other(3->4)  frames(3->4)
spk1     22/22        91->90     33->34      32/32        97124->97016
spk2     21/21        85/85      29/29       42/42        106589/106516
spk3     19/19        84->83     31->32      41/41        104430->103923
spk4     19/19        90->89     39->40      27/27        84395->83888
TR-2 ai   0/0         80/80      52/52       24/24        83270/83270
```
Reading: the number of THROW inputs is unchanged for every legacy bot; a single run flips from win to loss for each of
spk1, spk3 and spk4 (about 0.6 percent), spk2 identical. TR-2 issued zero throws in these 156 runs and its results and frames are
identical under both releases, so release 4 changes nothing measurable for TR-2 on the dev starts (it is not evidence that
TR-2 never throws elsewhere). Not a final-claim result: dev starts only, one seed.

## Findings
Reproduced:
- [minor] QA-THROW-1 `server/match.py:309-323` (`_tick` epilogue branch) with `connection_lost`/`advance` (`server/match.py:215-231, 292-298`)
  — the match stays "playing" for the ~0.83 s epilogue after the engine is already terminal, so a disconnect inside that window
  pauses it and, after `FORFEIT_GRACE_S` (15 s), `_end_by_forfeit` records a forfeit. If the winner dropped, the winner is recorded as
  having lost by forfeit although the engine said `won:A`. Before this change the match ended in the same tick, so the window did not exist.
  Reproduction: `uv run --all-extras pytest -q tests/test_rc4_throw_qa.py --runxfail -k winner_dropping`. Expected `m.forfeit is None`
  (result stands); actual `'A'`. The test is strict-xfail with reason QA-THROW-1. Narrow (needs a close inside under one second), but it
  flips a recorded result. Suggested direction for the Bug Fix or Tech Lead: treat a terminal engine as decided in `connection_lost`/`advance`
  (finish at once or ignore the forfeit when `episode.outcome()["status"] == "terminal"`).

Unverified concerns (not reproduced):
- `play.py` and the browser were not run, so the pixel-level sync and the overlay timing in the pygame window and in `web/main.js` are
  read from code only.
- `Duel.impacts` grows by one entry per hit per duel and is never trimmed (display only, small).
- A non-fatal hit pushes the victim one cell; the drawn impact uses the cell where the sword met the body (tested for hp 3).

No other findings: no leak of display-only keys, no change to trace, outcome, hearts or observations, no weakened test.

## Known limitations
Not checked: Playwright browser smoke and screenshots (no browser environment run here; the brief did not require it); `play.py` under
pygame (no display); the art itself (index 4 judged from the implementer's evidence and Saad's #290.4, not re-viewed); recomputing the
TR-2 weights SHA (no `agents/` diff); a concurrent RC4-DK-r1 merge.

## Unresolved findings
QA-THROW-1 (minor, open). Combined `VERSUS_REPIN` with RC4-DK-r1 at integration.

## Requested next action
Evaluation Specialist (Gate 2): confirm no new field reaches an AI observation (`pop/display_view.py` is the only reader of
`epilogue`, `impacts`, `died_at`; see my four boundary tests) and read the release 3 vs 4 table. Orchestrator: decide whether QA-THROW-1 goes
to the Bug Fix Agent (one change in `server/match.py`) or is accepted as a note; plan the combined re-pin with RC4-DK-r1.

## Student decision required
None.
