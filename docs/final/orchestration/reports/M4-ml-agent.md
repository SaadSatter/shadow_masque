---
handoff_id: HO-M4-ml-agent
task_id: M4
date: 2026-12-02 ET
from: ml-agent
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M4.md@3c958b1; reports/M1-ml-agent.md@ca868ef; backlog/ML_BACKLOG.md@ca868ef; reports/M1-eval.md@95cdc57 (N1)
source_branch: ml/M4
source_commit: ca868efc8e2dcabd5aad77cafd9d26adc777f5cb
reviewed_commit: n/a
verdict: n/a
scope: read-only investigation of the greedy (argmax) stalemate; backlog entry ML-D11; proposal M4-stalemate; dev-scenario measurement of stochastic inference with the shipped checkpoint
next_action: evaluation-specialist reviews methodology and claims; orchestrator takes the proposal to Saad
student_decision_required: yes
---

# M4: ml-agent report

Status: done. Read-only. Branch `ml/M4` from `ca868ef` (M1's commit). No change to `agents/rl/**`, `tools/rl/**` or weights; no training and no optimiser step; nothing read or run under `evaluation/heldout/**`; no H7. `source_commit` is the base because no code changed (this report's own commit is recorded by the next reader).

## Work completed
- Recomputed the run-1 greedy and sampled curves from `tools/rl/runs/run-1/log.jsonl` and added the high-priority demonstrated entry ML-D11 plus speculative ML-S10 to ML-S12 to the backlog.
- Reproduced the stalemate on the shipped weights with a read-only scratch harness (uncommitted, scratchpad): 120 W / 8 D / 0 L of 128, exactly the `summary.json` final check, so the harness matches the trainer's pure-Python path.
- Inspected one stalemate game decision by decision; measured stochastic-inference variants on the dev tuning scenarios.
- Wrote `proposals/M4-stalemate.md`.

## Paths
- `docs/final/orchestration/reports/M4-ml-agent.md` (this file)
- `docs/final/orchestration/backlog/ML_BACKLOG.md` (ML-D11, ML-S10 to ML-S12)
- `docs/final/orchestration/proposals/M4-stalemate.md`
- Scratch (uncommitted): `m4_measure.py` (variants), `m4_loop.py` (one-game inspection), and an extract of `f08c1a8` (the commit run-1 was made on) in the session scratchpad.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | High-priority demonstrated backlog entry citing log lines | Yes | ML-D11; section 1 |
| 2 | Explanations labelled demonstrated or hypothesis, with evidence | Yes | Section 2 |
| 3 | Proposal comparing improvements, including stochastic inference without retraining | Yes | `proposals/M4-stalemate.md`; section 3 |
| 4 | Dev scenarios, existing checkpoint, read-only; never H7 | Yes | Section 3 |
| 5 | No code or weights change, no training | Yes | Header; `git status` showed only docs |

## 1. The record (recomputed from `tools/rl/runs/run-1/log.jsonl`, 1568 rows)
Sums over the 8 greedy eval games per update, and the mean sampled baseline win rate (`train_win_rate_vs_baseline`):

| updates | greedy eval W / D / L | sampled win rate | mean entropy | train steps per update |
| --- | --- | --- | --- | --- |
| 100-200 | 366 / 404 / 30 | 0.890 | 0.41 | 562 (100-150), 798 (150-200) |
| 200-300 | **84 / 716 / 0** | **0.894** | 0.26 | 784 (200-250), 861 (250-300) |
| 300-400 | 502 / 298 / 0 | 0.914 | 0.18 | n/a |

In every fourth update from 157 to 289 the eval is `wins 0, draws 8` except updates 169 (4 W / 4 D), 241 (2 / 6) and 261 (4 / 4); it is `wins 8, draws 0` at 293 and 297 and at 105 to 149. Draws are 368 of 400 eval games in updates 150-200, 388 of 400 in 200-250, 328 of 400 in 250-300, 130 of 400 in 300-350. Because the eval is the same 8 scenarios, seed 900000, deterministic baseline, argmax policy, each update is one deterministic roll of the same scenarios; "716 draws" is the same few scenarios stalling together, not 716 independent games (ML-D1 describes the set).

## 2. Explanations: demonstrated versus hypothesis

### 2.1 Greedy action-selection loop. DEMONSTRATED (final checkpoint); HYPOTHESIS (the mid-run checkpoint)
Shipped weights, run-1 conditions (engine and encoder of `f08c1a8`), baseline opponent, 32 tuning combos x 4 seeds (seeds 10000 to 10003): **120 W / 8 D / 0 L, identical to `summary.json`**. All 8 draws are two combos: pair 2 (starts `(1,2,8,-1)` and `(4,2,4,+1)`), learner starting second, both seats, 4 seeds each. Inspection of one such game (seed 10000, learner A starting second): `draw:time_up`, 3,600 frames, 173 macro decisions, **39 distinct encoder feature vectors in 173 decisions; the last four decisions repeat the same four feature hashes** (`ae6ae348, 6863a40a, 75f15694, 3b68aaa8`); macros `BLEND` 138, `STRIKE` 26, `SEARCH` 4, `WAIT` 3, `FOLLOW` 2; the learner is in cells (2,5) and (2,6) for 159 of 173 decisions; no rival is in its observation in most decisions (a figure appears in 31 decisions, some of them guards). A deterministic net on a repeating input repeats its output: a cycle. Mean top-action probability: 0.87 over the decisions of draw games, 0.98 over won games. In winning games the policy is nearly deterministic in any case.
What is not demonstrated: that the mid-run stall (updates about 157 to 290) had this form. No checkpoint from then exists (only the last update was exported, no checkpoint selection). The all-or-nothing shape of the curve and the longer training games (562 to about 800 steps per update, 150-200 onward, against the same 16 episodes) are consistent with the same mechanism; they do not prove it.

### 2.2 Stochastic-training versus deployed-inference gap. DEMONSTRATED as a gap; mechanism as in 2.1
The sampled win rate stayed about 0.89 while the argmax policy drew 716 of 800 (section 1). On the final weights, sampling at T=1.0 (the training distribution) gives 373 W / 6 D / 5 L of 384 against greedy 360 / 24 / 0 (section 3). So the sampled and greedy policies differ in outcome on the same weights; the sampled training win rate is not a measurement of the policy that ships (M1-eval N1 confirmed).

### 2.3 Reward incentives (avoid defeat versus achieve victory; draw = 0). HYPOTHESIS
Evidence consistent with it: the stalling greedy policy had 0 losses in updates 200-300 and the final one 0 losses of 384 (greedy) but 24 draws; draw is 0, loss -1, win +1, shaping only +-0.1 per heart. Evidence against concluding it: the same policy wins 360 of 384 greedily; the cycle is in one scenario where the rival is out of sight, where the opponent also does not come (the baseline is not penalised); no ablation exists. I cannot separate "learned that BLEND is safe" from "no information tells it where to go".

### 2.4 Insufficient exploration. HYPOTHESIS, partly supported
Entropy fell to 0.26 (updates 200-300) and 0.10 to 0.14 at the end (M1-eval N3), `clip_frac` about 0.01. The greedy cycle sits where the policy's top probability is 0.87, i.e. exploration remained but did not break the greedy loop. No run varies the entropy coefficient.

### 2.5 Opponent diversity. HYPOTHESIS
50 % of run-1 games were against snapshots with an implied terminal near 0 (ML-D2); the stall scenario is a rival that never engages. No per-opponent log exists to test whether snapshot games reward stalling. M3 logging is the instrument.

### 2.6 Pursuit, sword and target-selection limits (ML-D7, ML-D8). Partly DEMONSTRATED (the limit exists), effect unmeasured
The macro target is the nearest non-downed figure (`policy.nearest_target`), and the rival is visible only within 4 columns on the scroll line (SIGHT 4). In the inspected stall the learner's observation held no rival for most decisions, and its macros were `BLEND` and a few `SEARCH`; there is no macro that walks to where the rival was last seen. That the missing pursuit ability causes the stall is a hypothesis; swords are not involved in this scenario (no sword macro, ML-D7).

### 2.7 Scroll-line condition. DEMONSTRATED as a caveat
The shipped weights are flagged invalid for the scroll encoder (`INVALID_FOR_ENCODER`, #156, #179). Run on the current line they behave differently: 112 W / 0 D / 16 L of 128 greedy, no stalemate at all. The run-1 stalemate therefore says nothing directly about a scroll-line checkpoint, which does not exist.

## 3. Stochastic-inference measurement (conditions)
Dev tuning scenarios only: `env.TUNING_STARTS` x `env.COMBOS` = 32 combos (8 ground pairs, both seats, both starts), seeds 10000 to 10011 (12) unless noted, the shipped weights `ppo-run-1.json` (sha `80e4a110...`), the scripted baseline, 3,600-frame limit, pure-Python path. Variants implemented in a scratch subclass of `PolicyMacro`; sampling uses `random.Random(f(episode seed))`, so each run is deterministic. Nothing from `evaluation/heldout/**` was touched. Greedy outcomes do not vary with the seed (deterministic baseline), so 12 seeds repeat 32 scenarios for greedy.

| Condition | Policy | Games | W / D / L |
| --- | --- | --- | --- |
| Run-1 (`f08c1a8`) | greedy | 384 | 360 / 24 / 0 |
| Run-1 | sample T=1.0 | 384 | 373 / 6 / 5 |
| Run-1 | sample T=0.5 | 384 | 374 / 8 / 2 |
| Run-1 | epsilon 0.1 | 384 | 362 / 22 / 0 |
| Run-1 (4 seeds) | sample T=0.25 | 128 | 121 / 7 / 0 |
| Run-1 (4 seeds) | epsilon 0.25 | 128 | 120 / 8 / 0 |
| Run-1 (4 seeds) | loop-break (4 repeats in 24, sample 3 decisions) | 128 | 120 / 8 / 0 |
| Current line (`aa2c0dd`, invalid weights, 4 seeds) | greedy | 128 | 112 / 0 / 16 |
| Current line | sample T=1.0 | 128 | 91 / 1 / 36 |
| Current line | sample T=0.5 | 128 | 90 / 0 / 38 |

Reading: with the run-1 weights on the run-1 line, sampling turns most draws into wins and adds a few losses (5 and 2 of 384, none for greedy); the net score (W + D/2) differs by 1 to 6 of 384 and rests on two scenarios, so it is not a demonstrated improvement. Epsilon-random and my one loop-breaker did not break the cycle (the loop-breaker sampled 10 % of decisions and still drew the same 8). On the current line sampling is clearly worse. Limitations: one checkpoint, ground pairs only, scripted baseline only, one parameterisation of the loop-breaker, no confidence intervals (games are not independent). The measurement shows possibility, not a recommendation.

## 4. Findings
- [major, demonstrated] The shipped argmax policy and the trained sampled policy diverge (ML-D11); the per-update eval and the training curve cannot be read as the shipped policy's strength.
- [minor] The per-update log cannot tell a time-up draw from a loss or distinguish scenarios (ML-D2; M3).
- No code defect found.

## Tests run
None needed: the task changes documents only (no code). The measurements above are scratch runs of the pure-Python policy path (not tests); the full suite was not run (#190; no code change).

## Known limitations
- The mid-run stalemate checkpoint does not exist, so 2.1 for that period stays a hypothesis.
- Measurements ran on a machine at load average up to 290; results are deterministic and unaffected, wall times are not reported.
- The run-1 condition was reproduced from an extract of commit `f08c1a8`; I confirmed it by the exact match 120/8/0 with `summary.json`, not by re-deriving the engine.
- The current-line numbers use weights flagged invalid for that encoder, so they show what a mismatched checkpoint does, not a scroll-line policy.

## Unresolved findings
None blocking.

## Requested next action
Evaluation Specialist: review sections 2 and 3 (what is called demonstrated, the measurement design, the reading of the numbers) at the commit of this report on `ml/M4`. Orchestrator: take `proposals/M4-stalemate.md` section 5 to Saad.

## Student decision required
Yes: whether to pursue any of options A to G in the proposal (deployed-policy change, reward or training change, contract change); recommended order is in proposal section 4. Not answered here.
