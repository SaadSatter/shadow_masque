---
handoff_id: HO-M3-F-c-qa
task_id: M3-F-c
date: 2026-12-03
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/M3-F-c-ml-agent.md@471300f
source_branch: gate/M3-F-c-qa
source_commit: see git log (head of gate/M3-F-c-qa)
reviewed_commit: 471300f
verdict: ACCEPT WITH NOTES
---

# M3-F-c QA (Gate 1)

## Acceptance criteria -> evidence
| Criterion | Result | Evidence |
| --- | --- | --- |
| Defaults sealed 0/2 (CLI and TrainConfig); aa2c0dd digests pass | met | `git diff 852d1d7 471300f -- tools/rl/train.py` shows defaults line differs by a comment only in that hunk; new test `test_sealed_defaults_cli_and_config`; `tests/test_M3_qa_equivalence.py` (aa2c0dd digests) passes in the run below |
| `test_M3_qa_metrics.py`, `test_M2_qa_independent.py` zero diff from 852d1d7 | met | `git diff 852d1d7 471300f --stat -- <both>` is empty |
| `--broad-eval-every 25 --broad-eval-seeds 1` enables one-seed check | met | `test_flags_enable_one_seed_check`; ml-agent cadence test (update 25 only) passes |
| Rename `slot`/`by_slot`/`by_pair_slot` complete, old keys/meanings unchanged | met | grep for `by_order`, `by_pair_order`, `["order"]` in all `*.py` outside worktrees: none. Diff of diagnostics.py is rename only; values first/second/unknown and `learner_first` unchanged; pre-M3-F keys (`all`, `by_opponent`, `by_group`, `by_seat`, `by_opponent_group`, `by_pair`, `duplicates`) untouched |
| No other change in `git diff 37ea1fb..471300f` | met | changed: tools/rl/train.py (defaults+comment), tools/rl/diagnostics.py (rename), 5 test files (rename/default asserts), the ml-agent report. Nothing else |

## Results
```
uv run --all-extras pytest -q tests/test_M3*.py tests/test_M2*.py tests/test_eval_M3F_gate2.py
96 passed in 23.80s
uv run --all-extras pytest -q tests/test_M3Fc_qa_independent.py
3 passed in 0.08s
```

## Findings
No blocker or major.
- minor (note): the ml-agent report's header says `source_commit: 9b5fcb1` while the report itself is at 471300f (the report-only commit on top). Not a code issue.
- note: the ml-agent report's test line (93 passed) omits `tests/test_eval_M3F_gate2.py`; I ran it too (96 total).
- note: tests in `tests/test_M3F_*` and `test_eval_M3F_gate2.py` were edited by the ml-agent (they are M3-F's own, not the frozen M2/M3 files). Within the brief.

## Not checked
Full suite, training, H7 (brief: targeted only). Older committed reports saying "start order" were left unedited, as stated.
