---
task: GUARD-DISARM
role: bug-fix
to: qa
status: complete
consumed: docs/final/orchestration/tasks/GUARD-DISARM.md@1c4a9fa6 (decision #351)
branch: fix/GUARD-DISARM
---

# GUARD-DISARM bug-fix report

## Merge
`origin/task/SWEEP-FACE` (tip 2348e3d2) merged into fix/GUARD-DISARM as a normal merge (e514dce0). No rebase, no force.

## Reproduction and root cause
`pop/versus.py` `Duel._contacts`, lunge windup branch (about line 1282): the gate checked only `isinstance(att, Rival)`,
so a Guard defender whose automatic stance copy (R-V15) landed on the lunge height during the windup produced a
"disarm" effect on the rival. R-V07 says a guard never disarms. Regression test
`tests/test_guard_disarm.py::test_guard_stance_landing_in_windup_does_not_disarm_the_rival` failed before the fix
(rival disarmed) and passes after; `test_rival_stance_landing_in_windup_still_disarms` pins that rival-vs-rival
disarm is unchanged.

## Fix (engine commit 899c1f7)
One added condition: `isinstance(other, Rival)` in the windup disarm gate. Comment now cites #351.

## Re-pins (approved #351 list, pin-only)
- `PROTOCOL_MANIFEST.json` and `.sha256`: only the `pop/versus.py` code-hash entry changed (4907b780... -> 51b6c58b...; manifest sha256 ace9abec...). No result row, control file, threshold or `engine_commit` changed.
- `evaluation/results/TR3-CRITERIA/ENGINE_CHANGE_NOTE.md`: appended "Second change (#351)".
- `tests/test_t44_qa.py`, `tests/test_t44c1_qa.py`: `VERSUS_REPIN` 82af510 -> 899c1f7.
- `tests/test_TR3_WIRE.py`: the last-engine-commit check also skips 899c1f7.
- `tests/test_eval_pt7_p1_eval.py`: the hunk-text check strips the new `isinstance(other, Rival)` clause, same method as the #349 facing edit (the `gate` hunk text in `evaluation/pt7_p1_eval.py` is frozen). This is a pin edit to a file on the approved list, but it is a text-hunk pin rather than a checksum or commit pin; QA please confirm it is within #351.
- `tests/test_ai3_difficulty.py` and `tests/test_bl3_baselines.py` needed no further edit (ALLOWED_EDITS and the pop/versus.py exemption from SWEEP-FACE already cover it).
- `docs/RULE_SOURCE_MAP.md` R-V07: locator `tests/test_guard_disarm.py` added with #351; label unchanged (`design`).
No result pin failed (M3, baselines, T43/T44 keys, held-out ledger all pass). No test was removed, skipped or weakened.

## Full suite
Command: `uv run --extra train --extra online --extra play pytest -q -rf -p no:cacheprovider` (plain `uv run pytest -q` lacks numpy here), clean committed tree:

`4949 passed, 72 skipped, 49 xfailed, 30 warnings in 600.43s (0:10:00)`

A first run on a dirty tree gave 4 failures: the pt7_p1 hunk pin (fixed above) and three held-out ledger tests
(`test_eval_suite`, two in `test_qa_T08_probes`) that refuse a dirty tree (decision #64); they pass on a committed tree.
The ledger itself was not touched.

## GKTY-014 replay
The trace is untracked, read read-only from the main checkout (`traces/playtest/final-2026-12-17/duel-GKTY-014-seed0.json`), not modified or copied.
`server.trace.replay` on the fixed engine: outcome still `won:B`, 282 frames, same input counts, but the state hash is
880c46f1... versus the recorded d93ecbf0.... So the replay no longer matches the recorded hash (expected: the disarm no
longer occurs); the outcome fields happen to be equal. The trace was not edited.

## Notes
Behaviour change affects guarded duels; Gate 2 should assess. No training, no paid calls.
