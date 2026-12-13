---
handoff_id: HO-M5-qa
task_id: M5
date: 2026-12-03
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/M5-ml-agent.md@d8fd778 (with tasks/M5-qa.md on origin/main d00d628)
source_branch: gate/M5-qa
source_commit: see the commit that adds this file (tests + report); base d8fd778
reviewed_commit: d8fd778f0393233282589c2974c2b09c1448831b
verdict: ACCEPT WITH NOTES
scope: M5 wiring of baseline-disguise / baseline-weapon into train.py opponent mixes, no-snapshot rule, measurements
next_action: Gate 2 (evaluation); Saad to rule on flags A and B below
student_decision_required: yes (flags A, B; the mix weights are Saad's)
---

# M5: QA report

Status: done. No training, no optimiser step, no H7, no paid call.

## Findings
No blocker, major or minor defect reproduced. Notes only:
- N1 (note) `tests/test_M5_opponents.py` and the report say the kind stream "does not depend on pool state except through the pool-index draw". Confirmed, and it matters: a real snapshot game consumes one extra `rng2` value, so a run with a pool and a run without one agree draw-for-draw only up to the first real snapshot game. The substitution itself consumes nothing. Not a defect; do not expect pool-on and pool-off plans to line up after that point.
- N2 (note) Source commit named in the handoff header is 3419542 while the report is at d8fd778 (report-only commit on top). Reviewed d8fd778; code is identical.
- N3 (note) Divergence table and throughput figures were not re-run (about 3 min, needs the update-0 network over 256 paired games); method read only. See "Not checked".

## Flags for Saad (not ruled)
**A. Four existing tests edited by the ml-agent.** Each checked against `git diff 0fef4a5..d8fd778`:
1. `test_M2_opponent_sampling.py::test_unwired_kinds_are_rejected_by_name`: loop list changed from (`baseline-disguise`, `baseline-weapon`, `nonsense`) to (`baseline-disguises`, `nonsense`); `OPPONENT_KINDS` set assertion widened to four kinds. Minimal consequence of the approved wiring: the two names are now valid, and a misspelling keeps the "rejected by name" intent.
2. `test_M2_opponent_sampling.py::test_mix_with_empty_pool_falls_back_to_baseline`: expected counter gains two zero keys. Minimal consequence (counter is now built from `OPPONENT_KINDS`, the M2-eval follow-up); the played result (16 baseline) is unchanged.
3. `test_M2_qa_independent.py::test_mix_requires_rng2_and_empty_pool_yields_baseline_only`: same two zero keys. Minimal, same reason.
4. `test_M2_qa_independent.py::test_unwired_kinds_raise_in_every_entry_point`: parametrisation drops the two now-valid names and adds `baseline-disguises`. Minimal; the `match="not wired"` check is kept.
No assertion was weakened beyond what the wiring requires. All four still pass.

**B. Substitution rule changes the old non-default empty-pool behaviour.** Confirmed by reading `_plan` against 0fef4a5: old code dropped `snapshot` and renormalised the remaining weights; new code keeps all weights, plays baseline-4 for a snapshot draw while the pool is empty, and logs it. For two-kind mixes (baseline+snapshot) the played result is the same; for three or more it differs (specialists 15 / 10 % instead of 30 / 20 %). Per #203 this is the required direction (no silent redistribution). Confirmed no approved run used a non-default mix. Saad to confirm the rule (substitute versus renormalise-and-log).

**M4-FA G2 (`paired_table` hook in train.py): not addressed.** `git grep paired_table` on d8fd778 finds nothing in `tools/` or `tests/`, and the M5 diff does not touch any reporting hook. Still open for whoever takes it.

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | `baseline-disguise` / `baseline-weapon` registered | yes | `OPPONENT_KINDS` = 4 kinds in order; `env.specialist_opponent`, `make_opponent` build fresh controllers; CLI parses the proposed mix (`test_M5_opponents.py`, 19 pass) |
| 2 | Default byte-identical to sealed plan | yes | My `test_default_plans_match_the_sealed_code_draw_for_draw`: loads 0fef4a5 `train.py` via `git show`, compares plans (opponent, starts, seeds, seat, first) and primary RNG state over 60 updates x 3 seeds with a growing pool; 2-key counter. `test_default_run_has_two_key_counter_and_no_m5_keys`. Existing M2 equivalence and M3 digest tests pass. Two-kind non-default mix with a pool also matches old code |
| 3 | Sampling frequencies (independent re-measure) | yes | See table below; matches the ml-agent to the decimal |
| 4 | Deterministic under fixed seeds | yes | `test_plan_determinism_and_primary_rng_untouched`; same plans, primary `rng` state unchanged |
| 5 | No-snapshot rule explicit, logged, no renormalisation | yes | `test_end_to_end_stub_run_logs_and_stderr` (3-update stub run): `config.json.opponent_rule`; each row has `opponent_mix`, `opponent_sampled`, `opponent_substituted`, `snapshot_pool_size`; played = sampled adjusted only on snapshot/baseline; specialist counts equal sampled counts; stderr line exactly once. 4000-episode empty-pool plan: 75 / 15 / 10 % (not 50/30/20); all-snapshot mix with empty pool is all baseline, 16 counted |
| 6 | Per-opponent diagnostic attribution | yes | ml-agent's `test_diagnostic_attribution_is_per_opponent_kind` passes; `diag.stochastic_train.by_opponent` keys follow the played mix |
| 7 | Observation (251) and action slots unchanged | yes | `git diff --name-only 0fef4a5..d8fd778` touches only `tools/rl/{env,train,m5_measure}.py`, two M2 tests, `tests/test_M5_opponents.py`, the M5 report; `agents/rl`, `pop` untouched; `N_FEATURES == 251` asserted; specialist opponent spec is `{"kind": ...}` with no state |
| 8 | Throughput plausible | plausible, not re-run | 0.09 s/episode for scripted, 0.127 for snapshot is consistent with a scripted controller costing about the same as baseline-4; expected cost per episode equal to rounding. Scope within permitted paths |
| 9 | Divergence method | method sound, numbers not re-run | Paired design (same seed and learner stream against baseline-4 and the specialist, 64 training combos x 4 streams) isolates the opponent; caveat stated by the ml-agent (update-0 learner loses 88 % in about 800 frames) is the correct limit; I accept it as bounded evidence only |

### Independent sampling re-measure (zero updates, seed 0, mix stream `seed ^ MIX_STREAM_XOR`, 100 updates x 16 = 1,600 episodes, pool 0 for updates 1-5 then growing to 6)
| | baseline-4 | disguise | weapon | snapshot |
| --- | --- | --- | --- | --- |
| played | 28.0 % | 14.5 % | 8.7 % | 48.8 % |
| drawn | 25.1 % | 14.5 % | 8.7 % | 51.8 % |
47 episodes substituted. Equal to the ml-agent's figures. Expected with pool: 4.0 / 2.4 / 1.6 / 8.0 per update; empty pool: 12.0 / 2.4 / 1.6 / 0 (8.0 substituted).

## Tests
```
uv run --all-extras pytest -q tests/test_M2*.py tests/test_M3*.py tests/test_M5*.py tests/test_rl_train.py tests/test_t28prep_train_starts.py
153 passed in 74.08s   (d8fd778, before my file)
uv run --all-extras pytest -q tests/test_M5_qa_independent.py tests/test_M5_opponents.py tests/test_M2_opponent_sampling.py tests/test_M2_qa_independent.py
80 passed in 6.22s     (with my 9 new tests)
```
My new file `tests/test_M5_qa_independent.py` (9 tests) has one redundant tautological clause in the 4000-episode assertion; harmless. Full suite not run (orchestrator holds the slot).

## Not checked
- Divergence and throughput numbers (not re-run; 3 minutes and an untrained network, ml-agent method read only).
- CI workflows (no change in the diff).
- Full suite; any trained policy; H7.
