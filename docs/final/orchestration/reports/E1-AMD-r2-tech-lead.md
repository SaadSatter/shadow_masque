---
handoff_id: HO-E1-AMD-r2-tech-lead
task_id: E1-AMD-r2
date: 2026-12-05 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/E1-AMD-r2.md@715ecb6; docs/final/orchestration/reports/E1-AMD-evaluation-specialist.md@cdac55a
source_branch: task/E1-AMD-r2
source_commit: 9678b30
reviewed_commit: n/a
verdict: n/a
---

# E1-AMD-r2: tech-lead report

Status: done

## Work completed
Base `task/E1-AMD` 9fe56c5 (merging `experiment/scroll` was already up to date). The brief cites `reports/E1-AMD-eval.md`; the file at cdac55a is `E1-AMD-evaluation-specialist.md`, which I read (note 1 is the numstat recommendation). Failing tests first (8778e14, collection ImportError), then the implementation (9678b30).
1. Real-repository append-only check now uses `no_deletions()`: `git diff --numstat` only, deleted == 0. No `-U0`, no diff body, no `show`. The synthetic-repo tests keep the full `only_appended` logic.
2. `frozen_commit_exempt()` in `tests/test_e1_i_docs.py`: `H7.frozen_commit` skips the seal-blob comparison only if its content is exactly one lowercase 40-hex SHA, a commit object, not the seal itself, and a descendant of aa2c0dd (`merge-base --is-ancestor`). Every other sealed path is compared as before.
Not touched: scenarios, scoring, criteria, run_h7, h7_decision, stats, single-claim tests. I did not run run_h7 and read no heldout file beyond what the exemption needs: at most the content of `H7.frozen_commit` (a SHA) through `git show`, only in the seal comparison.

## Paths
`tests/test_e1_i_docs.py`, `tests/test_e1_amd_ledger.py`, this report.

## Acceptance criteria → evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | real-repo check numstat only | yes | `no_deletions`; `test_the_real_repository_check_never_asks_git_for_ledger_content` spies every subprocess call |
| 2 | exemption only for descendant 40-hex SHA | yes | `test_a_descendant_sha_is_exempt`; 10 mutation cases (unrelated commit, seal itself, short, long, non-hex, uppercase, non-commit, empty, two lines, ref name) all not exempt |
| 3 | other seal checks unchanged | yes | exemption is path-gated; `test_the_exemption_is_only_for_the_frozen_commit_file` |
| 4 | failing tests first | yes | 8778e14 |

## Tests run
```
uv run --frozen --all-extras pytest -q tests/test_e1_amd_ledger.py tests/test_e1_i_docs.py tests/test_e1_i_t2.py tests/test_t41_fix2_run_h7.py
91 passed in 8.18s
```
Targeted only, as instructed; the full suite was not run. Scope: `git diff --name-only 9fe56c5..HEAD` is the two test files (plus this report).

## Findings
No findings. Residual (from the Evaluation Specialist): numstat alone cannot see an insertion before sealed lines with no deletion; Gate 3 reads the committed ledger after the run.

## Known limitations
`frozen_commit_exempt` also accepts any file named `H7.frozen_commit` for synthetic repos; the real call is gated on the exact `FROZEN` path. The existing test `test_sealed_h7_data_and_protocol_are_still_compared` was reworded (it asserted "not exempted").

## Requested next action
Commit to review: 9678b30 on task/E1-AMD-r2
What changed: ledger real-repo check reads counts only; `H7.frozen_commit` may move forward to a descendant SHA without failing the seal test.
How to check it: the targeted command above; mutate the file content in a synthetic repo as the parametrised cases do.
What I am unsure about: whether Saad wants the exemption to also accept the seal SHA itself (I refuse it; strict descendant).
Touches the knowledge boundary or AI seat: no (Gate 2 does not apply by code; the brief routes to the evaluation-specialist regardless)
