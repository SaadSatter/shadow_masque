---
handoff_id: HO-GUARD-DISARM-eval
task_id: GUARD-DISARM
date: 2026-12-17
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/GUARD-DISARM-bug-fix.md@deeb1b3a; docs/final/orchestration/reports/GUARD-DISARM-qa.md@5e9f8698 (gate/GUARD-DISARM-qa); docs/final/orchestration/tasks/GUARD-DISARM-eval.md@290d65e9
source_branch: gate/GUARD-DISARM-eval
reviewed_commit: deeb1b3a (engine 899c1f7)
verdict: ACCEPT WITH NOTES
scope: Gate 2 of decision #351 (a guard never disarms a rival)
next_action: Gate 3
student_decision_required: no
---

# GUARD-DISARM: Gate 2 evaluation

Verdict: **ACCEPT WITH NOTES**. The fix removes exactly the defect: 24 guard-caused disarms in 4,000 scripted games on the old engine, 0 on the new. Those 24 games are the only 24 that change; no win/draw/loss changes anywhere. Baselines and shipped TR-3: 0 fallbacks, 0 aborts, 50 of 50 replays match. Seat-visible diff empty. No training, no held-out set, no paid call.

Pending Saad (unchanged, decision #9): B2 "low" threshold, D1 "on screen".

## 1. Baselines and shipped TR-3
Harness: `evaluation/results/GUARD-DISARM-eval/run.py` (SWEEP-FACE run.py with the counter swapped; no gameplay edit). Same design as SWEEP-FACE Gate 2: 5 controllers (default, hunter, disarmer, skirmisher from `server/baseline_trio.py`, shipped TR-3 `rival_weights/tr3-run-1.json`), all 25 ordered pairs, 8 `TUNING_STARTS` pairs, both seats, both start assignments, seeds 20000-20004: 160 games per pair, 4,000 per engine, fresh controllers. Old = 6df17609 (detached worktree, same venv), new = deeb1b3a (engine 899c1f7).

| | New 899c1f7 | Old 6df17609 |
|---|---|---|
| games | 4,000 | 4,000 |
| aborted | 0 | 0 |
| fallbacks (both seats) | 0 | 0 |
| outcomes | won:A 1982, won:B 1850, draw:time_up 168 | identical |
| replay of 50 sampled games (`replay`, final digest) | 50/50 match | 50/50 match |

Replays are a fidelity check, not new evidence. The totals equal the SWEEP-FACE Gate 2 totals (same seeds, same design).

## 2. Disarm counts
Counter wraps `Duel._contacts` and `Duel.drop_sword`: `gate_met_def_<kind>` replays the windup-disarm gate without the new clause (defender kind recorded); `drop_via_disarm` counts sword drops made by the windup-disarm effect itself.

| Measure | Old | New |
|---|---|---|
| windup-gate met, defender is a guard | 24 | 24 (gate inputs unchanged, effect now suppressed) |
| windup-gate met, defender is a rival | 0 | 0 |
| actual windup disarms (`drop_via_disarm`) | **24** (all guard-caused) | **0** |
| kick/sweep sword drops (`drop_via_swept`, R-V10/V11 25 percent roll) | 1,678 | 1,678 |

Guard-caused disarms on the old engine by focal controller (counter is per game, so a game appears under both focals): hunter 6, disarmer 12, skirmisher 6, default 0, TR-3 0. In every one the rival disarmed was a scripted baseline; the shipped TR-3 was never disarmed by a guard in this set. Rival-vs-rival windup disarms: 0 on both engines, so "should match where play is unchanged" holds, but trivially: no controller produced one on the tuning starts. The rival-vs-rival path is covered only by the unit tests (`test_rival_stance_landing_in_windup_still_disarms` and QA's 12 controls), not by this population.

## 3. Win/draw/loss per pair
Full 25-pair table with Wilson 95 percent intervals: `analysis.out`. 24 of 4,000 games have a different final hash; 3,976 are bit-identical. **0 result flips**: every pair has the same win, draw and loss counts on both engines. Pairs containing changed games (6 each of 160): hunter-v-disarmer, disarmer-v-hunter, disarmer-v-skirmisher, skirmisher-v-disarmer. For those pairs the win percentages are identical (hunter 63.7 [56,71], disarmer-v-hunter 36.2 [29,44], disarmer-v-skirmisher 50.6 [43,58], skirmisher-v-disarmer 49.4 [42,57]). A game that changes after a guard disarm no longer happens ends with the same winner. TR-3 pairs do not shift (TR-3 v default 90.6 [85,94], v hunter 69.4, v disarmer 48.8, v skirmisher 70.6, v TR-3 6.2 with 87.5 percent time-up draws). Tuning starts only; not strength claims.

## 4. One scenario through the real R-V15 timer
Script `r_v15_scenario.py` (outputs `r_v15_old.out`, `r_v15_new.out`). Rival A is drawn at mid next to an armed, mid-stance, facing guard, started in the engine; the guard's stance copy comes from `Guard.update` (REACTION_FRAMES = 6), nothing hand-set after the start except clearing the guard's leftover walk and, in the quiet run, its attack cooldown so it does not strike first. A presses STANCE_UP (or STANCE_DOWN), waits `delay` frames, then LUNGE; delays 0 to 13.

- Old engine, quiet guard: A is disarmed at delay 5 and delay 6 for both STANCE_UP and STANCE_DOWN (4 of 28 cases), at lunge frames 1 and 0; delays 0-4 and 7-13 are not.
- New engine, same inputs: A keeps its sword in all 28 cases.
- Unquiet guard (free decision logic, cooldown 0): no disarm on either engine in these arrangements (the guard acts first, so the windup contact does not arise). This is an observation of one arrangement, not a claim about all guard behaviour.

So the lunge about 5 to 6 frames after a stance change reproduces the bug through the real timer, and the fix removes it.

## 5. Hidden information
`git diff 6df17609 deeb1b3a` over `pop/observation.py`, `pop/interface.py`, `pop/seats.py`, `pop/runner.py`, `pop/versus_runner.py`, `agents/`, `server/`, `web/`, `tools/`: empty. The only `pop/` change is the 3-line hunk in `Duel._contacts`. No observation field, legal action, snapshot key or log field changed. Tests run on the clean tree: `test_guard_disarm.py test_leakage.py test_t28_leaks.py test_traps_leaks.py test_TR3_WIRE.py test_TR3_FINAL.py`: 68 passed. Seat-visible diff is empty. No leak found.

## Gate 2 headings
Leak findings: none found. Probed the diff of every seat-visible file and the leakage, trap-leak and TR-3 pin tests above.
Baseline fairness: unchanged by this task (observation and affordances untouched); all four scripted baselines completed 0 fallbacks. Note the baselines are the only controllers disarmed by guards here.
Reward and training method: not touched; no training run.
Checkpoint reproducibility: `rival_weights/tr3-run-1.json` loads through `make_tr3_rival` with `sm_playtest.TR3_SHA256` (the harness would refuse a mismatch); TR3_WIRE and TR3_FINAL pin tests pass.
Train / held-out separation: not touched; held-out set not read or run.
Evaluation validity and confounds: tuning starts only (8 pairs), 5 seeds, seat-swapped, fresh controllers; deterministic engine, so seed repeats are not independent samples and intervals are indicative. The comparison old vs new is paired (same seed, same start), so the 24 differing games are exact, not sampled. The population has no rival-vs-rival windup disarm, so the unchanged-rival-path claim rests on unit tests. The frozen TR-3-EVAL rows still describe engine 888172a (ENGINE_CHANGE_NOTE says so); this is not a re-run on the frozen protocol.
Local inference performance: not re-measured (policy and encoder unchanged). Harness wall time 150 s per 4,000 games, both engines (measured, this machine); no per-decision latency claim.
Replay and fallback: 50 of 50 replays match on both engines; 0 fallbacks, 0 aborted. The fallback path is untouched.
Training-run readiness: not applicable. The fix does not require retraining (TR-3 was never disarmed by a guard in this set); this does not speak to what a learned policy might do in guard rooms outside the tuning starts.

## Notes
- N1: the benefit is real but small in scripted play (24 of 4,000 games, no outcome change). Whether it fixes the human experience in room GKTY needs Saad's playtest: the GKTY-014 replay still ends won:B (QA note 1), so the disarm was one event among several there.
- N2: the 24 affected games involve only hunter, disarmer and skirmisher; their guard-loss rate is unchanged, so the baselines' relative standing is unchanged.
- N3: the R-V15 scenario relies on the guard's stance landing on the exact contact frame; a lunge at delay 5 or 6 is a narrow window, which matches the low count in play.
- N4: old control 6df17609 and the new commit differ in `pop/` only by the #351 hunk (`git diff` shows 1 file, 3 insertions, 3 deletions), so the comparison isolates this change.

## Files
`evaluation/results/GUARD-DISARM-eval/`: `run.py`, `analyse.py`, `analysis.out`, `new_899c1f7.json`, `old_6df17609.json`, `r_v15_scenario.py`, `r_v15_new.out`, `r_v15_old.out`.
Commands: `python run.py new_899c1f7.json 5` (run from the checkout under test; the same file on a detached worktree at 6df17609 for old), `python analyse.py new_899c1f7.json old_6df17609.json > analysis.out`.
Not run: full suite (QA ran it: 4949 passed), training, held-out set, `--live`.
