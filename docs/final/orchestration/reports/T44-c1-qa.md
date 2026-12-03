---
handoff_id: HO-T44-c1-qa
task_id: T44-c1
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T44-c1-bug-fix.md@3c2d7c2 ; docs/final/orchestration/reports/T44-eval.md@c4d56d6 ; docs/final/orchestration/reports/T44-qa.md@d984ab2 ; docs/final/orchestration/tasks/T44-c1.md@a20e9b0
source_branch: gate/T44-c1-qa
source_commit: the commit that adds this file (branch tip)
reviewed_commit: 3c2d7c2
base_commit: c4d56d6
status: done
verdict: ACCEPT WITH NOTES
student_decision_required: no
---

# T44-c1: QA Gate 1 re-check

Targeted tests only (no full suite, #190). Dev starts only; no H7, no heldout, no paid call. No production code or existing test edited (the old module was swapped in temporarily for red checks, then restored with `git checkout 3c2d7c2 -- agents/weapon_baseline.py`; tree clean apart from my new test).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | The 5 stuck runs recover or no longer throw (re-run by me, full 3600-frame duels, seed 0) | Met | `tests/test_t44c1_qa.py::test_stuck_runs_full_duration_no_endless_sweep` (armed >= 30 frames, sweeps <= 150). My own harness over all dev starts: F5-c stand-in armed 5 to 52, sweeps 43 to 0; F5La stand-in 5 to 157, 227 to 2; F5La vs b4 5 to 118, 72 to 2; V7-5 vs b4 5 to 134, 0 to 3; V7-7 seat B vs b4 5 to 3441, 506 to 120. Matches the Bug Fix table |
| 2 | Regression test red on c4d56d6, green now, not weakened | Met | With c4d56d6's `weapon_baseline.py`: all 5 `test_t44c1_recovery` cases FAILED, plus my 5 full-duration cases and both sweep-probe cases. At 3c2d7c2: 5 passed. The test is new (nothing to weaken); it requires armed at some point, re-armed after any loss, and >= 30 armed frames |
| 3 | Throw-recoverability check uses only the seat's own observation | Met | `_recoverable` reads `ctx.view.supported/blocks` (FieldView built from `obs["tiles"]`) and `ctx.figures` (visible figures). Junk keys `_seed _other _trap_owner _game_state _rooms` injected on all 5 throw starts: identical inputs (5 cases). Key spy over the 5 runs: reads are a subset of `OBSERVATION_KEYS`. Source import ban check (no random, time, evaluation, agents.rl, pop.versus, pop.engine) passes. `waited` is a per-seat counter reset in `reset` |
| 4 | PATIENCE causes no new loop or unsafe behaviour elsewhere | Met | All 78 dev starts x {stand-in, baseline-4} x seats A and B (312 runs, full duration) old vs new: 12 changed, 300 byte-identical in sweeps/armed/inputs. Every changed row has armed frames up or equal in kind (none lower); max sweeps 506 to 125 (V7-6 seat B vs b4, was already near). No run exceeds the 150-sweep bound. The longest disarmed stretches (up to 3600 frames: V7-1/V7-2 seat A, V7-5 seat B vs stand-in, B2-a, D1La etc.) are identical to c4d56d6 (those seats are never armed or have no sword in view; not a c1 change) and none of the 12 changed rows is among them |
| 5 | baseline-4, disguise, engine, macro vocabulary byte-identical | Met | `test_untouched_files_equal_the_base_commit` for `agents/{versus_baseline,disguise_baseline,baseline,macros}.py`, `pop/{seats,versus,observation,interface,versus_runner}.py` vs c4d56d6; the existing `test_t44_qa` frozen-file and vocabulary tests also pass |
| 6 | Scope limited | Met | `git diff --name-only c4d56d6..3c2d7c2`: `agents/weapon_baseline.py`, `docs/final/MACROS.md`, `tests/test_t44c1_recovery.py`, the Bug Fix report. No `evidence/`, `agents/rl`, `tools/rl`, engine |
| 7 | Committed evidence still replays | Met | `tests/test_t44_evidence.py` incl. `test_committed_episodes_replay_exactly` passes at 3c2d7c2 |
| 8 | MACROS.md N1 corrected | Met | ARM_RANGE row now says 8 vs 5 is inert (a rival is seen only within 4 columns) and adds the throw and patience conditions; value untouched |

## Tests run
```
PYTHONPATH=. uv run pytest -q tests/test_t44c1_recovery.py tests/test_t44_baseline_weapon.py tests/test_t44_evidence.py tests/test_t44_qa.py tests/test_t44c1_qa.py
77 passed in 42.97s
```
(`tests/test_t44c1_qa.py` alone: 24 passed in 38 s.) Red check on c4d56d6 module: 12 failed, 17 passed (the 17 are the unrelated hygiene and identity tests).

## Findings (none blocker or major)
| id | sev | finding |
| --- | --- | --- |
| N1 | minor, expected | D1-c and D1-c-B are unchanged by design (identical rows old and new): lost at once after a throw at an unarmed baseline-4 that draws. Needs a new throw rule (style change); orchestrator or Saad to decide whether a separate task is wanted. Not a regression |
| N2 | minor | F5La vs stand-in is re-armed (157 frames, 2 sweeps) but still has a 397-frame unarmed stretch before it gets the sword back (old: 1792). Recovery, not a loop. V7-7 seat B vs baseline-4 still sweeps 120 times in a 3600-frame duel and ends drawn; far below the old 506 and bounded, but the sweep pressure is not gone |
| N3 | minor | The recovery test asserts "armed again" only; it would pass if the seat re-armed and did nothing else useful, and it plays 900 frames, so it does not catch a late relapse. My full-duration cases cover that for these 5 |
| N4 | note | `PATIENCE` makes the seat kneel beside an armed figure after 8 decisions, which is the accepted risk the old rule avoided; on the 312 dev runs no changed row got worse in armed frames. Outcomes (win/loss) were not independently re-scored by me; the Bug Fix report states F5Lb vs b4 went won:B to draw and V7-5 to won:A, F5La vs b4 stays won:B |
| N5 | note | Gate 2 counts ("20 of 94 diverge", "5 of 20 stuck") are stale; three throws are now refused (F5-c, F5La vs stand-in, V7-7), so divergence from baseline-4 on dev starts is lower. Evaluation may re-count if the diversity claim matters (the Bug Fix report did not re-run the 282-run harness) |

## Not checked
Full suite (#190, Gate 3). Win-rate effects. The 282-run diversity harness. Browser/Pyodide load. H7 and heldout (not touched).

## Verdict
ACCEPT WITH NOTES. All five stuck runs recover or stop throwing, the regression test is red before and green after, the new gate reads only the seat's own observation, nothing outside the permitted scope changed, and 300 of 312 dev conditions are byte-identical.

## Requested next action
Orchestrator: Gate 2 re-count of the diversity figure if wanted (N5) and decide on D1-c (N1); then Gate 3.
