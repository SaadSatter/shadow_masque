---
handoff_id: HO-TR-XR-c1-qa
task_id: TR-XR
date: 2026-12-03 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/reports/TR-XR-c1-bug-fix.md@b03534c; docs/final/orchestration/reports/TR-XR-qa.md@890aeea
source_branch: gate/TR-XR-c1-qa
source_commit: see the final message (the commit that adds this file)
reviewed_commit: b03534c
verdict: ACCEPT WITH NOTES
---

# TR-XR c1: QA re-check (Gate 1)

Status: done. Targeted tests only; no full experiment, training, H7 or full suite.

## Paths
- `tests/test_TRXR_qa.py`: removed the strict xfail marker on `test_rows_record_checkpoint_identity` (F1); nothing else touched.
- `tests/test_TRXR_c1_qa.py` (new, 8 probes: 6 pass, 2 `xfail(strict)` for F3)
- this report

## Acceptance
| Item | Met? | Evidence |
| --- | --- | --- |
| F2: `verify` replays full `replay_set` in-process, two fresh processes (hash seeds 1, 2), policy-free | Met | code `verify_replay_set` (greedy and loss/time_up/abort/fallback members); a skipped item is not a pass; CLI smoke: stray smoke rows (greedy seed 30001, not planned) made `verify` fail on `rows_checkpoint.unknown`, rc 1 |
| F2: `report` refuses sampled arms without matching, complete `replay-full.json` | Met | `report` CLI on smoke dir with failing `replay-full.json`: "replay not verified ... rows not read" for S1 and S05; probes: absent, passed False/None, other weights, partial coverage, rows without SHA, row appended after verify all unreadable |
| F1: rows carry weights SHA; resume refuses mismatch | Met | marker removed, test passes; probe with a foreign-SHA row mid-file refuses; rows without SHA refuse |
| N2: `run` refuses gate with `--max-frames` < 3600 | Met | CLI probe returns rc 2 |

## Tests
```
uv run --all-extras pytest -q tests/test_TRXR_c1_qa.py tests/test_TRXR_qa.py tests/test_TRXR_c1.py tests/test_TRXR_runner.py tests/test_M4FA_sampler.py
104 passed, 2 xfailed in 13.75s
```
Smoke (random-init net, scratch): `smoke --conditions 1` 35 s wall; `verify` on its 12 rows 16 s (real fresh processes ran, failed only on the stray-row check, correctly).

## Findings
- **[minor] F3: `verify` does not compare the row's recorded outcome.** `verify_replay_set` checks `state_hash` and `trace_sha` only. A row whose `result`/`status` was edited (hashes intact) passes `verify` and is read by `report`. Reproduce: `tests/test_TRXR_c1_qa.py::test_verify_detects_edited_result_field` and `::test_edited_outcome_of_non_member_sampled_row_is_not_read` (both xfail strict, F3: the second edits an aborted replay-set sampled row to "win"; report reads it). Expected: compare `result`/`status` (and fallbacks) with the replayed values. Needs a hand edit of a result file, so not reachable by the runner itself; non-member sampled rows (ordinary wins on seeds 30002+) are by protocol never replayed, so this cannot be fully closed for them.
- **[minor] F4: no completeness check.** Deleting rows (for example sampled losses) before `verify` is not detected; the report does not compare rows with the planned 1,584 + 48. Not tested.
- **[info]** N1, N3, N4 unchanged (out of scope per the fix report). `build_report` default `require_full=False` is used only by smoke and old tests; the `report` CLI always requires full.
- Full 1,584-game verify not run; synthetic and 12-row smoke only. Platform: this machine, Python 3.13.

## Requested next action
Orchestrator: ACCEPT WITH NOTES for F1, F2, N2. F3/F4 are tamper-evidence hardening for the Tech Lead, not blockers to Evaluation Specialist Gate 2.
