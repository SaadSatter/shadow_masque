---
handoff_id: HO-M3-F-c-ml-agent
task_id: M3-F-c
date: 2026-12-03
from: ml-agent
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent (orchestrator records the verified id in REVIEW_LOG.md)
consumed: docs/final/orchestration/tasks/M3-F-c.md@059e008; docs/final/orchestration/reports/M3-F-eval.md@37ea1fb; decision #203
source_branch: ml/M3-F-c
source_commit: 9b5fcb1
reviewed_commit: n/a
verdict: n/a
---

# M3-F-c: ml-agent report

## Changes
1. `tools/rl/train.py`: `broad_eval_every` 0 and `broad_eval_seeds` 2 restored (diff vs 852d1d7 is one comment). `tests/test_M3_qa_metrics.py` and `tests/test_M2_qa_independent.py` checked out from 852d1d7 (zero diff vs 852d1d7). M3-F tests now assert the 0/2 default and that `--broad-eval-every 25 --broad-eval-seeds 1` enables it; the cadence test sets 25/1 explicitly.
2. Rename in the new M3-F keys only: `order` -> `slot`, `by_order` -> `by_slot`, `by_pair_order` -> `by_pair_slot`; comments and test names say "start slot". Values (`first`/`second`/`unknown`) and the `learner_first` diag key are unchanged. Pre-M3-F keys untouched. Older committed reports that say "start order" were not edited.

Nothing else changed. No training, no H7, no held-out read, no weights.

## Tests
```
uv run --all-extras pytest -q tests/test_M3*.py tests/test_M2*.py
93 passed in 21.37s
```
Includes the M3 equivalence digests, M3F follow-ups, QA independent and Gate 2 tests. Full suite not run (brief: targeted only).

## Gate 2
No change to training behaviour; defaults are the sealed values.
