---
handoff_id: HO-CI-T-tech-lead
task_id: CI-T
date: 2026-12-05 03:35 ET
from: tech-lead
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/CI-T.md@origin/main (fetched 2026-12-05)
source_branch: task/CI-T
source_commit: 41e1f46
reviewed_commit: n/a
verdict: n/a
scope: dev CI workflow only (.github/workflows/ci.yml); no test changed
next_action: QA reviews the diff and the run; orchestrator decides on the 6 platform-dependent M3 failures
student_decision_required: no
---

# CI-T: tech-lead report

Status: partial (timeout fixed; 6 pre-existing Linux-only test failures remain, not fixed)

## Work completed
Branch task/CI-T from experiment/scroll 8e35b97. Three workflow changes in `.github/workflows/ci.yml`: `timeout-minutes` 10 to 45; `--extra play` added to sync and run (pygame for t38); `fetch-depth: 0` on checkout (tests `git show` sealed commits 0fef4a5, aa2c0dd, 852d1d7). Draft PR #47 to experiment/scroll. No test skipped or weakened.

## Paths
`.github/workflows/ci.yml` and this report. Commits 0fbf20f (timeout, extra), 1d96c63 (YAML fix: a colon in a step name broke parsing; the first run failed as a workflow-file error), 41e1f46 (full history).

## Acceptance criteria -> evidence
| # | Criterion | Met? | Evidence |
| --- | --- | --- | --- |
| 1 | Jobs no longer cancelled by timeout | yes | run 47497900657: 3.11 job 10m22s, 3.12 job 16m16s; both reached the result line |
| 2 | Extras match test needs (pygame) | yes | skipped count fell 71 -> 34 with `--extra play` and full history |
| 3 | No test skipped or weakened | yes | diff touches only ci.yml |
| 4 | CI green | no | 6 failures, below |

## Tests run
CI, run 47497900657 (head 41e1f46):
```
6 failed, 3389 passed, 34 skipped, 7 xfailed, 21 warnings in 968.28s (0:16:08)   (3.12)
6 failed, 3389 passed, 34 skipped, 7 xfailed, 19 warnings in 614.09s (0:10:14)   (3.11)
```
Earlier run 47496755159 (shallow checkout) had 8 failed; the 2 extra were test_M5_qa_independent (git show 0fef4a5), fixed by fetch-depth 0. Local, macOS py3.13: `pytest -q tests/test_M3_diagnostics.py tests/test_M3_qa_equivalence.py tests/test_M3F_followups.py` gave `24 passed in 33.19s`. The full suite was not run locally.

## Findings
- [major] tests/test_M3_diagnostics.py (2), tests/test_M3_qa_equivalence.py (3), tests/test_M3F_followups.py (1): equality against pre-M3 code fails on ubuntu CI (digests differ per Python version: 7382eb87... on 3.12, 6848749e... on 3.11, expected 561569af...) and passes locally on macOS. Reproduced on CI only; likely platform or numpy float dependent. Not investigated further; no test changed (weakening forbidden). Needs a decision on whether these goldens are platform-pinned.
- [minor] Job durations are 10 to 16 min, so 45 min leaves ample margin.

## Known limitations
Job splitting not done; not needed. Web smoke (Playwright) passed on the same PR.

## Unresolved findings
The 6 M3 failures above.

## Requested next action
Orchestrator: decide how to handle the 6 Linux-only M3 failures (bug-fix, or an owner-approved platform marker). QA: review ci.yml at 41e1f46.

## Student decision required
none
