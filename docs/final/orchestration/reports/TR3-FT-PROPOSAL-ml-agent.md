---
handoff_id: HO-TR3-FT-PROPOSAL-ml-agent
task_id: TR3-FT-PROPOSAL
date: 2026-12-10 05:00 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-FT-PROPOSAL.md@3800f8a (main); decision #297 (DECISIONS-2026-11-28.md@3800f8a); docs/final/orchestration/reports/TR3-EVAL.md@f511ea5 (gate/TR3-EVAL, with evaluation/results/TR3-EVAL/); docs/final/orchestration/reports/TR3-FINAL-ml.md@7996dc5; run folder tools/rl/logs/tr3-run-1 (read-only, weights 7723bcee...7ab)
source_branch: ml/TR3-FT-PROPOSAL
source_commit: 7996dc5 (base; this branch adds only this report and throwaway analysis scripts)
reviewed_commit: n/a
verdict: n/a
---

# TR3-FT-PROPOSAL: ml-agent report (proposal only)

Status: done. A proposal. Nothing implemented, nothing trained, no optimiser step, no game played (every number below is read from existing logs and evaluation rows), no H7, no `evaluation/heldout/**`, no V7 starts, no `--live`, no stash. The run folder was only read. `agents/rl/weights/**` untouched. No code changed; the only additions are this report and four throwaway analysis scripts in `reports/TR3-FT-PROPOSAL-analysis/`.

## Summary for Saad (read this first)

1. **The failure is not hesitation in combat. It is that TR-3 almost never reaches the lurker.** In the greedy evaluation against `baseline-lurk-spk1`, TR-3 saw the rival in 6 of 64 games and every one of the other 58 games was a time-up draw. Of the 186 greedy time-ups, only 22 followed a sighting. In training the pattern is the same: against the lurker, 924 of 1,140 late-run games were time-ups with no sighting at all.
2. **The reward made that rational.** A draw pays 0. A fight against the lurker was close to a coin flip (sampled evaluation, after a sighting: 42 wins, 40 losses, 38 draws), so engaging had an expected value near 0 and risked hearts, while waiting had exactly 0 and no risk. TR-3 learned this in the first ~340 updates: its losses to the lurker fell from 43 to 12 percent, its SEARCH share from 10 to 2 percent, and its wins stayed at 2 to 10 percent.
3. **Fine-tune design (recommended):** warm start from `weights.json` (no critic or optimiser state was ever saved, so a full resume is impossible), a 10-update critic-only warm-up, learning rate 2e-4 (0.4 of TR-3's), the same clip, epochs and entropy, about 270 updates in 20 minutes, the lurker raised from 14 to 30 percent of games, self-play kept at 22, and a time-up draw penalty of 0.25 (a time-up costs a quarter of a loss) applied to the reward only.
4. **No edit to any existing file is needed.** I propose a new entry point `tools/rl_ft/train_tr3_ft.py` that wraps three functions of `tools.rl.train` for the duration of one run. That keeps `tools/rl/**` byte-identical, so the locked manifest `c4a0034e...` stays byte-identical too (it hashes `tools/rl/*.py`; section 3.1). The alternative (edit `train.py`, `ppo.py`, `env.py`, about 25 lines) changes the manifest hash and needs Saad to accept "same protocol, new manifest hash".
5. **Honest odds.** The run is short (about 4,000 to 5,000 episodes, of which about 1,400 against the lurker) and is a single seed. C5 needs 115 fewer time-ups than TR-3 had (186 to at most 71). It is plausible that the penalty moves the lurk cells and not enough; it is also possible that it fixes them. Training cannot tell which. The cost of trying is bounded by the schedule below, and TR-2 stays the fallback.
6. **Schedule:** about 5 hours of serial work after approval (7.5 buffered), hard cutoff for a verdict 2026-12-11 12:00 ET, a latest-approval time of 2026-12-10 14:00 ET, else TR-2 stays (section 4).

## 1. Diagnosis, with evidence

### 1.1 Reward terms and the payoff of a time-up draw

Code, `tools/rl/env.py` at 7996dc5:

| Term | Value | Where |
| --- | --- | --- |
| terminal | +1 win, -1 loss, 0 for any draw (time-up and both-died alike) | `terminal_reward`, lines 116-118; added to the last step, line 324 |
| heart dealt / taken | +0.1 / -0.1 each, read every 6 frames | `RewardConfig` line 105 onward; `_Shaper.__call__`, line 282 onward |
| disguise gained | +0.05 | same |
| knockdown, kick, throw, time | no term (knockdown reward 0, #293.4) | none |
| discount, GAE | gamma 0.995 per decision, lambda 0.95; advantages normalised per batch | `tools/rl/train.py` lines 55, 288 |

A full duel is 3,600 frames = 600 decisions (`time_limit=3600`, `EVERY=6`). Two consequences.

- **A time-up is worth exactly 0, the same as a perfectly balanced fight, and it costs nothing.** There is no term for time passing, so against an opponent that never attacks, doing nothing has zero variance and zero downside.
- **The terminal reward is faint at the start of a long game.** `0.995^600 = 0.05`: a win at the last decision is worth 0.05 to the first decision of the game, while a heart is worth 0.1 immediately. Over a long stalemate the hearts term, not the result, is what a decision a few hundred steps before the end can "feel". The effective horizon is about 200 decisions (1,200 frames).

Measured against the lurker (`baseline-lurk-spk1`, TR-3 sampled evaluation, 640 games, `tr3_final.jsonl`):

| Result of a game | Games | Share | Hearts lost / opponent hearts lost per game |
| --- | --- | --- | --- |
| rival sighted, then win / loss / draw | 42 / 40 / 38 (of 120 sighted) | 35 / 33 / 32 percent of sighted | 0.24 / 0.33 over all games (net shaping +0.009) |
| never sighted: draw / loss / win | 504 / 16 / 0 (of 520) | 97 percent draws | about 0 |

Expected return of engaging is `p - q + shaping - 0*draws = 0.35 - 0.33 + 0.009 = about +0.03`; waiting is `0.00`. With variance and a cost in hearts, there is nothing to learn from toward searching. The same data for TR-2 (which does find the lurker): sighted in 422 of 640 sampled games, 193 wins, 199 losses (`tr2_control_rc4.jsonl`), the same parity, and a loss rate of about 57 percent in all sampled lurk games (367 of 640 on the historical lurker). TR-3 is therefore not worse at fighting the lurker than TR-2; it simply no longer starts the fight. Its reward for doing so is no better than before, and its reward for staying home improved (a draw instead of a loss).

### 1.2 Pursuit, navigation, observation limits, hesitation: what the data separates

Greedy evaluation (704 games; 64 per cell), `tr3_final.jsonl`:

| Cell | Games | W / L / D | Rival ever sighted | Time-ups | Time-ups after a sighting |
| --- | --- | --- | --- | --- | --- |
| lurk-spk1 | 64 | 3 / 1 / 60 | 6 | 60 | 2 |
| lurk (historical) | 64 | 9 / 1 / 54 | 6 | 54 | 2 |
| all 11 cells | 704 | 457 / 61 / 186 | 22 of 186 time-ups | 186 | 22 |

(TR-2 control, same cells: 20 of 64 and 18 of 64 lurk wins, 46 and 44 sighted in 64, 10 time-ups each.) Time-ups are symmetrical by start pair: for nearly every one of the 16 start pairs both seats draw (the draw is a property of the start geometry and the passive policy, not of a seat). Sampled arm, all cells: 152 of 1,524 time-ups follow a sighting (TR-2: 160 of 235).

| Candidate cause | Evidence | Reading |
| --- | --- | --- |
| Pursuit / hesitation after contact | sighted-then-time-up: 22 of 186 greedy, 152 of 1,524 sampled; late training lurk games 79 of 1,140 | minor. Not the main cause. |
| Failing to make first contact (navigation / search) | 58 of 64 greedy lurk-spk1 games never sighted; late training lurk games 924 of 1,140 time-ups with no sighting; rival in view for 5 percent of decisions | main cause |
| Observation limits | the lurker is in another room or out of view (the learner sees only the current room and the figures in view); only searching or climbing changes that. The policy has no unobserved information it could use; the lack of a sighting is a decision outcome, not an encoder fault. The TR-3 encoder and observation are unchanged from TR-2, which does find the lurker 46 of 64 times | contributing, not a defect to fix here (no observation changes are allowed) |
| Reward | section 1.1: draw 0, fight about +0.03, any approach exposes hearts | root cause of the choice |
| Learned abandonment of search | lurk blocks below | the mechanism |

Training curve against the lurker (stochastic training games, blocks of 172 updates, `log.jsonl` `by_opponent`, `a6.py`):

| Updates | Games | Win | Draw | Loss | No-sight time-ups | Time-up after sight | SEARCH share | CLIMB share | BLEND share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1-172 | 414 | .02 | .54 | .43 | 195 | 30 | .10 | .36 | .29 |
| 173-344 | 363 | .01 | .88 | .12 | 267 | 51 | .02 | .28 | .44 |
| 345-516 | 378 | .03 | .92 | .05 | 317 | 32 | .01 | .15 | .41 |
| 689-860 | 375 | .10 | .81 | .09 | 271 | 33 | .03 | .10 | .51 |
| 1033-1204 | 386 | .08 | .84 | .09 | 312 | 12 | .03 | .13 | .59 |
| 1549-1720 | 393 | .05 | .88 | .08 | 308 | 36 | .02 | .10 | .80 |

Reading: the "plateau" the Evaluation Specialist saw is not a plateau of slow improvement; the policy settled within 340 updates on a stable local optimum. While losses were 43 percent, searching was punished; the policy cut losses by stopping the search (SEARCH 10 to 2 percent, CLIMB 36 to 10, BLEND, a patrol macro, up from 29 to 80 percent) and never again met the lurker enough to discover that a fight is roughly even. Win rate against the lurker stayed 1 to 10 percent for 1,380 updates. Entropy fell to 0.14 (1.54 at update 1), so the policy rarely samples a rediscovery. Against active opponents the same passivity is harmless, even good: they come to the learner (win rate 0.71 to 0.96, loss 3 to 11 percent), and the snapshot opponent mirrors it (74 percent draws, 1,265 of 2,086 late games a no-sight time-up).

### 1.3 Low kick effectiveness (brief)

TR-3's own KICK: 101 attempts in 7,744 games, 0 knockdowns (3 guard knockdowns), in `tr3_final.jsonl` (`a4.py`). Attempts are the share of choices of the macro (about 1 to 2 percent early in training, about 0 to 1 percent late, see the macro tables in `a2.py`), so it is chosen rarely. Likely causes, in order of confidence:

1. **The macro does not aim.** `Tr3Executor._do_kick` (`agents/rl/tr3.py` lines 160-171) flips toward any live figure in the row within 4 columns, then presses KICK at the first decision where it is legal. The engine's kick hits the cell beyond the flip's landing or two cells from take-off (R-V10), so timing and distance matter. The scripted kicker `baseline-kick-v1` predicts the hit cell and only flips from 2 to 4 cells away (`agents/kick_bot.py` header); it knocked TR-3 down 68 times in 819 attempts. TR-3's executor has no such model, so most of its kicks miss.
2. **No reward and no gradient.** Knockdown reward is 0 (#293.4); a miss costs time and exposure, a hit is not paid. The kicker is 20 percent of training, but it teaches avoidance (TR-3 is kicked less than half as often as TR-2), not use.
3. **Entropy collapse** (0.14) means rare macros are rarely tried.

Fixing this needs either an executor change (an action-interface change, out of scope under #297) or a knockdown reward (a methodology change). I do not propose either. The fine-tune is not expected to improve it and it is not a criterion.

## 2. Fine-tune design

### 2.1 Checkpoint: warm start only

There is no full checkpoint. `tools/rl/train.py` writes `weights.json` (actor only, `ppo.export_json`) and one actor-only file per update under `snapshots/`; it never saves the critic, the Adam moments or the step counter (`grep` for `np.save`, `pickle`, `checkpoint` in `train.py`: only the `checkpoint_chosen_by_score: false` flag). I confirmed the run folder contains `config.json games.jsonl log.jsonl provenance.json snapshots/ snapshots.jsonl summary.json weights.json`, and `weights.json` keys are `activation features format layers macros sizes`. So: a **warm start of the actor** from `weights.json` (sizes [263, 64, 64, 11]; JSON floats round-trip exactly, so re-exporting the loaded actor must reproduce sha256 `7723bcee...7ab` byte for byte; that is a test), a **fresh critic** (`ppo.init_params` seeds it) and **fresh Adam state**.

A fresh critic is the main risk of a warm start, because the first advantages `r - V(s)` come from a random value function and would push the actor in random directions. Measured in the TR-3 log: the critic's value loss was 1.12 at update 1, 0.23 by update 7 and 0.09 by update 49 (`a6.py`). So I propose a **critic-only warm-up of 10 updates**: the 10 first updates collect on-policy rollouts from TR-3 unchanged (actor frozen) and train only the critic. About 40 seconds of the budget, no actor change.

### 2.2 Minimum loader change, with no edits to existing files

`train.train()` has no hook, and I propose not to add one. New package `tools/rl_ft/` (`__init__.py`, `train_tr3_ft.py`; about 120 lines), plus `tests/test_TR3_FT_*.py`. The entry point builds a `TR3FTConfig(train_tr3.TR3Config)` (new fields: `init_weights`, `init_sha256`, `critic_warmup_updates=10`, `time_up_draw=0.25`; they land in `config.json` through `asdict`) and, inside one `with` block, replaces three module attributes of `tools.rl.train` / `tools.rl.ppo` for the call of `train.train(cfg)` and restores them in a `finally`:

| Replaced | Wrapper does | Why |
| --- | --- | --- |
| `ppo.init_params` | call the original (critic from the seed), then verify the sha256 of `weights.json` as `load_net_tr3` does (format, sizes, macros), and overwrite `params["actor"]` layers with the file's float64 arrays | warm start |
| `train._batch` | before delegating, for each episode whose `outcome == "draw:time_up"`, add `-time_up_draw` to `ep["rewards"][-1]`; leave `ep["terminal"]` and the logs untouched | the penalty (reward only: eval and logs still count a draw as a draw). `both_died` is not penalised |
| `ppo.update` | for the first `critic_warmup_updates` calls, fit only the critic: call `ppo._forward`, `_backward` and `_adam(..., "critic", ...)` with a private Adam state whose step counter I set myself, then discard that state; afterwards call the original unchanged | critic warm-up. `_adam` only increments `t` for the actor (`ppo.py` line 99), so a critic-only loop on the shared state would run with `t = 1` and a bias correction that overshoots about tenfold; a private state avoids it, and the actor starts with a cold Adam consistently with the critic |

Rollout workers are forked after the wrappers are installed; they use only `env.play_episode`, which is unchanged. Everything else (rollouts, opponent plan and redistribution, snapshot gate, logging, final check, export) is the existing code, so the run logs the same keys as TR-3 and C7's `mix_check(rows, mix=FT_MIX)` already accepts a mix argument (`tr3_thresholds.py` line 151). Output goes to a new directory (`--out tools/rl/logs/tr3-ft-run-1`, refused if it exists, as `train_tr3.main`), seed 1 (a different draw stream from TR-3's seed 0). TR-2 and TR-3 weights, snapshots and logs are not read for writing.

**QA this needs** (independent QA, no training; tiny synthetic batches only):

1. Loader: loading TR-3 `weights.json` then `export_json` gives sha256 `7723bcee...7ab`; a wrong sha, wrong sizes or macros raise; the critic equals `init_params(seed).critic`.
2. Default behaviour: with the wrappers not installed, `tools.rl.train`, `ppo`, `env` are the originals (no residue after `finally`, also after an exception); `git diff 7996dc5 -- agents tools/rl pop evaluation` is empty; the regenerated manifest is byte-equal to `c4a0034e...` (the existing `test_TR3_FINAL`).
3. Warm-up: after `K` updates on a synthetic batch the actor arrays are bit-identical to the loaded ones and the critic changed; the (K+1)-th update changes the actor; Adam of the critic has the right bias correction (compare with a reference computed by hand for two steps).
4. Penalty: only `draw:time_up` episodes change, only the last reward, by exactly `-d`; wins, losses, both-died, `terminal` and the empty-episode case are untouched; `d = 0` reproduces `_batch`'s output exactly.
5. Config: `config.json` lists the new fields; entry point refuses an existing out dir and a missing or wrong sha; `fail_on_policy_error` stays True.
6. Hidden information and held-out source scans (the existing tests) pass on the new files (no `evaluation/heldout`, no engine access).
7. One full suite once, on the committed tree.

The Evaluation Specialist then reviews the wiring (the three wrappers, mix, seeds, no held-out opponent, the exact command) without training, as in TR3-WIRE.

### 2.3 Hyperparameters

| Item | TR-3 | Proposed | Reason |
| --- | --- | --- | --- |
| Learning rate | 5e-4 | **2e-4** (0.4x) | Adam steps scale with lr. TR-3 lost its search within ~170 updates at 5e-4; at 1e-4 over ~270 updates the total movement (27 lr-units) would be a third of that (86) and unlikely to reverse it; 2e-4 (54 units) is about 100 TR-3 updates of movement, with clip and gradient clipping bounding each step. Conservative alternative: 1e-4 |
| Clip, epochs, minibatch, vf, ent, gamma, lambda, grad norm | 0.2, 4, 256, 0.5, 0.01, 0.995, 0.95, 0.5 | unchanged | no methodology change beyond what #297 names. The low entropy (0.14) is a risk; raising `ent` is not proposed without evidence |
| Critic warm-up | n/a | 10 updates, critic only | section 2.1 |
| Episodes per update, workers | 16, 2 | 16, 2 (4 only if the machine is idle; results do not depend on the worker count: episode seeds and order are fixed) | |
| Seed | 0 | 1 | fresh sampling streams |
| Seconds | 5,100 | **1,200** (20 min; the brief allows 15 to 25) | |
| Snapshot every / pool | 5 / 6 | 5 / 6 | |

**Expected updates.** TR-3 throughput over the last 400 updates was 14.9 to 17.8 updates/min (354 to 398 steps/s; the early run was 30/min, falling as games lengthened; `a5` figures from `log.jsonl` elapsed time; 2 workers, includes the 8-episode greedy evaluation per update and the broad evaluation every 25). With 30 percent lurk games (long: about 2,400 to 3,250 frames) I expect the lower end: **12 to 16 updates/min, so about 240 to 320 updates in 20 minutes** (10 warm-up plus about 230 to 310 actor updates; 3,800 to 5,100 episodes; about 1,100 to 1,500 against the lurker). This is an estimate from the TR-3 log, not a measurement; no throughput was measured because I may not run a learning run. A 25-minute run gives 300 to 400 updates; 15 minutes about 180 to 240. For comparison TR-3 made 1,722 updates, so this is a short run: that is why I do not recommend lowering the learning rate to 1e-4.

### 2.4 Opponent mix (more lurk exposure, diversity and self-play kept)

Existing flags only (`--opponent-mix`, `--redistribute-no-snapshot`), no code:

| Opponent | TR-3 (percent) | TR-3-FT (percent) | Why |
| --- | --- | --- | --- |
| baseline-lurk-spk1 | 14 | **30** | the diagnosed gap; 2.1x |
| baseline-4-spk1 | 15 | 14 | 17 percent late-run draws, keep |
| baseline-disguise-spk1 | 11 | 10 | kept |
| baseline-weapon-spk4 | 15 | 14 | kept |
| baseline-kick-v1 | 20 | 10 | already 96 percent wins and 3 percent losses; a smaller share keeps the avoidance skill (guards against forgetting) and frees episodes |
| snapshot (self-play) | 25 | 22 | kept; self-play stays above 20 |

Sum 100. The pre-snapshot redistribution of #284 applies to the first 5 updates, as in TR-3 (C7 `mix_check` takes this mix). **Snapshot pool seeding needs no code:** `snapshot_every=5`, so at update 5 the pool receives the actor as it is; during the 10 critic-only updates that actor is exactly TR-3-final, so the pool then holds TR-3-final (twice, at updates 5 and 10; the gate admits duplicates) and drifts only as fast as the fine-tune moves, over 30 updates. Self-play therefore starts against TR-3 itself, an anchor against drift, which also gives the penalty something to work on (74 percent of TR-3's self-play games were draws).

### 2.5 Time-up draw penalty: magnitude and justification

Proposal: **-0.25** on the last learner step of a game that ends `draw:time_up`, nothing for `draw:both_died`. Reward only: eval, logs and diagnostics still count a draw as a draw.

Why it is justified from the numbers in 1.1: without it, engaging the lurker is worth `p - q = +0.02` against `0` for waiting, so nothing pushes toward searching. With a draw penalty `d`, engaging beats a no-contact draw by `0.02 + 0.68 d` (0.19 at d = 0.25, 0.36 at 0.5), and a fight is worth taking when `p > q (1-d)/(1+d)`:

| d | Break-even `p/q` | Engaged minus draw, lurk-spk1 sampled data | Comment |
| --- | --- | --- | --- |
| 0 | 1.00 | +0.02 | TR-3 |
| 0.10 | 0.82 | +0.09 | one heart; too weak against the discounting below |
| **0.25** | **0.60** | **+0.19** | a time-up is a quarter of a loss; recommended |
| 0.50 | 0.33 | +0.36 | encourages gambling; a loss is only twice a draw |

Arguments for 0.25. The loss budget is large (TR-3: 38 losses on tuning starts against a cap of 148 for C6; 0 spike deaths against a cap of 64 for C3), so accepting more risk is affordable. A penalty is much smaller than a loss (-1), so the ordering win > draw > loss stays, and it stays well below the 1.0 scale so the PPO scale is not distorted. It applies to every opponent, so it also discourages the 12 to 17 percent late draws against b4-spk1 and disguise-spk1 and the self-play stalemates.

Arguments against or limits, stated plainly: (a) **discounting dilutes it**: at 600 decisions the penalty is worth `0.25 * 0.995^600 = 0.012` to the first decision and about 0.05 to one 300 decisions from the end, against 0.1 per heart. It reaches earlier decisions through the critic's bootstrapped values and GAE, as wins and losses do, but it is a weak push and one 20-minute run cannot tune it; I would rather accept that than change gamma (a methodology change). (b) It can teach gambling against strong opponents; the loss and spike headroom above is the guard. (c) It changes the return scale in the logs (`mean_return` includes it), so training-curve comparisons with TR-3 must use `mean_terminal` and the diag counts. (d) It is a reward-value change, so it needs Saad's explicit approval. If Saad prefers no reward change, the fine-tune is still defined (set `time_up_draw = 0`), but I expect that variant to do little: its only new force is more lurk exposure, and the diagnosis says engaging the lurker has no positive value without the penalty. I do not recommend it.

## 3. Evaluation (same locked protocol)

### 3.1 Protocol and manifest

Same `evaluation.tr3_criteria run` command per cell, 64 development conditions, greedy seed 10000, sampled seeds 60000..60009 at T = 1.0, engine 888172a, 11 gated cells plus the ungated kicker cell (8,448 games), the unmodified `tr3_thresholds judge` against `tr2_control_rc4.jsonl`. Thresholds C1 to C9 (148 / 205 / 64 / 20 and 18 / 71 / 148 / C9 12 and 124) unchanged. Label `tr3-ft`, `--vocab tr3`, `--sha <FT weights sha>`. C7 is evaluated with the FT mix passed to `mix_check`; C8 with `replay_check.py` as in TR3-EVAL.

**Manifest note.** `PROTOCOL_MANIFEST.json` (`c4a0034e...`) hashes every `*.py` in `evaluation/`, `pop/`, `agents/`, `agents/rl/` and `tools/rl/` (`_tree`, a non-recursive glob). The recommended wiring adds files only under `tools/rl_ft/` and `tests/`, so the manifest, its sha256 and `test_TR3_FINAL` stay byte-identical and the "same locked protocol c4a0034e..." holds literally. If Saad prefers editing `train.py`, `ppo.py` and `env.py` instead (about 25 lines: a `warm_start` call after `init_params`, a `time_up_draw` field in `RewardConfig` used in `play_episode`, a `critic_only` flag in `ppo.update` with the `t` fix), the manifest must be regenerated; the protocol sha `bafaf7c2...`, thresholds, starts and control would be unchanged but the manifest hash would be new and QA would need to confirm that. I recommend the no-edit path.

### 3.2 Comparison table to produce

| Measure | Threshold | TR-2 (RC4 control) | TR-3 | TR-3-FT |
| --- | --- | --- | --- | --- |
| C1 greedy in-mix wins of 256 | >= 148 | 116 | 146 | to measure |
| C2 greedy out-of-mix wins of 448 | >= 205 | 227 | 311 | |
| C3 spike deaths of 704 | <= 64 | 128 | 0 | |
| C4 wins spk4 / spk2 of 64 | >= 20 / >= 18 | 27 / 25 | 54 / 42 | |
| C5 time-ups of 704 | <= 71 | 36 | 186 | |
| C6 losses on tuning starts of 352 | <= 148 | 148 | 38 | |
| C7 training integrity | pass | n/a | pass | |
| C8 determinism, hidden information | 0 | not re-run | pass | |
| C9 loop games greedy / sampled | <= 12 / <= 124 | 12 / 124 | 4 / 26 | |
| Lurk cells: greedy W/L/D (lurk-spk1; lurk) and sighted games | reported | 20/34/10, 18/36/10; 46, 44 sighted | 3/1/60, 9/1/54; 6, 6 sighted | |
| Kicker cell (ungated) greedy and all-games wins | reported | 36 of 64; 425 of 704 | 62 of 64; 672 of 704 | |

The TR-3 and TR-2 columns are copied from `TR3-EVAL.md`, `tr3_final.jsonl` and `tr2_control_rc4.jsonl`. The TR-3 result remains on record as a failed evaluation (C1 146, C5 186) and is not edited or replaced by TR-3-FT; TR-3-FT is a separate candidate.

### 3.3 Disclosure text (for the report and any write-up)

"TR-3-FT is a follow-up to TR-3, which failed C1 (146 of 256, threshold 148) and C5 (186 time-up draws, cap 71) on the frozen protocol. TR-3-FT is a fine-tune of TR-3's final weights and was designed after, and informed by, TR-3's development-set results (the lurker cells and the time-up count). Its opponent mix, learning rate and time-up draw penalty were chosen from those results. It is evaluated on the same 64 development conditions and the same thresholds as TR-3, so the evaluation is not independent of the design: selection on the development set can overstate a pass. All 64 conditions are training starts, so no claim about unseen starts is made; the V7 and H7 starts and the held-out opponents were never used in training or evaluation of TR-3-FT. One training seed, one run, the last checkpoint (not chosen by score), and the sampled arm is reported but not gated. TR-3's result is preserved unchanged."

## 4. Schedule with a hard cutoff

Assumptions: approval of this proposal at T0; every step serial (each depends on the previous one's output); QA, Evaluation Specialist and Saad's exact-command approval are separate steps; the machine runs one heavy job at a time (#190). Times are estimates.

| Step | Who | Duration | Notes |
| --- | --- | --- | --- |
| Implementation: `tools/rl_ft/`, tests | ML Agent | 1.5 h | new files only |
| Independent QA incl. one full suite | QA | 1.0 h | the suite alone is about 18 min (4,630 tests, 1,072 s at TR3-FINAL) |
| Wiring review, no training | Evaluation Specialist | 0.75 h | |
| Freeze, Saad approves exact command and commit | Orchestrator, Saad | 0.25 h (waiting time not counted) | |
| Training run (1,200 s) plus start-up and final check | ML Agent | 0.45 h | writes only `tools/rl/logs/tr3-ft-run-1` |
| Evaluation (8,448 games, 12 processes) and report | Evaluation Specialist | 0.75 h | games take about 1 s each; 12 parallel processes |
| Gate 3, Saad's decision | Orchestrator, Saad | 0.25 h | |
| **Total** | | **5.0 h; 7.5 h with a 50 percent buffer** | |

Dates (ET, from the day of writing, 2026-12-10 05:00): internal G4 2026-12-11, official G4 2026-12-14 23:59, external playtesting between them (I was not given its start; Saad must confirm, because the AI that testers face must be settled before it begins).

- **Latest approval (go/no-go): 2026-12-10 14:00 ET.** Counting 7.5 hours buffered, results by about 21:30 ET on 12-10, with the night as slack.
- **Hard cutoff: 2026-12-11 12:00 ET.** By then Gate 3 must have a TR-3-FT evaluation report, or the line stops. That leaves the afternoon of 12-11 to 12-14 for external playtesting and G4 material on a settled rival.
- **Intermediate checkpoints:** training must have started by 12-10 22:00 ET; evaluation must have started by 12-11 06:00 ET. Missing any one of them ends the attempt.
- **Fallback: TR-2 stays the rival** (the state before this proposal), unchanged. Nothing is promoted automatically: TR-3-FT is promoted only if all nine criteria pass, Gate 3 accepts, and Saad decides (#297). A partial pass (for example C5 only) is reported, not promoted, and TR-2 remains the fallback.
- If anything fails (QA finding, wiring defect, policy error, snapshot gate halt), one Bug Fix cycle is allowed only if it fits before the next checkpoint; after two failed QA cycles the line stops (project rule).

## Acceptance criteria to evidence

| # | Criterion (#297 and brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Diagnosis: reward terms with code citations, time-up draw vs loss payoff | Yes | 1.1 |
| 2 | Representative TR-3 vs lurk games: pursuit, navigation, observation, hesitation, reward; plateau vs lurk; kick | Yes (from existing training logs and evaluation rows, no replays) | 1.2, 1.3, `reports/TR3-FT-PROPOSAL-analysis/` |
| 3 | Full checkpoint vs warm start; minimum loader change and QA | Yes | 2.1, 2.2 |
| 4 | lr vs TR-3's, clip, updates; expected updates from throughput | Yes | 2.3 |
| 5 | Opponent mix, snapshot pool seeding | Yes | 2.4 |
| 6 | Draw penalty: magnitude and justification, or against | Yes | 2.5 |
| 7 | No engine, observation, action, architecture change; TR-2 and TR-3 untouched; new out dir | Yes | 2.2 (no edits to existing files), `--out tools/rl/logs/tr3-ft-run-1` |
| 8 | Evaluation: locked protocol, nine criteria, three-way table, disclosure | Yes | section 3 |
| 9 | Schedule with hard cutoff, fallback TR-2 | Yes | section 4 |
| 10 | No training, H7, heldout, V7, `--live`; commit with consumed line, push | Yes | header |

## Tests run

None (no code). Analysis scripts only read existing logs and evaluation rows; their output is quoted in the tables above.

## Findings

- [note] The training logs and evaluation rows were not reconciled against a game replay; every figure is read from `log.jsonl` (by_opponent aggregates) and `tr3_final.jsonl` / `tr2_control_rc4.jsonl` rows. "Sighted" is the evaluation field `sighted` (an undisguised rival in view at some decision) and the training probe's `no_rival_sight_time_up`.
- [note] The lurk statistics apply to the lurker's two variants; the sample is 64 greedy and 640 sampled games per cell, so single-cell greedy counts swing by several games.
- [note] The existing `tools/rl/train.py` writes no checkpoint with critic or optimiser; a future full-resume design would need that to be added before a run, which is why this one is a warm start.
- [note] `ppo._adam` increments the step counter only for the actor call; any code that updates the critic alone must handle it (2.2). Not a defect in TR-3 (both are updated together there).

## Known limitations

- The diagnosis is from logs and evaluation rows, not from watching games; no replay was run. It establishes that contact is not made and that the reward does not pay for making it; it does not show which route or navigation step fails in each start. A short replay on a few development starts (no learning) could be added in the implementation step if Saad wants it.
- Expected update counts are estimated from TR-3's log; the penalty and learning rate are not tunable inside one run. No claim that TR-3-FT will pass any criterion.
- The 0.25 penalty is a judgement from the measured parity of fights and the loss headroom, not a derived optimum; the alternative 0.5 and 0.1 values are in the table.
- Time estimates for QA and evaluation are mine, taken from TR3-FINAL and TR3-EVAL; the schedule depends on those workers and on Saad's response time.

## Unresolved findings

None.

## Requested next action

Orchestrator: bring this report (branch `ml/TR3-FT-PROPOSAL`) to Saad. QA reads it only if Saad approves implementation.

## Student decision required

Yes, Saad's, none answered here:

1. Proceed with the TR-3-FT line at all, given the schedule and the cutoff (and when external playtesting starts).
2. Approve the reward change: time-up draw penalty 0.25 (or another value, or none).
3. Approve the no-edit wiring (`tools/rl_ft/`) over editing `train.py`, `ppo.py`, `env.py` (manifest hash change).
4. Approve a later exact training command (not requested now): 1,200 s, seed 1, lr 2e-4, mix lurk 30 / b4-spk1 14 / disguise 10 / weapon-spk4 14 / kicker 10 / snapshot 22.
