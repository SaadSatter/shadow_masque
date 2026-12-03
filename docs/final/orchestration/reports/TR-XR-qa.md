---
handoff_id: HO-TR-XR-qa
task_id: TR-XR
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-XR-tech-lead.md@578cf41; docs/final/orchestration/tasks/TR-XR-qa.md@3a32237; proposals/TR-X-greedy-vs-sampled.md@769e06c
source_branch: gate/TR-XR-qa
source_commit: 578cf41
reviewed_commit: 578cf41
verdict: ACCEPT WITH NOTES
---

# TR-XR: QA report (Gate 1)

Status: done. Reviewed `evaluation/greedy_vs_sampled.py` (873 lines) and `tests/test_TRXR_runner.py` at 578cf41 against protocol sections 2 to 9 and #205. Scope check: `git diff --name-only 5942015..578cf41` lists exactly the runner, its tests and the tech-lead report; no `agents/`, `pop/`, `tools/` change.

## Paths
- `tests/test_TRXR_qa.py` (new, 20 tests: 19 pass, 1 `xfail(strict)` for F1)
- this report

## Acceptance criteria to evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Plan: arms G/S1/S05, seeds 30000-30015, 1,584 games + 48 repeats (seed 30015, greedy only) | Met | `test_plan_counts_and_repeat_seed`; code `plan_games` L160 |
| 2 | Tuning then V7, separate tables, ordering | Met | `test_tuning_precedes_validation_in_conditions`; cells keyed (arm, table); `check_validation_allowed` refuses on 10 rows or no `--tuning-commit` (`test_validation_refused_with_incomplete_tuning`) |
| 3 | One weights SHA-256 across arms | Met for the run; weak on resume (F1) | single `net`, mandatory SHA checked at load, `run` refuses a gate for other weights (`test_run_refuses_gate_for_other_weights`) |
| 4 | Replay gate enforced before sampled rows are read | Met on the slice gate; full-set replay not wired (F2) | `build_report` returns `readable: False` with no or failed gate (`test_sampled_unreadable_without_gate_and_with_failed_gate`); `run` refuses without a passed gate (`test_run_refuses_without_gate_and_without_sha`) |
| 5 | Refusals: non-baseline-4, H7/held-out paths, run-1 weights, missing SHA, V7 before tuning, >10 min without approval | Met | `test_cli_refuses_each_other_opponent` (6 names), `test_h7_paths_refused` (incl. `..` and upper-case), missing SHA (rc 2 and argparse exit), over-budget (rc 2, blank approval refused); run-1 weights by code read (`INVALID_FOR_ENCODER`) and the tech-lead test |
| 6 | Report contents: W/D/L, aborts, time_up share, headline, outcome row, starts/conditions/replicates, fallbacks per arm and seat, runtime, platform | Met | smoke `report.txt` shows all; `test_outcome_rows_section_8` (6 cases, exact Fraction, strict inequalities, matches section 8 table); header records Python, platform, machine, numpy, commit, SHA, scenario hashes |
| 7 | Bounded smoke (<10 min, random-init) | Met | below |
| 8 | Cost projection method confirmed | Met with notes (N1, N2) | below |
| 9 | Full-replay sub-command assessed | Needed (F2) | below |
| 10 | Diff limited to runner, tests, report | Met | above |

## Tests run
```
uv run --all-extras pytest -q tests/test_TRXR_runner.py tests/test_M4FA_sampler.py tests/test_M4FA_c2_qa.py
80 passed in 5.89s
uv run --all-extras pytest -q tests/test_TRXR_qa.py
19 passed, 1 xfailed in 0.17s
```
Full suite not run (brief: targeted only).

## Smoke (re-run by QA)
```
python -m evaluation.greedy_vs_sampled smoke --weights <scratch>/rand.json --sha256 74a9ab77...1e41a --out <scratch>/smoke --conditions 2 --seeds 30000,30001
```
Same random-init net (`init_params(seed=5)`), 24 real games, gate (6 items) **passed**, wall **27.5 s**. Per game mean 0.192 s (G 0.349, S1 0.102, S05 0.124, max 0.497). The tech lead measured 0.239 mean and 0.453 for G; the difference is machine noise and confirms the order of magnitude. Smoke result rows are not an experiment result.

Projection method: `total = 1,584 + 48 + replays (3 x 288 replay-set + 384 gate-subset = 1,248) = 2,880` game-equivalents times a measured per-game cost. The arithmetic is correct. The smoke's central estimate (365 s, `needs_approval: false`) is below the 10-minute line because random-init sampled games end early. `run` instead applies the dearest arm's measured cost (greedy, full length) to all 2,880: about 2,880 x 0.35 = 1,000 s (16.8 min), above budget, so `run` demands a quoted approval. That conservative method is the right one. The real run on a trained policy will likely be 15 to 25 min.

## Findings
No blockers. Reproduced and unverified items, by severity.

- **[major, process] F2: the section 5 replay set cannot be verified at full scale.** The protocol fixes a replay set (all greedy games and repeats, sampled seeds 30000/30001, every sampled loss, time_up, abort or fallback) to be replayed in the same process, in two fresh `PYTHONHASHSEED` processes, and without the policy, and says every item passes before any sampled row is read. The runner only runs a slice gate (2+2 conditions x 2 seeds x 3 arms) before the run. `replay_set(rows)` exists but nothing replays it, and `build_report` marks sampled arms readable on the slice gate alone. Outcome-driven members (losses, draws) cannot exist before the rows do, so the gate as coded cannot cover them. Reproduce: read `_main` (`run`, `report`): no path calls `replay_set`. **Recommendation: yes, add a `verify` (full-replay) sub-command** that re-plays `replay_set(rows)` in-process, in two fresh processes (hash seeds 1 and 2) and via `runner_replay`, compares `state_hash` and `trace_sha`, and writes a `replay-full.json` that `report` requires; failed or absent means "replay not verified" for the affected arm. Its cost (3 x 288 plus outcome-driven) is already in the projection. Until it exists, a report must not say "replay verified" beyond the slice. Fine to approve the runner for the smoke, but this must land before the experiment's report is read.
- **[minor] F1: result rows carry no weights SHA.** `run_games` resumes by `game_id` only. Re-running `run` into the same `--out` with different weights (the gate would also need to be re-run, but a stale `rows-*.jsonl` is not checked) silently mixes two checkpoints in one table. Reproduction: `tests/test_TRXR_qa.py::test_rows_record_checkpoint_identity` (xfail strict, F1). Expected: each row (or the file header) records `weights_sha256`, and resume or `report` refuses a mismatch.
- **[minor] N1: smoke projection can say `needs_approval: false`** (365 s here) while the real run will need approval. The smoke label already says "do not read", but the field could be misread. Cosmetic-level; the `run` path is correct.
- **[minor] N2: per-arm cost in `gate.json` is the measured slice (full length, no cap unless `--max-frames` given).** If the gate is run with `--max-frames`, `run`'s projection uses capped, cheaper games and may skip the approval demand. Suggest `run` refuse a gate whose `slice.max_frames` is set.
- **[minor] N3: approval is any non-blank string**; `--tuning-commit` only has to resolve to some commit (HEAD qualifies), not to one containing the tuning rows. Both are acknowledged by the tech lead as unverifiable; a human check is needed.
- **[info] N4:** gate item 3 does not recompute `GREEDY_GOLDEN` (covered by `tests/test_M4FA_sampler.py`, passing); hash seeds fixed at 1 and 2. Acceptable.
- **[info]** `build_report` for sampled arms stays readable if the slice gate passed even when `gate.weights_sha256` differs from the rows' checkpoint (follows from F1).

No leak, determinism or engine issue found; the runner uses the shipped `VersusRunner` and `sampler=None` for greedy.

## Known limitations
- QA did not run the full 1,584 games, any trained checkpoint, H7 or the full suite.
- Reproducibility claims are for this machine and Python 3.13 only.

## Unresolved findings
F2 (add full-replay verification before the report is read), F1, N1 to N3.

## Requested next action
Orchestrator: verdict ACCEPT WITH NOTES. Route F2 and F1 (and N2) to the Tech Lead as a small follow-up before Evaluation Specialist Gate 2 or before any run; the experiment still waits for an approved checkpoint, the run and the over-10-minute budget (#205).
