# Consolidated implementation proposal: PT-4, PT-5, PT-6, PT-7 (orchestrator, 2026-12-09)

Not approved. Requested by Saad (#247, #248, #254). Sources: reports PT-4-qa @5e40037, PT-5-qa @6938f37, PT-6-qa @0294fd1, PT-RR, PT-456-ML @89056f8, PT-456-eval @dc649e4, PT-7-TL @b5eb8e2, PT-7-RR, PT-DK-qa @6727d01, PT-7-ML @6be53c1, PT-7-eval @b658edf. All numbers are scratch approximations on engine 4568dbf, development starts only.

## Rules (decided)
| ID | Rule | Decision | Classification |
|---|---|---|---|
| PT-5 | A move crossed by a closing gate stops at the last open cell; checked every frame of runs, steps and flips (climb/push to be checked) | #249 | engine defect |
| PT-6 | Being pushed (hit or block) onto sprung spikes impales; careful step stays safe; R-C13 wording fixed ("while sprung" vs code) | #249 | rule gap |
| PT-4 | Thrown sword continues into linked rooms; flight stays filtered by sees_figure / view | #249 | rule change (R-V08) |
| PT-7a | No damage to a knocked-down body (lunge, thrown sword); no re-knockdown while down | #248, #250 | design (R-V12) |
| PT-7b | One 25% disarm roll per applied knockdown on a drawn rival (kick or sweep); guaranteed kick disarm removed | #251 | design (R-V10/R-V11, new R-V49) |
| PT-7c | Guards: N hearts, standing sword combat, same knockdown protection, non-disarmable, instant death from lethal traps/falls, pushed away from attacker, may leave post and walk back, turn and engage when hit from behind | #251, #254 | design (R-V16) |
| PT-7d | Knocked-down rival cannot disarm by queued stance change | #254 | defect |
| PT-7e | Protection window documented as 9 contact frames; counter unchanged | #254 | doc |

## Still to decide (Saad)
1. Guard hearts: 3 or 2 (#254 provisional). Win rates do not separate them; 2 gives baselines slightly more uniforms and shorter guard fights.
2. Disarm roll: keep 25%?
3. Stuck guard: a pushed guard that cannot return to post (16 TR-2 games) — behaviour unspecified; risk of a visible tell.
4. TR-2: keep as H7 candidate on the new engine, or retrain (#192). PT-7 alone takes TR-2 from 532/10/10 to ~331/43/178; PT-6 adds losses at 3 starts.
5. Re-measure TR-2 and TR-1 on the final engine before any H7 authorisation (~6 min + 20–30 min, development only).
6. Draw-criterion gap in TR-2-V (no loss penalty on problem starts).
7. Sequencing (below).

## Proposed sequencing
1. PT-DK input fix (cycle 3 in progress) → QA → Gate 3 → PR to experiment/scroll.
2. PT-5 (Bug Fix, from PT-5-qa defects) and PT-6 (Tech Lead) — engine, independent.
3. PT-4 (Tech Lead) — plus three cross-room hidden-information tests (PT-456-eval).
4. PT-7 (Tech Lead) — one task after decisions 1–3; includes PT-7d.
Each: failing tests first, RULE_SOURCE_MAP rows, QA, Gate 2 (all touch AI-visible dynamics), full suite, Gate 3, PR unmerged until Saad.
Then one consolidated re-measurement on the final engine; H7 disclosure 7 extended (PT-2, PT-4..PT-7); H7 candidate C descends from all.

## Existing tests that must change (needs Saad approval at implementation)
- tests/test_swordplay.py::test_knocked_down_cannot_act_and_a_lunge_always_hits
- tests/test_swordplay.py::test_dive_kick_disarms_and_knocks_down_without_a_heart
- Guard one-hit tests: tests/test_guards.py, tests/test_disguise.py, tests/test_t24_kneel_takes_uniform.py (exact list by the Tech Lead)
- Baseline win-rate and seeded-RNG tests around kicks/sweeps (test_gate_t05_*, test_t44_baseline_weapon, test_t44c1_qa, test_versus_baseline) — exact list by the Tech Lead
- QA's PT-4/5/6 strict xfails become passes (QA's own edits)

## New coverage
Gate crossing at every intermediate frame; push onto sprung spikes; cross-room sword flight + 3 leak tests; knockdown protection for lunge and thrown sword; no re-knockdown; roll determinism and draw order; guard hearts never in observations or traces (Guard.snapshot is vars(self)); downed disguised rival and downed guard observe identically; counter-disarm closed.

## Evaluation implications
TR-2's development evidence must be labelled pre-R-V22a and pre-PT-4..7; no claim that TR-2 passes TR-2-V on the new engine. Baseline-4 symmetry reference, determinism replay and "strongest baseline" must be recomputed. Recorded traces with kicks/sweeps on drawn rivals will not replay (extends #232).
