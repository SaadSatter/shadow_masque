---
handoff_id: HO-INT-PT4-merge-tech-lead
task_id: INT-PT4-merge
date: 2026-12-07
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/INT-PT4-merge.md@a43601c
source_branch: int/PT-4-on-PT-5
source_commit: 4c49715
reviewed_commit: n/a
verdict: n/a
---

# INT-PT4-merge: tech-lead report

Status: done

## Work completed
Branch int/PT-4-on-PT-5 from origin/experiment/scroll (a94303f). Merged origin/gate/PT-4-impl-eval (7fa95d5) with --no-ff, merge commit 614b9b1. Only tests/test_t44_qa.py and tests/test_t44c1_qa.py conflicted (VERSUS_REPIN); pop/versus.py merged cleanly. A commit cannot name its own hash, so the merge commit kept the conflicted pin line as the PT-4 value (2bcd1a4), and the follow-up commit 4c49715 re-pinned `VERSUS_REPIN = "614b9b1"` (pop/versus.py is identical in 614b9b1 and the branch head). The comment keeps the whole history: f1b3c13, 9f13b87, 2bcd1a4. The lock mechanism is unchanged. Tests at 614b9b1 itself fail the pin until 4c49715; the head is what counts.

## Paths
tests/test_t44_qa.py, tests/test_t44c1_qa.py (pin and comment only). This report.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Merge, no force, no rewrite; only VERSUS_REPIN resolved | yes | merge 614b9b1, pin commit 4c49715 |
| 2 | pop/versus.py has PT-5 gate cut and PT-4 throw change | yes | `git diff a94303f -- pop/versus.py` shows only the PT-4 release_sword and flight-stop hunks; the R-V-PT5 `_cut` code (lines ~145-175) is retained |
| 3 | Full suite once, real line | yes | below, on the clean committed head 4c49715 |
| 4 | PT-4 and PT-5 QA/eval files explicitly | yes | below |

## Tests run
```
uv run --all-extras pytest -q
3983 passed, 34 skipped, 12 xfailed, 10 warnings in 1041.23s (0:17:21)

uv run --all-extras pytest -q tests/test_pt4_impl_eval.py tests/test_pt4_impl_qa.py tests/test_pt4_throw_qa.py tests/test_qa_pt5_gate_crossing.py tests/test_qa_pt5_impl_gate_cut.py tests/test_t44_qa.py tests/test_t44c1_qa.py
98 passed in 32.54s
```

## Findings
No findings. Note: an earlier full run with the pin edit uncommitted (dirty tree) gave 3 failed, 3980 passed (heldout ledger tests in test_eval_suite.py and test_qa_T08_probes.py, which need a clean tree). It passed after committing; the line above is the clean run. That run was the only other full run.

## Known limitations
Intermediate commit 614b9b1 fails the pin tests by construction.

## Unresolved findings
None.

## Requested next action
QA: review int/PT-4-on-PT-5 at 4c49715 (merge 614b9b1) before PR #72 merges.

## Student decision required
none
