---
handoff_id: HO-PT-4-impl-qa
task_id: PT-4-impl
date: 2026-12-07 18:10 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/PT-4-impl-qa.md@5b92059; reports/PT-4-impl-tech-lead.md@862c95a (task/PT-4-impl; engine 2bcd1a4)
source_branch: gate/PT-4-impl-qa
source_commit: the commit that adds this file (tests/test_pt4_impl_qa.py + this report); based on 862c95a
reviewed_commit: 862c95a
verdict: ACCEPT WITH NOTES
scope: Gate 1 on the thrown sword crossing into the linked room (#249 PT-4(b), #266 D3/D4, #264.6, #267)
next_action: Gate 2 (hidden information; the Tech Lead flags the knowledge boundary), then orchestrator Gate 3
student_decision_required: no
---

# PT-4-impl: QA report

Status: done

## Work completed
Read the brief and handoff, switched to gate/PT-4-impl-qa at 862c95a, reviewed the diff against e9eb09c, ran the whole suite myself in one process (after the PT-5 QA suite finished), and added 11 probes (tests/test_pt4_impl_qa.py) for what the implementer's tests miss. Mutation check: with pop/versus.py reverted to e9eb09c, 7 of my 11 probes fail (so they test the change); with the change all 11 pass. No production code or existing test was edited.

## Paths
tests/test_pt4_impl_qa.py (new); this report.

## Acceptance criteria → evidence
| # | Criterion (from the brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Throw crosses into the linked room, incl. from the last column | met | implementer's tests plus `test_seat_b_crosses_leftwards_from_the_first_column_of_a_room` (B at col 0 flies to (1,0,7) in the release tick); last column A -> (3,0,2) |
| 2 | Stops at the void | met | every outer edge of the arena is a wall, so I cut room links in a copy of the situation: `test_a_throw_from_the_last_column_into_the_void_drops_at_the_feet`, `test_a_flight_that_runs_into_the_void_rests_on_the_last_open_cell` |
| 3 | Stops at a wall | met | `test_the_sword_rests_on_the_cell_before_a_wall_not_on_it`; implementer's wall test |
| 4 | Stops at a closed gate | met | implementer's gate-in-next-room test (rests at (2,1,4)); an adjacent closed gate still drops at the feet |
| 5 | Stops at a rival, mirrored for seat B | met | `test_seat_b_throw_hits_seat_a_in_the_previous_room` (A faces away; an armed rival facing the throw at the same stance deflects, by R-V08); A hits B in room 3 (implementer) |
| 6 | Stops at a guard | met | `test_a_throw_into_the_next_room_knocks_out_a_guard_there`: a throw from (6,2,9) downs the Pit Hall guard at (5,2,7); the sword rests on its cell |
| 7 | Determinism | met | `test_same_seed_same_throw_across_the_edge_gives_identical_snapshots` (3 seeds; flight trace and full `snapshot()` equal across two runs) |
| 8 | A sword in another room never appears in either seat's observation | met | `test_a_sword_in_flight_or_resting_beyond_both_windows_is_in_no_observation`: on every tick of a crossing throw, B (two rooms away) sees `swords == []` in `observe` and `display_observation`; A's entries carry only row/col/flying |
| 9 | Online server sends nothing extra | met | `test_online_messages_for_a_far_seat_carry_no_sword_while_the_other_throws_across_rooms`: a real `Match` driven by keys (f+w); the sword lands at (3,0,8) (asserted, so the test is not vacuous); every state message to B has `seat_view.swords == []`, no room or owner text, and only the allowed top-level keys |
| 10 | Each changed assertion was one the brief allowed | met | `git diff e9eb09c..862c95a`: test_swordplay (A and B8 fixture), test_t19_kneel (B8 fixture only), the four pins and the un-xfail in test_pt4_throw_qa.py, B1 re-pin in test_t44_qa and test_t44c1_qa with the old sha kept in a comment. No other test file touched. The B8 fixtures changed only start and stand columns (7 -> 6 in room 3, 9 -> 8); the asserted behaviour is unchanged. |
| 11 | Scope | met | `git diff --name-only e9eb09c..862c95a`: pop/versus.py, the tests above, docs/RULE_SOURCE_MAP.md, the handoff. The engine diff is two conditions (`release_sword`, `_fly_swords`); `_enter` is untouched. |
| 12 | Full suite run by QA, not copied | met | below |

## Tests run
```
uv run --all-extras pytest -q -rs -p no:cacheprovider    (load average 3.4 at start; no other pytest running)
3955 passed, 34 skipped, 12 xfailed, 10 warnings in 649.24s (0:10:49)

uv run --all-extras pytest -q -p no:cacheprovider tests/test_pt4_impl_qa.py
11 passed in 0.07s

uv run --all-extras pytest -q -p no:cacheprovider tests/test_eval_suite.py tests/test_qa_T08_probes.py
39 passed, 1 xfailed, 1 warning in 2.84s
```
The full-suite figure includes my 11 new tests. The implementer reported `3937 passed, 35 skipped, 12 xfailed in 755.98s`, which has the same timing as the PT-5 line, so I did not use it; mine differs in passed, skipped and time. I did not find which skip makes the count one lower; every skip listed by `-rs` is environmental (yaml, PIL, original images, the T28 ppo fixtures). Plain `uv run pytest -q` without extras cannot collect (numpy), as the handoff says.

## Findings
No blocker or major finding was reproduced.

Unverified or minor:
- [minor, unverified] The three ledger tests (`test_eval_suite`, `test_qa_T08_probes` x2). Not reproduced: they pass in the full run and alone on identical code. Their ledger is a tmp path patched per test (`monkeypatch.setattr(manifest, "LEDGER_PATH", ...)`), so they share no state with other tests or another checkout. The `test_eval_suite` fixture times itself with `time.perf_counter`. The likeliest cause is machine load from a concurrent suite, but I have no failure text, so this is a hypothesis. Not order-dependent in my single-process run.
- [note] A wall throw into room 3 rests at (3,0,8), a tower tile `t` (arena row `_.__P___t#`). `t` is neither wall nor blocked, so the sword lands on it and can be picked up. The Tech Lead asked whether that is intended; the engine treats it like floor. A design call, not an engine defect.
- [note] A flying sword can appear in a seat's observation or display view while it is in the adjacent room but inside the 4-column or 11-column window. That is the window rule (R-V44, #160), not a leak: nothing outside the window appears, which the tests check.
- [note] Re-pin collision with PT-5: both change pop/versus.py; whichever merges second must re-pin `VERSUS_REPIN` to its own sha.

## Known limitations / Not checked
- Vertical links (out of scope in the brief).
- The AI policy seeing a sword it never saw fly: not run (no retraining, no H7); that is Gate 2.
- Browser and Playwright smoke: not run; the diff has no web changes.
- `.github/workflows/` and `ci/` are unchanged in the diff.
- The original failure of the three ledger tests: no failure text available.

## Unresolved findings
None reproduced.

## Requested next action
Orchestrator: send 862c95a to Gate 2 (hidden information), then Gate 3. Keep tests/test_pt4_impl_qa.py from gate/PT-4-impl-qa with the change.

## Student decision required
None.
