# TR-1: first improved training run, specification draft

Status: DRAFT for the evaluation-specialist, Gate 3 and Saad. **Training is not authorised** (#197, #203, #204). Nothing here was run as training: no optimiser step, no H7, no `--live`.
Documented code: `ml/TR-1` = dfdfa23 (`experiment/scroll`) + `origin/gate/M4-FA-c2-qa`@e09a88b + `origin/gate/M5-eval`@53f83f6, merged locally (merge c1f7389). The run commit is the orchestrator's final integrated commit and **replaces** this one (section 6). M4-FA does not touch `tools/rl/train.py`; seeded sampling is experimental and is not used by training.
Every item carries its source. `[P]` = proposal for Saad (new); `[A]` = already approved or sealed; `[M]` = measured here.

## 1. Exact command

From the repository root, on the frozen run commit, clean tree:

```
uv run --frozen --extra play --extra train python -m tools.rl.train \
  --out tools/rl/logs/scroll-run-2 --seed 0 --seconds 5100 --workers 2 \
  --opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50 \
  --broad-eval-every 25 --broad-eval-seeds 1
```

| Item | Value | Source |
| --- | --- | --- |
| Opponent mix | baseline-4 25 / disguise 15 / weapon 10 / earlier-policy self-play 50 | #204 (Saad), M5 |
| Substitution | a drawn `snapshot` with an empty pool is played by baseline-4; weights never renormalised | #204, `NO_SNAPSHOT_RULE` in `tools/rl/train.py` |
| Broad greedy eval | every 25 updates, 1 fixed dev seed (901000) | #202, #203 (M3-F) |
| Workers | 2 | #197 |
| Seed | 0 | [A] #183 (Saad: seed 0); confirmed by the evaluation specialist (`reports/TR-1-eval.md@7fda35f`) |
| Runtime cap | 5,100 s (`total_seconds`), a ceiling not a target; checked between updates, so one update plus the final check may overshoot | #183, `tools/rl/completion.py` `WALL_CAP_SECONDS` |
| Output directory | `tools/rl/logs/scroll-run-2` | [P] the only new item in this row: the folder name. **`tools/rl/logs/` is not in `.gitignore` (checked with `git check-ignore`), so the output must stay uncommitted** (ml-agent rule) |
| Not set | `--no-shaping`, `--no-diagnostics` | defaults; the parser has no max-iters flag, so the cap is the stop |

**Settings at sealed defaults** (from `TrainConfig` in `tools/rl/train.py`; the `config.json` of a zero-update call confirmed them):

| Setting | Default |
| --- | --- |
| episodes_per_iter | 16 |
| max_frames | None (full duels, 3,600-frame limit) |
| hidden | (64, 64); 251 features, 9 macro slots |
| gamma / lam | 0.995 / 0.95 |
| lr / clip / epochs / minibatch | 5e-4 / 0.2 / 4 / 256 |
| vf / ent | 0.5 / 0.01 |
| snapshot_every / snapshot_pool | 5 / 6 (`snapshot_prob` 0.5 is unused when a mix is given) |
| eval_episodes (per-update greedy vs baseline-4, dev seed 900000) | 8 |
| final_eval_seeds (pure-Python final check, 128 duels) | 2 |
| shaping | on, approved reward values unchanged |
| fail_on_policy_error | True (#47: stop on the first policy or encoder error) |
| diagnostics | True (logging only, no RNG, no reward) |
| RNG streams | main `default_rng(seed)`; mix stream `default_rng(seed ^ 0x4D325F4D4958)` |
| Eval inference | greedy (#204: greedy is default; seeded sampling is experimental and not wired into training) |

No reward, hyperparameter, evaluation-set or CQ-1 change is proposed (#197).

## 2. Throughput and runtime [M]

Conditions: this machine (10 logical CPUs, macOS), load average 3.6 to 8 during the runs (other agents active, not quiet), `uv run --frozen --all-extras`, tree c1f7389, 2 forked workers, **untrained random-init learner (seed 0, never updated)**, one snapshot in the pool (the post-update-5 regime), the approved mix, full-length games, diagnostics on. The harness called `tools.rl.train._plan` and `_run` as `train()` does and **never called `ppo.update`**. It is a scratch script (not committed); one invocation of 6 updates plus one broad pass, plus one `max_iters=0` trainer call.

| Quantity | Measured |
| --- | --- |
| 16 training episodes, 2 workers | 0.49 to 1.04 s, mean 0.78 s (mean 740 macro steps per update) |
| 8 greedy eval episodes vs baseline-4, 2 workers | 0.21 to 0.23 s, mean 0.22 s |
| Rollout + eval per update | about 1.0 s |
| One broad pass (64 greedy duels, 1 seed, 2 workers) | 2.85 s (mean 705 frames per duel); 0.11 s per update amortised over 25 |
| `train()` with `max_iters=0` (export + 128-duel pure-Python final check) | 9.5 s wall in total |
| `ppo.update` (optimiser) | **not measured** (forbidden here) |

An untrained learner plays short games (mean 705 frames of up to 3,600). A trained learner plays longer ones, so about 1.0 s is a **lower bound**, not a forecast. Reference points from other configurations:

| Reference | s/update | Source |
| --- | --- | --- |
| Run 1 (trained, optimiser included, old encoder, 8 eval episodes, no broad pass, Saad's Mac) | 3.06 (1,568 updates in 4,801 s; 949 macro steps per update) | `tools/rl/runs/run-1/log.jsonl`, recomputed |
| M3 estimate for this line | about 7 (about 700 updates in 85 min), **estimated** | `reports/M3-F-eval.md` |
| Broad-pass overhead on a trained policy | 3 to 10 % fewer updates in the cap, estimated; up to 20 to 40 s CPU per pass if many combos stall | `reports/M3-F-eval.md` (not re-measured) |

**Updates achievable within the 5,100 s cap** (`5100 / s-per-update`, before the broad-pass overhead and the final check):

| Per-update cost | Updates | Basis |
| --- | --- | --- |
| 1.0 s | about 5,000 without the broad pass; **about 4,600 with it** (1.11 s per update: 0.78 + 0.22 + 0.11) | an upper bound on updates (lower bound on cost, untrained rollouts only); do not quote it as an expectation |
| 3.06 s | about 1,670 (about 1,500 to 1,620 after broad overhead) | run 1 rate |
| 7 s | about 730 (about 660 to 710 after broad overhead) | M3 estimate |

Every case clears the floor of 100 updates. Revision r1 (`TR-1-eval.md@7fda35f`): the 1.0 s row is an upper bound on the updates, about 4,600 once the broad pass is included.

**Where the cap is checked.** `total_seconds` is tested only at the top of the loop, between updates (`time.time() - t0 >= cfg.total_seconds`). The broad pass runs inside an update, so it can overshoot by one pass (2.85 s untrained; the M3 estimate for a trained policy that stalls many combos is 20 to 40 s CPU, so roughly 10 to 20 s wall on 2 workers, estimated). The 128-duel final check runs after the loop and is outside the cap entirely (9.5 s total with export, untrained; longer for a trained policy, unmeasured). Run 1 overshot its 4,800 s cap by 12.6 s (4,812.6 s). Margin to the 5,400 s course cap (90 minutes) is 300 s on paper: one last update (3 to 7 s), one broad pass (up to roughly 40 s) and the final check (about 10 s untrained, unmeasured trained, 128 full duels) leave an expected total of roughly 5,130 to 5,200 s. **Recommendation [P]:** keep 5,100 s. It is the approved #183 value, the expected overshoot is well inside the 300 s margin, and lowering it buys nothing but fewer updates. If Saad wants the final check's unmeasured cost covered with certainty, 5,000 s would leave 400 s; this is his call and changes an approved number, so it is not made here. Record `wall_seconds` from `summary.json` against 5,400 s. A real figure comes from the run's own `elapsed_s`. The self-play share is unavailable only for the first 5 updates (`snapshot_every` 5). A better throughput basis needs a short run with optimiser steps, which this task may not do.

## 3. Training floor and development validation criteria

Approved and unchanged ([A], #183; `tools/rl/completion.py`; `T28-prep-final.md` 5.1; check with `python -m tools.rl.completion tools/rl/logs/scroll-run-2`):

- Integrity: stop reason `time_cap` or `max_iters`; `policy_errors` 0 in every update and the summary; weights exported (not `weights.failed.json`); pure-Python final check not failed; every logged number finite.
- Floor: at least 100 updates, at least 50,000 macro decisions, and a learning signal (mean `train_win_rate_vs_baseline` over the last 20 updates greater than over the first 20).
- A crash, policy error, failed final check or missed floor is a result, not a retry; a second run needs a new decision.

**Final-check comparability (r1).** The 128-duel final check of this run is not comparable with run 1's 120 of 128. Run 1 used 4 seeds over the 32 midterm-era combos; the current code uses `final_eval_seeds` 2 over those 32 combos plus the distinct combos of the ledge pairs (`final_check` in `tools/rl/train.py`). Do not compare the counts; comparison with the sealed policy goes through proposal 2 below under identical E1 conditions. The ledge pairs: checked in code, they are `TRAIN_STARTS` entries beyond `TUNING_STARTS`, loaded from `evaluation/t28prepdist/train_distribution.json` (rule `tr|`, T28-prep). They are **training starts** (the learner is trained on them), not validation or held-out: the summary key `final_check_vs_baseline_tuning_pure_python` says "tuning" for starts the policy trained on, so the final check is a smoke check on training starts, as RL_POLICY.md already says of run 1. They are generated to be cell-disjoint from the H7 pool (`T28-start-distribution.md`, `check_separation.py`; I did not re-run it), and `tools/rl/train.py` has no reference to `evaluation/heldout/`.

Development validation (no H7): the floor, plus the M3 diagnostics already logged (`diag.greedy_eval` per update, `diag.broad_greedy_eval` per 25 updates; stalemate = `draw:time_up`, aborts separate, #202 D7) and E1-revised tables on tuning and validation scenarios (PROTOCOL-E1-revised sections 1 to 5). The 10 % divergence figure is an exploratory diagnostic, not an acceptance criterion (#204).

New, **proposals for Saad [P]**:
1. Mix-fidelity report (not a gate): requested vs played shares. At 16 episodes per update the weapon cell is 0 to 5 episodes, so read specialist numbers over windows of at least 10 updates (#204; `M5-eval.md`).
2. No-regression report (not a gate): final greedy results against baseline-4 on tuning starts compared with the sealed run-1 policy `aa2c0dd` under the same E1 conditions. No win-rate threshold is proposed, because none is approved.
3. Learning-signal caveat and diagnostic series (r1). The approved criterion reads `train_win_rate_vs_baseline`, which counts only episodes against `baseline` (baseline-4). Under the approved mix and substitution rule that sample changes size and difficulty: in updates 1 to 5 the pool is empty, so about 75% of episodes are baseline-4 (25% drawn plus the 50% self-play share substituted, about 12 of 16); from update 6 about 25% (about 4 of 16), so a 20-update window has about 80 baseline-4 episodes, rows can be `None`, and the late rate is noisier. The first window is therefore a larger and probably easier sample than the last, and the floor's signal check can pass or fail for reasons other than learning. The criterion is not changed (it is approved, #183). The report must show beside it the constant-opponent greedy series (`win_rate_vs_baseline_tuning`, 8 greedy episodes per update vs baseline-4, and the broad passes) over the same first-20 and last-20 windows, **labelled diagnostic, not a criterion**.
4. Stalemate report: the `draw:time_up` share of the first and last broad greedy pass, labelled diagnostic (the 62 % figure was measured on V7, #202).

## 4. Candidate selection and checkpoint export (consistent with E1)

- Last weights are exported ([A]: `checkpoint_chosen_by_score: false`). No checkpoint is picked by training win rate, per-update eval, broad pass or anything else. Snapshots live only in the in-memory opponent pool and are not written.
- One candidate: this run's weights file, identified by its SHA-256 in `summary.json`. If the final check fails, `weights.failed.json` is not a candidate (#50).
- H7 is not consulted in training, validation or selection. It is reserved for one final frozen candidate, one claim (#198, #202 D6; `PROTOCOL-E1-revised.md` section 6; no second claim authorised). Greedy argmax is the primary and only H7 mode. Seeded sampling is a separate post-training experiment on tuning and validation only, not deployable (#202 D5, #204).
- Time-ordered evidence only: comparisons use log rows in `update` order and the broad passes at their indexes; nothing is chosen after reading a later row. The per-update eval and broad pass use fixed dev seeds (900000, 901000) on the training pairs, so they are tuning evidence, not held-out.
- Baseline-4 is the only opponent for H7 and the per-update eval (#202 D3); specialists are development and validation only.
- Output stays under `tools/rl/logs/scroll-run-2`, uncommitted. The run writes nothing to `agents/rl/weights/**`; shipping or replacing `ppo-run-1.json` is a separate decision for Saad.

## 5. Training summary contents required by #204 item 2

Current code logs most of this per update. **Gap for Gate 3:** `summary.json` does not carry these fields (its key set is pinned by a Gate 1 test); they sit in `log.jsonl` and `config.json`. Proposal [P]: a read-only reporter under `tools/rl/` (with a test) that writes `training-summary.md` next to the run, so the summary is not assembled by hand. Not built here (documents only); it needs a brief.

| #204 requirement | Where it is now | Derivation |
| --- | --- | --- |
| Requested distribution | `config.json` `opponent_mix`, `opponent_rule` | copy |
| Actual counts and frequencies | per update `opponent_mix` (played), `opponent_sampled` (drawn) | sum, divide by episodes |
| Substituted count | per update `opponent_substituted` | sum |
| First usable snapshot | `snapshot_pool_size` > 0 | first such update (expected update 6) |
| Per-opponent performance | `diag.stochastic_train.by_opponent`; the greedy eval is baseline-4 only | aggregate specialists over at least 10 updates (#204) |
| Also | floor assessment (`tools.rl.completion`), stop reason, wall seconds, policy errors, weights SHA-256, frozen commit, broad-pass series with stalemate counts | existing outputs |

## 6. Frozen-code provenance and rollback

Provenance ([P] procedure from existing mechanisms):
1. After Gate 3, the orchestrator integrates M4-FA and M5 into `experiment/scroll` and names one commit `C` as the run commit. This spec's code evidence is from local merge c1f7389; if `C` differs, the diff of `tools/rl/**` and `agents/rl/**` between c1f7389 and `C` must be empty or reviewed.
2. Before the run: **record the output of `git status --short` (it must be empty) and of `git rev-parse HEAD` in the readiness package, with the time**; after the run record `git status --short` again, which must show nothing new under `tools/rl/logs/` committed or staged (it is untracked and not ignored; it must never be added). `git status --short` empty, `git rev-parse HEAD` equals `C`, `C` recorded in the readiness package, and the full suite on `C` (one at a time, #190) passed with the real result line recorded. The trainer writes `git rev-parse HEAD` as `commit` in `summary.json` but does not detect a dirty tree, so cleanliness is checked by hand and recorded.
3. Record with the run: `config.json`, `summary.json`, `log.jsonl`, stdout, start and end time, exit code, weights SHA-256 (as `run-1.meta` did) and the exact command line.
4. No source edit between freeze and run end. The H7 claim and weights hash tie to `C` (`PROTOCOL-E1-revised.md` section 6, the `run_h7` frozen-commit check).

Rollback:
- The run writes only under `tools/rl/logs/scroll-run-2`; rolling it back is moving or deleting that folder.
- The sealed fallback stays: `aa2c0dd` and the original H7 artifact (#198, #202); `agents/rl/weights/ppo-run-1.json` is untouched.
- The new candidate replaces nothing until Saad decides. A failed integrity check or missed floor is reported as it is, the sealed policy stays, and a second run needs a new decision (#183).
- To abort mid-run, interrupt the process; an interrupted run exports no weights (the export is after the loop) and nothing else changes.

## Open items for Saad (not answered here)

1. The folder name `scroll-run-2` [P] (seed 0 is already approved, #183).
2. Whether 5,100 s still stands with the broad pass on (about 3 to 10 % fewer updates), or a different cap.
3. The three reporting proposals in section 3 and the reporter script in section 5.
4. Whether a short timing run that includes optimiser steps is wanted (needs his approval; not done).
