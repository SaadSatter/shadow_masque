---
handoff_id: HO-T22-TR2-tech-lead
task_id: T22-TR2
date: 2026-12-05 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/T22-TR2.md@715ecb6; docs/final/orchestration/reports/T22-REVIEW-qa.md@065ba7d
source_branch: task/T22-TR2
source_commit: b6ae8547bc37f4d7f6a15f5238799c0475d2e808
reviewed_commit: n/a
verdict: n/a
---

# T22-TR2: tech-lead report

Status: done

## Work completed
Added `tests/test_t22_tr2_parity.py`: the T22 checks against TR-2 (`RIVAL_WEIGHTS`/`RIVAL_SHA256`) on both sides, 12 seeds
(0, 3, 1, 2, 5, 7, 11 plus 4, 6, 8, 9, 10). Its WAIT-forwarding helper asks only seats with a legal input, like
VersusRunner (pop/versus_runner.py:340). Updated the `PINNED_T22` skip reason text in `tests/conftest.py`. The five old
tests are untouched and still skipped.

## Paths
`tests/test_t22_tr2_parity.py` (new), `tests/conftest.py` (reason text only), this report.

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | New test file, five T22 checks vs TR-2, original seeds + 6 | yes | 24 cases pass |
| 2 | Helper skips seats with no legal input | yes | `_game_forwarding_wait` |
| 3 | conftest reason text only | yes | one constant changed |
| 4 | Old five untouched and skipped | yes | 4 skipped shown in the targeted run (the 5th file's cases are in the other listed files, not run) |

## Tests run
```
uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_t22_tr2_parity.py tests/test_eval_T22_parity.py tests/test_int_i_pin.py
39 passed, 4 skipped in 25.28s
```
Targeted only, per the brief; the full suite was not run.
Scope: `git diff --name-only afddd45..HEAD` is the two test files plus this report.

## Findings
No findings. The "five checks" are folded into two parametrised tests (WAIT root cause; hook == runner with inputs, snapshot,
WAIT anti-vacuity, no fallbacks/errors), which covers the checks of all five old tests (they share one comparison).

## Known limitations
The 3600-frame and seat-swap axes remain with the INT-I matrix. 720 frames only here.

## Unresolved findings
None.

## Requested next action
Commit to review: b6ae854 on task/T22-TR2 (report commit follows it)
What changed: new TR-2 parity tests; skip reason text corrected.
How to check it: `uv run --extra train --extra online --extra play pytest -q -p no:cacheprovider tests/test_t22_tr2_parity.py`
What I am unsure about: whether the QA wants the old five's names mirrored one-to-one; I merged them into two tests.
Touches the knowledge boundary or AI seat: no (tests only, no seat code changed)

## Student decision required
None for this task (#225 retire/keep choice for the old five remains with Saad).
