---
handoff_id: HO-SWEEP-FACE-tech-lead
task_id: SWEEP-FACE
date: 2026-12-17
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/SWEEP-FACE.md@710ae34
source_branch: task/SWEEP-FACE
source_commit: 82af510
reviewed_commit: n/a
verdict: n/a
scope: low-stance sweep block requires facing the sweeper (decision #347)
next_action: orchestrator asks Saad to re-pin 3 existing pin tests; then QA and Gate 2
student_decision_required: no
---

# SWEEP-FACE: tech-lead report

Status: blocked at addendum r1 (4 failures caused by the change; at least one is a frozen evaluation-result pin, TR-3 final)

## Work completed
Tests first (b3 commit "failing tests"): `tests/test_sweep_face.py`, 5 tests (low+facing blocks;
low+back turned is swept with the 25 percent disarm roll; airborne from behind still avoids;
guard defender facing blocks; guard defender back turned is swept). Two failed before the change.
Engine: `pop/versus.py` `Duel._contacts` sweep branch now `other.armed and facing_me and other.stance == "low"`
(same `facing_me` as the lunge block); airborne unchanged; R-V12 unchanged. Rule map R-V11 amended (`design`, Saad #347).

## Paths
`pop/versus.py`, `docs/RULE_SOURCE_MAP.md`, `tests/test_sweep_face.py`, this report.
(The brief says `reports/SWEEP-FACE.md`; I used the procedure's `SWEEP-FACE-tech-lead.md`.)

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Low block needs facing | yes | `tests/test_sweep_face.py` 5 passed |
| 2 | Airborne from any direction | yes | `test_airborne_from_behind_still_avoids` |
| 3 | Guard defenders | yes | two guard tests |
| 4 | No existing test edited | yes | but 3 now fail, below |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q   (plain `uv run pytest -q` cannot collect: numpy missing, 57 errors)
10 failed, 4937 passed, 72 skipped, 49 xfailed, 30 warnings in 1206.02s (0:20:06)
```
Run on the engine change before the rule-map edit. I only retained 7 of the 10 FAILED names; I re-ran
the relevant files (6 failed, 143 passed) and re-ran them on the base without the engine change (3 failed).
So the 3 ledger failures are pre-existing; the 3 below are caused by this change. The other
3 of the 10 were not identified (the retained output was tail only; `test_versus_runner.py::test_seat_is_asked_again_once_its_late_call_has_returned`
passed on rerun, so likely a timing flake under load 10). A clean full re-run was not done.

## Findings
Reproduced, caused by this change (old rule / pinned file), tests not edited:
- major `tests/test_eval_pt7_p1_eval.py::test_every_revert_hunk_appears_exactly_once_in_the_engine` asserts the exact old sweep line text ("sweep" hunk).
- major `tests/test_t44_qa.py::test_frozen_files_equal_the_base_commit_byte_for_byte[pop/versus.py]` (BASE/repin pins at lines 20-33): byte pin of `pop/versus.py`.
- major `tests/test_t44c1_qa.py::test_untouched_files_equal_the_base_commit[pop/versus.py]` (pin near lines 26-41, check line 140).
Past rule changes re-pinned these by editing the tests; that needs Saad's approval.
Pre-existing on base (not mine): `tests/test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy`, two in `tests/test_qa_T08_probes.py` (ledger).

## Known limitations
Gameplay shift (not measured): sweeps from behind now land on low-stance defenders; baselines were not run (Gate 2).

## Unresolved findings
The 3 pin tests above; the 3 unidentified failures of the full run.

## Requested next action
Commit to review: 82af510 on task/SWEEP-FACE (report committed after it)
What changed: sweep is blocked by a low stance only when the defender faces the sweeper; applies to rivals and guards.
How to check it: `uv run --extra train --extra online --extra play pytest -q tests/test_sweep_face.py tests/test_swordplay.py tests/test_pt7_p1_protected_body.py`
What I am unsure about: the 3 unidentified failures; whether Saad wants the pins re-pinned (needs his approval).
Touches the knowledge boundary or AI seat: yes (combat outcome seen by baselines and RL; Gate 2 applies)

## Student decision required
none

## Addendum r1 (decision #349) results
Re-pinned only the `pop/versus.py` expectations in the 3 named tests (commit "SWEEP-FACE r1"):
`tests/test_t44_qa.py` and `tests/test_t44c1_qa.py` `VERSUS_REPIN` 888172a -> 82af510 (the engine commit
on this branch); `tests/test_eval_pt7_p1_eval.py` normalises the new `facing_me` clause out before counting
the frozen diagnostic hunk (`evaluation/pt7_p1_eval.py` is not editable here). Those 3 files pass (41 passed, 3 skipped).

Full suite, once, with `-rf` (command: `uv run --extra train --extra online --extra play pytest -q -rf -p no:cacheprovider`):
```
4 failed, 4943 passed, 72 skipped, 49 xfailed, 30 warnings in 998.45s (0:16:38)
FAILED tests/test_TR3_FINAL.py::test_the_committed_manifest_is_the_regeneration_of_the_committed_tree
FAILED tests/test_TR3_WIRE.py::test_the_engine_in_the_protocol_is_the_last_commit_that_changed_pop
FAILED tests/test_ai3_difficulty.py::test_frozen_files_and_existing_tests_are_unchanged
FAILED tests/test_bl3_baselines.py::test_agents_tree_is_untouched
```
Classification: I ran these 4 files in a clean detached worktree of origin/main: 114 passed. So none is
pre-existing; all 4 are caused by the change (each pins `pop/versus.py`: TR-3 manifest sha256 of
pop/versus.py af5e1b19... vs 4907b780..., TR3_WIRE last-commit-that-changed-pop, ai3 and bl3 frozen-tree checks).
The ledger failures (test_eval_suite, test_qa_T08_probes) seen in the first run did not recur; they appear environment- or load-dependent.

**Stop condition met:** `tests/test_TR3_FINAL.py` is a frozen evaluation-result pin (TR-3 final manifest) failing because of the change.
Per the addendum I did not touch it, nor the other three. They need an orchestrator/Saad decision (re-pin or re-run the
TR-3 evaluation under the new rule).
