---
handoff_id: HO-T44-c1-bug-fix
task_id: T44-c1
date: 2026-12-03 (ET)
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T44-eval.md@c4d56d6 ; docs/final/orchestration/reports/T44-qa.md@d984ab2 ; docs/final/evaluation/t44/stuck.py@c4d56d6 ; docs/final/orchestration/tasks/T44-c1.md@a20e9b0
source_branch: fix/T44-c1
source_commit: see the commit that adds this file (branch tip)
base_commit: c4d56d6
status: done (M1 repaired; one residual noted)
verdict: n/a (QA reviews)
student_decision_required: no
---

# T44-c1: Bug Fix report

## Defect and reproduction
M1: after its own throw, baseline-weapon sometimes never regains its sword. Reproduced on c4d56d6 with the Gate 2 rows (armed frames, own observation): F5-c vs stand-in 5, F5La vs stand-in 5, F5La vs baseline-4 5, V7-5 vs baseline-4 5, V7-7 seat B vs baseline-4 5 (sweeps 43, 227, 72, 0, 506).

## Root cause (three, all in `agents/weapon_baseline.py`)
1. **Sword under an unpushable target (F5-c, V7-7).** A thrown sword that hits rests on the target's cell and the target is pushed one cell back only if that cell is free and supported (`pop/versus.py` `_sword_meets` then `_hit` then `_push`, `_free`). In F5-c the cell behind the target is a gap, so no push: the stand-in keeps standing on the sword. The walk to a sword cell is stopped by a body (`FieldView._move`, engine `body_in`), the planner then "reaches" it by a jump that lands 3 cells past it, and the sweep loop follows (a sweep knocks down, never pushes: R-V11). Unrecoverable by any later action, so the throw itself was the fault.
2. **Sword lost to an unseen row (F5La vs baseline-4 and vs stand-in).** The target stood where the sword settles to a lower row (`_settle`), out of view, so no loose sword is ever seen.
3. **Deferred kneel for ever (V7-5).** The fetch rule (`WeaponBaseline.choose`) refuses to kneel while an armed figure or rival is within 2 cells in the row. Baseline-4 stayed 2 cells away without attacking and a guard patrolled over the sword, so the deferral never ended.

## Repair (module only; no engine, macro vocabulary, baseline-4, disguise, rl or tools change)
- `WeaponExecutor._recoverable` (new), called from `_can_throw`: throw only if the target's cell is supported floor in view and the cell behind the target is free supported floor in view (no wall, gate, gap, other figure, or window edge). Otherwise the seat keeps its sword and plays as baseline-4 (walk up, lunge).
- `WeaponBaseline`: `waited` counter and `PATIENCE = 8`. The two-cell danger deferral applies for 8 decisions (48 frames), then the seat kneels anyway. Reset when the seat is armed or the sword is out of view, and in `reset`.
- `docs/final/MACROS.md`: N1 corrected (ARM_RANGE 8 vs 5 is inert because a rival is seen only within 4 columns; measured 0 of 94 traces changed), plus the new throw and patience conditions. Module docstring updated the same way. `ARM_RANGE` value untouched (changing it would change no trace but is not needed).

## Tests
New `tests/test_t44c1_recovery.py` (5 parametrised cases, the 5 stuck starts, 900 frames each): the seat is armed at some point, and either never loses its sword to its own throw or is armed again later, and is armed at least 30 frames.

Red on c4d56d6 (agents/weapon_baseline.py restored from that commit, test file present):
```
FAILED ...[F5-c-A-standin]  FAILED ...[F5La-A-standin]  FAILED ...[F5La-A-b4]
FAILED ...[V7-5-A-b4]       FAILED ...[V7-7-B-b4]
5 failed in 1.45s
```
Green after the fix:
```
PYTHONPATH=. uv run pytest -q tests/test_t44c1_recovery.py
5 passed in 0.96s
PYTHONPATH=. uv run pytest -q tests/test_t44c1_recovery.py tests/test_t44_baseline_weapon.py tests/test_t44_evidence.py tests/test_t44_qa.py
53 passed in 10.77s
```
The committed `evidence/T44` episodes still replay exactly (`test_committed_episodes_replay_exactly` is in that run), so no evidence refresh. Full suite not run (#190). Dev starts only; no H7, heldout, training or paid call.

## Result on the 5 stuck runs (full scenario duration, seed 0, armed frames before to after)
| run | armed | sweeps | outcome |
| --- | --- | --- | --- |
| F5-c vs stand-in | 5 to 52 | 43 to 0 | draw:time_up to won:A (no throw now: gate refuses it) |
| F5La vs stand-in | 5 to 157 | 227 to 2 | draw:time_up to won:A (no throw now) |
| F5La vs baseline-4 | 5 to 118 | 72 to 2 | won:B to won:B (throws, regains it, loses the duel) |
| V7-5 vs baseline-4 | 5 to 134 | 0 to 3 | draw:time_up to won:A (regains via patience) |
| V7-7 seat B vs baseline-4 | 5 to 3441 | 506 to 120 | draw:time_up to draw:time_up (no throw now) |

5 of 5 recover or stop throwing; no indefinite sweep loop (max 120 sweeps over a 3600-frame duel, down from 506). Of the other 15 throw runs (the 20 of Gate 2 minus the 5), 12 are identical in armed frames and outcome; F5Lb vs baseline-4 changed (armed 241 to 1622, won:B to draw:time_up), V7-6 armed 79 to 86 (same outcome), and 1 more is D1-c/D1-c-B counted once per seat below. Throws still happen on D1-b, B2-a/c, F5-a, F5Lb, V7-1/4/5/6 and F5La vs baseline-4; three throws are now refused (F5-c, F5La vs stand-in, V7-7). I did not re-run the 282-run diversity harness; Gate 2 figures (20 of 94) should be re-counted by Evaluation if wanted.

## Not repaired, and why
- **D1-c and D1-c-B (lost at once after a throw).** Not a recovery failure: the seat throws at an unarmed baseline-4 that then draws, kills the disarmed seat while the sword lies 1 to 2 cells away next to an armed rival (the two-cell danger rule, correctly, refuses to kneel; the seat flees). Armed frames and outcome are identical to c4d56d6. Avoiding it needs a new throw rule (for example never throw at a target that can draw in time), which changes play style and diversity, so it is left for the orchestrator or Saad. I tried "never throw at an armed target": it did not change D1-c (the target was unarmed when thrown at) and removed the V7-1 throw, so I reverted it.
- F5La vs baseline-4 still ends won:B for baseline-4 (the seat regains its sword, 118 armed frames, and loses the duel). That is strength, not M1.

## Files changed
`agents/weapon_baseline.py`, `docs/final/MACROS.md`, `tests/test_t44c1_recovery.py` (new), this report.

## Requested next action
QA: confirm the regression test is red on c4d56d6 and green here, re-run the T44 targeted tests, and decide whether D1-c needs a separate task. Orchestrator Gate 3 for the full suite.

## Student decision required
None.
