---
task: GUARD-DISARM
role: qa
to: orchestrator
status: complete
consumed: docs/final/orchestration/reports/GUARD-DISARM-bug-fix.md@deeb1b3a
reviewed_commit: deeb1b3a8e657f882acb3ee3929a396acf9fa0aa
brief: docs/final/orchestration/tasks/GUARD-DISARM-qa.md@1c18776e
branch: gate/GUARD-DISARM-qa
verdict: ACCEPT WITH NOTES
---

# GUARD-DISARM Gate 1 QA

Verdict: **ACCEPT WITH NOTES** (no blocker, major or minor defect; notes below).

## Criteria

| # | Criterion | Result | Evidence |
|---|---|---|---|
| 1 | Engine diff vs e514dce0 is only `isinstance(other, Rival)` in the windup disarm gate | met | `git diff e514dce0 deeb1b3a -- pop/` is one hunk in `Duel._contacts` (6 lines: condition re-wrapped, `and isinstance(other, Rival)` added, comment). Engine commit 899c1f7 exists. |
| 1b | Regression and probe coverage | met | Bug Fix's two tests in `tests/test_guard_disarm.py` plus my 44 probes in `tests/test_guard_disarm_qa.py`: both seats (attacker A or B, so both facings), heights high/mid/low, landing on windup frame 1 and frame 2, guard facing toward and away, each paired with a rival-vs-rival control that must still disarm (all 12 controls pass). After the landing the lunge resolves with the sword still held. A guard attack window with a rival landing never disarms the guard (6 cases). Mutation check: run on e514dce0 (pre-fix), the 12 guard-faces-attacker cases fail; the guard-faces-away cases pass on both (the `facing_me` clause already excluded them). So the probes catch the defect. |
| 2 | Test edits within #351 | met, with a note | Changed tests: `test_TR3_WIRE.py` (skip 899c1f7), `test_t44_qa.py`, `test_t44c1_qa.py` (`VERSUS_REPIN`), `test_eval_pt7_p1_eval.py` (hunk text), new `test_guard_disarm.py`. All edited files are on the #351 list. `test_TR3_FINAL`, `test_ai3_difficulty`, `test_bl3_baselines` untouched (not needed). No test removed, skipped, or weakened. The pt7_p1 hunk strip: the file is listed and the edit is an expectation about the `pop/versus.py` text (same method as the #349 facing strip, which it extends); it adds one `replace` and does not loosen the frozen hunk assertions. I judge it within #351. The orchestrator may want to say so on the record because it is text, not a checksum or commit pin. |
| 3 | TR-3 manifest diff | met | Only the `pop/versus.py` hash line and the `.sha256` line change. `shasum -a 256 PROTOCOL_MANIFEST.json` = `ace9abec...`, equals the `.sha256` file. No result row, control, threshold or `engine_commit` changed. ENGINE_CHANGE_NOTE "Second change (#351)" matches (engine 899c1f7, hash-only regeneration, Gate 2 question). `test_TR3_FINAL` and `test_TR3_WIRE` pass. |
| 4 | Clean full suite, fresh worktree, `-rf` | met | `uv run --extra train --extra online --extra play pytest -q -rf -p no:cacheprovider` at deeb1b3a, clean worktree: `4949 passed, 72 skipped, 49 xfailed, 30 warnings in 590.54s (0:09:50)`. No failures listed. Plain `uv run pytest -q` lacks numpy, so the extras are required. |
| 5 | GKTY-014 replay | met | Read-only from the main checkout (file sha256 `13c8e48e...` before and after; not copied or committed). `server.trace.replay`: on e514dce0 (pre-fix) hash = recorded `d93ecbf0...`; on deeb1b3a hash = `880c46f1...`, outcome `won:B`, 282 frames, inputs A 116 / B 47 (same as pre-fix). Both claims reproduced: outcome unchanged, hash differs. |

## Findings

None at blocker, major or minor level.

Notes (not defects):
1. The replay outcome is `won:B` before and after, so the recorded loss does not by itself show the fix helps the player; the disarm was only one event in that duel. Gate 2 should measure behaviour (the Bug Fix report already says so).
2. There is only one frame at which a stance can land inside the windup that the gate can see per windup frame; both windup frames were probed (landing before the first tick, and after one tick). Landing on a third tick is the active phase and is the normal block/hit path.
3. Bug Fix's guard test sets the guard's stance by hand rather than by the R-V15 reaction timer. My probes do the same; the R-V15 path itself was not separately driven. The engine condition is on the contact, so the risk is low.
4. Frozen TR-3 results are not re-run on the new engine (stated in ENGINE_CHANGE_NOTE); this is for Gate 2.

## Not done
No training, no paid calls, no production or existing test edits. No screenshots.
