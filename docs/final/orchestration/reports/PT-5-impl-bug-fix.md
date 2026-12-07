---
handoff_id: HO-PT-5-impl-bug-fix
task_id: PT-5-impl
from: bug-fix
to: qa
configured_model: claude-sonnet-5-5
consumed: docs/final/orchestration/reports/PT-5-qa-defects.md@6938f37 (gate/PT-5-qa); docs/final/orchestration/reports/PT-47-INV-tech-lead.md@fe0a1d9 (task/PT-47-INV-r2); docs/final/orchestration/tasks/PT-5-impl.md@cf9cb78
branch: fix/PT-5-impl (from e9eb09c)
status: done
---

# PT-5-impl: gate cut stops at the last open cell

## Defects
PT-5-F1, F2, F3 (4 strict xfails): reproduced (xfail), fixed, un-xfailed (decorators removed; bodies untouched). The 4 controls still pass.

## Root cause
`Game._run/_step/_jump` (pop/engine.py) test `blocks()` once at planning; `_enter` then places the kid at the target without re-testing the path (R-C28). Left unchanged: single-player midterm behaviour.

## Fix (pop/versus.py, `Rival` only; `_fly_swords` and `Duel` untouched)
- `Rival._plan` (existing override): records the move's origin cell, clears the cut.
- `Rival._gate_cut(target)`: walks the cells from the origin to the target (target included) and returns the last open cell before the first cell whose gate bars; standing climb tests only its ledge cell.
- `Rival._tick`: every frame, records the first cut (so a gate that bars for one frame and rises again still cuts) and updates `plan["to"]`.
- `Rival._enter`: uses the recorded cut (or re-tests at arrival); a cut to the origin leaves the rival in place; no damage, same effect.
Out of scope, stated: hang climbs (origin is not the body cell) and hit pushes/recoil (`Duel._push`, not `_enter`) are not cut.

## Tests
- `tests/test_qa_pt5_gate_crossing.py`: 4 un-xfailed; 3 added (run into a slam ends at col 4 with 3 hearts; one-frame bar still cuts a flip; determinism). Not added: careful step, climb, both seats beyond the B mirror, leak test (see "Not done").
- D4 changes (every changed assertion): `tests/test_M3_qa_equivalence.py` GOLDEN "train" and "updates" regenerated (old values in a comment; "greedy" and "rows" unchanged, so it fixes 3 tests and `test_M3F_followups::test_default_stream...`); `tests/test_t44_qa.py` and `tests/test_t44c1_qa.py` `VERSUS_REPIN` f1b3c13 -> 9f13b87 (history in a comment). `test_M3_diagnostics` did not fail. Nothing else changed.
- RSM: `docs/RULE_SOURCE_MAP.md` row `R-V-PT5` (`design`, #249, #264.6, #266 D4).

## Results
- `uv run --all-extras pytest -q` before D4 changes: `9 failed, 3927 passed, 34 skipped, 12 xfailed` (the 9: 4 B2 goldens, 2 B1 pins, 3 dirty-tree ledger tests that need a committed tree).
- After (committed tree): `3937 passed, 35 skipped, 12 xfailed, 10 warnings in 755.98s`. One more skip than before (not investigated; no test was marked skipped by me).

## Not done / for QA
Careful-step, climb and recoil regression tests; leak test (the cut changes only the rival's own position and `plan["to"]`, no new observation field). Gate 2 applies (hazard behaviour seen by the policy; TR-2 evidence at V7-1/B will not hold, no retraining here). The B1 pin refers to 9f13b87; PT-4 (`_fly_swords`) will need its own re-pin on merge.
