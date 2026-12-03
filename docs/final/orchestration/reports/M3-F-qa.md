---
handoff_id: HO-M3-F-qa
task_id: M3-F
date: 2026-12-03
from: qa
to: evaluation-specialist
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id)
consumed: docs/final/orchestration/reports/M3-F-ml-agent.md@0ab6f2c; docs/final/orchestration/tasks/M3-F-qa.md@1647d76
source_branch: gate/M3-F-qa
source_commit: see git log (this report is committed with tests/test_M3F_qa_independent.py)
reviewed_commit: 0ab6f2c
verdict: ACCEPT WITH NOTES
scope: Gate 1 for M3-F diagnostic follow-ups (#202 item 4)
next_action: evaluation-specialist Gate 2; Saad rules on the three existing-test edits
student_decision_required: no
---

# M3-F: QA report (Gate 1)

Verdict: **ACCEPT WITH NOTES**. No blocker or major finding. No production code or existing test touched by QA.

## Scope check
`git diff --name-only 852d1d7..0ab6f2c`: `tools/rl/diagnostics.py`, `tools/rl/env.py`, `tools/rl/train.py`, `tests/test_M3F_followups.py` (new), `tests/test_M3_qa_metrics.py`, `tests/test_M2_qa_independent.py`, the ml-agent report. Nothing under `pop/`, `agents/`, `server/`, `evaluation/`, CI or weights. No images.

## Acceptance criteria -> evidence
| Criterion | Met? | Evidence |
| --- | --- | --- |
| Three follow-ups (start order, frames since rival seen, 25/1 default broad check) | yes | Read the diff. `learner_first` in `diag`, `order`, `by_order`, `by_pair_order`; `frames_since_rival_seen` = `frames - (last-1)*6`, `None` if never seen; defaults 25/1 with CLI following. QA tests `test_frames_since_seen_formula_and_never_seen_is_none`, `test_real_play_probe_invariants_and_determinism` (real engine, both seats and orders, same seed twice, `1<=first<=last<=decisions`) |
| Metric keys preserved, historical comparability | yes | `test_old_aggregate_is_a_subset_of_new_on_identical_episodes`: the 852d1d7 `diagnostics.py` is extracted from git, run on 300 identical synthetic episodes, and every key and value of its `aggregate(by_pair=True)` is present and equal in the new one; the only new top-level blocks are `by_order`, `by_pair_order`. Log row keys: ml-agent `test_log_row_has_new_keys_and_keeps_old_ones` |
| Equivalence proof vs aa2c0dd digests | yes | `tests/test_M3_qa_equivalence.py` unchanged since M3 (GOLDEN digests from aa2c0dd) passes under the new 25/1 default; ml-agent `test_default_stream_and_rows_unchanged_with_every_follow_up_on` passes. The broad pass uses `mapper` with greedy `rng_seed=0` and no trainer RNG (read in `train.py`) |
| Stalemate = `draw:time_up` only, aborts separate | yes | `test_partitions_and_stalemate_abort_identities` (aborted-with-`draw:time_up` outcome string is `aborted`, not a stalemate; `stalemates == time_up_after_sight + no_rival_sight_time_up`) |
| Duplicate labelling | yes | `duplicate_label` read; `test_duplicate_label_counts_distinct_combos`; label on `greedy_eval` and `broad_greedy_eval`, none on the sampled training block |
| Overhead re-measured | yes, see below | independent run |
| No training, no H7, no heldout | yes | none run |

## Test results (real lines)
```
uv run --all-extras pytest -q tests/test_M3F_followups.py tests/test_M3_diagnostics.py tests/test_M3_qa_metrics.py tests/test_M3_qa_equivalence.py tests/test_eval_M3_pool.py tests/test_M2_qa_independent.py
73 passed in 43.51s
uv run --all-extras pytest -q tests/test_M3F_qa_independent.py
6 passed in 0.40s
```
Full suite not run (brief).

## Overhead (independent, no learning)
`time.process_time`, 8 episodes, random-init 64x64 actor, baseline opponent, `max_frames` 1200, diagnostics on, 1 warm-up + 7 repeats, old tree = `git archive 852d1d7`, load not controlled, two interleaved rounds:
- old: median 0.599 s / 0.670 s; new: median 0.615 s / 0.704 s. About +3 to +5 % per episode, with run noise of similar size (ranges overlap). ml-agent measured about +1 %. The per-episode cost is small and the same order as noise; the broad pass (64 full greedy duels per 25 updates, ml-agent: 10.8 s CPU) is the real cost and I did not re-time it, since it needs no new code path.

## Existing-test edits (FLAG FOR SAAD, not ruled)
Three assertions changed in existing tests, confirmed by diff to be the only edits to existing tests:
1. `tests/test_M3_qa_metrics.py`: `broad_eval_every == 0` -> `== 25` (one token). The "plan disjoint" checks below it are untouched.
2. `tests/test_M2_qa_independent.py` (equal-training-plan test): config comparison now excludes `broad_eval_every` and `broad_eval_seeds` on both sides. Minimal, but note it weakens the check for those two keys only; the new 25/1 values are asserted elsewhere (`test_default_cadence_is_25_with_one_seed_and_cli_matches`).
3. `tests/test_M2_qa_independent.py` (CLI parity test): when the flag is absent from argv the expected value is the new default.
Assessment: each is the minimal consequence of changing the default to 25/1 (ml-agent says 11 tests failed before; I did not re-verify that number). Alternative with no existing-test edits: keep the default opt-in (0/2) and pass `--broad-eval-every 25 --broad-eval-seeds 1` on runs. That is Saad's call; QA does not rule.

## Findings
- [minor] `tools/rl/diagnostics.py` `frames_since_rival_seen` is 6 x decision index (approximate) and about 0 when the rival is in view at the end; correct only read together with `max_unseen_gap_frames` (ml-agent also notes this). Not a defect.
- [minor] With broad pass default-on, a time-capped run completes fewer updates for the same wall clock (ml-agent caveat). Decision for the orchestrator/Saad.
- [minor] `duplicate_label` counts distinct `(pair, seat, order)`; with 1 seed over 64 combos `repeated_games` should be 0 in the broad block. Not asserted by QA on a real broad pass (would cost about 11 s per pass; skipped).
- No reproduced defects.

## Not checked
Full suite; a real broad pass end to end through `train()` (ml-agent test patches the optimiser and runs 26 updates with stubs); the broad-pass wall-clock cost; any learning behaviour.
