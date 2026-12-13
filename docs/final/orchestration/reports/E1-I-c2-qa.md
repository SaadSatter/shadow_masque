---
handoff_id: HO-E1-I-c2-qa
task_id: E1-I-c2
date: 2026-12-03 (ET)
from: qa
to: orchestrator
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/E1-I-c2-bug-fix.md@0223355 ; docs/final/orchestration/reports/E1-I-c1-qa.md@856dc76
reviewed_commit: 0223355
source_branch: gate/E1-I-c2-qa
source_commit: see the commit holding this file
verdict: ACCEPT WITH NOTES (QA-F1 and QA-F2 closed; no remaining bypass found; two existing tests disagree, flagged for Saad)
scope: re-check of QA-F1, QA-F2
status: done
student_decision_required: no
---

# E1-I-c2: QA (Gate 1 re-check)

Never opened `evaluation/heldout/H7*` or any ledger; never ran `run_h7` on H7. Tmp stand-ins only (`main` with `run_h7` stubbed, `DEFAULT_*` patched). Targeted tests only.

## Acceptance criteria -> evidence
| Criterion | Met? | Evidence |
| --- | --- | --- |
| QA-F1 closed (custom frozen file cannot replace the real check on the sealed set) | Met | `main` drops the custom file when `is_real_sealed`; `run_h7` checks `guard_frozen_path` in addition to `frozen_commit_path`. Former xfail passes with the marker removed |
| QA-F2 closed (byte copy guarded) | Met | `is_real_sealed` matches path, resolved path (symlink probe passes), real file hash, and manifest `sha256` (key matches `verify_sealed`). Former xfail passes with the marker removed |
| Real frozen check always applies to the sealed set | Met | Probes: custom frozen + `--ledger` + `--manifest` + copy + symlink all give `guard_frozen_path == DEFAULT_FROZEN` |
| Unrelated synthetic files unguarded | Met | Edited copy gets no guard; unrelated file keeps its custom frozen file; missing sealed file does not crash detection |
| No remaining bypass | Met within probes | Edited bytes are a different `h7_sha256` and so a different set under D6; without `--test-paths` any non-default path is refused |

## Findings
No new findings. Note: if the real sealed file and manifest are both unreadable, `is_real_sealed` is path-only, but then `verify_sealed` refuses the run anyway.

## Flag for Saad (existing tests, not edited)
- `tests/test_t41_fix5.py::test_explicit_frozen_commit_file_is_used` now fails. It runs `main --test-paths --frozen-commit-file f` on the default real `--h7` and asserts `frozen_commit_path == f`, which is exactly QA-F1. Retargeting it to a non-sealed `--h7` stand-in preserves its original intent (an explicit frozen file is used instead of the default) and the sealed-set case is now covered, with the opposite assertion, by `test_e1_i_c2_fix.py`. Recommend retargeting.
- `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run`: pre-existing, superseded by D6, untouched.

## Test adjustments
Removed the two strict xfail markers in `tests/test_e1_i_c1_qa.py` (both pass). Added `tests/test_e1_i_c2_qa.py` (4 probes).

## Tests run
```
uv run --all-extras pytest -q tests/test_e1_i_c2_qa.py tests/test_e1_i_c2_fix.py tests/test_e1_i_c1_qa.py tests/test_e1_i_c1_fixes.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_t41_fix5.py tests/test_e1_i_h7.py
2 failed, 112 passed
```
The 2 failures are the two existing tests above.

## Not checked
Full suite; `main()` on the real sealed file (would open it).
