---
handoff_id: HO-T41-fix5-tech-lead
task_id: T41-fix5
date: 2026-12-02 19:45 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T41.md@a0d83c3 (T41-fix5), docs/final/orchestration/reports/T41-fix4-qa.md@4f05678
source_branch: task/T41-fix5
source_commit: 77f6611
reviewed_commit: n/a
verdict: n/a
---

# T41-fix5: tech-lead report

Status: done

## Work completed
Branch `task/T41-fix5` from `gate/T41-fix4-qa` 4f05678. Failing tests first (a5ddfb8: 2 failed, 7 passed), then the fix (77f6611). `tools/eval/run_h7.py` changed by two lines of logic:
- QA-F1: `check_frozen` runs `git diff --name-only --no-renames frozen..HEAD`, so a rename onto an allowed path lists the deleted old path and is refused (also independent of `diff.renames` config).
- QA-F2: `main` passes `frozen_commit_path=None` only when `--test-paths` is given AND a non-default path is in use. `--frozen-commit-file` still wins when given; all-default paths (with or without `--test-paths`) always get `DEFAULT_FROZEN`.

## Paths
- `tools/eval/run_h7.py` (changed)
- `tests/test_t41_fix5.py` (new, 9 tests, reuses QA's helpers from `tests/test_t41_fix4_qa.py`, which is unedited)
- this report

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | QA-F1 rename refused | yes | `test_rename_onto_an_allowed_name_is_refused`, `..._even_when_git_config_disables_rename_detection`; plain seal still passes |
| 2 | QA-F2 default paths always check | yes | `test_test_paths_with_default_paths_still_runs_the_frozen_check`; non-default `--h7/--manifest/--ledger` with `--test-paths` -> None; explicit `--frozen-commit-file` used; no `--test-paths` -> default |
| 3 | Scope | yes | diff vs 4f05678 touches only `tools/eval/run_h7.py` and `tests/test_t41_fix5.py` (plus this report); no existing-test edit, nothing under `agents/rl/weights`, no real H7, no training, no network |

## Tests run
```
uv run --frozen --all-extras pytest -q -rfs   (clean committed tree at 77f6611; load average 3.8 at end, 4.7 at start)
2 failed, 2785 passed, 33 skipped, 6 xfailed, 21 warnings in 456.19s (0:07:36)
```
The 2 failures are exactly QA's two strict xfails, which now XPASS (strict turns that into FAILED). I did not edit them, per the brief:
- `tests/test_t41_fix4_qa.py::test_rename_of_evaluator_onto_an_allowed_name_is_still_refused` (QA-F1): QA to remove the xfail marker.
- `tests/test_t41_fix4_qa.py::test_test_paths_flag_with_default_paths_must_not_skip_the_frozen_check` (QA-F2): QA to remove the xfail marker.
Once un-xfailed the expected line is 0 failed, 2787 passed, 6 xfailed (not run by me). The 6 xfailed and 33 skipped are pre-existing (same skip set as QA's fix4 run, for example PIL missing).

## Findings
No findings. Note: a direct `run_h7(...)` call without `frozen_commit_path` still skips the check; only the CLI is guarded (as QA already noted).

## Known limitations
Suite is red by exactly the two XPASS(strict) tests until QA un-xfails them.

## Unresolved findings
none

## Requested next action
QA: short check of `task/T41-fix5` at 77f6611 (report commit read from my final message), un-xfail the two tests above, rerun the suite. Then Gate 3; the integrated commit is the T42 frozen commit.

## Student decision required
none
