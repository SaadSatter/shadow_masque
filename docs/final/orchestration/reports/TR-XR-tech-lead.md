---
handoff_id: HO-TR-XR-tech-lead
task_id: TR-XR
date: 2026-12-03 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/TR-XR.md@a9092df (origin/main); proposals/TR-X-greedy-vs-sampled.md@769e06c; reports/TR-X-review.md@d7061a5; reports/M4-FA-eval.md@41c21fc; reports/M4-FA-c2-qa.md@e09a88b (as cited by the brief); docs/final/evaluation/PROTOCOL-E1-revised.md; DECISIONS-2026-11-28.md row 205
source_branch: task/TR-XR
source_commit: db89aaec8b0a05845d71f7db52608698395df7f8
reviewed_commit: n/a
verdict: n/a
scope: greedy-versus-sampled experiment runner for Option 1 (baseline-4 only, 1,584 games); synthetic fixtures and a bounded smoke only; no full experiment, no training, no H7
next_action: QA reviews the runner against the protocol, then Evaluation Specialist Gate 2, then Gate 3; the experiment itself waits for an approved checkpoint
student_decision_required: no
---

# TR-XR: tech-lead report

Status: done. Base `experiment/scroll` at 5942015. Branch `task/TR-XR`. No engine, encoder, policy, sampler, trainer or test-of-others change: two new files plus this report.

## Work completed
- New `evaluation/greedy_vs_sampled.py`: the runner for protocol sections 2 to 8, Option 1 only. Tests first (`9bade6b`, failing on import), then the module (`db89aae`).
- It plans the 1,584 games (tuning 32 + 2x32x16 = 1,056; V7 16 + 2x16x16 = 528) plus the 48 greedy seed-30015 repeats, plays them on the existing `VersusRunner` with default limits and the shipped `PolicyMacro` (arm G is `sampler=None`; S1 and S05 add the committed `SeededSampler`), and writes one JSON line per game (resumable).
- It builds the section 6 tables with the existing `evaluation/e1_reporting` helpers, the approved headline comparison and the section 8 outcome row, fallback counts per arm, table and seat, latency, and measured per-game cost with a runtime projection.
- Greedy stays the shipped default: nothing here changes `agents/rl/*`, no flag or env var enables sampling elsewhere.

## Design notes (where I had to choose)
- **Condition identity.** `e1_reporting` keys a condition by (start, seat, opponent). The tuning table has two start orders, so the adapter puts `"<seat>/<order>"` in the seat field; the start id stays the cluster.
- **Tuning table** = `tools/rl/env.COMBOS` over `TUNING_STARTS` (ids `T0` to `T7`); **V7 table** read through `evaluation.spec.load_scenario_file(validation_b.json, "tuning")`. Condition id `<table>/<start>/<seat>/<order>`; V7 order is `-`. The gate subset sorts these strings and takes 16 per table (outcome-blind).
- **Runner.** `VersusRunner(factory, {subject, baseline}, decision_every=6, limits=VersusLimits(max_frames=...))`: shipped defaults (deepcopy, threaded, 5 s timeout), as the protocol says "as shipped". Json/unthreaded mode gave identical hashes in a probe but is not used.
- **Sampler seed.** The sampler's episode seed is whatever `PolicyMacro.reset` receives, the runner's `controller_seed(seed, seat, None)`, so it is deterministic from the game seed and seat. Unchanged M4-FA behaviour.
- **Replay gate items** (`replay_gate`): same process twice (state hash and a decision-level trace hash, latency excluded); fresh processes with `PYTHONHASHSEED` 1 and 2 against the in-process result; greedy path (our controller against `make_rl_rival(sampling=None)`, plus `sampler is None`); replay without the policy (`pop.versus_runner.replay` from recorded inputs reproduces the final-state hash); liveness (different seeds differ; a change in a masked-out logit changes nothing); stream independence (a second seat's draws between A's draws leave A's choices identical). Items 3, 5 and 6 are structural checks on the slice, and `GREEDY_GOLDEN` stays a unit test (P2), not repeated in the gate. A skipped item is not a pass.
- **Gate is enforced, not advisory.** `build_report` returns `{"readable": False, "reason": "replay gate not passed"}` for S1 and S05 unless `gate.passed`; `run` refuses without a passed `gate.json` for the same weights SHA.
- **Refusals.** Any opponent but baseline-4 (specialists, model, wait, H7); any path with a `heldout` part or named `H6.json`, `H7.json`, `ledger.jsonl` (weights, output, anything); missing weights SHA; run-1 weights (`INVALID_FOR_ENCODER`); V7 before the tuning table is complete and a `--tuning-commit` is given and resolves; a projection over 10 minutes without a quoted `--approval`. The module imports neither `evaluation.manifest` nor pygame (tested). Nothing opens `evaluation/heldout/**`.
- **Outcome table.** `classify_cell` follows section 8 with exact (Fraction) comparison, strict inequalities; greedy repeat mismatches and a failed gate give "Unreadable". Cross-cell text is the fixed catch-all; no cross-cell summary is computed.
- **Latency.** Per-game summary (n, median, p95, max, sum) of the subject seat's decision latency from the runner's own clock, stored per row; the report aggregates conservatively (mean, median of game medians, max of game p95, max).

## Paths
- `evaluation/greedy_vs_sampled.py` (new, about 870 lines)
- `tests/test_TRXR_runner.py` (new, 49 tests)
- `docs/final/orchestration/reports/TR-XR-tech-lead.md` (this report)

CLI: `python -m evaluation.greedy_vs_sampled {plan,gate,smoke,run,report}` (`digest` is internal). Output default `evaluation/runs/greedy-vs-sampled` (that folder is gitignored by `evaluation/runs/.gitignore`).

## Acceptance criteria to evidence
| # | Criterion (brief) | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Option 1 only, baseline-4, 1,584 games, arms G/S1/S05, seeds 30000 to 30015 | Met | `test_fixed_seeds_and_arms`, `test_conditions_and_game_counts` (1,056 + 528; +48 repeats) |
| 2 | Tuning then V7, separate tables | Met | cells keyed (arm, table); `check_validation_allowed`; `test_no_pooling_across_arms_tables_or_opponents`, `test_validation_refused_before_the_tuning_table_is_written` |
| 3 | One frozen checkpoint, SHA-256 recorded | Met | `load_checkpoint` (mandatory SHA, hash checked at load), `make_header` records it; one `net` object serves every arm |
| 4 | Replay gate first on a small slice; sampled rows refused on failure | Met | `replay_gate`, `test_replay_gate_passes_on_a_small_slice`, `test_replay_gate_fails_closed_on_a_mismatch`, `test_sampled_rows_are_refused_when_the_replay_gate_fails`, `test_sampled_rows_are_refused_when_no_gate_was_run`, `test_run_refuses_without_a_passed_gate_and_over_budget_without_approval` |
| 5 | W/D/L, aborts, `draw:time_up` share, headline, outcome-table row | Met | `build_report`, `_headline`, `classify_cell`; `test_report_counts_and_headline`, `test_aborts_are_separate_from_draws_and_stay_in_the_denominator`, `test_outcome_table_is_exhaustive_per_section_8` |
| 6 | Starts vs conditions vs stochastic replicates; E1 helpers | Met | `execution_kinds`, `start_level_summary` reused unchanged; intervals only at 8 or more starts (`test_start_level_intervals_only_with_enough_starts`) |
| 7 | Fallback counts per arm and seat | Met | `fallback_table`, `test_fallbacks_are_counted_per_arm_and_seat` (NaN-logit net gives labelled WAIT fallbacks, counted) |
| 8 | Runtime and per-game cost, Python/platform | Met | `smoke`, `make_header`, `project_runtime`, `test_smoke_is_bounded_and_measures_cost`, `test_header_records_environment` |
| 9 | Greedy default untouched; no automatic inference change | Met | diff touches no `agents/`, `pop/`, `tools/`; `test_greedy_uses_the_unmodified_sampler_none_path` |
| 10 | Refuse H7 paths and any other opponent | Met | `test_refuses_every_opponent_but_baseline_4`, `test_refuses_h7_paths`, `test_refuses_weights_under_heldout`, `test_module_never_reads_held_out_or_imports_pygame`, `test_cli_refuses_other_opponent_and_h7_out` |
| 11 | Synthetic fixtures and a bounded smoke test, under 10 minutes | Met | random-init net only; smoke 28.8 s wall (below) |
| 12 | No full experiment, training or H7 | Met | none run; 24 smoke games and their replays only |

## Smoke test (measured, this machine)
Command (random-init weights from `ppo.init_params(seed=5)`, SHA-256 `74a9ab77...1e41a`, written to scratch outside the repo):
```
python -m evaluation.greedy_vs_sampled smoke --weights <scratch>/rand-init.json --sha256 74a9ab77792527499563589e1da1334dad0d8fa19b257775c6aabffbe6d1e41a --out <scratch>/smoke --conditions 2 --seeds 30000,30001
```
Slice: the first 2 tuning and first 2 V7 conditions (sorted ids), 3 arms, seeds 30000 and 30001: 24 real games, full length (no cap), plus the gate (same process, two fresh processes with different `PYTHONHASHSEED`, greedy path, replay without policy, liveness, stream independence). **Gate passed (all six items).** Wall time for the whole smoke: **28.8 s**. Python 3.13.5 (uv venv, /opt/anaconda3 base), macOS Darwin 25.5 arm64.

Measured per-game wall cost (policy decisions in pure Python, deepcopy/threaded runner): mean **0.239 s**; by arm G **0.453 s** (greedy games drew to the 3,600-frame limit), S1 0.113 s, S05 0.151 s; max 0.98 s. The random-init sampled games all ended in quick losses (frames well below 3,600), so they are cheaper than a trained policy's will be.

Projection (`project_runtime`, the main 1,584 games, 48 greedy repeats, and 1,248 replay re-plays = 2,880 game-equivalents, weighted by arm counts): **435 s (7.2 min)** from the smoke mix, upper bound 986 s (16.4 min) if every game were replayed three times. This is almost certainly an underestimate, because the smoke's sampled games ended early. If every game ran to the limit like the greedy ones (0.45 s), the central projection is about 2,880 x 0.45 = 1,296 s, about **21.6 min**. **The real run will very probably exceed 10 minutes, so decision #205 requires Saad's explicit approval, quoted with `--approval`, before `run` starts;** `run` computes a conservative projection (dearest arm's measured cost for every game) from `gate.json` and refuses otherwise. The 1,584 main games alone take about 12 min at 0.45 s per game.

The smoke result rows are not an experiment result (random-init policy, 2 of 8 starts per table); do not read them.

## Tests run
```
uv run --all-extras pytest -q tests/test_TRXR_runner.py
49 passed
uv run --all-extras pytest -q tests/test_TRXR_runner.py tests/test_M4FA_sampler.py tests/test_M4FA_c2_qa.py
80 passed in 5.07s   (run before the 49th test was added; 49 passed in the final run below)
uv run --all-extras pytest -q tests/test_eval_suite.py tests/test_TRXR_runner.py
74 passed, 1 warning in 5.85s
```
Also ran, on the dirty tree before commit: `test_e1_i_*`, `test_eval_M3_pool`, `test_eval_registry`, `test_eval_t08fix1_h6`, `test_eval_t28prep_review`, `test_gate_w3_qa_T07_rl`: 120 passed; `test_eval_suite.py::test_a_real_heldout_run_is_claimed_once_per_frozen_policy` failed only because the tree was dirty (decision #64 clean-tree guard); it passes on the committed tree (74 passed above). Full suite not run: the orchestrator holds that slot.

## Findings
No findings. Items for QA to look at, not defects:
- `replay_gate` is only run on a slice; the full replay set (`replay_set`) is selected and tested but the full-scale re-play loop over it (after the real rows exist) is not wired into a sub-command. `replay_set(rows)` returns the set, `replay_gate` verifies the mechanism. If QA wants the full-set replay as a command, that is a small follow-up.
- Item 3 of the gate does not recompute `GREEDY_GOLDEN`; it compares against `make_rl_rival(sampling=None)` and relies on `tests/test_M4FA_sampler.py` for the golden hash (P2).
- Hash seeds in the fresh-process item are fixed at 1 and 2.
- `run` records the approval text in `header-<table>.json`; it cannot verify it came from Saad.

## Known limitations
- Reproducibility is on this platform and Python build only (`math.exp`; M4-FA note 3). Not claimed across machines or the web path.
- `starts=1` style counts in smoke output come from the 1-start slice; the real run has 8 starts per table, so intervals are wide (protocol section 6).
- Per-game cost depends on the checkpoint's game length; the projection above is from an untrained policy.
- Latency is the runner clock around the controller call (includes the macro executor), not the net forward alone.

## Unresolved findings
None.

## Requested next action
QA: review `evaluation/greedy_vs_sampled.py` and `tests/test_TRXR_runner.py` at `db89aae` against protocol sections 2 to 9 and #205; check the replay-set rule and the section 8 table; confirm no `agents/`, `pop/`, `tools/` change. Orchestrator: no checkpoint exists, so nothing runs; when one does, Saad must approve the checkpoint, the run and the over-10-minute budget.

## Student decision required
None for this task. Later: approval of the first checkpoint, of the run, and of the projected runtime above 10 minutes (#205).
