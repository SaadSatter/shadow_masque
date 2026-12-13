# T28-prep: retraining preparation, no training (decisions #164–#172)

Handoff id: HO-T28-prep-orchestrator.
Step A (evaluation-specialist): start distribution. Step B (tech-lead): step-0 rule commit and final proposal. Step C (evaluation-specialist): review. Then Gate 3 and presentation to Saad. **No training, no H7 run, no paid calls (#172).**
Base: `task/T28-fix4-prop` at 0e63b4a (proposal), review `reports/T28-fix4-prop-eval.md`@263ed10.

## Step A — evaluation-specialist (branch `eval/T28-prep-dist` from 263ed10)

Propose the training and tuning start distribution covering ground-floor and valid upper-ledge starts (#169): candidate sets, weights, reachability check (map-only connectivity from each start), and proof of strict separation from H6 and the H7 candidate pool (disjoint cells and configurations). Write `docs/final/orchestration/proposals/T28-start-distribution.md`; counts from read-only scripts. Do not generate or seal H7.

## Step B — tech-lead (branch `task/T28-prep` from Step A's report commit)

1. The five step-0 corrections from 263ed10: one-room guard spans; name `evaluation.spec._floor_ok`; criterion 3 wording (draws treatment, drop or define "both seat orders", baseline mirror after the seal in the same CLI call); H7 vs validation batch (b) generation order; encoder test that `view` is read only from `obs["view"]` (write it, failing first if the encoder change exists; otherwise specify it).
2. Apply #164–#168: scratch only; 9/5 separations; tie-break 2 kept for completeness; 50/50 mix; D1 uses the 4-column/1-row figure-sight predicate (implement in the scenario evaluator with a failing test if needed).
3. Wire Step A's distribution into the training/tuning start config (code change allowed, no training run).
4. Consistency check: training, tuning and held-out protocols match the final gameplay rules (#152–#163, #170 trap key does not change RIG rules).
5. State plainly that H7 measures generalisation to unseen starting configurations on a known, fixed map (not to new maps).
6. Final section for Saad: exact training command, compute budget (steps, wall-clock cap, $0 API), acceptance criteria, rollback conditions (shipped rival on `main` untouched; new weights only on the experiment line).

## Step C — evaluation-specialist

Review Step B; verdict READY FOR SAAD / NOT READY.

## Step B dispatch note (2026-11-30)

Step A done: `proposals/T28-start-distribution.md` and `reports/T28-prep-dist-eval.md` at 2029fff on `eval/T28-prep-dist`. Saad approved its defaults (#174–#176). Branch `task/T28-prep` from 2029fff. In addition to the Step B list: add the 12 new cells to the H7 rule inputs; wire `evaluation/t28prepdist/train_distribution.json` into the trainer start list; author the eight ledge tuning scenarios; the real-engine test loading every training pair (proposal §6) and the other failing-first tests of §6. Code changes allowed; **no training run**, no H7/validation start generation or seal.

## Step C dispatch note (2026-11-30)

Review `task/T28-prep` at f4359c5 (code b6063ac). Branch `gate/T28-prep-eval` from f4359c5. Read `reports/T28-prep-tech-lead.md`@f4359c5. Points: encoder diff not applied (needs Saad, CQ-1) and the `view` guard test; D1 split (`DisguiseMonitor` old reading vs `make_monitor` sight reading); `COMBOS` vs `TRAIN_COMBOS` and the two smoke tests that monkeypatch `COMBOS`; `final_eval_seeds` 4 → 2; ledge-scenario deviations; H7 pool 62 cells / 19 pairs; #170 consistency: merge `task/T28-prep` with `experiment/scroll` b9f96a0 in a scratch worktree (do not push the merge) and report conflicts and the suite result. Verdict READY FOR SAAD / NOT READY for the final package `proposals/T28-prep-final.md`. No training, H7 generation, H6 or paid calls.
