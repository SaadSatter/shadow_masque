---
handoff_id: HO-M5-ml-agent
task_id: M5
date: 2026-12-03
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M5.md@059e008 (with its #203 update); decisions #202, #203; reports/M2-ml-agent.md@a9ece55; reports/M2-eval.md@df61fc8; reports/T43-eval.md@07a141e; reports/T44-c1-eval.md@f04df58; proposals/E1-revised.md@f05a7ab (not needed for this task; D3 and D4 noted); reports/M3-F-ml-agent.md; reports/M3-F-c-ml-agent.md@471300f
source_branch: ml/M5
source_commit: 3419542 (base experiment/scroll 0fef4a5)
reviewed_commit: n/a
verdict: n/a
---

# M5: ml-agent report

Status: done. No training, no optimiser step, no H7, no held-out read, no weights written.

## Work completed
1. `baseline-disguise` and `baseline-weapon` are training opponent kinds, reachable by `--opponent-mix`. `OPPONENT_KINDS` is now `("baseline", "snapshot", "baseline-disguise", "baseline-weapon")` and the mix counter of a non-default mix is built from it (the M2-eval follow-up).
2. The default (no `--opponent-mix`) is unchanged: same `plan_opponents` draws from the primary RNG, same two-key counter `{"baseline","snapshot"}`, same log keys, same `config.json`. The existing pre-M2 equivalence tests (250 updates, 3 seeds, RNG state compared) and the M3 digests still pass.
3. The no-snapshot rule is explicit and logged (below).
4. `tools/rl/m5_measure.py`: zero-update measurements (sampling, divergence, throughput).

## The no-snapshot rule (decision #203: never silently redistribute)
`train.NO_SNAPSHOT_RULE`: the snapshot weight is not redistributed. While the pool is empty, a draw of `snapshot` is played by baseline-4 (`baseline`), the sealed no-snapshot opponent. The other weights are never renormalised, so the specialists keep their approved 15 % and 10 % at every update.
- The kind is drawn from the full weight list whether or not a pool exists, so the draw stream does not depend on pool state except through the pool-index draw of a real snapshot game.
- Visibility, non-default mixes only (the default log is byte-identical): `config.json` gets `opponent_rule`; every `log.jsonl` row gets `opponent_mix` (what was played, 4 keys), `opponent_sampled` (what was drawn), `opponent_substituted` (e.g. `{"snapshot": 8}`) and `snapshot_pool_size`; the first substitution prints one line to stderr.
- Behaviour change to flag, in a path that no approved run has used: before M5, a non-default mix with an empty pool silently dropped `snapshot` and renormalised the rest (for the proposal that would have been 50/30/20 over baseline/disguise/weapon). For two-kind mixes the played result is the same; for three or more it differs. This was the silent redistribution #203 forbids.
- The alternative (renormalise, but log it) would give the specialists 30 % and 20 % for the first five updates. I chose substitution because it keeps the approved shares and matches the sealed rule.

## Measurements (zero-update; `PYTHONPATH=. uv run --all-extras python -m tools.rl.m5_measure`, JSON at `tools/rl/logs/m5/measure.json`, uncommitted)
Conditions: 16 episodes per update (default), `snapshot_every` 5, pool 6, mix 25 baseline-4 / 15 disguise / 10 weapon / 50 snapshot, seed 0, primary stream untouched, mix stream `seed ^ MIX_STREAM_XOR`.

**Effective sampling frequencies per update (expected, 16 episodes):**

| | baseline-4 | disguise | weapon | snapshot |
| --- | --- | --- | --- | --- |
| pool present | 4.0 | 2.4 | 1.6 | 8.0 |
| pool empty (rule above) | 12.0 | 2.4 | 1.6 | 0 (8.0 drawn, substituted) |

Measured over the first 100 updates (1,600 episodes), seed 0: played 28.0 / 14.5 / 8.7 / 48.8 %; drawn 25.1 / 14.5 / 8.7 / 51.8 %; 47 episodes substituted. Sampling noise is large per update: a weapon opponent appears in 1.6 of 16 episodes on average and in none of them 18.5 % of updates (0.9^16); the mix is a long-run share, not a per-update guarantee. In 9,600 simulated episodes (test) every share is within 2 points of its weight.

**Snapshot availability:** the first snapshot is added after update 5, so updates 1 to 5 (80 episodes, 5 % of the 100-update completion floor) have none; updates 6 onward draw from a pool that grows to 6 (every 5 updates). Under the sealed default those updates are all baseline-4; under the proposal they are 75 % baseline-4, 15 % disguise, 10 % weapon.

**Determinism:** same seed gives identical plans; a different mix seed changes them; the primary RNG state is unchanged by a non-default mix (tests).

**Behavioural divergence of each specialist from baseline-4 on training starts.** Learner: the update-0 network (hidden 64x64), sampled stochastically ("PPO-like at the start of training"); all 64 distinct training combos (16 pairs x seat x start slot), 4 learner streams each, 256 paired games per specialist, same seed and learner stream against baseline-4 and the specialist, full duels. Not V7; no held-out data.

| | opponent input differs from baseline-4 (first diverges at decision, median / range) | final state differs | outcome differs | ground-ground / ground-ledge / ledge-ledge, state differs |
| --- | --- | --- | --- | --- |
| baseline-disguise | 46.9 % (42.5; 8 to 170) | 46.1 % | 7.8 % | 57.8 / 31.3 / 37.5 % |
| baseline-weapon | 21.1 % (40; 12 to 348) | 21.1 % | 3.9 % | 18.8 / 28.1 / 18.8 % |

Opponent macro shares are close to baseline-4's (SEARCH 61 to 65 %, STRIKE 25 to 26 %); the disguise seat BLENDs 2.4 % against 0.6 %, the weapon seat FOLLOWs 2.7 % against 1.7 %. Learner results against baseline-4 / disguise / weapon: 26 / 30 / 26 wins of 256, no draws except 2 against the weapon seat. Caveats, stated plainly: the update-0 learner loses 88 % of games in about 800 frames, so the game rarely reaches the situations where the specialists differ (T44-c1: weapon divergence is throw-only; T43: disguise helps in B2 and F5-b and regresses on V7-3 and V7-8). A learner that survives longer would likely diverge more; I did not measure it (that needs a trained policy). Divergence here is not V7's limited divergence assumed, but it is bounded by the weak learner. Frames per episode are close across kinds (795 / 774 / 830).

**Per-opponent diagnostic attribution:** `diag.aggregate` already keys cells by `ep["opponent"]`; `log.jsonl` `diag.stochastic_train.by_opponent` now has cells for `baseline-disguise` and `baseline-weapon` (tested: cell counts equal the played mix per update). The per-update greedy eval is always against baseline-4, unchanged.

**Throughput:** seconds per episode, update-0 learner, one process: baseline-4 0.091, disguise 0.090, weapon 0.095, snapshot 0.127. Expected cost per episode: sealed default after the pool exists 0.109, proposed mix 0.109 (equal to rounding); before the pool 0.091 sealed against 0.092 proposed. No measurable effect from the specialists. These are rollout times with a short-lived untrained learner; a trained learner's episodes are longer for all kinds alike.

## Recommended distribution (for Saad's approval; nothing is approved)
Keep 25 / 15 / 10 / 50 and the substitution rule. Evidence: it preserves the approved 50 % self-play and 50 % scripted split (#183) and only divides the scripted half; both specialists measurably change play on training starts (disguise about 2x as often as weapon, so the smaller weapon share is consistent with its narrower, throw-only difference); no throughput cost; the unavailable-snapshot period is five updates. Limits: all divergence evidence is against an untrained learner, specialist shares are noisy per update (1.6 weapon episodes on average), and no outcome benefit is claimed. If Saad wants more weapon exposure, 25 / 12.5 / 12.5 / 50 is the obvious variant; I have no evidence that favours it, so I do not recommend it. Changing the weights needs no code change (`--opponent-mix`); the proposed training command would be `--opponent-mix baseline=25,baseline-disguise=15,baseline-weapon=10,snapshot=50` (not run; training unauthorised).

## Paths
`tools/rl/env.py` (`SPECIALIST_KINDS`, `specialist_opponent`, `make_opponent` branches); `tools/rl/train.py` (`OPPONENT_KINDS`, `SEALED_KINDS`, `NO_SNAPSHOT_RULE`, `_plan`, `plan_opponents` wrapper, logging); `tools/rl/m5_measure.py`; `tests/test_M5_opponents.py` (19 tests, written first, failing before the code: 14 failed, 5 passed). Three assertions in existing tests that stated "specialists not wired" or the 2-key counter were updated, one-line each: `tests/test_M2_opponent_sampling.py` (2 tests), `tests/test_M2_qa_independent.py` (2 tests); QA should review these edits. Unchanged: `agents/rl/**`, `pop/**`, `agents/*baseline.py` (`git diff 0fef4a5 -- agents/rl pop` is empty), rewards, hyperparameters, observation (251 features), action slots (RIG_TRAP masked).

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Opponent registration, counter from `OPPONENT_KINDS` | yes | `test_kinds_are_registered_in_order`, `test_non_default_counter_is_built_from_opponent_kinds` |
| 2 | Default byte-identical | yes | M2 equivalence tests pass unchanged; `test_default_log_row_and_config_have_no_m5_keys`; M3 digests pass |
| 3 | Actual sampling frequencies | yes | tables above; `test_effective_frequencies_with_a_pool_match_the_weights` |
| 4 | Deterministic under fixed seeds | yes | `test_sampling_is_deterministic_under_a_fixed_seed...` |
| 5 | Snapshot availability and explicit no-snapshot behaviour | yes | rule section; `test_no_snapshot_*`, `test_the_rule_and_the_substitution_are_logged` |
| 6 | Per-opponent attribution | yes | `test_diagnostic_attribution_is_per_opponent_kind` |
| 7 | Behavioural diversity on training scenarios | measured, bounded | divergence table and caveats |
| 8 | Observation/action boundaries unchanged | yes | `test_observation_and_action_boundaries_are_unchanged`; empty diff on `agents/rl`, `pop` |
| 9 | Throughput effect | measured | throughput paragraph |

## Tests run
```
uv run --all-extras pytest -q tests/test_M2*.py tests/test_M3*.py tests/test_M5*.py tests/test_rl_train.py tests/test_t28prep_train_starts.py
153 passed in 59.55s
```
Run after the code commit f0a6036. Full suite not run (brief: targeted only). The M5 tests stub `ppo.update`; they run short fixed-policy rollouts (`max_frames` 30), no optimiser step.

## Known limitations
- Divergence evidence uses the update-0 network only; a trained learner is not measured. Seed-level variation of scripted opponents is nil (T44: seeds do not vary scripted play), so streams vary the learner only.
- `measure.json` is not committed (training logs stay uncommitted); regenerate with the command above (about 3 minutes).
- Gate 2 applies: this wires opponents into training and sets how the mix behaves before snapshots exist.
