---
handoff_id: HO-TR-XR-c2-fix
task_id: TR-XR
date: 2026-12-03 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-XR-eval.md@1ee4769; docs/final/orchestration/reports/TR-XR-c1-qa.md@6179260; tasks/TR-XR-c2.md@origin/main
source_branch: fix/TR-XR-c2
source_commit: see the final message (the commit that adds this file)
reviewed_commit: 1ee4769
status: done, with one test conflict for QA (see "Conflict")
---

# TR-XR c2: F4 completeness and F3 recorded outcomes

Files changed: `evaluation/greedy_vs_sampled.py`; new `tests/test_TRXR_c2.py`; this report. No existing test edited.

## Root cause
- F4: `build_report` (`_cell`/`_headline`) and `verify_replay_set` only ever looked at the rows given; nothing compared them with `plan_games`, so a resumed or interrupted `run` prefix verified and reported as finished.
- F3: `verify_replay_set` compared `state_hash` and `trace_sha` only, not the recorded `result`, `reason`, `status`, `fallbacks`, `sampler_fallbacks`, `policy_errors`.

## Repair
- `completeness(rows)`: per table with any rows, compares game ids with `plan_games` for that table (tuning 1,088 incl. repeats, validation likewise; a table with no rows is "not run"). Rows outside the plan do not count.
- `build_report(require_full=True)`: an incomplete table makes the greedy and both sampled cells `readable: False` with "Unreadable: incomplete (n of N planned ...)", and the section 8 outcome row for both sampled arms reads "Unreadable: incomplete (n of N planned games); rows not read, no outcome row." No headline is computed. `format_report` prints it. The report JSON gains a `completeness` block. For sampled arms the existing replay-gate and replay-verified reasons take precedence when they apply; incompleteness is shown once they pass (greedy always shows it).
- `verify_replay_set(..., require_complete=False)`: with True (the `verify` CLI now passes it) item `rows_complete` fails unless every table with rows is complete, so `verified_game_ids` cannot be a subset by omission. Default False keeps existing partial-row tests and `smoke` working.
- F3: new item `recorded_outcome` compares the six fields above against the in-process replay for every replay-set row; mismatches fail `verify`. Outcomes of non-replayed rows (ordinary sampled wins, seeds 30002+) are as recorded and were not re-derived; this is stated in the docstring and must be stated in the real-run report.
- `smoke` still uses `require_full=False`, so it does not show incomplete cells.

## Tests
```
uv run --all-extras pytest -q tests/test_TRXR_c2.py tests/test_TRXR_eval.py tests/test_TRXR_c1_qa.py tests/test_TRXR_qa.py tests/test_TRXR_c1.py tests/test_TRXR_runner.py tests/test_M4FA_sampler.py
4 failed, 110 passed in 25.99s
```
New `tests/test_TRXR_c2.py`: 8 passed (complete table read; three missing-row cases; verify completeness; three edited fields; unedited passes). Full suite and smoke not run (targeted only, per brief).

The 4 failures:
- Three are `XPASS(strict)`: `tests/test_TRXR_eval.py::test_partial_table_is_not_read_as_a_finished_table` (F4), `tests/test_TRXR_c1_qa.py::test_verify_detects_edited_result_field` and `::test_edited_outcome_of_non_member_sampled_row_is_not_read` (F3). The repair makes them pass; the Evaluation Specialist and QA remove the markers.
- **Conflict:** `tests/test_TRXR_c1.py::test_verify_passes_and_report_requires_it` (last two lines) asserts that a 5-row table (2 of 512 S1 planned games) with a passing `verified_game_ids` is read as `readable` under `require_full=True`. That is exactly the partial table F4 forbids, and it has the same call shape as the Gate 2 probe, so both cannot hold. I did not edit it. Needed: QA/Tech Lead update that test to use a complete planned table (the `small` fixture pattern in `tests/test_TRXR_c2.py` shows how) or assert the unreadable result. Its other assertions pass.

## Defects
F4 fixed; F3 fixed; not reproduced: none; escalated: none.
