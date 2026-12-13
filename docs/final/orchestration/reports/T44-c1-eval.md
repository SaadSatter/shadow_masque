---
handoff_id: HO-T44-c1-evaluation-specialist
task_id: T44-c1
date: 2026-12-03 (ET)
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/T44-c1-qa.md@89b43cb ; docs/final/orchestration/reports/T44-c1-bug-fix.md@3c2d7c2 ; docs/final/orchestration/reports/T44-eval.md@c4d56d6
source_branch: gate/T44-c1-eval
source_commit: the commit that adds this file (branch tip)
reviewed_commit: 89b43cb
base_commit: 89b43cb
verdict: ACCEPT WITH NOTES
scope: Gate 2 re-check of baseline-weapon after the T44-c1 corrective cycle (diversity, fairness, hidden information). Dev starts only.
student_decision_required: no
---

# T44-c1: evaluation-specialist report (Gate 2 re-check)

No engine, baseline or test edit. No `evaluation/heldout/**` (not read), no H7, no training, no paid call, no full suite (#190). Same harness as T44 (`docs/final/evaluation/t44/div.py`, unchanged), re-run at 89b43cb: 282 runs, seed 0, 94 conditions per controller (about 108 s). Raw rows `rows_c1.json`, analysis `an_c1.txt`, old-vs-new `cmp_c1.py` and `cmp_c1.txt`, all in `docs/final/evaluation/t44/`.

## Figures, old (c4d56d6) next to new (89b43cb)
| measure | old | new |
| --- | --- | --- |
| weapon vs baseline-4 traces that differ (of 94) | 20 (10 + 10) | 17 (8 vs stand-in + 9 vs baseline-4) |
| weapon vs disguise | 38 | 35 (19 + 16) |
| disguise vs baseline-4 (not changed) | 20 | 20 |
| independent divergent situations (mirror starts merged) | about 13 | 11 (D1-b, D1-c, B2-a, B2-c, F5-a, F5La, F5Lb, V7-1, V7-4, V7-5, V7-6) |
| throw runs | 20 | 17 |
| stuck throw runs (armed 5 frames, never re-armed) | 5 of 20 | 0 of 17 |
| throw runs armed under 60 frames | 9 | 4 |
| armed frames vs baseline-4 (opponent baseline-4), weapon | 47,493 (baseline-4 59,304, -20%) | 52,552 (-11%) |
| armed frames vs stand-in, weapon | 5,888 (baseline-4 6,350) | 6,094 |
| sweeps vs baseline-4 / stand-in (weapon) | 2,248 / 286 | 1,852 / 20 |

Divergence is still exactly the throw runs (17 of 17 divergent rows have THROW > 0; the 3 refused throws, F5-c, F5La vs stand-in and V7-7, dropped out of the count). The weapon seat is still as distinct from baseline-4 as disguise is (17 against 20 of 94, from 20 against 20), and different from disguise in 35 places. Diversity is slightly thinner in count, healthier in quality: 0 runs end disarmed for good. Armed time is still below baseline-4 (-11% against baseline-4), as expected for a seat that throws its sword.

All 188 baseline-4 and disguise rows are byte-identical (trace and final-state hash) to the T44 run. Only 7 weapon rows changed (all in the five stuck starts plus F5Lb and V7-6), which matches QA's 12 of 312 on a wider set.

## The 7 changed rows
| run | armed | throw | sweeps | outcome (seat hearts, rival hearts) |
| --- | --- | --- | --- | --- |
| F5-c A vs stand-in | 5 to 52 | 1 to 0 | 43 to 0 | draw (3,2) to won:A (3,0) |
| F5La A vs stand-in | 5 to 157 | 1 to 0 | 227 to 2 | draw (3,3) to won:A (3,0) |
| F5La A vs baseline-4 | 5 to 118 | 1 | 72 to 2 | won:B (0,3) to won:B (0,2): still a loss |
| F5Lb A vs baseline-4 | 241 to 1622 | 2 to 1 | 2 to 59 | won:B (0,2) to draw (3,2) |
| V7-5 A vs baseline-4 | 5 to 134 | 1 | 0 to 3 | draw (3,3) to won:A (2,0) |
| V7-6 A vs stand-in | 79 to 86 | 1 | 0 to 2 | won:A, unchanged |
| V7-7 B vs baseline-4 | 5 to 3441 | 1 to 0 | 506 to 120 | draw to draw (2,2) |

## Win/loss changes from the PATIENCE rule and the throw gate (QA did not re-score)
Four outcome changes, none a new loss: three draws became wins for the weapon seat (F5-c and F5La vs stand-in, V7-5 vs baseline-4) and one loss became a draw (F5Lb vs baseline-4). Tallies (A wins / B wins / time_up): weapon vs stand-in 21/15/11 to 23/15/9 (now equal to baseline-4's 23/15/9); weapon vs baseline-4 12/14/21 to 13/13/21 (baseline-4: 10/12/25). The V7-5 win comes from PATIENCE (kneel after 8 decisions); F5-c, F5La vs stand-in and V7-7 come from the throw gate refusing the throw. Rival hearts taken: 92 to 97 vs stand-in, 28 to 32 vs baseline-4. This is a mild strength gain from recovery, not dominance: against baseline-4 the weapon seat still draws in 21 of 47 and loses 13 (#194 holds). Seat is A in all four changes, so this is a handful of runs, not a rate; seed 0 only (seeds do not vary scripted play, see T44 arena section).

## Judgement
Diversity: met. The weapon baseline is still a distinct third opponent by the same measure as the accepted disguise baseline, and the defect that made its signature move end the match for it (M1) is repaired in all 5 reproduced cases. Not dominant.

Remaining notes (all minor, none a gate failure):
- D1-c and D1-c-B are unchanged, byte-identical in the weapon rows: throw at an unarmed baseline-4, which draws, and the seat is lost at once (armed 40, hearts 0 vs 2). Confirmed a known limit. A rule such as "never throw at a target that can draw in time" changes play style and diversity, so it is Saad's design call, not a defect for Bug Fix. Bug Fix's trial of "never throw at an armed target" did not help and was reverted; I did not re-try it.
- Residual sweep pressure: V7-7 seat B vs baseline-4 still sweeps 120 times and draws; F5Lb vs baseline-4 sweeps 59 times (up from 2, as the seat now spends its time armed and in a standoff, and draws instead of losing). Bounded, not a loop (QA bound is 150).
- Divergence remains throw-only (one behaviour). Unchanged from T44 N2.
- N1 of T44 (ARM_RANGE inert) is now documented correctly in MACROS.md per QA; I did not re-measure it (ARM_RANGE untouched).

## Fairness and hidden information (unchanged)
Leak findings: none found. `git diff c4d56d6 89b43cb -- agents pop` touches only `agents/weapon_baseline.py` (44 lines). The new `_recoverable` reads the seat's own tiles and visible figures (QA injected `_seed _other _trap_owner _game_state _rooms`: identical inputs; key spy within `OBSERVATION_KEYS`; import ban passes). `waited` is a per-seat counter reset in `reset`. Macro vocabulary, baseline-4, disguise, observation, interface and engine are byte-identical (QA test, plus the existing T44 frozen-file tests, re-run by me). The T44 disclosure stands: the scripted-only `fetch` parameter is an affordance the PPO action space cannot express, a comparison note and not a leak. Baseline fairness: same observation and macros as baseline-4; competence gap M1 closed. Seed-independence (T44 arena finding) unchanged: scripted pairs are one trial per start and seat, not per seed.

## Tests run
```
PYTHONPATH=. uv run pytest -q tests/test_t44c1_recovery.py tests/test_t44_qa.py tests/test_t44_evidence.py tests/test_t44c1_qa.py
47 passed in 33.37s
```
Targeted only; full suite not run (#190). Browser load, H7, heldout, win rate against the PPO policy, latency, training: not touched or n/a (scripted).

## Unresolved findings
D1-c / D1-c-B (design call for Saad); residual sweep pressure on V7-7 and F5Lb (minor). No defect handoff to Bug Fix.

## Requested next action
Orchestrator: Gate 3 (full suite). Record the new figures (17 of 94, 35 of 94, 0 of 17 stuck) in place of the T44 ones, and ask Saad whether a throw rule for D1-c is wanted.

Leak findings: none found.
Baseline fairness: unchanged; same observation and macros as baseline-4; M1 repaired.
Reward and training method: n/a (scripted).
Checkpoint reproducibility: n/a.
Train / held-out separation: n/a; heldout and `tools/rl/` not read or changed.
Evaluation validity and confounds: 94 dev conditions per controller, seed 0, mirror starts counted twice, scripted seeds not independent trials; stand-in opponents passive; four outcome changes are single runs.
Local inference performance: n/a (scripted).
Replay and fallback: committed evidence replays exactly (test passes); fallback path untouched; no run in 282 aborted or fell back (all outcomes `won:*` or `draw:time_up`).
Training-run readiness: n/a for this task.
