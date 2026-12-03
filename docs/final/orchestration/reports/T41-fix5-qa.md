---
handoff_id: HO-T41-fix5-qa
task_id: T41-fix5
date: 2026-12-02 19:50 ET
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/T41-fix5-tech-lead.md@b93fa70
source_branch: task/T41-fix5
source_commit: 77f6611
reviewed_commit: b93fa70
verdict: ACCEPT
---

# T41-fix5 short Gate 1: QA report

Branch `gate/T41-fix5-qa` from b93fa70. Test commit 8c1af90 removes exactly two
`@pytest.mark.xfail(strict=True, ...)` lines from `tests/test_t41_fix4_qa.py`
(the QA-F1 rename test and the QA-F2 `--test-paths` test). Nothing else edited.

## Acceptance
| # | Criterion | Met | Evidence |
| --- | --- | --- | --- |
| 1 | QA-F1: rename onto an allowed name refused | yes | `run_h7.py` diff: `git diff --name-only --no-renames`; my un-xfailed `test_rename_of_evaluator_onto_an_allowed_name_is_still_refused` passes; TL's config-independent test passes |
| 2 | QA-F2: `--test-paths` with default paths still checks frozen file | yes | `frozen_path = ... None if (args.test_paths and bad) else DEFAULT_FROZEN`, where `bad = non_default_paths(args)`; my un-xfailed `test_test_paths_flag_with_default_paths_must_not_skip_the_frozen_check` passes. Non-default paths with `--test-paths` still skip, as intended; `--frozen-commit-file` still wins |
| 3 | Scope | yes | diff vs 4f05678: only `tools/eval/run_h7.py` (2 logic lines), `tests/test_t41_fix5.py`, the TL report; no existing-test edit by TL; none under `agents/rl/weights`; no real H7, training, H6, paid call or network; no ports used |
| 4 | Full suite, 0 failures | yes | below |

## Full suite
Clean committed tree at 8c1af90 (`git status` empty before the run):
```
uv run --frozen --all-extras pytest -q -rfs
2787 passed, 33 skipped, 6 xfailed, 21 warnings in 449.46s (0:07:29)
```
Load average at start 3.25, at end 5.46. 0 failed. Skips and xfails match the
TL's pre-existing set (for example PIL missing).

## Findings
None. Residual, already noted: a direct `run_h7(...)` call without
`frozen_commit_path` still skips the check; only the CLI is guarded
(informational, unchanged since fix4).

## Fit to freeze for T42
Yes on content: code, tests and tools at 8c1af90 are green and carry no open
finding. Caveat (verified in `allowed_after_seal()`): the only paths allowed to
differ between the frozen commit and HEAD at run time are the seal data, seal
test and ledger files and the frozen-commit file. Orchestration docs are NOT in
that set, so this report commit and any later records commit differ from 8c1af90
outside the allowed set. The frozen commit recorded for T42 must therefore be
the final commit that will be HEAD at the real run (after all reports and
merges), not 8c1af90 itself, unless the run is made from a checkout at that
commit. Not tested: a real sealed H7 run (out of scope).

## Student decision required
none
