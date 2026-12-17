---
handoff_id: HO-PT-5-qa-defects
task_id: PT-5
date: 2026-12-06 (ET)
from: qa
to: bug-fix
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/PT-5-qa.md (this branch)
source_branch: gate/PT-5-qa
source_commit: see the commit that holds this file (git log gate/PT-5-qa -1)
reviewed_commit: 4568dbf
verdict: REJECT
scope: a move planned over an open gate is completed through or into the gate after it closes
next_action: HOLD until Saad chooses the behaviour (PT-5-qa.md, Student decision); then fix, report, QA un-xfails
student_decision_required: yes
---

# PT-5: QA defect handoff

Reviewed commit 4568dbf (experiment/scroll). Decision-reserved area touched: yes (rule behaviour for a closing gate; R-V22/R-C28 text; needs an RSM row and Saad's choice).

## PT-5-F1 (major): running or standing flip crosses a gate that closed in flight
- Steps: `uv run pytest -q tests/test_qa_pt5_gate_crossing.py --runxfail -k "flip"`
- Expected: a flip never ends beyond a barred gate. Observed: A lands (2,1,7) from (2,1,3) with the gate at pos 0; seat B mirror lands (2,1,3).
- Failing tests (strict xfail): `test_running_flip_from_a_plate_does_not_cross_the_gate_it_slams`, `test_running_flip_seat_b_mirror` (F1), `test_a_slowly_closing_gate_also_stops_a_flip_in_flight` (F3, same cause, timer closing).
- Suspected (advisory): `pop/engine.py` `Game._jump`/`_phase`/`_enter` (test `blocks` per frame, or every passed cell and the target at landing); `pop/versus.py` `Rival.blocks`, `Duel.claims`. Gate timing: `pop/mechanics.py` `Gate` (slam 188, 125, 62, 0; bars below 136).

## PT-5-F2 (major): a run ends inside a closed gate
- Test: `test_a_run_planned_before_the_slam_does_not_end_inside_the_closed_gate`. Expected: A not on the barred gate cell. Observed: A at (2,1,5), gate pos 0.
- Same suspected place; also `_step`, and by reading `_climb` and `_push`.

Constraints: no change to rival weights, H7, heldout or the frozen suite. Recheck replays and baseline pins (movement rules touch traces). The four passing control tests in the same file must keep passing (an open gate still lets a flip cross; a standing flip from the plate still lands at col 4). Gate 2 (evaluation) likely applies: hazard behaviour is seen by the policy.
