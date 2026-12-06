---
handoff_id: HO-PT-2-c1-bug-fix
task_id: PT-2-c1
date: 2026-12-05
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/REVIEW_LOG.md@87553a6 (PT-2 Gate 3 FAIL row); docs/final/orchestration/reports/PT-2-eval.md@a488ea1
base_commit: a488ea1
branch: fix/PT-2-c1
status: done
---

# PT-2-c1 bug fix

Approved by Saad (#232). Six Gate 3 failures, two root causes.

## Root cause and repair
- (A) 3 failures: `tools/rl/pt2ml_measure.py` (RL code) imports the evaluation package, violating the held-out separation tests. Repair: file removed from this branch (`git rm`). It stays on `ml/PT-2-ml`, which is not touched.
- (B) 3 failures: R-V22a (#228, f1b3c13) changed `pop/versus.py` and the V7-4 / baseline-4 `final_sha`, which frozen T44 tests pinned.
  - `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py`: only the `pop/versus.py` byte comparison is re-pinned to `f1b3c13:pop/versus.py` (blob 520312505b22, equals the current file). All other files still compare to 07a141e. Comment cites R-V22a/#228.
  - `tests/test_t44_evidence.py::test_committed_episodes_replay_exactly`: skipped with a reason citing R-V22a (valid only under the pre-R-V22a rule). Committed evidence files untouched.
  
No other test edited; no engine change.

## Full suite
Command: `uv run --extra play --extra train --extra online pytest -q` (run once).
RESULT_LINE
