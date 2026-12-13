---
task: INT-76-fix
role: bug-fix
to: qa
status: done
consumed: docs/final/orchestration/tasks/INT-76-fix.md@85c06ad
---
# INT-76-fix report

Branch `fix/INT-76`: base origin/gate/T14-HIDDEN-qa (57498b5), then `git merge --no-ff origin/experiment/scroll` (8babd41), merge commit ead2959. No conflicts; no VERSUS_REPIN change needed. Test fix commit: see branch head (before this report).

## Changes (tests/test_pt7_p1_qa2.py only, two assertions)
1. `test_reproduction_disguised_rival_picks_up_a_sword_by_play_and_stays_disguised`: `("drawn", True)` and `obs["disguised"] is True` became `("drawn", False)` and `obs["disguised"] is False` (armed still True), per #264.6 / #277 (pickup breaks the disguise). Old to new is documented in a comment. Test name kept.
2. `test_no_engine_files_changed_by_r2`: diff base 3c6ebcd to `dab7c21` instead of `HEAD`; same path list, same empty-output assertion. Comment added.

## Result
First full run (dirty tree, before commit): 3 failed, 4156 passed; the 3 failures were the held-out ledger tests refusing a dirty tree (my own uncommitted edit), not a defect. Rerun on the clean committed tree, `uv run --all-extras pytest -q`:
`4159 passed, 67 skipped, 41 xfailed, 10 warnings in 970.17s` (0 failed).

Counts separated: failed 0; skipped 67; xfailed 41; passed 4159. Both named tests pass.

## Behaviours confirmed present
PT-7 p1 files (tests/test_pt7_p1_*, evaluation/pt7_p1_*), pickup-breaks-disguise in pop/versus.py:454 (#277), and T14 tests (test_gate_t14_*, test_gate_w3_*T14fix1*) all present and passing.
