---
handoff_id: HO-FREEZE-TR3-fix
task_id: FREEZE-TR3-fix
date: 2026-12-08 ET
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
runtime_model: not visible to the agent
consumed: docs/final/orchestration/reports/FREEZE-TR3-qa.md@c621b0c (gate/FREEZE-TR3-qa); docs/final/orchestration/tasks/FREEZE-TR3-fix.md@main
reviewed_commit: c621b0c
source_branch: fix/FREEZE-TR3
status: done
---

# FREEZE-TR3-fix

## Defect F1: fixed
Root cause (QA, confirmed): `evaluation/pt6_eval.py:60` and `evaluation/tr3_criteria.py:183` each assigned a fresh subclass of `pop.versus_runner.VersusRunner` to `T.VersusRunner`, so the last import replaced the other's capture.

Repair (only those two modules):
- Each module now subclasses the current `T.VersusRunner`, so the wrappers stack. The tr3 `_CaptureRunner` keeps its `__init__` hook and `run`; pt6 `_CapturingRunner` keeps its `run`.
- Double-wrap guard: the wrap is skipped when a class with the module's marker (`_pt6_capture`, `_tr3_capture`) is already in `T.VersusRunner.__mro__` (reload-safe; module-level dicts are looked up at call time).
- No change to game logic, engine, `tr2_eval.py`, thresholds, starts, seeds or game counts.

## Tests
- Removed the strict-xfail marker (and the now-unused `pytest` import) in `tests/test_FREEZE_TR3_qa.py`; it passes.
- New `tests/test_FREEZE_TR3_fix.py` (3 tests): both captures (`P._LAST`, `C._CUR` snap and det) fill in a fresh process in each import order (pt6 first, tr3 first); reloading both modules leaves `T.VersusRunner` unchanged with one wrapper of each kind.
- Targeted (qa, fix, pt6, tr3_criteria, tr3_thresholds): 25 passed.

## Results unchanged
Scratch script (not committed): 5 games (conditions 0..3, opponents b4/dis/wpn, seed `GREEDY_SEED+i`, `max_frames=400`, ppo-scroll-run-3) printing `state_hash`, run in each import order, before (c621b0c) and after.
- Before: hashes identical across both orders, but only one capture filled per order (the bug).
- After: the same five hashes in both orders (97def167..., 8a93b97d..., 7b09a8dd..., 1a16dba5..., 97def167...); both captures filled in both orders.

## Full suite (clean tree, commit 48ecaa1; `uv run --frozen --all-extras pytest -q -p no:cacheprovider`)
`4358 passed, 71 skipped, 49 xfailed, 11 warnings in 591.79s` (0 failed).
Disclosure: an earlier full run on an uncommitted tree gave 3 failures (`test_eval_suite` claimed-once and two `test_qa_T08_probes` ledger tests), because the held-out ledger tests refuse a dirty tree (decision #64). Unrelated to the fix; they pass on the committed tree. Two full runs in total.

## For the Evaluation Specialist
Evaluation code hashes change (`pt6_eval.py`, `tr3_criteria.py`, and the test files in the manifest), so the frozen manifest checksum 12478b09...6790 must be redone. Results are identical (above). No training, H7, heldout or --live.
