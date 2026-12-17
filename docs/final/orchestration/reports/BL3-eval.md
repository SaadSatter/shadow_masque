---
handoff_id: HO-BL3-eval
task_id: BL3
date: 2026-12-15
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/BL3-qa.md@origin/gate/BL3-qa (and BL3-tech-lead.md@a3753e3)
reviewed_commit: 12f5c2b
source_branch: gate/BL3-eval
verdict: ACCEPT WITH NOTES (Hunter, Disarmer); Skirmisher NOT shown "very capable" (defect BL3-EVAL-1)
student_decision_required: no
---

# BL3 Gate 2 (Evaluation Specialist)

No training, no paid calls, no held-out H6/H7. Targeted runs only; harness is a scratch script (not committed), 1800-frame cap, seat-swapped.

## Checks
| Point | Result |
| --- | --- |
| Hidden information | Pass. `server/baseline_trio.py` reads only `obs` (own seat) and `legal`; no engine, seed, `GameState` or owner access. The `kind == "rival"` test is the same field `agents/macros.py` uses. `GuardWatchView.standing` is built from visible `obs["figures"]`. The client sends only an id; unlisted ids give `bad_mode` (QA drove 13 bad values on a real socket). |
| Determinism | Pass. No clock or RNG in the file; my reruns reproduced identical outcomes per (seat, seed); TL and QA same-trace tests pass. |
| Default baseline, `agents/`, `pop/`, evaluation, TR-3 pins | Pass. `git diff --name-only ddb6320..12f5c2b -- agents pop evaluation tools` is empty; `tests/test_TR3_FINAL.py` plus `tests/test_bl3_baselines.py` (minus the 3 slow comparison tests) gave 54 passed. Placing the code in `server/` to keep the pin is the right call; the cost (not in `--rival`, `play.py`, Pyodide) is disclosed. |
| Labelled fallback | The wrapper is `agents.modes` rival class, so fallbacks keep `"source": "fallback"`; the label is `Hunter (scripted)` etc. Not exercised further. |
| Reward, training, checkpoints, replay | N/A: scripted, no PPO artefacts touched. |

## Capability (seat-swapped, my own runs)
Arena (STARTS, seeds 20 to 29, both seats, 20 duels per cell), W/L/D for the new style:
| Style | vs `baseline` | vs `baseline-weapon-spk4` |
| --- | --- | --- |
| Hunter | 18/2/0 | 13/7/0 |
| Skirmisher | 8/12/0 | 8/12/0 |
| Disarmer | 19/1/0 | 13/7/0 |

Arena with three alternative placements I chose (not tuned against; seeds 31, 32, both seats, 12 duels per cell): Hunter 11/1 and 5/7; Skirmisher 8/4 and 9/3; Disarmer 10/2 and 10/1/1 (default / spk4).

Tuning scenarios (23 starts, seed 7, both seats, 46 duels per cell): Hunter 31/7/8 and 23/15/8; Skirmisher 29/13/4 and 20/21/5; Disarmer 28/15/3 and 20/20/6.

Seat B (the seat the server gives these bots), arena seeds 20 to 39, 20 duels: Hunter 18/2 and 17/3; Disarmer 18/2 and 17/3; Skirmisher 5/15 vs default and 9/11 vs spk4.

Reading:
- Hunter and Disarmer: clearly beat the default baseline and beat or hold `baseline-weapon-spk4` in the arena. On tuning scenarios against spk4 they are about even or slightly ahead (Hunter), so "very capable" is fair against the default and "competitive" against spk4.
- Skirmisher: above half on tuning scenarios against the default, but loses in the arena, worst as seat B against the default (5 of 20). Against spk4 it is at or under parity everywhere (20/21/5 tuning). "Very capable" is not demonstrated.

## Judging the QA findings
- QA-2 (Skirmisher 4-8): confirmed and larger on a fresh seed range (8-12; 5-15 as seat B). It is a real weakness, in the product-relevant seat. Because the avoidance style gives up melee against a baseline that closes in, it is a design cost, but Saad asked for "very capable". Defect, minor-to-moderate, below.
- QA-1 (four-cell standoff): confirmed as a mutual stall with the default baseline (both turn in place), not a new-bot fault alone; the default also does it. Rare in the arena starts (no draws in my 120 arena duels except one alt-placement draw). Accept as a documented limitation; it is a gap against "Hunter presses combat" but not a safety issue. The strict xfail keeps it visible.
- QA-3 and QA-4: agree with QA. QA-4 dead code (`if False and disarmed(...)`, docstring band 3 to 6 versus code 2 to 4) should be cleaned up; it also hides that the Skirmisher's flee branch was switched off, which is likely related to QA-2.

## Is the comparison inflated by tuning?
Yes, partly, and the TL says so: styles were tuned on the 23 tuning starts and the pinned test then measured on them. Evidence: Skirmisher's tuning-set result (29/13 vs default) overstates its arena result (8/12). Hunter and Disarmer hold up on arena and alternate placements, so their advantage is not only fitting, but the arena has one start and the alternatives are only 3 placements, so independence is limited. The pinned test (`>= half` against the default only) is a weak guard and does not test `baseline-weapon-spk4`. Not a protocol breach: held-out H6/H7 untouched, and these bots are not part of the PPO claim. No result here belongs in the PPO evidence.

## Defect handoff (for the Bug Fix Agent)
BL3-EVAL-1 (minor to moderate, reproduced). `baseline-skirmisher` loses more than it wins in the arena against the default baseline and `baseline-weapon-spk4`.
- Repro: arena `STARTS`, both seats, seeds 20 to 29, 1800 frames, `server.baseline_trio.make_controller("baseline-skirmisher")` against `agents.modes.make_controller("baseline")`: 8 wins, 12 losses (as seat B 2 of 10; seeds 20 to 39 as B: 5 of 20).
- Expected: roughly parity or better, as Hunter and Disarmer (18 to 19 of 20) are.
- Suspect: `SkirmisherBaseline.choose` has the retreat branch disabled (`if False and disarmed(...)`), and `SkirmisherExecutor._do_strike` backs away with STEP only 1 cell and fights when cornered. Check the retreat and the throw-then-fetch window.
- Allowed to change: `server/baseline_trio.py`, `tests/test_bl3_baselines.py`. Do not touch `agents/`, `pop/` or evaluation data. Tune only against tuning scenarios plus arena seeds 20 to 39, never H6/H7, and report arena numbers on a seed range not used for the fix.
- Acceptance: add a test (arena, both seats, at least 10 seeds, not the same seeds as the fix) asserting at least half wins against the default baseline.
Also fix BL3-QA-4 (dead code, docstring) in the same change.

## Not covered
No browser run, no Pyodide build, no PPO checks, held-out set not touched, full suite not rerun (QA ran 4836 passed on this commit).

## Verdict
ACCEPT WITH NOTES for Hunter and Disarmer. For the Skirmisher the "very capable" requirement is unmet: open BL3-EVAL-1 before the orchestrator tells Saad all three are strong. Safety, determinism and the frozen default are clean.
