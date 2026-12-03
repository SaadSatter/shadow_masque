---
handoff_id: HO-M3-ml-agent
task_id: M3
date: 2026-12-03 00:30 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M3.md@3c958b1; reports/M1-ml-agent.md@ca868ef (section 7); reports/M1-eval.md@95cdc57 (N1, N4, N5)
source_branch: ml/M3
source_commit: 11831e9 (code and tests; this report is committed after it)
reviewed_commit: n/a
verdict: n/a
scope: logging-only training diagnostics in tools/rl (per-update greedy and stochastic W/D/L by opponent, pair group, seat; durations and end reasons; behaviour probes; optional wider greedy eval)
next_action: qa verifies the equivalence proof and the log keys; evaluation-specialist then judges the diagnostics against N1, N4, N5
student_decision_required: no
---

# M3: ml-agent report

Status: done. Base `experiment/scroll` aa2c0dd (never committed to). No training, no optimiser step (the equivalence test patches `ppo.update` out), no `evaluation/heldout/**`, no weights touched, no paid calls.

## Work completed
Added a read-only diagnostics layer. Each update row in `log.jsonl` gains one new key, `diag`, beside every old key. Aggregation runs in the main process from returned episodes (N5); workers only return a small per-episode `diag` dict. Default trajectories, training RNG stream, rewards, eval-set meaning (`eval_vs_baseline_tuning`, still the first 8 combos, seed 900000) and `summary.json` keys are unchanged (tests below). Throughput overhead is measured.

## Paths
- `tools/rl/diagnostics.py` (new): `EpisodeProbe`, `episode_record`, `cell`, `aggregate`.
- `tools/rl/env.py`: `TRAIN_KINDS` (pair group per `TRAIN_STARTS`, read from the committed distribution file), `TrainPolicy` probe hooks, `_Shaper.totals`, `play_episode(..., diagnostics=True)` adds the `diag` key.
- `tools/rl/train.py`: `TrainConfig.diagnostics=True`, `broad_eval_every=0`, `broad_eval_seeds=2`; CLI `--no-diagnostics`, `--broad-eval-every`, `--broad-eval-seeds`; `broad_eval_tasks`; the `diag` row key.
- `tests/test_M3_diagnostics.py` (new, 8 tests).

## What is logged (`row["diag"]`)
Three blocks, each an `aggregate()` with `all`, `by_opponent` (baseline, snapshot), `by_group` (ground-ground, ground-ledge, ledge-ledge), `by_seat`, `by_opponent_group`:
1. `stochastic_train`: the 16 training rollouts (sampled policy, all opponents).
2. `greedy_eval`: the per-update argmax eval (same games as `eval_vs_baseline_tuning`, so baseline only, pairs 0 and 1). Greedy and stochastic are separate blocks (M1-eval N1).
3. `broad_greedy_eval`: only when `update % broad_eval_every == 0`: all 16 pairs x 4 seat/start combos (64 distinct combos) x `broad_eval_seeds` dev seeds (default 2, seeds 901000+s; 128 greedy duels), with `by_pair` (16 keys). The old 8-game eval is kept as is (N4); broad eval errors add to `eval_policy_errors` and `policy_errors` (decision #47) only when it is switched on.

Each cell: n, wins, draws, losses, mean steps (macro choices) and frames, `ends` (win, loss, time_up, both_died, aborted), `no_rival_sight_time_up` (time-up draws in which the learner never saw an undisguised rival in its own observation: the stalemate signature that needs no hidden state). `all` and `by_opponent` add: macro share and WAIT share, mean policy entropy, episodes with rival sight, mean first-rival-sight frame and sight-to-end frames (decision index x 6, approximate), loop probes (distinct positions, decisions without moving, longest still run, longest same-macro run; raw values, no thresholds), disguise gained, armed gained and armed lost (proxies for pick-up/retrieval and for throwing; there is no throw macro), own hearts lost, and shaping totals (hearts dealt, hearts taken, disguise count, credit; only when shaping is on).

Not done: encounter-to-resolution is only "first rival sight to end of episode" (no contact definition without hidden state); opponent hearts and true throw/retrieval events are not in the learner's observation, so they are not counted.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Greedy and stochastic W/D/L separate | yes | `stochastic_train` vs `greedy_eval` blocks; `test_log_rows_keep_every_existing_key_and_add_diag` |
| 2 | By opponent, pair group and seat | yes | `by_opponent`, `by_group`, `by_seat`, `by_opponent_group`; `test_aggregate_separates_opponent_group_seat_and_end_reasons` |
| 3 | Duration, termination, timeout/stalemate | yes | `mean_steps`, `mean_frames`, `ends`, `no_rival_sight_time_up` |
| 4 | Broader greedy eval, 16 pairs, several seeds, configurable cadence | yes | `broad_eval_tasks`, `test_broad_eval_plan_covers_all_16_pairs_and_every_distinct_combo` (128 tasks); default 0 = off |
| 5 | Existing metrics and `summary.json` keys unchanged | yes | key-set assertions in the log-row test; `eval_vs_baseline_tuning.n` still 2 when `eval_episodes=2` |
| 6 | Default trajectories and RNG stream byte-identical | yes | `test_default_trajectories_and_rng_stream_equal_the_pre_M3_code`: two digests taken on aa2c0dd before any change, equal after (3 updates, 4 episodes each, snapshot opponents active, optimiser patched out). Also identical with `diagnostics=False` and with broad eval on (training rollouts only) |
| 7 | Overhead measured | yes | below |
| 8 | No training, no heldout | yes | none run; none read |

## Throughput overhead (no-learning)
`play_episode` against the baseline, 8 episodes (`max_frames` 1200, 205 macro choices), same process, alternating `diagnostics=False` / `True`, 5 repeats, CPU time (`time.process_time`). Wall time was unusable: machine load average was about 330 from other workers (wall 5 to 23 s for the same work).
- off: 2.15, 2.97, 2.36, 2.42, 2.14 s (median 2.358)
- on: 2.65, 2.99, 2.47, 2.55, 2.33 s (median 2.555)
- median overhead about +8 % CPU per rollout (run-to-run spread is of the same size; read it as "under about 10 %", not as a precise figure). The per-update aggregation in the main process is small next to the rollouts. Switching broad eval on costs 128 greedy duels per trigger; at `--broad-eval-every 25` over a run of about 700 updates that is about 28 triggers; the cost per duel was not timed here (load), so set the cadence with the M1 rollout rate in mind.

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_M3_diagnostics.py tests/test_rl_train.py
2 failed, 14 passed in 1108.76s   (first run; see below)
uv run --frozen --all-extras pytest -q tests/test_M3_diagnostics.py -k additive
1 passed, 7 deselected in 2.94s
uv run --frozen --all-extras pytest -q -rfs   (clean tree at 11831e9, one run)
1 failed, 2794 passed, 33 skipped, 6 xfailed, 21 warnings in 1987.75s (0:33:07)
FAILED tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back
uv run --frozen --all-extras pytest -q tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back   (re-run, load average about 15)
1 failed in 67.59s
same test on a detached checkout of base aa2c0dd (no M3 code), load average about 9
1 failed in 79.19s (call 77.89 s)
```
The first run's two failures: (a) my own test compared a numpy `masks` array with `==` (test bug, fixed, now passes); (b) `tests/test_rl_train.py::test_smoke_training_runs_logs_exports_and_loads_back` asserts wall time under 60 s and took about 500 s because the machine was at load about 330. It is a timing assertion (`time.time() - t0 < 60`), not a logic failure. In the final full run it failed again (the only failure of 2,794 passed). Re-run alone it took 67.6 s on M3 and 77.9 s on the unmodified base aa2c0dd under similar load, so the failure is pre-existing on this machine at present load and is not caused by M3 (M3 is not slower than base on that test). It needs a quiet machine or a relaxed bound; I did not edit an existing test.

## Findings
No findings in the code under review. Notes for QA and the Evaluation Specialist:
- [minor] Pair group is the distribution file's `kind` (three groups). Brief's "ground, ledge" maps to ground-ground versus the two ledge-containing groups; `by_pair` in the broad block gives the 16 individual pairs.
- [minor] `eval_policy_errors` includes broad-eval errors only when broad eval is on.
- [minor] The probe runs inside the worker's `choose` path but is wrapped in its own try/except, so a probe fault disables diagnostics for that episode and is never counted as a policy error.

## Known limitations
Approximate frames for first sight; proxies as above; shaping totals missing when `--no-shaping`; `broad_eval_every` default 0 means the sealed run recipe gets no wider eval unless the flag is passed (an orchestrator or Saad choice for the run command, ML-D1). No default cadence was chosen because that would change run length.

## Unresolved findings
None.

## Requested next action
QA: read `ml/M3` at the source commit, run `tests/test_M3_diagnostics.py`, and re-derive the equivalence digests on aa2c0dd with the harness `_record_digest` (it runs on the old code unchanged) if wanted. Evaluation Specialist: check the greedy/stochastic split answers N1 and N4. Orchestrator: choose `--broad-eval-every` for the Dec 5-6 run if Saad authorises it.

## Student decision required
None.
