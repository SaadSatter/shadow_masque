---
handoff_id: HO-TR-XR-c2-eval
task_id: TR-XR
date: 2026-12-03 ET
from: evaluation-specialist
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: reports/TR-XR-c2-bug-fix.md@0301796; reports/TR-XR-c2-qa.md@13527f3; reports/TR-XR-eval.md@1ee4769; tasks/TR-XR-c2-eval.md@origin/main
source_branch: gate/TR-XR-c2-eval
source_commit: 13527f3
reviewed_commit: 13527f3
verdict: ACCEPT WITH NOTES
scope: Gate 2 re-check of F4 (completeness) and F3 (recorded outcomes) in evaluation/greedy_vs_sampled.py
next_action: orchestrator Gate 3; the real-run report must carry the F3 disclosure below
student_decision_required: no
---

# TR-XR-c2: evaluation re-check

Status: done. Targeted tests only. No smoke rerun (QA's 18.6 s smoke at 13527f3 is relied on and not re-derived), no full experiment, training, H7 or paid call.

## F4 (my blocker): closed
My strict-xfail probe `test_partial_table_is_not_read_as_a_finished_table` XPASSed at 13527f3 (the same call shape that previously read a partial table as finished). I removed its marker; it now passes as a plain test. Per the fix report and QA, `build_report(require_full=True)` marks every arm of an incomplete table unreadable with no headline or outcome row, and `verify` fails `rows_complete` on partial tables. The c1 test that conflicted was updated by QA to assert the unreadable result, and a complete-table positive test was added, so the rule is tested both ways.

## F3: adequate with disclosure
`verify` now compares recorded `result`, `reason`, `status`, `fallbacks`, `sampler_fallbacks` and `policy_errors` against the in-process replay for every replay-set row. Outcomes of rows outside the replay set (ordinary sampled games) are as recorded and not re-derived. That limit is acceptable for this protocol (the replay set is the audited sample, and state-hash and trace checks cover it), provided it is stated.

**Required disclosure in the real-run report:** "Outcomes of non-replayed rows were not independently re-derived; only replay-set rows had result, reason, status and fallback counts checked."

## Tests
```
uv run --all-extras pytest -q tests/test_TRXR_c2.py tests/test_TRXR_c1_qa.py tests/test_TRXR_qa.py tests/test_TRXR_c1.py tests/test_TRXR_runner.py tests/test_M4FA_sampler.py tests/test_TRXR_eval.py
115 passed in 25.77s
```
Full suite not run.

## Findings
- [cosmetic] QA's note stands: incomplete reason text mixes per-arm and per-table counts.
- [info] Fresh-process verify on full data and any trained checkpoint remain unchecked; no checkpoint exists, so nothing here is a result.

## Defects for Bug Fix
None.
