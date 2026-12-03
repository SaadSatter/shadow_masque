---
handoff_id: HO-M3-F-ml-agent
task_id: M3-F
date: 2026-12-03 13:20 ET
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M3-F.md@1efcf8c; reports/M3-ml-agent.md@7dac1b0; reports/M3-qa.md@fb05385; reports/M3-eval.md@4dc8609 (N2, N3, N4, N6)
source_branch: ml/M3-F
source_commit: see the commit that adds this file (git log -1 ml/M3-F); code and tests are the parent commit
reviewed_commit: n/a
verdict: n/a
scope: M3 diagnostic follow-ups (#202 item 4): default broad greedy check every 25 updates (1 seed), learner start order, frames since the rival was last seen, duplicate labels
next_action: qa verifies equivalence and the new keys; evaluation-specialist then Gate 2
student_decision_required: no
---

# M3-F: ml-agent report

Status: done. Base `experiment/scroll` 852d1d7. No training, no optimiser step (the tests that run `train()` patch `ppo.update` out or use `max_iters=0`), no H7, no `evaluation/heldout/**`, no weights, no paid calls. Logging only.

## Work completed
1. **Default broad greedy check.** `TrainConfig.broad_eval_every` 0 -> 25 and `broad_eval_seeds` 2 -> 1 (CLI defaults follow; `--broad-eval-every 0` switches it off). Tuning pairs only (the 16 `TRAIN_STARTS` pairs x 64 combos, dev seed 901000), as M3. I made it the default, not opt-in, because the broad pass uses only greedy games (`rng_seed=0`) in the main loop's `mapper`, draws nothing from the trainer RNGs and feeds nothing to the optimiser. The M3 equivalence proof still holds (tests below). Caveat: it adds wall clock, so a time-capped run completes fewer updates in the same seconds; per-update trajectories are unchanged (see overhead).
2. **Start order.** `play_episode` puts `learner_first` into `diag`; `episode_record` derives `order` (`first` / `second`; `unknown` if absent, never guessed). New blocks `by_order` in every aggregate and `by_pair_order` (key `pair|order`) in the broad block. This isolates the M3-eval N2 stall (both seats stall when starting second).
3. **Frames since the rival was last seen.** The probe records last sighting decision, decisions with the rival in view and the longest run of decisions without it. Per episode: `frames_since_rival_seen` (at termination; `None` if never seen), `max_unseen_gap_frames`, `rival_in_view_share`. Per cell: `frames_since_rival_seen` and `max_unseen_gap_frames` as a descriptive distribution (n, min, p25, median, p75, max, mean; no thresholds), `mean_rival_in_view_share`. Frame values are decision index x 6 (approximate, as in M3). "Seen" is still an undisguised `kind == "rival"` in the learner's own observation.
4. **N3 blind spot closed.** New cell keys `time_up_after_sight` (time-up with a sighting; `no_rival_sight_time_up` keeps its old meaning), `stalemates` (= `draw:time_up` only) and `aborts` (runner `max_frames` cap, counted separately though both are draws in W/D/L, N6).
5. **E1-1 label.** `greedy_eval` and `broad_greedy_eval` blocks carry `duplicates` = `{games, distinct_combos, repeated_games, note}`: deterministic repeats and re-evaluation at a fixed dev seed are duplicates, not independent evidence. The training block has none (it is sampled).

Every existing key and meaning is preserved (`eval_vs_baseline_tuning`, existing `diag` keys, `summary.json`). All new keys are additive.

## Paths
- `tools/rl/diagnostics.py`, `tools/rl/env.py` (one `diag` field), `tools/rl/train.py` (two defaults, two `duplicates` labels).
- `tests/test_M3F_followups.py` (new, 12 tests; written first, 11 of 12 failed before the change, the 12th is the equivalence test that must keep passing).
- **Existing tests edited (needs the orchestrator's note, they encode the old default 0/2 that #202 changes):** `tests/test_M3_qa_metrics.py` (one assertion `broad_eval_every == 0` -> `25`); `tests/test_M2_qa_independent.py` (two config-equality checks now ignore or expect only the two changed defaults; every other config key still compared against the frozen old module). If you prefer opt-in, revert `train.py` defaults and these two edits; nothing else depends on them.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Broad check every 25, one dev seed, tuning pairs | yes | `test_default_cadence_is_25_with_one_seed_and_cli_matches`; `test_default_update_cadence_triggers_only_on_multiples_of_25` (26 updates, exactly one trigger, 1 seed) |
| 2 | Equivalence proof holds | yes | `test_default_stream_and_rows_unchanged_with_every_follow_up_on` (QA's harness and GOLDEN digests from aa2c0dd: training tasks, optimiser inputs, old log rows equal with a broad pass every update); the four QA equivalence tests still pass |
| 3 | Start order logged and aggregated W/D/L | yes | `test_play_episode_records_start_order_in_diag`, `test_by_order_splits_wdl_and_partitions_n`, `test_unknown_order_is_labelled_not_guessed` |
| 4 | Frames since rival last seen at termination and distribution | yes | `test_probe_tracks_last_sight_and_longest_unseen_gap`, `test_episode_record_frames_since_last_seen_and_never_seen`, `test_cell_distribution_and_time_up_after_sight_blind_spot_closed` |
| 5 | Existing metric keys unchanged | yes | `test_log_row_has_new_keys_and_keeps_old_ones`, M3 `test_log_rows_keep_every_existing_key_and_add_diag`, QA metrics and pool tests all pass |
| 6 | Stalemate = `draw:time_up` only, aborts separate; duplicates labelled | yes | `test_stalemates_count_time_up_only_and_aborts_are_separate`, `test_duplicate_label_marks_deterministic_repeats` |
| 7 | Overhead measured | yes | next section |
| 8 | No training, no H7, no heldout | yes | none run or read |

## Overhead (no-learning)
Conditions: load average about 7 to 10, `time.process_time`, one process, random-init actor (hidden 64x64, no learning), baseline opponent, 8 episodes (`max_frames` 1200), 5 timed repeats after one warm-up, runs interleaved. Old = tree at 852d1d7 extracted to scratch.
- Old code, diagnostics on: 0.64 to 0.66 s, 0.63 to 0.72 s (two runs).
- M3-F code, diagnostics on: 0.63 to 0.66 s, 0.63 to 0.65 s.
- M3-F code, diagnostics off: 0.63 to 0.66 s, 0.63 to 0.66 s.
Medians all about 0.64 s per 8 episodes. The follow-up probe fields and the extra cell keys are within run-to-run noise (about +1 %, not distinguishable from 0). Aggregation of a 64-duel broad block took 0.005 s CPU in the main process.

Broad pass cost, which is the real new cost: 64 greedy duels (full length, no `max_frames`, random-init actor, one process) took 10.8 s CPU (11.0 s wall, 0.17 s per duel, mean 1679 frames; this is a timing fixture, the outcome mix is not evidence about anything). One pass per 25 updates. I did not time a rollout update, so I cannot give a percentage of a real run; with `workers=2` the pass uses the same pool as rollouts.

## Tests run
```
uv run --extra train --extra play pytest -q tests/test_M3F_followups.py
12 passed in 7.74s
uv run --extra train --extra play pytest -q tests/test_M3_diagnostics.py tests/test_M3_qa_metrics.py tests/test_M3_qa_equivalence.py tests/test_eval_M3_pool.py tests/test_M2_qa_independent.py tests/test_M3F_followups.py
73 passed in 41.59s   (after the two existing-test edits above; before them 11 failed, all on the old default 0/2)
uv run --extra train --extra play pytest -q tests/test_rl_train.py
8 passed in 32.26s
uv run --extra train --extra play pytest -q tests/test_rl_fix1_errors.py tests/test_eval_t19.py tests/test_rl_t17_withhold.py tests/test_M2_opponent_sampling.py tests/test_gate_T17_qa.py tests/test_eval_t28prep_review.py tests/test_gate_T16_qa.py
52 passed, 3 skipped
```
Full suite not run (orchestrator holds the slot).

## Findings
- [minor] `by_pair_order` exists only in the broad block (16 pairs x 2 orders, up to 32 keys of 64 games); the per-update `greedy_eval` is still the first 8 combos.
- [minor] `frames_since_rival_seen` uses the last decision with the rival in view, so a rival visible at the final decision gives about 0; the quantity answers "stalled while out of sight" only together with `max_unseen_gap_frames`. Not a threshold.
- [minor] With `--broad-eval-every 25` default, `config.json` of a new run records 25/1; old runs' configs record 0/2.

## Known limitations
Frame values approximate (6 x decision index). Nothing here says why a stall happens or whether the baseline never approached (M3-eval Gate 2 note: baseline behaviour is not logged). No performance claim.

## Unresolved findings
None.

## Requested next action
QA: confirm the equivalence digests and that the three edited existing-test assertions are the only edits to existing tests. Orchestrator: decide on the default (keep 25/1, or revert to opt-in); note the wall-clock cost under a fixed time cap.

## Student decision required
None.
