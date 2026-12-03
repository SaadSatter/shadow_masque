---
handoff_id: HO-M1-ml-agent
task_id: M1
date: 2026-12-02 23:10 ET
from: ml-agent
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M1.md@fb9a410
source_branch: ml/M1
source_commit: aa2c0dd27ab20ee68e71b4fbe05edb9af0194595
reviewed_commit: n/a
verdict: n/a
scope: read-only audit of the PPO pipeline on experiment/scroll aa2c0dd; measured rollout rate; populated ML backlog; M2/M3 needs; Dec 5-6 feasibility
next_action: evaluation-specialist reviews methodology and the claims below; orchestrator takes the Saad items to him
student_decision_required: yes
---

# M1: ml-agent report

Status: done. Read-only. Base `experiment/scroll` aa2c0dd (never modified); work on `ml/M1`. No training, no optimiser step, no `evaluation/heldout/**`, no weights touched, ports 8000/8765 and the main checkout untouched. This report records its own commit under `consumed` for the next reader; `source_commit` is the base because the task changes no code.

## Work completed
- Read `agents/rl/**`, `tools/rl/**`, `docs/final/RL_POLICY.md`, `evaluation/RESULTS-T09.md`, `proposals/T28-retrain.md`, `proposals/T28-prep-final.md`, the T07-run1, T17, T41 reports and the run-1 log (`tools/rl/runs/run-1/log.jsonl`, 1568 rows).
- Measured rollouts with a random-initialised policy (never updated), timed them, profiled them and checked worker-count determinism.
- Checked the PPO gradients against finite differences with the optimiser replaced by a recorder (no parameter changed; asserted).
- Wrote `backlog/ML_BACKLOG.md` (10 demonstrated, 9 speculative) and this report.

## Paths
- `docs/final/orchestration/reports/M1-ml-agent.md` (this file)
- `docs/final/orchestration/backlog/ML_BACKLOG.md`
- Scratch scripts (not committed, in the session scratchpad): rollout timing, pooled timing, profile, worker determinism digest, gradient check, `max_iters=0` trainer call. Their results are in the sections below with their conditions.

## Acceptance criteria -> evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Audit encoder, rewards, credit assignment, exploration, sample efficiency, opponent sampling, self-play, config, run record | Yes | Sections 2 to 6 |
| 2 | Measure the rollout step rate with no learning | Yes | Section 1 |
| 3 | `backlog/ML_BACKLOG.md`, demonstrated vs speculative, with evidence, benefit, effort, risk, validation, approval | Yes | the backlog file |
| 4 | Ranked experiment recommendations; flag what needs Saad | Yes | Sections 8, 10 |
| 5 | What M2 and M3 need | Yes | Section 7 |
| 6 | Could training start Dec 5-6 (#191) | Yes (conditional) | Section 9 |
| 7 | Read-only; no learning, no H7, no weights | Yes | Header; the only trainer call was `max_iters=0`, `final_eval_seeds=0`, output to the scratchpad (summary: `updates 0, episodes 0, stopped max_iters`) |

## 1. Rollout step rate (measured, conditions stated)

Conditions: Apple M4, 10 cores, 24 GB; **the machine was busy** (load average 10 at start, 15 to 31 during the runs: other agents and servers). Random-initialised actor (251-64-64-9), never updated, `tools.rl.env.play_episode`, 16 tuning pairs of `TRAIN_STARTS`, full 3,600-frame limit, no learning step. One "step" is one macro decision of the learner (what `log.jsonl` calls `steps`). Untrained episodes end early (about 40 to 85 steps), so this is a lower bound on per-episode cost, as `T28-retrain.md` §4 already said.

| Setup | Result |
| --- | --- |
| 1 process, vs baseline, 16 episodes, 3 repeats | 27 to 96 steps/s (first run included warm-up; 490 to 1,750 engine frames/s) |
| 1 process, vs snapshot opponent, 16 episodes, 3 repeats | 137 to 189 steps/s (2,500 to 3,500 frames/s) |
| Pool, 48 episodes in three batches of 16, 50/50 baseline/snapshot (the trainer's own task shape) | 1 worker 175, **2 workers 281**, 4 workers 498, 8 workers 731 steps/s |
| Run-1 for comparison (old encoder, one-room engine, Saad's Mac, 2 workers, includes PPO updates; evaluation games not counted as steps) | 309 steps/s (1,487,955 steps in 4,812.6 s); 3.06 s per update |

Reading:
- The brief says the rate "was never measured". Two earlier figures exist: `T28-retrain.md` §4 (about 259 steps/s, one process, random policy, 32 episodes, unloaded) and run-1's own aggregate. They agree with this measurement for two workers (281 against 309). The 0.5 to 1.5 million estimate is plausible for the sealed config, not verified for a trained scroll-line policy, whose episodes will be longer. Steps per update in run-1 grew from about 50 to about 70 per episode as it learned.
- My figures are under heavy load and are noisy (the same 16 episodes ran at 55 and 95 steps/s on two repeats). Treat "about 280 steps/s at two workers, about 730 at eight" as indicative, not as a benchmark. A clean figure needs an idle machine.
- Budget arithmetic, an **estimate not a claim**: 281 steps/s x 5,100 s is about 1.4 M rollout steps if training episodes were as short as these and no time went to evaluation games; the 8 evaluation games per update take about a third of the episode compute and add no steps, so about 1.0 M is the more realistic order at 2 workers. 0.5 to 1.5 M stands.
- Where the time goes (cProfile, 12 episodes, one process, loaded, profiler overhead inflates everything): macro executors of both seats 56 % (`plan_path` 38 %); the shaping hook's full state snapshot (deep copy and JSON hash, once per decision frame) 15 %; encoder plus numpy forward passes about 4 %. The PPO update (4 epochs over about 1,000 rows) was not timed because it needs optimiser steps; it is small by size (roughly 16 minibatch passes of a 251-64-64-9 net). The network is not the bottleneck; the simulation and the baseline's path planner are.
- Determinism across worker count: a digest of actions, rewards, frames, outcome and final state hash for 16 fixed-seed episodes was identical for 1, 2, 4 and 8 workers. Learning is untouched by worker count except through the time cap, because `pool.map` returns results in task order and the update runs in the main process. Only rollouts were tested, not a full run.
- A `train(TrainConfig(max_iters=0, final_eval_seeds=0, workers=1))` call completed (stopped `max_iters`, 0 updates, 0 episodes), writing to the scratchpad; the git tree stayed clean.

## 2. What the run record shows (run-1, one-room line)

From `tools/rl/runs/run-1/log.jsonl` (1568 updates, 25,088 episodes), in blocks of 100 updates:
- Win rate vs baseline, training episodes: 0.58 (updates 0-100), 0.89 (100-200), 0.94 to 0.98 afterwards. The 8-game greedy eval first reached 8/8 at update 88 and averaged 0.94 over the last 400 updates (about 22 % of those updates had at least one non-win; draws about 4.6 %, losses about 1.1 %).
- Entropy 0.98 -> 0.41 (100-200) -> 0.18 (300-400) -> 0.10 at the end. `clip_frac` about 0.01 throughout. Value loss falls from 0.11 to 0.03.
- Half the training games (12,554 of 25,088 = 50.0 %; `opponent_mix` snapshot share 0.48 to 0.53 in every block) were against snapshots. The shipped weights are the last update, no checkpoint selection.
- Held-out H6 (T09, old line): 13 W, 2 D, 1 L of 16, bar 14, NOT SUPPORTED; the draws are time-up stalemates (H6-1, H6-2). Those weights are invalid on the scroll line (#156).
- No scroll-line run exists, so no statement about learning on this line, this encoder or the 16-pair distribution can be made from data. Everything below about scroll is code reading.

## 3. Encoder (#179) audit

- 251 features, same 9 macro slots. Reads only the seat's own observation (T41 tests: `test_t41_encoder.py`, `test_rl_encoder.py`, `test_t28prep_encoder_view.py`: 99 targeted tests pass, see Tests run). Hidden-information rule holds as far as code reading and those tests go; no leak found.
- Figure tracks are in world rows and columns; `still` and `noreact` survive a scroll. Fine.
- Position: `me_row`, `me_col` are window-relative (nearly constant) and `view_left`, `view_top` give absolute position, so the net can memorise the fixed map (disclosed, #179).
- Gaps: `sword_dx` scaled by 9 although a figure is at most 4 columns away (T41 limitation, now ML-D7); flying swords are not an input; the "special" tile channel lumps gates, plates and exits; opponent hearts are not an input (only what the seat could see in its observation, so this is not a leak but an absence).
- Evaluation of the encoder as a cause of weakness: **unknown**. No scroll-line training exists to attribute anything to it.

## 4. Rewards and credit assignment

- Terminal +1/-1/0; shaping +-0.1 per heart, +0.05 per disguise (`env.RewardConfig`). Heart shaping reads trusted engine state in the training hook only; the policy never sees it.
- Credit goes to the last macro decision before each shaping event (`TrainPolicy.credit`, pending reward added when the next macro is chosen). Correct for a macro-level MDP; gamma 0.995 and lambda 0.95 are per macro decision (about 60 per won game, up to about 600 for a stalemate).
- Draw handling: terminal 0 and GAE bootstraps with 0 at the 3,600-frame cut-off; the encoder has no clock (by design), so a stalemate end is not predictable by the critic (ML-D6, ML-S6).
- **PPO math verified**: finite-difference check of `tools/rl/ppo.update` gradients (masked softmax, clipped surrogate with the clip inactive, entropy bonus; critic MSE): maximum relative error 2.9e-10 for the actor and 1.7e-10 for the critic. Parameters were verified unchanged (the optimiser was replaced by a recorder). The clipped branch (`clipped` mask zeroing the gradient) and Adam were read, not numerically checked. I found no defect in `ppo.py`.
- Minor: the Adam step counter `t` advances once per actor step and the critic reuses it (consistent, not a bug); advantage normalisation is per batch; no value normalisation (returns are within about +-1.5, value loss 0.03).

## 5. Exploration and sample efficiency

- Entropy coefficient fixed at 0.01, no schedule; the policy is near-deterministic by update about 400 (ML-D9, ML-S1). With about 1,000 steps and 16 minibatch passes per update and `clip_frac` about 1 %, each update changes the policy little.
- Wasted work: one third of the rollout games per update are greedy evaluation games on two start pairs (ML-D1, ML-S7); the shaping hook takes a full snapshot (ML-D4).
- Run-1's baseline win rate was about 0.9 within the first 150 to 200 updates (150k steps at update 200); the remaining 1,300 updates raised it from about 0.9 to about 0.95 on the training starts. That is evidence that the baseline signal saturates early on the old line; whether the scroll line behaves alike, and whether the ledge half of the distribution is learned, is unmeasured, and the eval cannot see it (ML-D1).

## 6. Opponent sampling and self-play

- Mix as approved: 50 % baseline, 50 % one of the last 6 snapshots once one exists (first at update 5; update 6 first uses it), snapshots every 5 updates (#167, #183). Snapshots are argmax, the learner samples.
- Implied terminal of snapshot games is about zero (ML-D2, ML-D3); so half the games give a near-zero-sum signal while the baseline games carry the learning curve. This is arithmetic from aggregates, not a per-game measurement, and it does not show that self-play is useless (it may regularise or carry shaping credit). Per-opponent logging (M3) would settle what the aggregates cannot.
- The trainer's `rng` call order matters: `use_snap = bool(pool) and rng.random() < snapshot_prob` consumes a draw only once the pool exists, then `rng.integers` only when a snapshot is used. M2 must keep exactly this order for the default.

## 7. What M2 and M3 need

**M2: configurable opponent sampling, default = sealed config.**
1. New `TrainConfig` fields (all defaulting to today's values; `config.json` records them) and CLI flags (`--snapshot-prob`, `--snapshot-pool`, `--snapshot-every`); no flag, no change.
2. Factor the per-update task planning out of `train()` into a function of `(cfg, pool, rng, episodes)` returning the task list and mix. A test then fixes a fake pool and checks that for the default config the planned opponents, seeds, starts and `rng` state equal those of the current code for, say, 200 updates, **without any learning**. This is the equivalence proof for "default = sealed".
3. If a non-default mixture needs more randomness, take it from a second `np.random.default_rng(seed ^ constant)` so the primary stream is untouched in the default path.
4. New opponent kinds (the T43 disguise baseline) cannot exist on this base; keep M2 to existing kinds (baseline, snapshot) and leave a named hook.
5. Hard rule from the brief: no non-default mix is trained without Saad's approval; M2 supplies the mechanism only.

**M3: per-opponent diagnostics.** Everything needed is already in `play_episode`'s return (`opponent`, `terminal`, `outcome`, `frames`, `actions`, `learner_seat`, `fallbacks`) plus `_combo(i)` for pair and seat. Aggregate per update, by opponent kind (baseline, snapshot) and by pair group (ground, ledge) and seat: wins, draws, losses; mean steps and frames; time-up rate; macro histogram and WAIT share; learner policy entropy at sampling; shaping credit totals. Then evaluation games on a broader set (all 16 pairs, several seeds) at a lower cadence (ML-D1). Extra keys in `log.jsonl` are safe for the existing subset test (`tests/test_rl_train.py:81`); `summary.json` keys are pinned (`test_t41_completion.py`), so do not add there. Tests: a synthetic episode list, plus a `max_iters=0` call. Never changes the training RNG stream.

## 8. Recommended experiments, ranked

All need the approvals listed; none has been run.

1. **First run on the scroll line = the sealed config unchanged (#183), plus M3 logging.** Purpose: the first measured number for this encoder and this distribution, and a reference for every later comparison. Cost about 85 minutes of two workers. Needs M3 first (small, logging only) and Saad's explicit go.
2. **Diagnostics-only changes (ML-D1, ML-D2, ML-D4 shaper, ML-D10):** no methodology change, trace-neutral, shown by the digest test. About 15 % more steps per second from the shaper change alone. Orchestrator approval suffices.
3. **Opponent-mix arm (M2):** baseline-only against 50/50 against a lower snapshot share, same seeds, same budget, judged on validation pairs only, never H7. Needs Saad (training methodology).
4. **Worker count and batch size (ML-D5, ML-D9):** same method, more rollouts per second (8 workers about 2.6x under load) or a larger batch. Needs Saad (#183 says two workers).
5. **Draw handling, entropy schedule, curriculum (ML-D6, ML-S1, ML-S4):** only after experiments 1 and 3 give per-opponent data. Needs Saad.
6. **Interface changes (ML-D7 swords, ML-D8 target choice):** proposals first; contract changes need Saad (CQ-1). Traps stay out (#191).

## 9. Could training start Dec 5-6 (#191)?

Technically feasible, conditional. What exists: the config and completion rule (#183, #186), H7 sealed (63c61cd6..., not read by me), a trainer that runs (zero-update call passes) and a measured rate consistent with the 0.5 to 1.5 M estimate. What stands in the way, none technical:
- **Saad's explicit authorisation for the exact run** (#183: "Wait for my explicit authorization"; #192: every attempt needs separate approval). Nothing in this task authorises it.
- M3 logging should land first (small, logging only, needs QA, and an evaluation-specialist pass because it touches `tools/rl`); a first run without per-opponent logs would waste its one attempt at evidence. M2 is not needed for a sealed-config run.
- **Machine contention.** The 5,100 s run needs two cores that are not shared with a full suite (#190) or other agents. Load average was 15 to 31 during these measurements; a loaded machine only lowers the step count reached at the cap, but it also makes any "steps/s" a poor guide. Reserve the window.
- The Dec 5 course-tool strict date and the other Dec 5 items (#195) compete for attention but not for the machine.
- Timeline arithmetic (estimate): M3 plus QA plus Gate 2 by Dec 4 to 5, run Dec 5 to 6 (85 min, plus final check about 128 duels), validation and QA on Dec 6 to 8, G4 on Dec 11 with H7 once for the one frozen candidate. Tight, not impossible. A failed integrity check (policy error, final check) means no second attempt without a new decision (#183).
- The wall-clock cap is a ceiling; completion is judged by `tools/rl/completion.py` (at least 100 updates, 50,000 decisions, a rising baseline win rate over the first 20 vs the last 20 updates). That floor says nothing about strength.

## 10. Items that need Saad

1. Explicit go for any training run, including the first Dec 5-6 iteration, with the exact command, seed, workers, cap and output directory (#183, #192).
2. Whether the first iteration may use more than two workers (changes the budget approved in #183; results for a fixed seed are rollout-identical across worker counts, ML-D5).
3. Any non-default opponent mix, hyperparameter, reward or draw handling (ML-D3, ML-D6, ML-D9), and whether the evaluation set may change (ML-D1, a diagnostic).
4. Any sword macro or target-choice interface change (ML-D7, ML-D8; CQ-1). Trap placement is not proposed (#191).
5. Whether M3 may be logging-only without a Gate 2, or must go through the Evaluation Specialist (this report suggests Gate 2, because it touches `tools/rl`).

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs tests/test_rl_encoder.py tests/test_rl_policy.py tests/test_t41_encoder.py tests/test_t41_completion.py tests/test_rl_fix1_starts.py tests/test_t28prep_train_starts.py tests/test_t28prep_encoder_view.py
99 passed in 3.60s
```
Targeted only, by brief and #190. The full suite was not run (a bug-fix worker is running one concurrently; the task changes no code). Tests that take optimiser steps (`test_rl_train.py` and the gate tests that call `train` with updates) were deliberately not run.

## Findings
- [minor] `tools/rl/train.py` eval block: the per-update evaluation covers pairs 0 and 1 only of 16, with one seed; the scroll-line ledge pairs are invisible in the curve (ML-D1). Reproduced by printing the first 8 `TRAIN_COMBOS`.
- [minor] `tools/rl/env.py` `_Shaper.__call__`: a full state snapshot and hash per decision frame for two integers (ML-D4); about 15 % of rollout time in the profile.
- [minor] `tools/rl/train.py` `main()`: opponent mix, pool size, cadence and batch size are not CLI-configurable (ML-D3).
- [minor, reported earlier by T17] crash in `final_check` leaves weights without a summary (ML-D10).
- No defect in `tools/rl/ppo.py` found (finite-difference check, clip inactive). No hidden-information leak found in the encoder (read and 99 targeted tests). These are "no finding" statements limited to what was checked above.

## Known limitations
- Timings are from a heavily loaded machine; a random-initialised policy; one session; not a benchmark.
- The profile used cProfile (inflates); percentages are indicative.
- The snapshot-game terminal estimate in ML-D2 is arithmetic on aggregates and assumes near-zero baseline losses.
- No scroll-line run exists; the audit of learning behaviour on this line is code reading only.
- The clipped-surrogate branch of the gradient, Adam, GAE and the self-play loop were read, not independently reproduced numerically.
- I did not read H7 or any file under `evaluation/heldout/`; the H7 hash is taken from the status text.

## Unresolved findings
None blocking. The items in the backlog are proposals, not defects, except the minors above.

## Requested next action
Evaluation Specialist: review sections 1, 2, 6, 8 and 9 (methodology and any claim) at the commit of this report on `ml/M1`. Orchestrator: take section 10 to Saad; if he approves M3 as logging-only, brief it with the M3 needs in section 7; M2 after that. Dispatch no training.

## Student decision required
Yes, section 10, items 1 to 5. Not answered here.
