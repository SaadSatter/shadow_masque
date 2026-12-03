---
handoff_id: HO-M2-ml-agent
task_id: M2
date: 2026-12-03
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M2.md@ea9b212; docs/final/orchestration/reports/M1-ml-agent.md@ca868ef; docs/final/orchestration/reports/M3-eval.md@4dc8609
source_branch: ml/M2
source_commit: see `git log -1 --format=%H -- tools/rl/train.py tests/test_M2_opponent_sampling.py` on ml/M2 (the work commit; this report is in the same or the next commit)
reviewed_commit: n/a
verdict: n/a
scope: configurable opponent sampling in tools/rl/train.py; default = sealed config, proven without learning
next_action: qa reviews mechanism and equivalence proof; evaluation-specialist (Gate 2) afterwards
student_decision_required: no (no non-default mix is proposed or run; any such mix needs Saad)
---

# M2: ml-agent report

Status: done. Base `ml/M3` 4dc8609. No training run, no non-default run, no `evaluation/heldout/**`, no weights touched, no reward/draw/hyperparameter/inference/architecture/contract/eval-set change. Only `tools/rl/train.py` and one new test file changed.

## Work completed
- `plan_opponents(cfg, pool, rng, episodes, rng2=None) -> (plans, mix)`: the per-update planning loop factored out of `train()`. Default path is the pre-M2 code, same draws from `rng` in the same order (one `random()` per episode once the pool exists, one `integers` per snapshot game).
- New `TrainConfig.opponent_mix: tuple = ()` (the named hook, `((kind, weight), ...)`). Non-empty draws only from a second stream `default_rng(seed ^ MIX_STREAM_XOR)`; `rng` is untouched (tested). `rng2` is created only when `opponent_mix` is set.
- `OPPONENT_KINDS = ("baseline", "snapshot")`. `baseline-disguise` / `baseline-weapon` / anything else raises `ValueError` naming the kind; nothing new is wired. With an empty pool a mix skips `snapshot` (falls back to baseline).
- `snapshot_prob`, `snapshot_pool`, `snapshot_every` already existed as fields with the sealed values; they are now validated (`prob` in [0,1], pool >= 1, every >= 1, mix weights >= 0 and sum > 0) and exposed as `--snapshot-prob`, `--snapshot-pool`, `--snapshot-every`, `--opponent-mix kind=w,kind=w`. `main()` split into `build_parser()` (defaults read from `TrainConfig()`) and `config_from_args()`.
- Tests were written first (19 failed against 4dc8609), then the change.

## Paths
- `tools/rl/train.py` (changed)
- `tests/test_M2_opponent_sampling.py` (new, 19 tests)
- this report

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Fields and CLI flags, defaults = sealed, no flag = no change | Yes | `test_defaults_are_the_sealed_values`, `test_cli_without_flags_builds_the_default_config` (`TrainConfig() == config_from_args(parse([]))`) |
| 2 | Named hook for further kinds, not wired | Yes | `opponent_mix`, `OPPONENT_KINDS`, `test_unwired_kinds_are_rejected_by_name` |
| 3 | Planning factored out as a function of `(cfg, pool, rng, episodes)` | Yes | `plan_opponents` (`rng2` only for the non-default mix) |
| 4 | Extra randomness from a second stream, primary order untouched | Yes | `test_opponent_mix_uses_a_second_stream_and_leaves_the_primary_untouched`; `test_non_default_snapshot_prob_keeps_the_primary_call_order` |
| 5 | No-learning proof, >= 200 updates, fake pool: opponents, seeds, starts, RNG state equal pre-M2 | Yes | `test_default_plan_equals_pre_m2_over_250_updates` (seeds 0, 3, 17; 250 updates x 16 episodes; fake pool grows every 5 updates, capped at 6; compares the full plans, mix and `rng.bit_generator.state` after every update against a verbatim copy of the 4dc8609 loop) |
| 6 | M3 equivalence tests still pass | Yes | `tests/test_M3_qa_equivalence.py` golden digests unchanged (run below) |
| 7 | `summary.json` keys pinned | Yes | `test_zero_update_train_pins_summary_keys_and_records_config` pins 13 keys; `test_t41_completion.py` still passes |
| 8 | Failing tests first | Yes | 19 failed before the change, 19 passed after |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_M2_opponent_sampling.py
19 passed in 0.40s   (before the change: 19 failed in 3.15s)
uv run --frozen --all-extras pytest -q tests/test_M2_opponent_sampling.py tests/test_M3_qa_equivalence.py tests/test_M3_diagnostics.py tests/test_M3_qa_metrics.py tests/test_t41_completion.py
60 passed in 21.63s
```
Targeted only; full suite not run (#190, the orchestrator runs it at Gate 3). M2's own tests take no optimiser step (`ppo.update` is a stub that fails the test, or is never reached with `max_iters=0`). Disclosure: the existing M3 test `tests/test_M3_diagnostics.py::test_log_rows_keep_every_existing_key_and_add_diag` runs one real update on 4 episodes with an 8x8 net into a tmp dir (as it did on M3); that is the only optimiser step in the commands above, and it is a pre-existing unit test, not a training run.

## Findings
- [note] `opponent_mix` weights are over kinds, so `{"snapshot": 1.0}` on an empty pool silently becomes all-baseline (documented in code, tested). A real non-default run should log the realised `opponent_mix` per update, which it already does (`mix` in the log row).
- [note] `config.json` now includes `"opponent_mix": []` (an added key; `config.json` is not pinned by any test).
- [note] The pre-M2 equivalence rests on a verbatim copy of the old loop inside the test file, plus the M3 golden digests for the end-to-end path. Neither proves anything about non-default behaviour, which is out of scope.

## Known limitations
No non-default mix has been run; its statistics are unmeasured. The snapshot choice inside a non-default mix is uniform over the pool, as in the default.

## Unresolved findings
None.

## Requested next action
QA: review the equivalence test and the diff of `tools/rl/train.py` (task dict keys: `reward`, `max_frames`, `diagnostics` still passed; the M3 harness hashes them). Gate 2 applies (touches training configuration). Orchestrator: full suite once when the slot is free.

## Student decision required
No. A non-default opponent distribution would need a separate proposal to Saad (#196 to #198).
