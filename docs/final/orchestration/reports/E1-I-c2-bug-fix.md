---
handoff_id: HO-E1-I-c2-fix
task_id: E1-I-c2
date: 2026-12-03 (ET)
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/tasks/E1-I-c2.md@8ad940e ; docs/final/orchestration/reports/E1-I-c1-qa.md@856dc76
source_branch: fix/E1-I-c2 (from 856dc76)
source_commit: see the commit holding this file
status: done (QA-F1, QA-F2 repaired); one existing test now disagrees with the repair, listed below
scope: tools/eval/run_h7.py, tests/test_e1_i_c2_fix.py (new)
---

# E1-I-c2: bug-fix report

Never opened `evaluation/heldout/H7*` or any ledger; never ran `run_h7` on H7. Tmp stand-ins only; `DEFAULT_*` are patched before any call to the new function.

## Root cause
- QA-F1: `run_h7` used `if frozen_commit_path ... elif guard_frozen_path`, and `main` passed a caller's `--frozen-commit-file` as `frozen_commit_path`, so the real frozen check never ran.
- QA-F2: `main` set `real_sealed` from the `--h7` path, so a byte copy elsewhere got no guard.

## Repair (`tools/eval/run_h7.py`)
- New `is_real_sealed(h7_path)`: true by path, or when the file's SHA-256 equals the real sealed file's hash or the hash the real manifest records (as D6 keys on `h7_sha256`).
- `main`: guards come from `is_real_sealed`. For the sealed set a custom `--frozen-commit-file` is not passed on as the frozen check.
- `run_h7`: `guard_frozen_path` is checked in addition to `frozen_commit_path` (no longer an `elif`).

## Tests
New `tests/test_e1_i_c2_fix.py` (4 tests): custom frozen file on the sealed file, byte copy plus copied manifest plus custom frozen file, manifest-hash match, an unrelated file not guarded.

```
uv run --all-extras pytest -q tests/test_e1_i_c2_fix.py tests/test_e1_i_c1_qa.py tests/test_e1_i_c1_fixes.py tests/test_t41_fix2_run_h7.py tests/test_t41_fix4.py tests/test_t41_fix4_qa.py tests/test_t41_fix5.py tests/test_e1_i_h7.py
```
Result: see the line in the hand-back message. Expected non-passes, none edited:
- The two strict xfails in `tests/test_e1_i_c1_qa.py` now XPASS (reported as failed under strict): QA removes the markers.
- `tests/test_t41_fix2_run_h7.py::test_a_different_policy_may_still_run`: pre-existing, superseded by D6.
- **`tests/test_t41_fix5.py::test_explicit_frozen_commit_file_is_used` now fails.** It runs `main` with `--test-paths --frozen-commit-file f` on the default real `--h7` and asserts `frozen_commit_path == f`. That is exactly the QA-F1 case (real sealed file plus custom frozen file), so it cannot hold with F1 fixed. It is not a synthetic-file test. QA or the orchestrator should retarget it to a non-sealed `--h7` stand-in. A custom frozen file still works for a genuinely different file.

Full suite not run (targeted only, as instructed).
