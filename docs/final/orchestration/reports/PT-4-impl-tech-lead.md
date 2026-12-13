---
handoff_id: HO-PT-4-impl-tech-lead
task_id: PT-4-impl
date: 2026-12-07
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-4-impl.md@cf9cb78; gate/PT-4-qa tests/test_pt4_throw_qa.py@5e40037; reports/PT-47-INV-tech-lead.md@fe0a1d9 (task/PT-47-INV-r2)
source_branch: task/PT-4-impl
source_commit: 7f3cc0a
reviewed_commit: n/a
verdict: n/a
scope: thrown sword crosses into the next room (#249, #266 D3), engine change in pop/versus.py only
next_action: QA, then Gate 2 (hidden information)
student_decision_required: no
---

# PT-4-impl: tech-lead report

Status: done

## Work completed
Brought tests/test_pt4_throw_qa.py from 5e40037 and committed the failing tests first (11 failed). Then changed `Duel.release_sword` and `Duel._fly_swords` in pop/versus.py: the room-edge stop is gone, so a flight ends only at the void, a wall, a closed gate, a rival or a guard. A throw from the last column starts in the next room (no drop at the feet). No change to `_enter`, the observation code or the display view; they already filter flight and resting swords by the seat's view.

## Paths
pop/versus.py; tests/test_pt4_throw_qa.py, tests/test_swordplay.py, tests/test_t19_kneel.py, tests/test_t44_qa.py, tests/test_t44c1_qa.py; docs/RULE_SOURCE_MAP.md (row `R-V-PT4`, id at merge, amends R-V08); this report.

## Test changes (old -> new)
- A `test_swordplay::test_thrown_sword_stops_at_the_room_edge` -> `..._stops_at_a_wall_not_the_room_edge`: was "col 7 throw rests at col 9"; now it crosses into room 3 and rests at or before col 8 (room 3's wall is col 9).
- test_pt4_throw_qa.py pins: throw from col 2 now has a sword in flight at (3,0,1) at t[5] (was resting (2,0,9)); seat B mirror t[5] flies at (1,0,8) (was resting (2,0,0)); cols 7 and 8 now fly to (3,0,0) and (3,0,1) in the release tick (were resting at col 9); last-column throw flies to (3,0,2) (was a drop at the thrower's cell). The xfail on the crossing test is removed.
- B8 fixtures (#266 D4), fixture-only: the thrower starts at (3,0,6) and throws at room 3's wall; the sword rests at col 8 and the rival stands on col 8 (was start col 7 / stand on col 9). Asserted behaviour is unchanged.
- B1 byte pins (test_t44_qa, test_t44c1_qa): `VERSUS_REPIN` f1b3c13 -> 2bcd1a4, with the old pin kept in a comment. Note: PT-5 also edits pop/versus.py; whichever merges second must re-pin to its own sha.
- New tests: wall in the next room, closed gate in the next room, hit on a rival in the next room, determinism across the edge, a sword resting in an unseen room is in neither seat's `observe` nor the display view, a hit in an unseen room adds no flying sword to the thrower's view.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Failing tests first | yes | commit "PT-4: failing tests first" (11 failed before the engine commit) |
| 2 | Engine change in pop/versus.py only | yes | `git diff --name-only e9eb09c..HEAD` |
| 3 | Only the listed tests changed | yes | list above |
| 4 | No leak of a sword in another room | yes | the two hidden-information tests; observation code untouched |
| 5 | Full suite | yes | below |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider
3937 passed, 35 skipped, 12 xfailed, 10 warnings in 755.98s (0:12:35)
```
Plain `uv run pytest -q` stops at 45 collection errors here (numpy absent without `--extra train`); that is the environment, not the change. An earlier run before the re-pin gave `5 failed, 3932 passed`: the two byte pins (fixed by the re-pin) and three ledger tests (`test_eval_suite`, `test_qa_T08_probes` x2) that pass alone and passed in the final run. I did not find their cause (possibly the parallel agent's suite); QA should watch them.

## Findings
No findings. Scope check: only the paths above.

## Known limitations
Vertical links out of scope. No retraining, no H7, no measurement. The AI observation encoder is unchanged; a rival can now be hit by a sword it never saw fly (by design, R-V44).

## Unresolved findings
None.

## Requested next action
Commit to review: 7f3cc0a on task/PT-4-impl
What changed: a thrown sword keeps flying into the linked room (also from the last column) and stops only at the void, a wall, a closed gate, a rival or a guard.
How to check it: `uv run --extra train pytest -q tests/test_pt4_throw_qa.py tests/test_swordplay.py tests/test_t19_kneel.py tests/test_t44_qa.py tests/test_t44c1_qa.py`; probe a throw from (2,0,7) with the rival at (3,0,1).
What I am unsure about: the 3 ledger tests above; whether a resting sword at a tower tile ('t', col 8 of room 3) is the intended landing spot; the re-pin collision with PT-5.
Touches the knowledge boundary or AI seat: yes (a sword resting or flying in another room; Gate 2 applies)

## Student decision required
None.
