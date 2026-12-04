---
handoff_id: HO-TR-XR-c2-qa
task_id: TR-XR
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-XR-c2-bug-fix.md@0301796; docs/final/orchestration/reports/TR-XR-eval.md@1ee4769; docs/final/orchestration/reports/TR-XR-c1-qa.md@6179260
source_branch: gate/TR-XR-c2-qa
source_commit: see the final message (the commit that adds this file)
reviewed_commit: 0301796
verdict: ACCEPT
---

# TR-XR c2: QA re-check (Gate 1)

Targeted tests and a bounded smoke only. No full experiment, training, H7, paid call or full suite.

## Test changes (QA-owned, none in production code)
- `tests/test_TRXR_c1_qa.py`: removed both F3 strict-xfail markers (both now pass).
- `tests/test_TRXR_c1.py::test_verify_passes_and_report_requires_it`: per the orchestrator ruling (file created inside this unmerged line), the last two assertions now assert that the 5-row partial table is unreadable with "incomplete" in the reason (keeps the "report requires verify" intent and the F4 rule). The "readable after passing verify" intent moved to a new `test_complete_table_with_passing_verify_is_read`, which runs one complete planned tuning condition (`small` pattern: `tuning_conditions` monkeypatched to one condition) with capped games.
- `tests/test_TRXR_eval.py` marker left for the Evaluation Specialist: it XPASSes (strict), as expected.

## Acceptance
| Criterion | Met? | Evidence |
| --- | --- | --- |
| F4: incomplete table never yields an outcome row | Met | `test_any_missing_row_makes_every_arm_unreadable` (late sampled, greedy repeat, last row dropped): all arms unreadable, outcome rows "Unreadable: incomplete (n of N...)", no headline. Smoke CLI `report` on a 1-game tuning file: G cell "Unreadable: incomplete ... rows not read". The Gate 2 probe now XPASSes. |
| F4: `verify` fails incomplete tables | Met | `test_verify_requires_complete_tables`; CLI `verify` on partial rows-tuning.jsonl: `failed: ["rows_complete"]`, rc 1. |
| F3: recorded outcomes of replayed rows checked | Met | `test_verify_detects_edited_result_field` and `test_edited_outcome_of_non_member_sampled_row_is_not_read` pass without markers; c2 test covers status, fallbacks, reason edits; unedited rows pass. |
| Remove my two F3 markers | Done | see above |
| c1 conflict test updated, change recorded | Done | see above |
| Bounded smoke under 10 min | Met | random-init weights, `smoke --conditions 1 --no-fresh-process`: 18.6 s wall; projection 594.5 s (not over budget). |

## Tests
```
uv run --all-extras pytest -q tests/test_TRXR_c2.py tests/test_TRXR_c1_qa.py tests/test_TRXR_qa.py tests/test_TRXR_c1.py tests/test_TRXR_runner.py tests/test_M4FA_sampler.py tests/test_TRXR_eval.py
1 failed, 114 passed in 23.38s
```
The one failure is `tests/test_TRXR_eval.py::test_partial_table_is_not_read_as_a_finished_table`, `XPASS(strict)`: the Evaluation Specialist's F4 marker, expected, to be removed at its re-check. No other failure.

## Findings
- [cosmetic] Incomplete reason text reads "1 of 64 planned G games; table 3 of 1088": the two counts are per-arm and per-table, and are easy to misread. No action needed.
- [info] As the fix report states, outcomes of non-replayed rows are as recorded and not re-derived; the real-run report must say so. Fresh-process verify not run in smoke (`--no-fresh-process`); it is covered by `test_verify_fresh_processes_bounded`, which passed.

## Not checked
Full suite, 1,584-game verify, fresh-process CLI verify on full data, any trained checkpoint.
