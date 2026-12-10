---
handoff_id: HO-TR3-EVAL-evaluation-specialist
task_id: TR3-EVAL
date: 2026-12-10 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR3-EVAL.md@6926e9d (main); docs/final/orchestration/reports/TR3-FINAL-ml.md@7996dc5 (freeze/TR3-final); docs/final/orchestration/reports/TR3-FINAL-qa.md@ab79d21 (gate/TR3-FINAL-qa); decisions #290, #293, #296
source_branch: gate/TR3-EVAL
source_commit: 7996dc529b12cb14f688e1bb7320e760c7e66d50 (base; evaluation files and this report are added on top, no code changed)
reviewed_commit: 7996dc529b12cb14f688e1bb7320e760c7e66d50 (code 73ce79a); weights sha256 7723bceea4995154048b45f0fd9061cf72999aafbbc060ff124b768baf0de7ab
verdict: REJECT (TR-3 fails frozen criteria C1 and C5; the evaluation itself is valid and found no defect)
---

# TR3-EVAL: evaluation-specialist report (Gate 2)

Status: done. Nothing trained, no H7, no `evaluation/heldout/**`, no V7 starts, no designated test opponent, no `--live`, no stash. The run folder `../sm-tr3-run/tools/rl/logs/tr3-run-1` was only read (`weights.json` sha256 recomputed before and after: unchanged). No promotion is made or implied.

## Work completed

- Verified identities: manifest `PROTOCOL_MANIFEST.json` sha256 `c4a0034ea0b767cf91fc80b95a6ad6f35ed301d42d8b10ee9f9dc3508eb73a76` (equals its `.sha256`); weights `7723bcee...0de7ab` equals `summary.json` and the brief; run commit in `summary.json` and `provenance.json` is 7996dc5, the commit this branch is based on; the RC4 control `tr2_control_rc4.jsonl` and the kicker reference are the files QA hashed.
- Training record from `log.jsonl`, `games.jsonl`, `snapshots.jsonl`, `summary.json` (section 1).
- Played the frozen protocol with the TR-3 net, identical conditions to the RC4 control: 64 development conditions, greedy seed 10000, sampled seeds 60000..60009 at T = 1.0, engine 888172a, 11 gated cells = 7,744 games, plus the kicker twelfth cell = 704 games (8,448 games; 0 aborted, 0 policy errors, 0 fallbacks). Command per cell (12 parallel processes, one per `--opps` key, merged afterwards):
  `python -m evaluation.tr3_criteria run --weights <run>/weights.json --sha 7723bcee... --label tr3-final --vocab tr3 --opps <key> --out <part>`.
  Verdicts from the unmodified `python -m evaluation.tr3_thresholds judge tr2_control_rc4.jsonl tr3_final.jsonl`; observed values from `criteria_values.py` (read-only over the same rows).
- C8 checks (section 3) and the ungated kicker cell (section 4).

## Paths

All under `evaluation/results/TR3-EVAL/` on `gate/TR3-EVAL`:

| File | Content |
| --- | --- |
| `tr3_final.jsonl` | 7,744 rows, sha256 `0cfa5daabcba494c09cbee15672fd9a81cc9ea50e272faf5024a51cc8f3c3923` |
| `tr3_final_kick.jsonl` | 704 rows, sha256 `87e2ba7aec0f82e84f8d2db178a60284a9c2a6d9d7cbb7e6618c3b7054e44cc6` |
| `judge.json` | mechanical verdicts and C9 sweep report |
| `criteria_values.py`, `criteria_values.json` | observed values, per-cell, sampled arm, strata, kicker report |
| `report_tr3.txt`, `report_tr2_control.txt` | per-cell tables from `tr3_criteria report` |
| `training_record.py`, `training_record.json` | training-run analysis and `mix_check` |
| `replay_check.py`, `c8_replay.out`, `training_replay.out`, `c8_probe.out`, `c8_probe_wpns2.out` | C8 evidence |

## 1. Training record (from the log)

| Item | Value |
| --- | --- |
| Updates / episodes / steps / wall | 1,722 / 27,552 (16 per update in every update) / 2,486,210 / 5,111.8 s, stopped `time_cap`, 2 workers |
| Throughput | 20.25 updates/min, 5.4 episodes/s, 487 steps/s; mean steps per episode 24 (first 50 updates) rising to 86 (last 50), as the net stopped losing fast |
| policy_errors / fallbacks | 0 / 0 (train and eval sums over all updates); no `weights.failed.json`; `checkpoint_chosen_by_score` false |
| Snapshots | 344 registered (every 5 updates, 5..1720), 344 unique, 0 missing files, 0 hash mismatches, pool reached 6; `snapshots_rejected` 0, consecutive 0. The directory holds 1,722 files (one per update, content-addressed); only the 344 registered ones entered the pool. |
| Redistribution vs invalid fallback | `opponent_redistributed` 16 in updates 1-5 only (80 episodes), 0 in 6-1722. `opponent_invalid_fallback` sum 0 and `invalid_fallback_episodes_total` 0, so the redistribution is the designed pre-snapshot one and **fallback = 0 confirmed**. `opponent_substituted` empty in every update. |

Opponent distribution actually drawn (episodes; `games.jsonl` gives the same 27,552 draws):

| Phase | b4-spk1 | disguise-spk1 | weapon-spk4 | lurk-spk1 | kick-v1 | snapshot |
| --- | --- | --- | --- | --- | --- | --- |
| updates 1-5, 80 episodes, target 20/14.7/20/18.7/26.7/0 | 12 (15.0%) | 11 (13.8%) | 12 (15.0%) | 22 (27.5%) | 23 (28.8%) | 0 |
| updates 6-1722, 27,472 episodes, target 15/11/15/14/20/25 | 4,138 (15.06%) | 3,055 (11.12%) | 4,060 (14.78%) | 3,788 (13.79%) | 5,548 (20.20%) | 6,883 (25.05%) |

**C7 passes** (`mix_check`): every kind within 4 binomial SD in both phases (largest deviation 2.03 SD, lurk in the 80-episode phase; 1.03 SD in the large phase), redistributed equals the episodes while the pool is empty and 0 after, substituted empty, policy_errors 0, no failed marker, not chosen by score, completion verdict recorded (`time_cap`).

Learning curves (stochastic training games, blocks of 172 updates; win and loss are decisive outcomes, the rest are time-ups; win rate per opponent):

| Updates | win / loss | b4-spk1 | disguise | weapon-spk4 | lurk-spk1 | kick-v1 | snapshot | entropy |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1-172 | .436 / .309 | .53 | .58 | .63 | .02 | .77 | .18 | 1.10 |
| 345-516 | .505 / .080 | .68 | .77 | .79 | .03 | .93 | .04 | 0.61 |
| 689-860 | .569 / .115 | .71 | .82 | .84 | .10 | .96 | .17 | 0.49 |
| 1033-1204 | .579 / .108 | .73 | .83 | .89 | .08 | .95 | .19 | 0.39 |
| 1549-1720 | .543 / .104 | .71 | .76 | .84 | .05 | .97 | .14 | 0.16 |

Reading: the loss rate falls from 31 to about 10 percent and the policy converges to a low-entropy policy (1.10 to 0.16). The win rate plateaus near 0.57 from about update 700; the missing wins are time-ups, mostly against `lurk-spk1` (win rate 0.02 to 0.10 in training all run long), and against the snapshot opponent (self-play draws). The training signal already shows the behaviour that fails C5 below. Full table in `training_record.json`. The `summary.json` self-check (118 of 128 against baseline on tuning starts, pure Python) is a trainer sanity check, not an evaluation result.

## 2. Evaluation on the frozen protocol (C1 to C9, individually)

TR-3 `tr3-final` against the RC4 TR-2 control `846b67a4...` (7,744 rows, engine 888172a, same protocol hash `bafaf7c2...`). Greedy arm is gated; the sampled arm is reported, not gated, for C1 to C6.

| # | Criterion | Threshold | TR-3 | TR-2 control | Result |
| --- | --- | --- | --- | --- | --- |
| C1 | in-sample strength, greedy, 256 games, wins | >= 148 | **146** (0.570, Wilson 0.509 to 0.629) | 116 (0.453, 0.393 to 0.514) | **FAIL** (2 wins short; Wilson lower 0.509 does not exceed the control's upper 0.514) |
| C2 | out-of-mix non-regression, greedy, 448 games, wins | >= 205 | 311 (0.694, 0.650 to 0.735) | 227 (0.507) | PASS |
| C3 | spike deaths, greedy, 704 games | <= 64 | 0 | 128 | PASS |
| C4 | weapon class, wins of 64 vs spk4 / spk2 | >= 20 / >= 18 | 54 / 42 | 27 / 25 | PASS |
| C5 | time-up draws, greedy, 704 games (aborted must be 0) | <= 71 | **186** (aborted 0) | 36 | **FAIL** |
| C6 | losses on tuning starts, 352 games | <= 148 | 38 | 148 | PASS |
| C7 | training integrity | see section 1 | all conditions met | n/a | PASS |
| C8 | determinism, hidden information | 0 mismatches | see section 3 | not re-run | PASS |
| C9 | guard-sweep loop games (learner-attributed), greedy 704 / sampled 7,040 | <= 12 / <= 124 | 4 / 26 | 12 / 124 | PASS (both) |

Failures, stated plainly.

- **C1 fails by 2 wins** (146 vs 148). Per opponent, greedy: b4-spk1 40W 8L 16D, disguise-spk1 49W 7L 8D, weapon-spk4 54W 6L 4D, lurk-spk1 3W 1L 60D. Almost all of the shortfall is the lurk cell: 60 of 64 games are time-ups. The loss count is tiny (22 losses of 256, control 124); the policy fails C1 because it does not finish games, not because it loses them. The sampled arm shows the same ordering (in-sample wins 1,541 of 2,560 = 0.602 against the control's 1,247 = 0.487; not gated). The margin is small enough that one training seed cannot separate a real shortfall from noise; no re-roll or re-run of the criterion is proposed or allowed by the frozen protocol.
- **C5 fails by a wide margin** (186 against a cap of 71; the control had 36). The two lurk cells contribute 114 time-ups (54 vs baseline-lurk, 60 vs lurk-spk1). The other nine cells add 72, which alone is one above the cap. Time-ups by cell (greedy): b4-spk1 16, weapon-spk2 16, weapon-spk1 14, weapon-spk3 12, disguise-spk1 8, weapon-spk4 4, disguise 2, baseline-4 0, weapon 0. Distribution by start set: 86 on tuning starts, 100 on the other training starts. Every time-up is a draw by the 3,600-frame limit, not an abort and not a fallback. In plain terms, TR-3 has traded the control's spike deaths and losses for a passive, cautious style that often runs out the clock.
- C5's threshold was derived from the control's 36 plus 35 slack (TR3-FINAL-ml section 9); the slack was already flagged as a caveat there. It is the frozen threshold, and it is applied as frozen.

Further observed values (reported, not gated).

- All 704 greedy games: 457 wins, 61 losses, 186 draws (control 343 / 323 / 38). Sampled arm, 7,040 games: out-of-mix wins 3,276 of 4,480 (0.731, control 2,518 = 0.562), spike deaths 178 (control 1,530), time-ups 1,524 (control 235).
- Per-cell greedy win rates (W/L/D of 64): weapon-spk3 46/6/12, spk2 42/6/16, spk1 38/12/14, baseline-4 59/5/0, baseline-disguise 59/3/2, baseline-weapon 58/6/0, baseline-lurk 9/1/54. Each cell's sampled arm is within about ten points of its greedy arm (`report_tr3.txt`).
- C9 detail: greedy loop games 4 (all in the two lurk cells, severity 89), sampled 26 (all in the two lurk cells). Any-cause counts are higher (12 greedy, 112 sampled), because the weapon spk2 and spk3 cells show guard knockdown loops that the detector attributes to the opponent (8 greedy, 86 sampled); these are not gated and are reported for Saad.
- TR-3's own KICK macro: 101 attempts in 7,744 games, 0 knockdowns.
- policy_errors 0 and fallback_total 0 in all 8,448 rows.

## 3. C8: determinism, hidden information, source scan

| Check | Result |
| --- | --- |
| Same-seed replay of the TR-3 net | `replay_check.py`: 120 games (12 cells x 5 greedy + 5 sampled), state hash, result and reason equal to the stored rows: **0 mismatches** (the stock `tr3_thresholds replay` is hard-wired to the TR-2 weights and was not edited, so this is a separate script on the same game keys) |
| Training-game replay | `python -m tools.rl.replay <run>`: 20 of 20 (first updates), 16 of 16 (update 1700), 16 of 16 (update 1000) replayed to the logged `trace_sha256` and final snapshot hash, including snapshot opponents |
| Legal action vocabulary | `pt7_p1_probe` on 80 development conditions: vocabulary digest `ac6fcbba70946296`, equal to PT-7-p1-eval's 21-action digest; 0 non-deterministic pairs, 0 aborted |
| Observation key paths | **Not identical to the PT-7 count; explained.** The probe now reaches 73 key paths (digest `2519888cc77e08c8`) against PT-7's 76 (`6f4a4e316afe9e24`). I re-ran the same probe, with the same weapon bot, on `dab7c21` (the PT-7 candidate) and got 76; the diff is exactly `/suspicion[]/row`, `/suspicion[]/col`, `/suspicion[]/level`, nothing added. `git diff dab7c21 HEAD` is empty for `pop/observation.py`, `pop/interface.py`, `pop/seats.py`, `pop/versus_runner.py`, `agents/rl/encoder.py`, `agents/macros.py`; the suspicion list is a conditional key that this probe's bots no longer trigger after the RC4 guard changes (`pop/guards.py`). So the observation schema is unchanged and the set observed is a subset. The 21-action vocabulary matches. |
| Source scan and tests | `pytest -q` on `test_TR3_D6_wiring.py` (hidden-information source scan), `test_leakage.py`, `test_t28_leaks.py`, `test_rl_encoder.py`, `test_rl_policy.py`, `test_TR3_ACT_vocab.py`, `test_TR3_FINAL.py` (manifest regeneration byte-equal), `test_tr3_thresholds.py`, `test_tr3_criteria.py`: **112 passed in 8.79s** |

I did not rerun the full suite (QA recorded 4631 passed on this commit; nothing in `agents/`, `pop/`, `tools/` or `tests/` changed here).

## 4. Twelfth cell: kicker `baseline-kick-v1`, reported, ungated (#293.1)

Same 64 conditions, seeds and temperature; 704 games per policy; train-only stratum (in-sample, no generalisation claim). No threshold applies.

| Measure | TR-2 (RC4 control, pinned) | TR-3 |
| --- | --- | --- |
| Wins / games | 425 / 704 = 0.604 (0.567 to 0.639) | 672 / 704 = 0.955 (0.937 to 0.968); losses 30, draws 2 |
| Greedy arm | 36 / 64 (0.441 to 0.677) | 62 / 64 (0.893 to 0.991) |
| Sampled arm | 389 / 640 | 610 / 640 |
| Kicker seat: kick attempts | 656 | 819 |
| Kicker seat: successful kicks (policy knocked down) | 157, in 124 games | 68, in 62 games |
| Kicker seat: disarms by kick | 14 | 4 |
| Policy hearts lost within 30 / 60 frames after a kick knockdown (any cause) | 41 / 125 | 9 / 49 |
| Knockdowns with the policy armed | 114 | 29 |
| Policy's own kicks (attempts / knockdowns) | 0 / 0 (no KICK in TR-2) | 0 / 0 (TR-3 has KICK; it never used it against this opponent) |
| Disarms of the policy by other causes | 128 | 33 |

Reading, with the in-sample caveat: TR-3 beats the kicker far more often and is kicked down less than half as often, even though the kicker attempts more kicks against it. TR-3 never kicks back in this cell, and "avoid the kick" is learned from the kicker being 20 percent of the training mix, so this is in-sample performance. Reduced hearts lost after a kick knockdown follow the reduced knockdowns; the hearts figure is not proven to be caused by the kick (the metric is any cause within the window).

## 5. What is and is not claimed (strata)

All 64 evaluation starts are training starts (16 pairs: the 8 tuning pairs p00 to p07 and the other 8 training pairs p08 to p15). **No claim about unseen starts**; V7 and H7 starts were not played and are not evidence here.

| Stratum | Cells | What it supports |
| --- | --- | --- |
| In the training mix, on training starts | b4-spk1, disguise-spk1, weapon-spk4, lurk-spk1 (C1); kick-v1 (twelfth cell) | In-sample strength. TR-3 is far above TR-2 on losses and spike deaths and ahead on wins in the three non-lurk cells (greedy 143 of 192 against the control's 96 of 192), but does not beat the lurker and misses C1 by 2 wins. |
| Opponents not in training (out-of-mix bots), on training starts | weapon-spk3, -spk2, -spk1 and the four historical bots (C2) | Non-regression and a clear gain in wins (greedy 311 of 448 against 227). The bots are out-of-mix, the starts are not out-of-sample. weapon-spk3 and weapon-spk2 are also the cells with the guard-loop knockdown counts. The historical bots were in the TR-2 training mix, not in TR-3's; this is not a held-out claim. |
| Unseen starts | none | No claim. |

Conditions common to every claim: one training seed (seed 0), one weights file (the last checkpoint, not chosen by score), greedy arm gated and sampled arm reported, C5 slack equal to the control's own count, C9 sampled noise about 20.

## Acceptance criteria to evidence

| # | Criterion (TR3-EVAL brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 0 | Manifest `c4a0034e...` and weights SHA verified before evaluating | Yes | section Work completed |
| 1 | Training record: updates, drawn mix, redistribution vs invalid fallback (fallback = 0), snapshots, throughput, curves, C7 | Yes | section 1 |
| 2 | Frozen protocol, identical conditions to the RC4 control; C1 to C9 individually, failures included; C8 checks; twelfth cell for both policies | Yes (delivered; C1 and C5 fail) | sections 2 to 4 |
| 3 | In-training-mix versus out-of-mix separated; no unseen-start claim | Yes | section 5 |
| 4 | No V7, H7, heldout, designated test opponent, `--live`, training; run folder untouched; no promotion | Yes | header; weights SHA unchanged |

## Tests run

```
uv run --frozen --all-extras pytest -q -p no:cacheprovider tests/test_TR3_D6_wiring.py tests/test_leakage.py tests/test_t28_leaks.py tests/test_rl_encoder.py tests/test_rl_policy.py tests/test_TR3_ACT_vocab.py tests/test_TR3_FINAL.py tests/test_tr3_thresholds.py tests/test_tr3_criteria.py
112 passed in 8.79s
python -m evaluation.tr3_thresholds judge ... : C1 False, C2 True, C3 True, C4 True, C5 False, C6 True, C9_greedy True, C9_sampled True
replay_check.py: replayed 120 games, mismatches 0
tools.rl.replay: 20 of 20, 16 of 16, 16 of 16
```

## Findings

No defect, leak or process finding. Reproduced outcomes, not defects:

- [result] C1: 146 wins of 256, threshold 148. Reproduce: `python -m evaluation.tr3_thresholds judge evaluation/results/TR3-CRITERIA/tr2_control_rc4.jsonl evaluation/results/TR3-EVAL/tr3_final.jsonl`.
- [result] C5: 186 time-up draws of 704, cap 71 (114 against the two lurk cells; the other 72 alone exceed the cap by one).
- [note] The observation key path count differs from PT-7 (73 against 76); explained in section 3, no schema change.
- [note] `python -m evaluation.tr3_thresholds replay` always replays the TR-2 net, so it cannot check a TR-3 net. I did not edit it; `replay_check.py` replaces it for this task. The Tech Lead may want a `--weights` option for later runs.
- [note] The Wilson-based C1 and the 35-game C5 slack were fixed before this run (TR3-FINAL-ml section 9); they are applied as frozen and are not tuned here.
- [note] Policy decision latency is not separately measured (see below).

Leak findings: none found. Probed: observation key paths (73, all a subset of the PT-7 76, no new key), legal vocabulary digest equal to PT-7, `git diff` of observation, interface, seats, runner, encoder and macros against `dab7c21` empty, hidden-information source scan test, encoder and leak tests, 120-game replay.
Baseline fairness: not re-audited (no change since TR3-FINAL; the lurk and kicker bots read only `obs` and `legal`, per TR3-WIRE reviews). Note that lurk-spk1 is the opponent TR-3 cannot beat; the weakness is in the policy, not the baseline being deliberately weak.
Reward and training method: unchanged and as frozen (#293.4): mix 15/11/15/14/20/25, pre-snapshot redistribution, knockdown reward 0; the last weights were exported, `checkpoint_chosen_by_score` false, snapshot gate admitted 344 of 344.
Checkpoint reproducibility: weights sha256 recomputed and equal to `summary.json`; `load_net_tr3` loads only with the SHA (used for every game here); 52 training games from the log replay to their logged traces. A same-seed, one-worker retrain was not run (training not permitted).
Train / held-out separation: no held-out, V7 or designated test opponent was touched; the manifest and tests regenerate byte-equal; the `tools/rl` held-out source scan test is in the 112 passed.
Evaluation validity and confounds: protocol and engine pinned to the control (verified by `verify_control` in the manifest; the same protocol sha in every candidate row); development starts only (all training starts); one training seed; greedy arm is a single game per condition, which is why C1, C2 and C5 swing by a few games (C1 missed by 2); the sampled arm is not gated; C5 slack and C9 sampled noise as in TR3-FINAL-ml section 9; kicker cell in-sample.
Local inference performance: measured, as an upper bound only. From `wall_s` of all 7,744 gated games, run as 12 parallel processes on a 10-core Apple machine at load average about 45: mean 6.5 ms and median 5.6 ms of wall time per 6-frame decision interval including the engine and the opponent (maximum 68 ms); a game of mean 1,130 frames took 0.95 s. This is not an isolated policy forward-pass timing; none was taken. Browser latency not measured.
Replay and fallback: replay as in section 3 (0 mismatches); fallbacks 0 and policy_errors 0 in 8,448 evaluation rows and in all 1,722 training updates. The labelled `WAIT` fallback path was not exercised because no inference error occurred; it is covered by existing tests, not by this run.
Training-run readiness: not applicable (this task is a post-training evaluation). TR-3 does not meet the frozen gate, so a promotion is not supported by this evidence. Any further training run or change of criteria is Saad's decision; I do not propose changing the thresholds to fit this result.

## Known limitations

- One training seed, one evaluation checkpoint; two criteria fail by margins (C1 by 2 wins) that one seed cannot tell apart from noise, and a separate seed or longer run was not available.
- All starts are training starts; nothing here supports a claim about unseen starts, the V7 duel starts or H7.
- C8 key path digest is compared by explained subset, not equality, with PT-7.
- No isolated inference timing, no browser timing.
- The `evaluation/results/TR3-EVAL/*.jsonl` files total about 12 MB (the rows are needed to re-derive every number).

## Unresolved findings

None that are defects. C1 and C5 are failed criteria (results, above).

## Requested next action

Orchestrator: run Gate 3 on this report, `evaluation/results/TR3-EVAL/judge.json` and `criteria_values.json` at the sha of `gate/TR3-EVAL`, and bring the C1 and C5 failures and the lurk-spk1 behaviour (3 wins in 64 greedy games, 60 time-ups) to Saad. Tech Lead (optional, later): a `--weights` option for `tr3_thresholds replay`.

## Student decision required

Yes, Saad's. Whether to accept TR-3 as a result with two failed criteria, or open a different line (for example a change that addresses the lurker and time-up behaviour, a new training run, or other criteria). Recording the failure does not require changing the frozen thresholds, and I do not recommend doing so after seeing the result.
