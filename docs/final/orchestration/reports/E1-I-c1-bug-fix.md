---
handoff_id: HO-E1-I-c1-fix
task_id: E1-I-c1
date: 2026-12-03 (ET)
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/E1-I-c1.md@ab23eff ; docs/final/orchestration/reports/E1-I-eval.md@64dd109 ; docs/final/orchestration/reports/E1-I-qa.md@eb09cb4
source_branch: fix/E1-I-c1 (from 64dd109)
source_commit: see the commit holding this file
status: done (F1, N1, N4 repaired); two existing tests now disagree with the repair, listed below
scope: evaluation/e1_reporting.py, tools/eval/run_h7.py, tests/test_e1_i_c1_fixes.py (new)
---

# E1-I-c1: bug-fix report

Never opened `evaluation/heldout/H7*` or any ledger; never ran `run_h7` on H7. Synthetic files only. No existing test edited. Targeted tests only.

## Root causes and repairs
- **F1** `evaluation/e1_reporting.py` `start_level_summary`: `not_net_negative = n - neg` counted aborted starts as successes. Now `n - neg - aborted - flagged`; the exact interval keeps `n` as denominator, so an abort acts as a failure and cannot flatter it. New key `flagged_nondeterministic`.
- **N1** same file: `start_table` averaged a deterministic condition with several distinct state hashes. Each start row now carries `flagged_conditions` and `summary_class` (`aborted`, `flagged`, or the plain class). `start_level_summary` counts by `summary_class`, so a flagged start is in no positive, negative or neutral count and not in "not net negative". `class` is unchanged (see conflict 2).
- **N4** `tools/eval/run_h7.py`: D6 read only the ledger it was given and `--test-paths` skipped the frozen check whenever any path was non-default. `run_h7` gets `guard_ledger_path` (second ledger read for claims on the same sealed hash and written with each claim) and `guard_frozen_path` (frozen check applied when the ordinary one is None). `main` sets both to the real defaults whenever `--test-paths` is used with the real sealed `--h7`. A synthetic `--h7` adds no guard. Nothing opens H7 in tests.

## Tests
New: `tests/test_e1_i_c1_fixes.py` (9 tests; F1 x2, N1 x2, N4 x5).
```
uv run --all-extras pytest -q tests/test_e1_i_c1_fixes.py tests/test_eval_e1_i_gate2.py tests/test_e1_i_h7.py tests/test_e1_i_reporting.py tests/test_e1_i_variants.py tests/test_e1_i_docs.py tests/test_e1_i_qa.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_t41_fix5.py
2 failed, 179 passed in 3.21s
```
Full suite not run (orchestrator holds the slot).

## The two failures
1. `tests/test_eval_e1_i_gate2.py::test_an_aborted_start_is_not_counted_as_not_net_negative` (strict xfail): now XPASS, so strict makes it fail. This is the F1 flip. QA to remove the xfail marker.
2. `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run`: pre-existing, superseded by D6 (flag a in the QA report); not touched, Saad's call.

## Conflicts with existing characterisation tests (not edited)
1. `test_eval_e1_i_gate2.py::test_start_class_merges_opponents...` unaffected (N2 not in scope).
2. `test_a_deterministic_condition_with_two_outcomes_is_flagged_but_still_averaged` still passes because `start_table` keeps `class` as the plain mean (it asserts `neutral`). The summary no longer uses it. Its name now describes the table only; QA may retire it.
3. `test_t41_fix5.py` param `--ledger` with `--test-paths` expects `frozen_commit_path is None`. A stricter fix (refusing that combination) would break it, so the guard is passed through new keywords instead. Behaviour on the real file is still guarded.

## Not done
N2, N3, M1, the new freeze and the failing T41 test (out of scope, Saad decides). `docs/final/evaluation/PROTOCOL-E1-revised.md` not edited (not in scope); it could mention `summary_class` and the guard keywords.

## Student decision required
None.
