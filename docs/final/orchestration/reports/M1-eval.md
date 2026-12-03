---
handoff_id: HO-M1-eval
task_id: M1
date: 2026-12-02 23:30 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/M1-ml-agent.md@ca868ef; docs/final/orchestration/backlog/ML_BACKLOG.md@ca868ef; docs/final/orchestration/tasks/M1.md@fb9a410
source_branch: gate/M1-eval
source_commit: ca868efc8e2dcabd5aad77cafd9d26adc777f5cb
reviewed_commit: ca868efc8e2dcabd5aad77cafd9d26adc777f5cb (claims checked against code at aa2c0dd)
verdict: ACCEPT WITH NOTES
scope: Gate 2 review of the read-only PPO audit; re-measurement of the cheap claims; no training, no held-out, no weights change
next_action: orchestrator takes the notes to the ML Agent for a report amendment (N1 to N5) and the Saad items forward; no code defect found
student_decision_required: no (the Saad items are in the ML report section 10, not answered here)
---

# M1: evaluation-specialist report (Gate 2)

Status: done.

## Work completed
- Read the procedure, brief, ML report and backlog, then checked each claim against `aa2c0dd` in a detached worktree in the scratchpad (my own branch `gate/M1-eval` holds only this report).
- Recomputed every run-1 figure from `tools/rl/runs/run-1/log.jsonl` and `summary.json`.
- Re-measured the single-process rollout rate (CPU and wall), independently re-ran the PPO finite-difference gradient check (my own script, not the ML agent's), re-read the encoder, and re-ran the leak tests.
- Did not train, update weights, read `evaluation/heldout/**`, touch `experiment/scroll`, ports 8000/8765 or the main checkout. Machine was heavily loaded (load average 48 to 75 during my runs).

## Paths
- `docs/final/orchestration/reports/M1-eval.md` (this file). Scratch scripts (uncommitted): rate timing and gradient check in the session scratchpad.

## Acceptance criteria -> evidence
| # | Check | Result | Evidence |
| --- | --- | --- | --- |
| 1 | Step-rate measurements and caveats | Confirmed in order of magnitude; one comparison overstated (N2) | Re-measured below |
| 2 | ML-D1 to D10 evidence | 9 of 10 confirmed as stated; ML-D6 understated (N1); ML-D5 benefit extrapolated (N2) | Below |
| 3 | PPO gradient check | Independently reproduced | Below |
| 4 | Encoder no-leak claim | Holds for what was probed | Below |
| 5 | M2 / M3 requirements | Sound; two additions (N4, N5) | Below |
| 6 | Demonstrated vs speculative labels | Honest, with the N1 and N3 exceptions | Below |

## 1. Step rate: re-measured
- Single process, random-initialised actor, vs scripted baseline, 16 episodes spread over the 16 pairs, no learning, full 3,600-frame limit, load average about 50 (loaded, so wall time is weak evidence): 516 macro steps, 9,113 frames, **6.0 s wall, 3.9 s CPU**; 85 steps/s wall, **131 steps/s CPU**, 2,322 frames/s CPU. That sits inside the ML agent's 27 to 96 steps/s wall range for one process vs baseline and does not contradict 175 steps/s for one worker on the mixed task. Measured, loaded machine, not a benchmark.
- Untrained episodes here were about 32 steps each (ML report: 40 to 85), so the rate is specific to short games.
- Run-1 arithmetic confirmed: 1,487,955 steps / 4,812.6 s = 309 steps/s (log row 1568: 4,801 s at the last update); steps per episode 50.4 in updates 1 to 100 and 70.1 in 1,400 to 1,500, exactly the "50 to 70" stated.
- N2 (overstatement). The report says its 281 steps/s at 2 workers "agrees" with run-1's 309. They are not like for like: the 281 excludes the PPO update (serial, main process), excludes the 8 greedy eval games per update (a separate `pool.map` barrier), uses a random policy with short games, and ran on a loaded machine; run-1 includes all of that on an older, cheaper one-room engine and encoder. The agreement is plausible but coincidental. The honest conclusion is the one the report also gives ("0.5 to 1.5 M plausible, not verified for the scroll line"); the word "agree" should go. The 8-worker 731 steps/s and the "2.6x more steps in 5,100 s" in ML-D5 are a rollout-only extrapolation that ignores the serial update and the two per-update barriers (16 training tasks, then 8 eval tasks, each waiting for the slowest game). Disclosed as an estimate, but the headline 2.6x is an upper bound.

## 2. Run-1 record: recomputed
Confirmed exactly: 1,568 updates, 25,088 episodes, snapshot games 12,554 (50.04 %), per-block snapshot share 0.48 to 0.53, first 8/8 eval at update 88, last-400 eval non-win updates 21.75 % (about 22 %), draws 4.6 %, losses 1.1 %, `clip_frac` 0.0095 to 0.017, value loss 0.113 (first 100) to 0.027 (last 100), final-check 120 W / 8 D / 0 L of 128. No checkpoint selection (`checkpoint_chosen_by_score` false).

Small inaccuracies (N3, minor):
- "Win rate vs baseline, training episodes: 0.89 (100-200), 0.94 to 0.98 afterwards" is wrong for updates 200 to 600: block means are 0.894, 0.914, 0.917, 0.915. It reaches 0.94 only from about update 600. The later statement "about 0.9 within 150 to 200 updates, about 0.95 at the end" is right.
- "Entropy ... 0.10 at the end": last update 0.104, but the mean of the last 20 updates is 0.133 and the last 100-update block 0.137. Say "about 0.10 to 0.14".
- ML-D2's per-block snapshot terminal estimates are arithmetic on aggregates and the ML agent says so. My recomputation gives +0.11 for updates 100-200 (the -0.15 and +0.05 listed do not map clearly to blocks). The conclusion (near zero, within about 0.15) holds; the list is not reproducible as written.

## 3. Finding the report misses: the shipped-form (greedy) curve diverged from the training curve for 300 updates (N1)
The shipped policy is argmax (`agents/rl/policy.py` lines 75 to 80); the trainer's eval is greedy on pairs 0 and 1 only; the training win rate is the sampled policy on all 16 pairs. In the log these disagree strongly:

| updates | greedy eval W / D / L (8 games per update, pairs 0 and 1) | sampled train win rate vs baseline |
| --- | --- | --- |
| 0-100 | 86 / 210 / 504 | 0.58 |
| 100-200 | 366 / 404 / 30 | 0.89 |
| **200-300** | **84 / 716 / 0** | **0.89** |
| 300-400 | 502 / 298 / 0 | 0.91 |
| 400-600 | 1,094 / 396 / 110 | 0.92 |

Greedy win rate went 8/8 at update 88 (mean 1.0 over updates about 120 to 140), then fell to about 0 to 10 % for updates about 180 to 260, with 90 % of games time-up draws, while the sampled training rate stayed near 0.89. The report cites only "draws about 4.6 % over the last 400 updates" and "8 draws in 128" under ML-D6, and uses the train rate for "the baseline signal saturates early" (section 5). Consequences:
- ML-D6 (stalemates) is stronger than stated: the argmax policy stalled in most eval games for about 100 updates mid-run, and draws were 30 to 50 % through update 400. This is demonstrated by the log, it is the shipping-relevant form, and it supports prioritising per-opponent and greedy-versus-sampled logging in M3.
- The "8/8 at update 88" fact, quoted alone, is misleading: eight fixed-seed games on two pairs are close to all-or-nothing. Do not read any single eval number as strength.
- The report's reading that the early plateau means "the signal saturates" is about the sampled policy only. Whether the deterministic policy that ships was good at the same point is a different statement, and was not.

## 4. ML-D1 to ML-D10
- ML-D1 confirmed by me: `TRAIN_STARTS` 16, `TRAIN_COMBOS` 96, first 8 combos are pair 0 and pair 1 only (seats and order), eval seed `900_000 + k // 96 = 900000`; eval draws no training randomness.
- ML-D2, D3 confirmed (task-building rng order `rng.random()` only when a pool exists, then `rng.integers`; CLI has no mix flags).
- ML-D4: shaper takes `view.snapshot()` once per decision frame for two integers (code read). The 15 % and 38 % come from a loaded cProfile run I did not repeat; labelled indicative by the ML agent. Note that `plan_path` lives in `agents/macros.py` shared with the baseline (correctly flagged).
- ML-D5: see N2. Digest across worker counts not re-run by me (needs a pool run on a loaded machine); the design (per-task seeds, ordered `pool.map`, serial update) supports it by reading.
- ML-D6: see N1 (understated).
- ML-D7, D8 confirmed by reading `agents/macros.py` and `policy.nearest_target`. ML-D9: numbers confirmed (about 1,000 steps/update, 4 epochs, minibatch 256, `clip_frac` about 0.01, entropy 0.98 -> 0.41 -> 0.18). Unreported in D9: gradients are clipped to a global norm of 0.5 per network per minibatch (`ppo._adam`, `max_norm`) before Adam. Adam is nearly scale-invariant so this probably matters little, but a "slow learning" argument should mention it.
- ML-D10 confirmed by reading `train.py` (summary written after `final_check`; crash inside leaves weights with no summary).
- Speculative table: labelled honestly. ML-S1 says entropy was 0.18 by update 400 while the eval "was still rising to about 700"; the eval was not monotone (section 3), so "rising" should be "recovering".

## 5. PPO gradient check: independently reproduced
My own script (fake optimiser recorder, parameters asserted unchanged), 251-64-64-9 actor and critic, batch 32 with random action masks, ratios inside the clip, 15 random coordinates per parameter tensor, central differences with step 1e-6: **maximum relative error 3.4e-07 (actor, with entropy bonus) and 3.8e-08 (critic)**. The ML report's 2.9e-10 and 1.7e-10 are smaller (probably a larger step or different sampling); both indicate a correct gradient. I also read the clipped branch (zero gradient when the ratio is out of range in the advantage direction), the entropy derivative and GAE: correct. Not verified numerically, as the ML agent also states: the clipped branch and Adam.

## 6. Encoder no-leak
`agents/rl/encoder.py` reads only `me`, `view`, `tiles`, `edges`, `figures`, `suspicion`, `swords` and the macro status; no `minutes_left`, outcome, id or seed. Figures are ordered by distance then by field values, not by id. `kind == "rival"` is a feature, but `pop/versus.py:1239` reports a disguised rival as `"guard"`, so identity is not leaked. Hearts of the other seat are not an input. No reference to `heldout` anywhere in `agents/rl` or `tools/rl`. Tests run by me: the ML agent's 7 files, **99 passed in 14.0 s**, plus `tests/test_leakage.py` and `tests/test_t28_leaks.py`, **12 passed**. Not probed by me: error text and logs as an indirect channel, and the shaping view (`on_frame`) is only reached in training (`env.play_episode`), not in the exported-policy path (code read). No leak found. Absolute position (`view_left`, `view_top`) is an input by design (#179).

## 7. M2 and M3 requirements
Sound. The default-equivalence test for M2 (planned opponents, seeds, starts and rng state for 200 updates against a fake pool, no learning) is the right proof, and the rng order warning is correct. Additions:
- N4 (M3). The eval-set change must not alter `completion.py`, which reads only `train_win_rate_vs_baseline` and `policy_errors`; if M3 changes the number or composition of eval games the existing `eval_vs_baseline_tuning` key keeps its meaning only if the old 8-game set is retained or the new key is added beside it. Log both greedy and sampled outcomes per opponent and per pair group (section 3 shows they diverge). The `final_check` plan (64 distinct combos) already covers all 16 pairs; the per-update eval does not.
- N5 (M2). Snapshots are `actor_dict` copies and played argmax; any added per-opponent log must be computed in the main process from returned episodes, not inside workers, or the digest test could pick up ordering differences.

## 8. Dec 5-6 feasibility
The ML conclusion (feasible, conditional on Saad's explicit go, M3 first, an unshared machine) is reasonable. My machine runs showed load 50 to 75 from other sessions, which supports the contention warning: a capped 5,100 s run on a shared machine reaches fewer updates and fewer steps, and the completion floor (100 updates, 50,000 steps) is far below the 0.5 to 1.5 M estimate, so a contended run could "succeed" by the floor and still be much smaller than run-1. Report the achieved steps with the result.

## Leak findings
None found. Probed: encoder field access, ordering, disguise identity (`pop/versus.py:1239`), held-out references in `tools/rl` and `agents/rl` (none), 99 + 12 targeted tests.
## Baseline fairness
Not in scope of M1 (read-only audit); not assessed. The ML report's ML-D4 notes that the baseline's path planner is 38 % of rollout time.
## Reward and training method
Terminal reward dominates shaping (+-1 against +-0.1 and +0.05); shaping reads engine state only in the training hook; PPO gradients verified; last weights exported, no checkpoint selection (`checkpoint_chosen_by_score: false`). Hyperparameters and seed recorded in `config.json`. Grad-norm clipping 0.5 not mentioned by the ML report (N3).
## Checkpoint reproducibility
Not re-run (needs a learning run). By reading: per-task seeds and ordered `pool.map` make rollouts worker-count independent; `summary.json` lacks dirty-tree and numpy version (ML-D10, confirmed).
## Train / held-out separation
Source scan: no `heldout` or H7 reference in `agents/rl`, `tools/rl`. The ML agent states it never read `evaluation/heldout/**`; I did not either.
## Evaluation validity and confounds
The per-update eval is 8 fixed-seed greedy games on 2 of 16 pairs: high variance, blind to ledge starts, and not equal to training win rate (section 3). Confounds to carry forward: greedy vs sampled, ground vs ledge, baseline vs snapshot games pooled in `mean_terminal`.
## Local inference performance
Measured (not the stdlib inference path; rollout throughput only): 131 macro steps/s CPU, 2,322 frames/s CPU, one process, random policy, loaded Apple machine. Pure-Python decision latency not measured in this task.
## Replay and fallback
Not in scope; not assessed. `fallbacks` is logged per update (0 in run-1 summary: `policy_errors` 0).
## Training-run readiness
Not ready until: M3 logging lands with greedy-vs-sampled per-opponent and per-pair-group outcomes (N1, N4) and Saad gives explicit authorisation for the exact run (#183, #192). Estimated wall time about 85 minutes plus the final check (128 duels) at two workers (estimate from run-1, 4,812 s plus final check).

## Findings (QA defect format; none blocks)
- [minor] ML report section 1: "281 vs 309 agree" compares unlike measurements; reword (N2). Also bound the 2.6x in ML-D5 as an upper limit.
- [minor] ML-D6 evidence omits the mid-run greedy stalemate episode (draws 30 to 90 % of eval games for updates 100 to 400, 716 of 800 in 200 to 300); add it, and note that the argmax and sampled curves diverge (N1).
- [minor] ML report section 2 and ML-S1: the 0.94 to 0.98 range, the 0.10 final entropy and the "eval rising to 700" wording (N3).
- [minor] M3 should keep `eval_vs_baseline_tuning` meaning and add greedy and sampled per-pair-group logging (N4).
No finding in `tools/rl/ppo.py`, the encoder, or the opponent-sampling code.

## Known limitations
- Wall-time measurements on a machine at load 48 to 75; one process only; I did not re-run the pooled worker-count digest, the profile or the gradient check on the ML agent's exact inputs.
- Replay, fallback behaviour, baseline fairness and checkpoint reproducibility were not exercised (out of scope for a read-only audit, no training allowed).

## Unresolved findings
N1 to N4 above (all minor, documentation and M3 scope). None blocks M2, M3 or the Dec 5-6 plan.

## Requested next action
Orchestrator: have the ML Agent amend the M1 report (N1 to N3, one short commit) and add N4 to the M3 brief; keep Saad's items from ML report section 10.

## Student decision required
No.
